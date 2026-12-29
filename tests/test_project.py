import json
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.oneshot import _collect_full_dump
from src.config import CHARTS_DIR, PROJECT_ROOT, RESULTS_DIR, VALID_ROUTERS
from src.evaluator import evaluate_run, normalize_device
from src.faults import get_all_fault_cases
from src.lab_exec import lab_health_check
from src.llm import _extract_harmony_tool_calls, parse_diagnosis_json
from src.schemas import AgentRunResult
from src.tools import tool_check_interface_status, tool_show_running_config


class TestProjectSuite(unittest.TestCase):
    def test_parse_diagnosis_json_rejects_tool_args(self):
        self.assertEqual(parse_diagnosis_json('{"src": "H1", "dst": "10.2.2.20"}'), {})
        self.assertEqual(parse_diagnosis_json('{"node": "R1"}'), {})

    def test_parse_diagnosis_json_accepts_valid_fenced_and_plain(self):
        fenced = 'Analysis complete:\n```json\n{"faulty_device": "R2", "fault_category": "OSPF_Error", "fault_subcategory": "MTU_Mismatch"}\n```'
        res = parse_diagnosis_json(fenced)
        self.assertEqual(res.get("faulty_device"), "R2")
        self.assertEqual(res.get("fault_category"), "OSPF_Error")

        plain = 'Here is the JSON: {"faulty_device": "R6", "fault_category": "ACL_Error"}'
        res2 = parse_diagnosis_json(plain)
        self.assertEqual(res2.get("faulty_device"), "R6")
        self.assertEqual(res2.get("fault_category"), "ACL_Error")

    def test_extract_harmony_tool_calls(self):
        valid_tools = {"tool_show_ip_route", "tool_ping"}
        raw_leak = '<|start|>assistant<|channel|>commentary to=tool_show_ip_route <|constrain|>json<|message|>{"node": "R2"}<|call|>'
        calls = _extract_harmony_tool_calls(raw_leak, valid_tools)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["name"], "tool_show_ip_route")
        self.assertEqual(calls[0]["args"], {"node": "R2"})

        unknown_leak = '<|start|>assistant<|channel|>commentary to=tool_ssh <|constrain|>json<|message|>{"device": "R1"}<|call|>'
        self.assertEqual(_extract_harmony_tool_calls(unknown_leak, valid_tools), [])

    def test_evaluate_run_rules(self):
        # Passing run must have zero failure modes
        ok_res = AgentRunResult(
            case_id="PHY-01",
            category="Physical_Link",
            subcategory="Link_Down",
            gt_device="R1",
            system="single_agent",
            model="google/gemini-3.5-flash-lite",
            prediction={"faulty_device": "R1", "fault_category": "Physical_Link"},
            prompt_tokens=30000,
            completion_tokens=1000,
            total_tokens=31000,
            tool_calls_count=10,
            tool_trace=[{"step": 1, "tool": "tool_check_interface_status", "args": {"node": "R1"}}],
            hit_cutoff=True,
        )
        evaluated = evaluate_run(ok_res)
        self.assertTrue(evaluated.strict_joint_correct)
        self.assertTrue(evaluated.evidence_backed_correct)
        self.assertEqual(evaluated.failure_modes, [])
        self.assertGreater(evaluated.cost_usd, 0.0)

        # Passing prediction with 0 tool calls on single_agent -> evidence_backed_correct must be False
        guess_res = AgentRunResult(
            case_id="PHY-01",
            category="Physical_Link",
            subcategory="Link_Down",
            gt_device="R1",
            system="single_agent",
            model="openai/gpt-oss-120b",
            prediction={"faulty_device": "R1", "fault_category": "Physical_Link"},
            prompt_tokens=1000,
            completion_tokens=200,
            total_tokens=1200,
            tool_calls_count=0,
            tool_trace=[],
        )
        evaluated_guess = evaluate_run(guess_res)
        self.assertTrue(evaluated_guess.strict_joint_correct)
        self.assertFalse(evaluated_guess.evidence_backed_correct)
        self.assertGreater(evaluated_guess.cost_usd, 0.0)

        # Ambiguous device like "R1-R2" must be rejected
        self.assertEqual(normalize_device("R1-R2"), "")
        self.assertEqual(normalize_device("R2"), "R2")

        # Budget_Exhausted (no repeated tools) vs Infinite_Loop (repeated tools)
        budget_fail = AgentRunResult(
            case_id="OSPF-01", category="OSPF_Error", subcategory="Missing_Network", gt_device="R1",
            system="single_agent", model="google/gemini-3.5-flash-lite",
            prediction={"faulty_device": "R4", "fault_category": "OSPF_Error"},
            hit_cutoff=True, tool_calls_count=12,
            tool_trace=[{"step": i, "tool": "tool_ping", "args": {"src": "H1", "dst": f"10.1.1.{i}"}} for i in range(1, 13)],
        )
        self.assertEqual(evaluate_run(budget_fail).failure_modes, ["Budget_Exhausted"])

        loop_fail = AgentRunResult(
            case_id="OSPF-01", category="OSPF_Error", subcategory="Missing_Network", gt_device="R1",
            system="single_agent", model="google/gemini-3.5-flash-lite",
            prediction={"faulty_device": "R4", "fault_category": "OSPF_Error"},
            hit_cutoff=True, tool_calls_count=12,
            tool_trace=[{"step": 1, "tool": "tool_ping", "args": {"src": "H1", "dst": "10.2.2.20"}}] * 2,
        )
        self.assertEqual(evaluate_run(loop_fail).failure_modes, ["Infinite_Loop"])

    def test_fault_cases_count_and_no_hint_leakage(self):
        cases = get_all_fault_cases()
        self.assertEqual(len(cases), 40)
        cat_counts = Counter(c.category for c in cases)
        expected = {
            "Physical_Link": 8,
            "OSPF_Error": 8,
            "BGP_Error": 8,
            "ACL_Error": 8,
            "Interface_IP_Error": 8,
        }
        self.assertEqual(dict(cat_counts), expected)

        forbidden = [
            "EXSTART",
            "Idle (Admin)",
            "wrong BGP neighbor IP",
            "subnet mask is misconfigured",
            "administratively down",
            "has no OSPF neighbors",
            "IP conflict",
        ]
        for c in cases:
            for phrase in forbidden:
                self.assertNotIn(phrase.lower(), c.symptom.lower(), f"Leakage in {c.case_id}: {phrase}")

    def test_verifier_impact_buckets_and_final_labels(self):
        from scripts.analyze_and_plot import (
            VERIFIER_APPROVED_FIRST,
            VERIFIER_NOT_VERIFIED,
            VERIFIER_RETRIED,
            classify_verifier_bucket,
        )

        self.assertEqual(classify_verifier_bucket(0), VERIFIER_NOT_VERIFIED)
        self.assertEqual(classify_verifier_bucket(1), VERIFIER_APPROVED_FIRST)
        self.assertEqual(classify_verifier_bucket(2), VERIFIER_RETRIED)
        self.assertEqual(classify_verifier_bucket(3), VERIFIER_RETRIED)

        ver_rows = json.loads((RESULTS_DIR / "verifier_impact.json").read_text(encoding="utf-8"))
        actual = {(r["model_label"], r["vr_bucket"]): r for r in ver_rows}
        expected_counts = {
            ("GPT-5.4-Nano", VERIFIER_NOT_VERIFIED): 37,
            ("GPT-5.4-Nano", VERIFIER_APPROVED_FIRST): 3,
            ("Gemini-3.5-Flash-Lite", VERIFIER_NOT_VERIFIED): 19,
            ("Gemini-3.5-Flash-Lite", VERIFIER_APPROVED_FIRST): 15,
            ("Gemini-3.5-Flash-Lite", VERIFIER_RETRIED): 6,
        }
        self.assertEqual({key: row["n"] for key, row in actual.items()}, expected_counts)
        self.assertEqual(sum(row["n"] for row in ver_rows), 80)

        # vr=0 is a budget cutoff BEFORE the Verifier, not a round-1 approval.
        self.assertEqual(actual[("GPT-5.4-Nano", VERIFIER_NOT_VERIFIED)]["strict_joint_pct"], 8.1)
        self.assertEqual(actual[("GPT-5.4-Nano", VERIFIER_APPROVED_FIRST)]["strict_joint_pct"], 33.3)
        self.assertEqual(actual[("Gemini-3.5-Flash-Lite", VERIFIER_NOT_VERIFIED)]["strict_joint_pct"], 15.8)
        self.assertEqual(actual[("Gemini-3.5-Flash-Lite", VERIFIER_APPROVED_FIRST)]["strict_joint_pct"], 80.0)
        self.assertEqual(actual[("Gemini-3.5-Flash-Lite", VERIFIER_RETRIED)]["strict_joint_pct"], 33.3)

        summary_md = (RESULTS_DIR / "summary_tables.md").read_text(encoding="utf-8")
        self.assertIn("D3 Final v3", summary_md)
        self.assertNotIn("Clean v2", summary_md)
        self.assertIn(VERIFIER_NOT_VERIFIED, summary_md)

        slides_html = (PROJECT_ROOT / "deliverables/slides/SLIDES_NT539_D3.html").read_text(encoding="utf-8")
        self.assertNotIn("Clean v2", slides_html)
        self.assertIn("Bản cuối v3", slides_html)

        report_html = (PROJECT_ROOT / "deliverables/reports/REPORT_NT539_D3.html").read_text(encoding="utf-8")
        self.assertIn(VERIFIER_NOT_VERIFIED, report_html)
        self.assertIn("24/80 (30.0%)", report_html)
        self.assertIn("selection bias", report_html)

    def test_oneshot_collect_full_dump(self):
        dump = _collect_full_dump()
        self.assertGreater(len(dump), 15000)
        for r in VALID_ROUTERS:
            self.assertIn(f"=== {r} ===", dump)
        for section in [
            "[ip addr]", "[ip link]", "[tc]", "[iptables]",
            "[ospf neighbor]", "[bgp summary]", "[ip route]", "[running-config]",
        ]:
            self.assertEqual(dump.count(section), len(VALID_ROUTERS), section)
        self.assertIn("=== R10 ===", dump)
        self.assertIn("router bgp 65001", dump)
        self.assertIn("router bgp 65002", dump)

    def test_analyzer_separates_unanswered_api_errors(self):
        import tempfile
        from scripts.analyze_and_plot import load_dataframe, write_summary

        base = {
            "category": "Physical_Link", "subcategory": "Link_Down",
            "gt_device": "R1", "system": "oneshot",
            "model": "openai/gpt-5.4-nano-2026-03-17",
            "prediction": None, "top1_device_correct": False,
            "root_cause_correct": False, "strict_joint_correct": False,
            "evidence_backed_correct": False, "prompt_tokens": 0,
            "completion_tokens": 0, "total_tokens": 0, "latency_s": 1.0,
            "tool_calls_count": 0, "verifier_rounds": 0,
            "hit_cutoff": False, "failure_modes": ["Tool_Or_Parse_Error"],
            "error": "context_length_exceeded",
        }
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "runs.jsonl"
            answered = dict(base, case_id="PHY-01", error="")
            answered["prediction"] = {"faulty_device": "R1", "fault_category": "Physical_Link"}
            answered.update(top1_device_correct=True, root_cause_correct=True,
                            strict_joint_correct=True, evidence_backed_correct=True,
                            failure_modes=[], total_tokens=100)
            failed = dict(base, case_id="OSPF-01")
            src.write_text("\n".join(json.dumps(x) for x in (answered, failed)) + "\n", encoding="utf-8")
            df = load_dataframe(src)
            out = Path(tmp) / "out"
            write_summary(df, out, "Kiểm thử tách lỗi API")
            stats = json.loads((out / "summary_stats.json").read_text(encoding="utf-8"))[0]
            self.assertEqual(stats["n"], 2)
            self.assertEqual(stats["n_answered"], 1)
            self.assertEqual(stats["n_errors"], 1)
            self.assertEqual(stats["strict_joint_pct"], 50.0)
            self.assertEqual(stats["strict_joint_answered_pct"], 100.0)

    def test_topology_generator_scales(self):
        from src.topology_gen import build_topology

        for n, extra_links in ((6, 0), (10, 4), (70, 64), (150, 144)):
            bundle = build_topology(n)
            self.assertEqual(len(bundle["configs"]), n)
            self.assertEqual(len(bundle["links"]), 10 + extra_links)
            self.assertEqual(bundle["router_count"], n)
            self.assertEqual(bundle["metadata"]["router_count"], n)
            self.assertEqual(len(bundle["metadata"]["routers"]), n)
            self.assertIn(f"configs/R{n}.conf", bundle["configs"])
            self.assertIn(f"R{n}", bundle["metadata"]["routers"])
        with self.assertRaises(ValueError):
            build_topology(5)

        # R10 is a valid router on the 10-router lab and must normalize cleanly.
        self.assertEqual(normalize_device("R10"), "R10")
        self.assertEqual(normalize_device("R1-R10"), "")

    def test_tools_and_lab_health(self):
        self.assertTrue(lab_health_check(wait_sec=15, check_primary_path=True))
        acl_out = tool_show_running_config("R1", "iptables")
        self.assertIn("[iptables on R1", acl_out)
        iface_out = tool_check_interface_status("R1", "eth1")
        self.assertIn("-- ip -o addr --", iface_out)
        self.assertIn("-- ip -s link --", iface_out)
        self.assertIn("-- tc qdisc --", iface_out)

    def test_analyze_and_plot_outputs_exist(self):
        self.assertTrue((RESULTS_DIR / "benchmark_runs.jsonl").exists())
        self.assertTrue((RESULTS_DIR / "summary_stats.json").exists())
        self.assertTrue((RESULTS_DIR / "mcnemar_stats.json").exists())
        self.assertTrue((RESULTS_DIR / "verifier_impact.json").exists())
        self.assertTrue((RESULTS_DIR / "summary_tables.md").exists())
        for chart in [
            "1_accuracy_comparison.png",
            "2_accuracy_by_category.png",
            "3_tokens_and_latency.png",
            "4_tool_calls_distribution.png",
            "5_failure_modes.png",
        ]:
            self.assertTrue((CHARTS_DIR / chart).exists(), f"Missing chart {chart}")


if __name__ == "__main__":
    unittest.main()
