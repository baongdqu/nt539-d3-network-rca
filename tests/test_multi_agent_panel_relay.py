"""Offline protocol tests for V3 Parallel Panel and V4 Hierarchical Relay.

All models and laboratory tools are deterministic fakes. No test touches the
network, an LLM proxy or Containerlab.
"""

import copy
import json
import sys
import threading
import unittest
from pathlib import Path
from typing import Any, Callable, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.multi_agent_v3_panel import _default_budgets, run_multi_agent_panel
from src.agents.multi_agent_v4_relay import run_multi_agent_relay
from src.evaluator import evaluate_run
from src.faults import FaultCase
from src.tools import OPENAI_TOOLS, tool_check_interface_status


def _reply(content: str = "", calls: List[Dict[str, Any]] | None = None, pt: int = 13, ct: int = 5):
    return content, list(calls or []), pt, ct, pt + ct


def _call(name: str, args: Dict[str, Any], cid: str = "call_1"):
    return [{"id": cid, "name": name, "args": args}]


def _json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False)


def _case() -> FaultCase:
    return FaultCase(
        case_id="TEST-PANEL-RELAY-01",
        category="OSPF_Error",
        subcategory="MTU_Mismatch",
        symptom="Incident Alert: H1 cannot reliably reach H2; OSPF adjacency on the primary path flaps.",
        faulty_device="R2",
        ground_truth_explanation="Fixture only; never used by an architecture prompt.",
        evidence_commands=["show ip ospf neighbor"],
        recommended_fix="Align the MTU.",
        inject_fn=lambda: None,
        revert_fn=lambda: None,
        verify_cmd=("H1", ["ping", "-c", "1", "10.2.2.20"], 0),
    )


def _diagnosis(
    ids: List[str],
    device: str = "R2",
    category: str = "OSPF_Error",
    subcategory: str = "MTU_Mismatch",
) -> Dict[str, Any]:
    return {
        "faulty_device": device,
        "fault_category": category,
        "fault_subcategory": subcategory,
        "root_cause_explanation": "The cited raw record establishes this proposed router and mechanism.",
        "evidence_commands": ["show ip ospf neighbor"],
        "recommended_fix": "Correct the identified configuration/link.",
        "evidence_ids": list(ids),
    }


def _tools() -> Dict[str, Callable[..., str]]:
    def make_tool(name: str):
        def tool(**kwargs):
            return f"RAW::{name}::{json.dumps(kwargs, sort_keys=True)}::END-{name}"
        return tool

    return {entry["function"]["name"]: make_tool(entry["function"]["name"]) for entry in OPENAI_TOOLS}


def _detect_role(system: str) -> str:
    if system.startswith("You are the Data-plane"):
        return "path_specialist"
    if system.startswith("You are the Routing Control-Plane"):
        return "protocol_specialist"
    if system.startswith("You are the Policy, ACL"):
        return "policy_specialist"
    if system.startswith("You are the impartial **Chief Adjudicator**"):
        return "judge"
    if system.startswith("You are the **Field Surveyor**"):
        return "surveyor"
    if system.startswith("You are the **Mechanism Analyst**"):
        return "mechanism_analyst"
    if system.startswith("You are the **Red-Team Reviewer**"):
        return "red_team"
    raise AssertionError(f"Unrecognized system prompt: {system[:80]!r}")


class RoleChat:
    """Thread-safe deterministic fake model, routed by the role system prompt."""

    def __init__(self, handlers: Dict[str, Callable[[List[Dict[str, Any]], int, Any], Any]]):
        self.handlers = handlers
        self.calls: Dict[str, List[Dict[str, Any]]] = {}
        self.events: List[str] = []
        self._lock = threading.Lock()

    def __call__(self, model_name, messages, tools=None):
        system = messages[0].get("content", "") if messages else ""
        role = _detect_role(system)
        with self._lock:
            calls = self.calls.setdefault(role, [])
            n = len(calls)
            calls.append({"messages": copy.deepcopy(messages), "tools": tools})
            self.events.append(role)
        if role not in self.handlers:
            raise AssertionError(f"Unexpected LLM role: {role}")
        return self.handlers[role](messages, n, tools)


class TestParallelPanelV3(unittest.TestCase):
    def setUp(self):
        self.case = _case()
        self.tools = _tools()

    def _run(self, fake: RoleChat, **kwargs):
        return run_multi_agent_panel(
            self.case,
            "fake/panel-model",
            chat_fn=fake,
            tool_map=self.tools,
            max_tool_calls=kwargs.pop("max_tool_calls", 3),
            max_worker_steps=4,
            **kwargs,
        )

    def test_three_parallel_specialists_merge_global_ids_then_judge_arbitrates(self):
        def final(ids):
            return _reply(_json({"role_findings": "raw-specific finding", "provisional_diagnosis": _diagnosis(ids)}))

        fake = RoleChat({
            "path_specialist": lambda m, n, t: (
                _reply(calls=_call("tool_ping", {"src": "H1", "dst": "10.2.2.20"}))
                if n == 0 else final(["E1"])
            ),
            "protocol_specialist": lambda m, n, t: (
                _reply(calls=_call("tool_show_ip_ospf_neighbor", {"node": "R2"}))
                if n == 0 else final(["E1"])
            ),
            "policy_specialist": lambda m, n, t: (
                _reply(calls=_call("tool_show_running_config", {"node": "R2", "section": "acl"}))
                if n == 0 else final(["E1"])
            ),
            "judge": lambda m, n, t: _reply(_json(_diagnosis(["E1", "E2", "E3"]))),
        })
        res = self._run(fake, panel_budgets=[1, 1, 1])
        self.assertIsNone(res.error)
        self.assertEqual(res.architecture_version, "multi_agent_v3_panel")
        self.assertEqual(res.verification_status, "PANEL_ARBITRATED")
        self.assertEqual(res.terminal_reason, "judge_selected")
        self.assertEqual(res.tool_calls_count, 3)
        self.assertEqual(res.discovery_tool_calls, 3)
        self.assertEqual(res.verifier_tool_calls, 0)
        self.assertEqual(res.verifier_rounds, 0)
        self.assertEqual(res.evidence_count, 3)
        self.assertEqual([t["actor"] for t in res.tool_trace], [
            "path_specialist", "protocol_specialist", "policy_specialist"
        ])
        self.assertEqual([t["evidence_id"] for t in res.tool_trace], ["E1", "E2", "E3"])
        self.assertEqual([r["evidence_id"] for r in res.evidence_ledger], ["E1", "E2", "E3"])
        self.assertEqual({r["actor"] for r in res.evidence_ledger}, {
            "path_specialist", "protocol_specialist", "policy_specialist"
        })
        specialists = [d for d in res.dialogue_log if d.get("actor") in {
            "path_specialist", "protocol_specialist", "policy_specialist"
        }]
        self.assertEqual([
            d["provisional_diagnosis"]["evidence_ids"] for d in specialists
        ], [["E1"], ["E2"], ["E3"]])
        judge_call = fake.calls["judge"][0]
        self.assertIsNone(judge_call["tools"])
        judge_prompt = judge_call["messages"][1]["content"]
        self.assertIn("MERGED RAW EVIDENCE LEDGER", judge_prompt)
        for marker in ("RAW::tool_ping", "RAW::tool_show_ip_ospf_neighbor", "RAW::tool_show_running_config"):
            self.assertIn(marker, judge_prompt)
        self.assertIn("path_specialist", judge_prompt)
        self.assertEqual(res.prediction["faulty_device"], "R2")
        self.assertEqual(res.prediction["evidence_ids"], ["E1", "E2", "E3"])
        llm_calls = sum(len(v) for v in fake.calls.values())
        self.assertEqual(llm_calls, 7)
        self.assertEqual(res.prompt_tokens, 13 * llm_calls)
        self.assertEqual(res.total_tokens, 18 * llm_calls)
        evaluated = evaluate_run(res)
        self.assertTrue(evaluated.strict_joint_correct)
        self.assertTrue(evaluated.evidence_backed_correct)

    def test_one_specialist_exception_is_isolated_and_judge_still_runs(self):
        def boom(m, n, t):
            raise RuntimeError("specialist proxy down")

        def final(ids):
            return _reply(_json({"role_findings": "ok", "provisional_diagnosis": _diagnosis(ids)}))

        fake = RoleChat({
            "path_specialist": lambda m, n, t: _reply(calls=_call("tool_ping", {"src": "H1", "dst": "10.2.2.20"})) if n == 0 else final(["E1"]),
            "protocol_specialist": boom,
            "policy_specialist": lambda m, n, t: _reply(calls=_call("tool_show_running_config", {"node": "R1", "section": "acl"})) if n == 0 else final(["E1"]),
            "judge": lambda m, n, t: _reply(_json(_diagnosis(["E1", "E2"], category="Physical_Link"))),
        })
        res = self._run(fake, panel_budgets=[1, 1, 1])
        self.assertIsNone(res.error)
        self.assertEqual(res.verification_status, "PANEL_ARBITRATED")
        self.assertEqual(res.tool_calls_count, 2)
        self.assertEqual(len(res.evidence_ledger), 2)
        bad = [d for d in res.dialogue_log if d.get("actor") == "protocol_specialist"][0]
        self.assertIn("proxy down", bad["error"])
        judge_prompt = fake.calls["judge"][0]["messages"][1]["content"]
        self.assertIn("RAW::tool_ping", judge_prompt)
        self.assertIn("RAW::tool_show_running_config", judge_prompt)
        self.assertIn("proxy down", judge_prompt)

    def test_invalid_judge_uses_first_valid_specialist_with_correctly_mapped_ids(self):
        def final(ids):
            return _reply(_json({"role_findings": "ok", "provisional_diagnosis": _diagnosis(ids)}))

        fake = RoleChat({
            "path_specialist": lambda m, n, t: _reply(calls=_call("tool_ping", {"src": "H1", "dst": "10.2.2.20"})) if n == 0 else final(["E1"]),
            "protocol_specialist": lambda m, n, t: _reply(calls=_call("tool_show_ip_ospf_neighbor", {"node": "R2"})) if n == 0 else final(["E1"]),
            "policy_specialist": lambda m, n, t: _reply(calls=_call("tool_show_running_config", {"node": "R1", "section": "acl"})) if n == 0 else _reply("This is not JSON."),
            "judge": lambda m, n, t: _reply("I cannot decide, this is malformed."),
        })
        res = self._run(fake, panel_budgets=[1, 1, 1], max_judge_attempts=2)
        self.assertEqual(res.verification_status, "SPECIALIST_FALLBACK")
        self.assertEqual(res.terminal_reason, "judge_invalid_fallback")
        self.assertIn("Judge produced no valid grounded diagnosis", res.error or "")
        self.assertEqual(len(fake.calls["judge"]), 2)
        self.assertEqual(res.prediction["faulty_device"], "R2")
        self.assertEqual(res.prediction["evidence_ids"], ["E1"])
        self.assertEqual(res.tool_calls_count, 3)

    def test_multi_tool_call_cannot_overspend_or_execute_unknown_tool(self):
        seen: List[str] = []

        def counted_tool(**kwargs):
            seen.append(json.dumps(kwargs))
            return "RAW::counted"

        tools = dict(self.tools)
        tools["tool_ping"] = counted_tool

        def final(ids):
            return _reply(_json({"role_findings": "ok", "provisional_diagnosis": _diagnosis(ids)}))

        def greedy(m, n, t):
            if n == 0:
                return _reply(calls=[
                    {"id": "c1", "name": "tool_unknown", "args": {}},
                    {"id": "c2", "name": "tool_ping", "args": {"src": "H1", "dst": "10.2.2.20"}},
                    {"id": "c3", "name": "tool_traceroute", "args": {"src": "H1", "dst": "10.2.2.20"}},
                ])
            return final(["E1"])

        fake = RoleChat({
            "path_specialist": greedy,
            "protocol_specialist": lambda m, n, t: _reply(calls=_call("tool_show_ip_ospf_neighbor", {"node": "R2"})) if n == 0 else final(["E1"]),
            "policy_specialist": lambda m, n, t: _reply("bad") if n == 0 else _reply("bad"),
            "judge": lambda m, n, t: _reply(_json(_diagnosis(["E1", "E2"], category="Physical_Link"))),
        })
        res = run_multi_agent_panel(
            self.case, "fake/panel-model", chat_fn=fake, tool_map=tools,
            max_tool_calls=2, panel_budgets=[1, 1, 1], max_worker_steps=4,
        )
        self.assertEqual(len(seen), 1)
        self.assertEqual(res.tool_calls_count, 2)
        self.assertEqual([t["actor"] for t in res.tool_trace], ["path_specialist", "protocol_specialist"])
        self.assertTrue(res.hit_cutoff)
        greedy_msgs = fake.calls["path_specialist"][1]["messages"]
        tool_texts = [x["content"] for x in greedy_msgs if x.get("role") == "tool"]
        self.assertTrue(any("not available" in x for x in tool_texts))
        self.assertTrue(any("budget is exhausted" in x or "NOT executed" in x for x in tool_texts))

    def test_all_specialists_empty_returns_inconclusive_without_judge(self):
        fake = RoleChat({
            "path_specialist": lambda m, n, t: _reply("no tool, no diagnosis"),
            "protocol_specialist": lambda m, n, t: _reply("no tool, no diagnosis"),
            "policy_specialist": lambda m, n, t: _reply("no tool, no diagnosis"),
            "judge": lambda m, n, t: _reply(_json(_diagnosis(["E1"]))),
        })
        res = self._run(fake, panel_budgets=[1, 1, 1])
        self.assertEqual(res.verification_status, "INCONCLUSIVE")
        self.assertEqual(res.terminal_reason, "no_evidence_collected")
        self.assertEqual(res.tool_calls_count, 0)
        self.assertEqual(res.prediction, {})
        self.assertNotIn("judge", fake.calls)
        self.assertIn("No specialist executed", res.error or "")

    def test_default_panel_budget_is_weighted_but_keeps_team_cap(self):
        self.assertEqual(_default_budgets(3, 12), [3, 5, 4])
        self.assertEqual(sum(_default_budgets(3, 12)), 12)
        self.assertEqual(sum(_default_budgets(3, 11)), 11)

    def test_host_interface_probe_does_not_require_tc(self):
        from unittest.mock import patch

        with patch("src.tools.docker_exec", return_value=(0, "ok")) as exec_mock:
            result = tool_check_interface_status("H1", "all")
        self.assertIn("rc=0", result)
        command = exec_mock.call_args.args[1][-1]
        self.assertIn("command -v tc", command)
        self.assertIn("tc not installed on this node", command)


class TestHierarchicalRelayV4(unittest.TestCase):
    def setUp(self):
        self.case = _case()
        self.tools = _tools()

    def _run(self, fake: RoleChat, **kwargs):
        return run_multi_agent_relay(
            self.case,
            "fake/relay-model",
            chat_fn=fake,
            tool_map=self.tools,
            max_tool_calls=kwargs.pop("max_tool_calls", 3),
            stage_budgets=kwargs.pop("stage_budgets", [1, 1, 1]),
            max_stage_steps=4,
            **kwargs,
        )

    def test_ordered_handoff_revision_global_ledger_and_fresh_checks(self):
        def survey_final():
            return _reply(_json({
                "survey_summary": "Ping fails; R2 OSPF state needs scrutiny.",
                "suspects": [{"device": "R2", "layer": "OSPF", "why": "raw E1"}],
                "ruled_out": ["scheduled maintenance"],
                "working_thesis": _diagnosis(["E1"]),
            }))

        def redteam_final():
            return _reply(_json({
                "decision": "REVISE",
                "reason": "BGP output overturns the preliminary OSPF mechanism.",
                "challenges": ["The Surveyor had not looked at the BGP session."],
                "final_diagnosis": _diagnosis(
                    ["E1", "E2", "E3"], device="R3", category="BGP_Error", subcategory="Neighbor_Shutdown"
                ),
            }))

        fake = RoleChat({
            "surveyor": lambda m, n, t: (
                _reply(calls=_call("tool_ping", {"src": "H1", "dst": "10.2.2.20"}, "s1"))
                if n == 0 else survey_final()
            ),
            "mechanism_analyst": lambda m, n, t: (
                _reply(calls=_call("tool_show_ip_ospf_neighbor", {"node": "R2"}, "a1"))
                if n == 0 else _reply(_json(_diagnosis(["E1", "E2"])))
            ),
            "red_team": lambda m, n, t: (
                _reply(calls=_call("tool_show_ip_bgp_summary", {"node": "R3"}, "r1"))
                if n == 0 else redteam_final()
            ),
        })
        res = self._run(fake)
        self.assertIsNone(res.error)
        self.assertEqual(res.architecture_version, "multi_agent_v4_relay")
        self.assertEqual(res.verification_status, "REVISED")
        self.assertEqual(res.terminal_reason, "red_team_revision")
        self.assertEqual(res.prediction["faulty_device"], "R3")
        self.assertEqual(res.prediction["fault_category"], "BGP_Error")
        self.assertEqual(res.prediction["evidence_ids"], ["E1", "E2", "E3"])
        self.assertEqual(res.verifier_rounds, 1)
        self.assertEqual(res.discovery_tool_calls, 2)
        self.assertEqual(res.verifier_tool_calls, 1)
        self.assertEqual(res.tool_calls_count, 3)
        self.assertEqual(res.evidence_count, 3)
        self.assertEqual([t["actor"] for t in res.tool_trace], [
            "surveyor", "mechanism_analyst", "red_team"
        ])
        self.assertEqual([r["actor"] for r in res.evidence_ledger], [
            "surveyor", "mechanism_analyst", "red_team"
        ])
        self.assertEqual([r["evidence_id"] for r in res.evidence_ledger], ["E1", "E2", "E3"])
        self.assertEqual(fake.events[:2], ["surveyor", "surveyor"])
        self.assertEqual(fake.events[2:4], ["mechanism_analyst", "mechanism_analyst"])
        self.assertEqual(fake.events[4:6], ["red_team", "red_team"])
        analyst_prompt = fake.calls["mechanism_analyst"][0]["messages"][1]["content"]
        self.assertIn("RAW::tool_ping", analyst_prompt)
        self.assertIn("working_thesis", analyst_prompt)
        red_prompt = fake.calls["red_team"][0]["messages"][1]["content"]
        self.assertIn("RAW::tool_ping", red_prompt)
        self.assertIn("RAW::tool_show_ip_ospf_neighbor", red_prompt)
        self.assertIn('"fault_category": "OSPF_Error"', red_prompt)
        self.assertTrue(all(len(v) == 2 for v in fake.calls.values()))
        llm_calls = sum(len(v) for v in fake.calls.values())
        self.assertEqual(res.prompt_tokens, 13 * llm_calls)
        self.assertEqual(res.total_tokens, 18 * llm_calls)
        evaluated = evaluate_run(res)
        self.assertFalse(evaluated.strict_joint_correct)
        self.assertFalse(evaluated.evidence_backed_correct)

    def test_uphold_and_invalid_revise_paths(self):
        fake = RoleChat({
            "surveyor": lambda m, n, t: (
                _reply(calls=_call("tool_ping", {"src": "H1", "dst": "10.2.2.20"})) if n == 0
                else _reply(_json({
                    "survey_summary": "broad", "suspects": [], "ruled_out": [],
                    "working_thesis": _diagnosis(["E1"]),
                }))
            ),
            "mechanism_analyst": lambda m, n, t: _reply(_json(_diagnosis(["E1"]))),
            "red_team": lambda m, n, t: _reply(_json({
                "decision": "UPHOLD",
                "reason": "Raw E1 supports the same exact mechanism.",
                "challenges": ["Considered a link fault; E1 rules it out."],
                "final_diagnosis": _diagnosis(["E1"]),
            })),
        })
        res = run_multi_agent_relay(
            self.case, "fake/relay-model", chat_fn=fake, tool_map=self.tools,
            max_tool_calls=2, stage_budgets=[2, 0, 0], max_stage_steps=4,
        )
        self.assertIsNone(res.error)
        self.assertEqual(res.tool_calls_count, 1)
        self.assertEqual(res.discovery_tool_calls, 1)
        self.assertEqual(res.verifier_tool_calls, 0)
        self.assertEqual(res.verification_status, "UPHELD")
        self.assertEqual(res.terminal_reason, "red_team_upheld")
        self.assertEqual(res.prediction["faulty_device"], "R2")
        self.assertEqual(res.prediction["evidence_ids"], ["E1"])
        self.assertEqual([r["actor"] for r in res.evidence_ledger], ["surveyor"])

        fake_bad = RoleChat({
            "surveyor": lambda m, n, t: (
                _reply(calls=_call("tool_ping", {"src": "H1", "dst": "10.2.2.20"})) if n == 0
                else _reply(_json({
                    "survey_summary": "broad", "working_thesis": _diagnosis(["E1"])
                }))
            ),
            "mechanism_analyst": lambda m, n, t: _reply(_json(_diagnosis(["E1"]))),
            "red_team": lambda m, n, t: _reply(_json({
                "decision": "REVISE",
                "reason": "Claimed a new problem but cited a nonexistent record.",
                "challenges": ["unproven"],
                "final_diagnosis": _diagnosis(["E999"], device="R6", category="BGP_Error"),
            })),
        })
        res_bad = run_multi_agent_relay(
            self.case, "fake/relay-model", chat_fn=fake_bad, tool_map=self.tools,
            max_tool_calls=2, stage_budgets=[1, 0, 0], max_stage_steps=4,
        )
        self.assertEqual(res_bad.verification_status, "REVIEW_INVALID_FALLBACK")
        self.assertEqual(res_bad.terminal_reason, "red_team_revision_invalid_fallback")
        self.assertEqual(res_bad.prediction["faulty_device"], "R2")
        self.assertEqual(res_bad.prediction["fault_category"], "OSPF_Error")
        self.assertEqual(res_bad.prediction["evidence_ids"], ["E1"])
        self.assertIn("Red-team reviewer issue", res_bad.error or "")
        reviewer_entry = [d for d in res_bad.dialogue_log if d.get("actor") == "red_team"][0]
        self.assertIn("E999", reviewer_entry["invalid_evidence_ids"])

    def test_invalid_analyst_json_is_repaired_once_then_reviewer_upheld(self):
        def handler(m, n, t):
            last = m[-1].get("content", "")
            if "Your previous answer was rejected" in last:
                return _reply(_json(_diagnosis(["E1"], category="Physical_Link")))
            return _reply("not valid JSON")

        fake = RoleChat({
            "surveyor": lambda m, n, t: (
                _reply(calls=_call("tool_ping", {"src": "H1", "dst": "10.2.2.20"}))
                if n == 0 else _reply(_json({
                    "survey_summary": "broad",
                    "working_thesis": _diagnosis(["E1"], category="OSPF_Error"),
                }))
            ),
            "mechanism_analyst": handler,
            "red_team": lambda m, n, t: _reply(_json({
                "decision": "UPHOLD",
                "reason": "Raw E1 supports the repaired Physical_Link proposal.",
                "challenges": ["OSPF symptom is downstream of the link root."],
                "final_diagnosis": _diagnosis(["E1"], category="Physical_Link"),
            })),
        })
        res = run_multi_agent_relay(
            self.case, "fake/relay-model", chat_fn=fake, tool_map=self.tools,
            max_tool_calls=2, stage_budgets=[1, 0, 0], max_stage_steps=4,
            repair_analyst=True,
        )
        self.assertIsNone(res.error)
        self.assertEqual(res.verification_status, "UPHELD")
        self.assertEqual(res.terminal_reason, "red_team_upheld")
        self.assertEqual(res.prediction["fault_category"], "Physical_Link")
        self.assertEqual(len(fake.calls["mechanism_analyst"]), 2)
        analyst_entry = [d for d in res.dialogue_log if d.get("actor") == "mechanism_analyst"][0]
        self.assertIn("repair_attempt", analyst_entry)
        self.assertEqual(analyst_entry["diagnosis"]["fault_category"], "Physical_Link")
        self.assertIn(
            "Your previous answer was rejected",
            fake.calls["mechanism_analyst"][1]["messages"][1]["content"],
        )

    def test_explicit_inconclusive_review_is_clean_abstention_not_parse_error(self):
        for decision in ("INCONCLUSIVE", "REVISE"):
            with self.subTest(decision=decision):
                self._assert_inconclusive_review_abstains(decision)

    def _assert_inconclusive_review_abstains(self, decision):
        fake = RoleChat({
            "surveyor": lambda m, n, t: (
                _reply(calls=_call("tool_ping", {"src": "H1", "dst": "10.2.2.20"}))
                if n == 0 else _reply(_json({
                    "survey_summary": "broad",
                    "working_thesis": _diagnosis(["E1"]),
                }))
            ),
            "mechanism_analyst": lambda m, n, t: _reply(_json(_diagnosis(["E1"]))),
            "red_team": lambda m, n, t: _reply(_json({
                "decision": decision,
                "reason": "The available raw records do not establish the exact mechanism.",
                "challenges": ["A decisive interface counter was not observed."],
                "final_diagnosis": {"fault_category": "INCONCLUSIVE"},
            })),
        })
        res = run_multi_agent_relay(
            self.case, "fake/relay-model", chat_fn=fake, tool_map=self.tools,
            max_tool_calls=2, stage_budgets=[1, 0, 1], max_stage_steps=4,
        )
        self.assertIsNone(res.error)
        self.assertEqual(res.verification_status, "INCONCLUSIVE_REVIEW_FALLBACK")
        self.assertEqual(res.terminal_reason, "red_team_inconclusive_fallback")
        self.assertEqual(res.prediction["faulty_device"], "R2")
        reviewer = [d for d in res.dialogue_log if d.get("actor") == "red_team"][0]
        self.assertTrue(reviewer["abstained"])
        self.assertEqual(reviewer["validation_error"], "")

    def test_custom_stage_budgets_are_hard_capped_by_team_total(self):
        seen: List[str] = []

        def counted(name: str):
            def tool(**kwargs):
                seen.append(name)
                return f"RAW::{name}::{json.dumps(kwargs, sort_keys=True)}"
            return tool

        tools = dict(self.tools)
        tools["tool_ping"] = counted("ping")
        tools["tool_traceroute"] = counted("traceroute")
        tools["tool_show_ip_route"] = counted("route")

        def takes_all_calls(call_name: str, final_payload: Dict[str, Any]):
            def handler(m, n, t):
                if t is not None:
                    return _reply(calls=_call(call_name, {"src": "H1", "dst": "10.2.2.20", "node": "R1"}))
                return _reply(_json(final_payload))
            return handler

        fake = RoleChat({
            "surveyor": takes_all_calls("tool_ping", {
                "survey_summary": "s", "working_thesis": _diagnosis(["E1"]),
            }),
            "mechanism_analyst": takes_all_calls("tool_traceroute", _diagnosis(["E1"])),
            "red_team": lambda m, n, t: _reply(_json({
                "decision": "UPHOLD",
                "reason": "same",
                "challenges": [],
                "final_diagnosis": _diagnosis(["E1"]),
            })),
        })
        res = run_multi_agent_relay(
            self.case, "fake/relay-model", chat_fn=fake, tool_map=tools,
            max_tool_calls=6, stage_budgets=[4, 4, 4], max_stage_steps=10,
        )
        # Sequential clipping gives Surveyor 4, Analyst 2, Reviewer 0 out of a 6-call cap.
        self.assertEqual(seen, ["ping"] * 4 + ["traceroute"] * 2)
        self.assertEqual(res.tool_calls_count, 6)
        self.assertEqual(res.discovery_tool_calls, 6)
        self.assertEqual(res.verifier_tool_calls, 0)
        self.assertEqual([r["actor"] for r in res.evidence_ledger],
                         ["surveyor"] * 4 + ["mechanism_analyst"] * 2)
        self.assertEqual(res.verification_status, "UPHELD")
        self.assertEqual(res.prediction["evidence_ids"], ["E1"])
        self.assertTrue(res.hit_cutoff)


if __name__ == "__main__":
    unittest.main(verbosity=2)
