"""Offline protocol tests for the evidence-grounded Multi-Agent V2.

All LLMs and laboratory tools are deterministic fakes. These tests never import
network clients' live code paths, never call a model, and never touch a lab.
"""

import copy
import hashlib
import json
import sys
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.evidence import EvidenceLedger, normalize_evidence_ids
from src.agents.multi_agent_v2 import _normalize_diagnosis, run_multi_agent_v2
from src.config import (
    MAX_TOOL_CALLS,
    MULTI_AGENT_V2_DISCOVERY_TOOL_CALLS,
    MULTI_AGENT_V2_VERIFIER_RESERVED_TOOL_CALLS,
)
from src.evaluator import evaluate_run
from src.faults import FaultCase
from src.schemas import AgentRunResult
from src.tools import OPENAI_TOOLS


def _reply(content: str = "", calls: List[Dict[str, Any]] | None = None, pt: int = 11, ct: int = 7):
    return content, list(calls or []), pt, ct, pt + ct


def _tool_call(name: str, args: Dict[str, Any], call_id: str = "call_1"):
    return [{"id": call_id, "name": name, "args": args}]


def _json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False)


class ScriptedChat:
    """Route deterministic fake model turns by the role's system prompt."""

    def __init__(self, handlers: Dict[str, Callable[[List[Dict[str, Any]], int, Any], Any]]):
        self.handlers = handlers
        self.calls: Dict[str, List[Dict[str, Any]]] = {
            "planner": [], "investigator": [], "verifier": [], "synthesizer": []
        }

    def __call__(self, model_name, messages, tools=None):
        self.assert_model = model_name
        system = messages[0].get("content", "") if messages else ""
        if system.startswith("You are the **Planner** writing a forced"):
            role = "synthesizer"
        elif system.startswith("You are the **Planner** (diagnostic lead)"):
            role = "planner"
        elif system.startswith("You are the **Investigator**"):
            role = "investigator"
        elif system.startswith("You are the **Verifier**"):
            role = "verifier"
        else:
            raise AssertionError(f"Unrecognized role prompt: {system[:70]!r}")
        n = len(self.calls[role])
        if role not in self.handlers:
            raise AssertionError(f"Unexpected LLM role during test: {role} (turn {n})")
        self.calls[role].append({"messages": copy.deepcopy(messages), "tools": tools})
        result = self.handlers[role](messages, n, tools)
        return result


def _generic_tools() -> Dict[str, Callable[..., str]]:
    def make_tool(name: str):
        def tool(**kwargs):
            return f"RAW::{name}::{json.dumps(kwargs, sort_keys=True)}::END-{name}"
        return tool

    return {entry["function"]["name"]: make_tool(entry["function"]["name"]) for entry in OPENAI_TOOLS}


def _case() -> FaultCase:
    return FaultCase(
        case_id="TEST-V2-OSPF-01",
        category="OSPF_Error",
        subcategory="MTU_Mismatch",
        symptom=(
            "Incident Alert: OSPF adjacency on the primary path flaps and H1 cannot "
            "reach H2 reliably; backup path works."
        ),
        faulty_device="R2",
        ground_truth_explanation="Test fixture only; never used by the runner.",
        evidence_commands=["show ip ospf neighbor"],
        recommended_fix="Fix the MTU mismatch.",
        inject_fn=lambda: None,
        revert_fn=lambda: None,
        verify_cmd=("H1", ["ping", "-c", "1", "10.2.2.20"], 0),
    )


def _diagnosis(ids: List[str], device: str = "R2", category: str = "OSPF_Error") -> Dict[str, Any]:
    return {
        "faulty_device": device,
        "fault_category": category,
        "fault_subcategory": "MTU_Mismatch",
        "root_cause_explanation": "OSPF adjacency is stuck because R2 interface MTU disagrees with its neighbor.",
        "evidence_commands": ["show ip ospf neighbor"],
        "recommended_fix": "Align interface MTU on R2 and restore OSPF adjacency.",
        "evidence_ids": list(ids),
    }


def _finalize(ids: List[str], device: str = "R2", category: str = "OSPF_Error"):
    return _reply(_json({"action": "FINALIZE", "diagnosis": _diagnosis(ids, device, category)}))


def _investigate(task: str):
    return _reply(_json({"action": "INVESTIGATE", "task": task}))


def _approved(ids: List[str], reason: str = "The cited raw OSPF state proves the claimed device and category."):
    return _reply(_json({
        "verdict": "APPROVED",
        "reason": reason,
        "checked_evidence_ids": list(ids),
        "missing_evidence": [],
        "contradictions": [],
    }))


def _run(case: FaultCase, fake: ScriptedChat, tools: Dict[str, Callable[..., str]], **kwargs):
    return run_multi_agent_v2(case, "fake/evidence-test-model", chat_fn=fake, tool_map=tools, **kwargs)


class TestEvidenceLedger(unittest.TestCase):
    def test_append_only_ids_raw_output_hash_and_roundtrip(self):
        ledger = EvidenceLedger()
        raw = "  line one\nline two\ttrailing  \n"
        first = ledger.append("investigator", 1, "tool_x", {"node": "R2"}, raw)
        second = ledger.append("verifier", 2, "tool_y", {"node": "R3"}, "second raw")
        self.assertEqual(first.evidence_id, "E1")
        self.assertEqual(second.evidence_id, "E2")
        self.assertEqual(first.output, raw)  # verbatim, including whitespace
        self.assertEqual(first.output_sha256, hashlib.sha256(raw.encode("utf-8")).hexdigest())
        self.assertEqual(ledger.get("e1").evidence_id, "E1")
        self.assertIsNone(ledger.get("E99"))
        self.assertEqual(ledger.ids(), ["E1", "E2"])
        self.assertIn("line one", ledger.index())
        self.assertEqual(normalize_evidence_ids("E2, e1, E2"), ["E2", "E1"])
        restored = EvidenceLedger.from_dicts(json.loads(json.dumps(ledger.to_dicts())))
        self.assertEqual(restored.to_dicts(), ledger.to_dicts())
        self.assertEqual(restored.get("E1").output, raw)


class TestMultiAgentV2(unittest.TestCase):
    def setUp(self):
        self.case = _case()
        self.tools = _generic_tools()

    def test_raw_ledger_planner_open_and_verifier_local_read(self):
        fake = ScriptedChat({
            "planner": lambda m, n, t: (
                _investigate("On R2, inspect the OSPF routing state for the primary path.")
                if n == 0
                else _reply(_json({"action": "OPEN_EVIDENCE", "evidence_ids": ["E1"]}))
                if n == 1
                else _finalize(["E1"])
            ),
            "investigator": lambda m, n, t: (
                _reply(calls=_tool_call("tool_show_ip_route", {"node": "R2"}))
                if n == 0
                else _reply("Route output recorded as E1; raw details are in the ledger.")
            ),
            "verifier": lambda m, n, t: (
                _reply(calls=_tool_call("tool_read_evidence", {"evidence_ids": ["E1"]}))
                if n == 0
                else _approved(["E1"])
            ),
        })
        res = _run(self.case, fake, self.tools, max_tool_calls=12, verifier_reserve=2)
        self.assertIsNone(res.error)
        self.assertEqual(res.system, "multi_agent_v2")
        self.assertEqual(res.architecture_version, "multi_agent_v2")
        self.assertEqual(res.verification_status, "APPROVED")
        self.assertEqual(res.terminal_reason, "approved")
        self.assertFalse(res.hit_cutoff)
        self.assertEqual(res.verifier_rounds, 1)
        self.assertEqual(res.tool_calls_count, 1)
        self.assertEqual(res.discovery_tool_calls, 1)
        self.assertEqual(res.verifier_tool_calls, 0)
        self.assertEqual(res.verifier_local_reads, 1)
        self.assertEqual(res.evidence_count, 1)

        raw = self.tools["tool_show_ip_route"](node="R2")
        self.assertIn("RAW::tool_show_ip_route", raw)
        record = res.evidence_ledger[0]
        self.assertEqual(record["output"], raw)
        self.assertEqual(record["output_sha256"], hashlib.sha256(raw.encode("utf-8")).hexdigest())
        self.assertEqual(record["actor"], "investigator")
        trace = res.tool_trace[0]
        self.assertEqual(trace["evidence_id"], "E1")
        self.assertEqual(trace["actor"], "investigator")
        self.assertEqual(trace["output_preview"], raw[:300])

        # Planner opened E1 internally and actually saw the raw marker before finalizing.
        planner_turn3 = fake.calls["planner"][2]
        self.assertIn("RAW::tool_show_ip_route", planner_turn3["messages"][-1]["content"])
        self.assertIn("FULL RAW RECORDS OPENED IN THIS TURN", planner_turn3["messages"][-1]["content"])
        self.assertIsNone(fake.calls["planner"][0]["tools"])
        # Verifier received raw cited evidence and had local ledger tools available.
        self.assertIn("RAW::tool_show_ip_route", fake.calls["verifier"][0]["messages"][1]["content"])
        verifier_tool_names = {x["function"]["name"] for x in fake.calls["verifier"][0]["tools"]}
        self.assertTrue({"tool_read_evidence", "tool_search_evidence", "tool_show_ip_route"} <= verifier_tool_names)
        # Local ledger reads are not laboratory tool calls and do not enter tool_trace.
        self.assertNotIn("tool_read_evidence", {t["tool"] for t in res.tool_trace})
        actions = [d.get("action") for d in res.dialogue_log if d["role"] == "Planner" and d.get("action")]
        self.assertEqual(actions, ["INVESTIGATE", "OPEN_EVIDENCE", "FINALIZE"])
        self.assertEqual([d["round"] for d in res.dialogue_log if d["role"] == "Verifier"], [1])
        self.assertEqual(res.prediction["evidence_ids"], ["E1"])
        total_llm_calls = sum(len(calls) for calls in fake.calls.values())
        self.assertEqual(res.prompt_tokens, 11 * total_llm_calls)
        self.assertEqual(res.completion_tokens, 7 * total_llm_calls)
        self.assertEqual(res.total_tokens, 18 * total_llm_calls)

        evaluated = evaluate_run(res)
        self.assertTrue(evaluated.strict_joint_correct)
        self.assertTrue(evaluated.evidence_backed_correct)

    def test_approval_without_cited_ids_is_overridden_then_feedback_leads_to_new_evidence(self):
        def planner(m, n, t):
            if n == 0:
                return _investigate("Check R2 OSPF neighbor/routing state.")
            if n == 1:
                return _finalize(["E1"])
            if n == 2:
                # Verifier's rejection feedback must have reached this Planner turn.
                self.assertIn("checked_evidence_ids", m[-1]["content"])
                return _investigate("Check R3 interface state for the second path.")
            if n == 3:
                return _finalize(["E1", "E2"])
            raise AssertionError(f"Unexpected planner call {n}")

        fake = ScriptedChat({
            "planner": planner,
            "investigator": lambda m, n, t: (
                _reply(calls=_tool_call("tool_show_ip_route", {"node": "R2"}))
                if n == 0
                else _reply("E1 recorded: OSPF route state on R2.")
                if n == 1
                else _reply(calls=_tool_call("tool_check_interface_status", {"node": "R3", "iface": "all"}, "call_2"))
                if n == 2
                else _reply("E2 recorded: R3 interface counters.")
            ),
            "verifier": lambda m, n, t: (
                _reply(_json({
                    "verdict": "APPROVED", "reason": "I trust the Planner.",
                    "checked_evidence_ids": [], "missing_evidence": [], "contradictions": [],
                }))
                if n == 0
                else _approved(["E1", "E2"])
            ),
        })
        res = _run(self.case, fake, self.tools, max_verifier_rounds=2, max_planner_turns=5)
        self.assertEqual(res.verification_status, "APPROVED")
        self.assertEqual(res.verifier_rounds, 2)
        self.assertEqual(res.evidence_count, 2)
        self.assertEqual(res.discovery_tool_calls, 2)
        self.assertEqual([r["evidence_id"] for r in res.evidence_ledger], ["E1", "E2"])
        self.assertEqual([t["evidence_id"] for t in res.tool_trace], ["E1", "E2"])
        verifier_logs = [d for d in res.dialogue_log if d["role"] == "Verifier"]
        self.assertEqual([v["round"] for v in verifier_logs], [1, 2])
        self.assertEqual(verifier_logs[0]["verdict"], "REJECTED")
        self.assertIn("checked_evidence_ids", verifier_logs[0]["reason"])
        self.assertEqual(verifier_logs[0]["checked_evidence_ids"], [])
        self.assertEqual(verifier_logs[1]["verdict"], "APPROVED")
        self.assertEqual(verifier_logs[1]["checked_evidence_ids"], ["E1", "E2"])
        self.assertEqual(res.prediction["evidence_ids"], ["E1", "E2"])
        self.assertFalse(res.hit_cutoff)

    def test_invalid_candidate_without_real_evidence_never_reaches_verifier(self):
        fake = ScriptedChat({
            "planner": lambda m, n, t: _finalize(["E1"]),  # ledger is still empty
            "synthesizer": lambda m, n, t: _reply(_json(_diagnosis(["E1"]))),  # still invented
        })
        res = _run(self.case, fake, self.tools, max_planner_turns=1)
        self.assertEqual(res.verification_status, "INCONCLUSIVE")
        self.assertEqual(res.terminal_reason, "no_grounded_candidate")
        self.assertEqual(res.prediction, {})
        self.assertEqual(res.raw_output, "")
        self.assertEqual(res.verifier_rounds, 0)
        self.assertEqual(res.evidence_count, 0)
        self.assertEqual(res.evidence_ledger, [])
        self.assertEqual(res.tool_calls_count, 0)
        self.assertTrue(res.hit_cutoff)
        self.assertEqual(len(fake.calls["verifier"]), 0)
        planner_logs = [d for d in res.dialogue_log if d["role"] == "Planner"]
        self.assertTrue(any(d["action"] == "INVALID_FINALIZE" for d in planner_logs))
        self.assertTrue(any(d["action"] == "INVALID_SYNTHESIS" for d in planner_logs))
        self.assertEqual(len(fake.calls["synthesizer"]), 2)  # one repair retry, still grounded-checked

    def test_out_of_space_device_and_category_are_rejected_even_with_real_evidence(self):
        ledger = EvidenceLedger()
        ledger.append("investigator", 1, "tool_show_ip_route", {"node": "R2"}, "RAW::route-state")
        diag, error, invalid_ids = _normalize_diagnosis(_diagnosis(["E1"]), ledger)
        self.assertEqual(diag["faulty_device"], "R2")
        self.assertEqual(diag["evidence_ids"], ["E1"])
        self.assertEqual((error, invalid_ids), ("", []))
        for bad_device in ("R999", "H1", "R2; DROP TABLE"):
            bad = _diagnosis(["E1"], device=bad_device)
            diag, error, invalid_ids = _normalize_diagnosis(bad, ledger)
            self.assertEqual(diag, {}, bad_device)
            self.assertIn("faulty_device must be one of the active routers", error)
            self.assertEqual(invalid_ids, [])
        for bad_category in ("Fiber_Cut", "ospf_error", "OSPF_Error or BGP_Error", ""):
            bad = _diagnosis(["E1"], category=bad_category)
            diag, error, _ = _normalize_diagnosis(bad, ledger)
            self.assertEqual(diag, {}, bad_category)
            self.assertTrue("fault_category must be exactly one of" in error or "non-empty" in error)
            self.assertIn("fault_category", error)

    def _budget_exhausted_fakes(self, verdict_reply):
        fake = ScriptedChat({
            "planner": lambda m, n, t: _investigate("Spend up to the discovery cap on R1/R2/R3 checks."),
            "investigator": lambda m, n, t: (
                _reply(calls=_tool_call("tool_check_interface_status", {"node": f"R{n + 1}", "iface": "all"}, f"c{n}"))
                if t is not None
                else _reply("Summary: raw outputs E1-E3 are in the ledger.")
            ),
            "synthesizer": lambda m, n, t: _reply(_json(_diagnosis(["E1", "E2", "E3"]))),
            "verifier": verdict_reply,
        })
        return fake

    def test_discovery_cutoff_still_sends_forced_candidate_to_verifier_and_can_approve(self):
        fake = self._budget_exhausted_fakes(lambda m, n, t: _approved(["E1", "E2", "E3"]))
        res = _run(
            self.case, fake, self.tools,
            max_tool_calls=4, verifier_reserve=1, max_investigator_steps=4, max_verifier_rounds=2,
        )
        self.assertEqual(res.tool_calls_count, 3)
        self.assertEqual(res.discovery_tool_calls, 3)
        self.assertEqual(res.verifier_tool_calls, 0)
        self.assertEqual(res.evidence_count, 3)
        self.assertEqual(res.verifier_rounds, 1)
        self.assertEqual(res.verification_status, "APPROVED")
        self.assertEqual(res.terminal_reason, "approved")
        self.assertTrue(res.hit_cutoff)  # approved after capacity cutoff is still visibly marked
        self.assertEqual(len(fake.calls["verifier"]), 1)
        self.assertEqual(len(fake.calls["synthesizer"]), 1)
        synth_prompt = fake.calls["synthesizer"][0]["messages"][1]["content"]
        self.assertIn("Reason a forced candidate is needed: discovery_budget_exhausted", synth_prompt)
        self.assertIn("RAW::tool_check_interface_status", synth_prompt)
        logs = [d for d in res.dialogue_log if d["role"] == "Planner"]
        self.assertEqual([d["action"] for d in logs if d.get("action") == "FORCED_CANDIDATE"], ["FORCED_CANDIDATE"])
        # All three lab calls were real Investigator dispatches; none bypassed the cap.
        self.assertEqual([t["actor"] for t in res.tool_trace], ["investigator"] * 3)
        self.assertLessEqual(res.tool_calls_count, 4)

    def test_discovery_cutoff_candidate_can_be_rejected_and_is_not_marked_approved(self):
        fake = self._budget_exhausted_fakes(
            lambda m, n, t: _reply(_json({
                "verdict": "REJECTED",
                "reason": "Raw checks show link state, not the claimed OSPF MTU mismatch.",
                "checked_evidence_ids": ["E1", "E2", "E3"],
                "missing_evidence": ["show ip ospf neighbor on R2"],
                "contradictions": ["MTU mismatch was not observed"],
            }))
        )
        res = _run(
            self.case, fake, self.tools,
            max_tool_calls=4, verifier_reserve=1, max_investigator_steps=4, max_verifier_rounds=1,
        )
        self.assertEqual(res.verification_status, "REJECTED")
        self.assertEqual(res.terminal_reason, "verifier_round_cap")
        self.assertEqual(res.verifier_rounds, 1)
        self.assertTrue(res.hit_cutoff)
        self.assertEqual(res.prediction["faulty_device"], "R2")
        self.assertEqual(res.prediction["evidence_ids"], ["E1", "E2", "E3"])
        self.assertEqual(res.tool_calls_count, 3)
        verifier_log = [d for d in res.dialogue_log if d["role"] == "Verifier"][-1]
        self.assertEqual(verifier_log["verdict"], "REJECTED")
        self.assertEqual(verifier_log["missing_evidence"], ["show ip ospf neighbor on R2"])
        self.assertEqual(verifier_log["contradictions"], ["MTU mismatch was not observed"])
        self.assertEqual(len(fake.calls["verifier"]), 1)

    def test_rejection_then_malformed_verdict_and_round_cap_never_rubber_stamps(self):
        fake = ScriptedChat({
            "planner": lambda m, n, t: (
                _investigate("Check R2 routing state.")
                if n == 0
                else _finalize(["E1"])
            ),
            "investigator": lambda m, n, t: (
                _reply(calls=_tool_call("tool_show_ip_route", {"node": "R2"}))
                if n == 0
                else _reply("E1 recorded.")
            ),
            "verifier": lambda m, n, t: (
                _reply(_json({
                    "verdict": "REJECTED",
                    "reason": "Raw route state does not isolate the injected fault.",
                    "checked_evidence_ids": ["E1"],
                    "missing_evidence": ["show ip ospf neighbor"],
                    "contradictions": [],
                }))
                if n == 0
                else _reply(_json({"verdict": "MAYBE", "reason": "Cannot decide."}))
            ),
        })
        res = _run(self.case, fake, self.tools, max_verifier_rounds=2, max_planner_turns=4)
        # Planner retry after rejection saw the concrete verifier feedback.
        self.assertIn("Raw route state does not isolate the injected fault.", fake.calls["planner"][2]["messages"][-1]["content"])
        self.assertEqual(res.verification_status, "REJECTED")
        self.assertEqual(res.terminal_reason, "verifier_round_cap")
        self.assertEqual(res.verifier_rounds, 2)
        self.assertTrue(res.hit_cutoff)
        self.assertEqual(res.prediction["evidence_ids"], ["E1"])
        self.assertEqual(res.tool_calls_count, 1)
        logs = [d for d in res.dialogue_log if d["role"] == "Verifier"]
        self.assertEqual([d["verdict"] for d in logs], ["REJECTED", "REJECTED"])
        self.assertIn("Invalid verdict", logs[1]["reason"])

    def test_verifier_reserve_is_hard_cap_while_local_reads_are_free(self):
        fake = ScriptedChat({
            "planner": lambda m, n, t: (
                _investigate("Check R2 and R4 routing state.")
            ),
            "investigator": lambda m, n, t: (
                _reply(calls=[
                    {"id": "inv_1", "name": "tool_show_ip_route", "args": {"node": "R2"}},
                    {"id": "inv_2", "name": "tool_show_ip_route", "args": {"node": "R4"}},
                ])
                if n == 0
                else _reply("E1 and E2 recorded; raw outputs are in the ledger.")
            ),
            "synthesizer": lambda m, n, t: _reply(_json(_diagnosis(["E1", "E2"]))),
            "verifier": lambda m, n, t: (
                _reply(calls=[
                    {"id": "ver_1", "name": "tool_check_interface_status", "args": {"node": "R2", "iface": "eth1"}},
                    {"id": "ver_2", "name": "tool_check_interface_status", "args": {"node": "R4", "iface": "eth1"}},
                ])
                if n == 0
                else _reply(calls=_tool_call("tool_read_evidence", {"evidence_ids": ["E3"]}, "ver_local"))
                if n == 1
                else _approved(["E1", "E2", "E3"])
            ),
        })
        res = _run(
            self.case, fake, self.tools,
            max_tool_calls=3, verifier_reserve=1, max_planner_turns=4, max_verifier_steps=4,
        )
        self.assertEqual(res.verification_status, "APPROVED")
        self.assertTrue(res.hit_cutoff)  # discovery cap spent, so candidate was synthesized then verified
        self.assertEqual(res.discovery_tool_calls, 2)
        self.assertEqual(res.verifier_tool_calls, 1)
        self.assertEqual(res.tool_calls_count, 3)  # equals the total cap
        self.assertEqual(res.evidence_count, 3)
        self.assertEqual([r["actor"] for r in res.evidence_ledger], ["investigator", "investigator", "verifier"])
        self.assertEqual(res.evidence_ledger[2]["evidence_id"], "E3")
        self.assertEqual([t["actor"] for t in res.tool_trace], ["investigator", "investigator", "verifier"])
        self.assertEqual(res.verifier_local_reads, 1)
        self.assertNotIn("tool_read_evidence", {t["tool"] for t in res.tool_trace})
        verifier_turn2_messages = fake.calls["verifier"][1]["messages"]
        tool_messages = [m["content"] for m in verifier_turn2_messages if m["role"] == "tool"]
        self.assertEqual(len(tool_messages), 2)
        self.assertTrue(any("reserve exhausted" in text and "NOT executed" in text for text in tool_messages))
        self.assertEqual([m["tool_call_id"] for m in verifier_turn2_messages if m["role"] == "tool"], ["ver_1", "ver_2"])
        self.assertTrue(any(d["evidence_ids"] == ["E1", "E2"] for d in res.dialogue_log if d["role"] == "Investigator"))

    def test_verifier_tool_search_local_operation_is_counted_and_flagged_ids_are_checked(self):
        fake = ScriptedChat({
            "planner": lambda m, n, t: (
                _investigate("Collect one raw route.")
                if n == 0
                else _finalize(["E1"])
            ),
            "investigator": lambda m, n, t: (
                _reply(calls=_tool_call("tool_show_ip_route", {"node": "R2"}))
                if n == 0
                else _reply("E1 recorded.")
            ),
            "verifier": lambda m, n, t: (
                _reply(calls=_tool_call("tool_search_evidence", {"query": "END-tool_show_ip_route"}, "search_1"))
                if n == 0
                else _reply(_json({
                    "verdict": "APPROVED",
                    "reason": "Search found the cited raw route output and the IDs exist.",
                    "checked_evidence_ids": ["E1", "E99"],
                }))
            ),
        })
        res = _run(self.case, fake, self.tools, max_verifier_rounds=1)
        self.assertEqual(res.verifier_tool_calls, 0)
        self.assertEqual(res.verifier_local_reads, 1)
        self.assertEqual(res.verification_status, "REJECTED")  # invented checked ID invalidates approval
        verifier_log = [d for d in res.dialogue_log if d["role"] == "Verifier"][0]
        self.assertIn("E99", verifier_log["reason"])
        self.assertEqual(verifier_log["ledger_operations"][0]["tool"], "tool_search_evidence")
        self.assertEqual(verifier_log["ledger_operations"][0]["matched_ids"], ["E1"])

    def test_exception_is_recorded_and_legacy_schema_still_constructs(self):
        def boom(*args, **kwargs):
            raise RuntimeError("fake proxy unavailable")

        res = run_multi_agent_v2(
            self.case, "fake/evidence-test-model", chat_fn=boom, tool_map=self.tools,
            max_tool_calls=4, verifier_reserve=1,
        )
        self.assertEqual(res.error, "fake proxy unavailable")
        self.assertEqual(res.verification_status, "INCONCLUSIVE")
        self.assertEqual(res.terminal_reason, "exception")
        self.assertEqual(res.prediction, {})
        self.assertEqual(res.evidence_ledger, [])
        self.assertEqual(res.tool_calls_count, 0)
        self.assertEqual(res.verifier_rounds, 0)

        old = AgentRunResult(
            case_id="OLD", category="Physical_Link", subcategory="Link_Down", gt_device="R1",
            system="oneshot", model="fake/model", prediction={},
        )
        row = asdict(old)
        self.assertEqual(row["architecture_version"], "")
        self.assertEqual(row["verification_status"], "")
        self.assertEqual(row["terminal_reason"], "")
        self.assertEqual(row["evidence_ledger"], [])
        self.assertEqual(row["discovery_tool_calls"], 0)
        self.assertEqual(row["verifier_local_reads"], 0)
        self.assertEqual((row["prompt_tokens"], row["completion_tokens"], row["tool_calls_count"]), (0, 0, 0))

    def test_default_budget_configuration_keeps_total_and_reserve_invariant(self):
        self.assertEqual(MAX_TOOL_CALLS, 12)
        self.assertEqual(
            MULTI_AGENT_V2_DISCOVERY_TOOL_CALLS + MULTI_AGENT_V2_VERIFIER_RESERVED_TOOL_CALLS,
            MAX_TOOL_CALLS,
        )
        self.assertEqual(MULTI_AGENT_V2_DISCOVERY_TOOL_CALLS, 10)
        self.assertEqual(MULTI_AGENT_V2_VERIFIER_RESERVED_TOOL_CALLS, 2)

    def test_benchmark_runner_registration_and_append_only_csv_schema(self):
        from scripts.run_benchmark import RUNNERS, export_csv

        self.assertIs(RUNNERS["multi_agent_v2"], run_multi_agent_v2)
        self.assertEqual(set(RUNNERS), {
            "oneshot", "single_agent", "multi_agent", "multi_agent_v2",
            "multi_agent_v3_panel", "multi_agent_v4_relay",
        })
        old = asdict(AgentRunResult(
            case_id="OLD-CASE", category="OSPF_Error", subcategory="MTU_Mismatch", gt_device="R2",
            system="multi_agent", model="fake/model",
        ))
        new = dict(old, case_id="NEW-CASE", system="multi_agent_v2", architecture_version="multi_agent_v2",
                   verification_status="APPROVED", terminal_reason="approved", discovery_tool_calls=3,
                   verifier_tool_calls=1, verifier_local_reads=2, evidence_count=4)
        with tempfile.TemporaryDirectory() as td:
            jsonl = Path(td) / "runs.jsonl"
            csv_path = Path(td) / "runs.csv"
            jsonl.write_text("\n".join([json.dumps(old), json.dumps(new)]) + "\n", encoding="utf-8")
            export_csv(jsonl, csv_path)
            import csv
            with csv_path.open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
                fieldnames = list(rows[0].keys())
            old_columns = [
                "case_id", "category", "subcategory", "gt_device", "system", "model",
                "pred_device", "pred_category", "top1_device_correct", "root_cause_correct",
                "strict_joint_correct", "evidence_backed_correct", "prompt_tokens", "completion_tokens",
                "total_tokens", "cost_usd", "latency_s", "tool_calls_count", "verifier_rounds",
                "hit_cutoff", "failure_modes", "error",
            ]
            self.assertEqual(fieldnames[:len(old_columns)], old_columns)
            self.assertEqual(fieldnames[len(old_columns):], [
                "architecture_version", "verification_status", "terminal_reason",
                "discovery_tool_calls", "verifier_tool_calls", "verifier_local_reads", "evidence_count",
                "infra_retries", "infra_timeouts",
            ])
            by_case = {row["case_id"]: row for row in rows}
            self.assertEqual(by_case["OLD-CASE"]["verification_status"], "")
            self.assertEqual(by_case["OLD-CASE"]["evidence_count"], "0")
            self.assertEqual(by_case["NEW-CASE"]["verification_status"], "APPROVED")
            self.assertEqual(by_case["NEW-CASE"]["terminal_reason"], "approved")
            self.assertEqual(by_case["NEW-CASE"]["evidence_count"], "4")


if __name__ == "__main__":
    unittest.main(verbosity=2)
