"""Offline tests for the proposal-completion audit (no API or lab required)."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.audit_full40_proposal_outputs import build_audit  # noqa: E402
from src.evaluator import (  # noqa: E402
    REQUIRED_PREDICTION_FIELDS,
    audit_prediction_contract,
    diagnose_failure_signals,
    evaluate_run,
    normalize_subcategory,
)
from src.schemas import AgentRunResult  # noqa: E402


def valid_prediction() -> dict:
    return {
        "faulty_device": "R1",
        "fault_category": "OSPF_Error",
        "fault_subcategory": "MTU_Mismatch",
        "root_cause_explanation": "OSPF adjacency is stuck in Exstart because MTUs differ.",
        "evidence_commands": ["show ip ospf neighbor", "show interface"],
        "recommended_fix": "Align the interface MTU values on both OSPF neighbors.",
    }


class ProposalCompletionTests(unittest.TestCase):
    def test_contract_accepts_all_six_fields_and_extra_provenance(self):
        pred = valid_prediction()
        pred["evidence_ids"] = ["ev-001"]
        ok, issues = audit_prediction_contract(pred)
        self.assertTrue(ok)
        self.assertEqual(issues, [])
        self.assertEqual(len(REQUIRED_PREDICTION_FIELDS), 6)

    def test_contract_rejects_missing_and_empty_fields_without_crashing(self):
        for bad in (None, {}, {"faulty_device": "R1"}):
            ok, issues = audit_prediction_contract(bad)
            self.assertFalse(ok)
            self.assertTrue(issues)
        pred = valid_prediction()
        pred["evidence_commands"] = []
        pred["recommended_fix"] = "   "
        ok, issues = audit_prediction_contract(pred)
        self.assertFalse(ok)
        self.assertIn("invalid_list:evidence_commands", issues)
        self.assertIn("invalid_text:recommended_fix", issues)

    def test_subcategory_normalization_is_case_and_separator_insensitive(self):
        self.assertEqual(normalize_subcategory(" Wrong-Remote AS "), "wrong_remote_as")
        self.assertEqual(normalize_subcategory("wrong_remote_AS"), "wrong_remote_as")
        self.assertNotEqual(normalize_subcategory("short_name"), "mtu_mismatch")

    def test_evaluate_run_adds_audit_fields_without_changing_legacy_outcome(self):
        pred = valid_prediction()
        pred["faulty_device"] = "R2"
        res = AgentRunResult(
            case_id="OSPF-05", category="OSPF_Error", subcategory="MTU_Mismatch", gt_device="R2",
            system="single_agent", model="google/gemini-3.5-flash-lite",
            prediction=pred, hit_cutoff=False, tool_calls_count=4,
            tool_trace=[{"tool": "tool_show_ip_ospf_neighbor", "args": {"node": "R2"}}],
        )
        out = evaluate_run(res)
        self.assertTrue(out.strict_joint_correct)
        self.assertTrue(out.prediction_contract_valid)
        self.assertTrue(out.subcategory_exact_correct)
        self.assertEqual(out.failure_signals, [])
        self.assertEqual(out.failure_modes, [])

    def test_failure_signals_are_multilabel_and_do_not_equate_verifier_with_loop(self):
        res = AgentRunResult(
            case_id="PHY-02", category="Physical_Link", subcategory="Link_Down", gt_device="R6",
            system="multi_agent_v2", model="openai/gpt-5.4-nano-2026-03-17",
            prediction=valid_prediction(), hit_cutoff=True, tool_calls_count=2,
            verification_status="APPROVED",
            tool_trace=[{"tool": "tool_ping", "args": {"src": "H1", "dst": "10.2.2.20"}}] * 2,
        )
        out = evaluate_run(res)
        self.assertEqual(out.failure_modes, ["Infinite_Loop"])  # legacy label preserved
        self.assertEqual(out.failure_signals, [
            "BUDGET_EXHAUSTED",
            "REPEATED_IDENTICAL_TOOL_CALL",
            "GROUND_TRUTH_DEVICE_NOT_PROBED",
            "VERIFIER_ACCEPTED_WRONG_DIAGNOSIS",
        ])
        res.hit_cutoff = False
        res.tool_trace = [{"tool": "tool_check_interface_status", "args": {"node": "R6"}}]
        res.verification_status = "REJECTED"
        self.assertEqual(diagnose_failure_signals(res), ["EARLY_STOP_MISDIAGNOSIS"])

    def test_audit_is_reproducible_and_counts_are_consistent(self):
        audit = build_audit()
        oc = audit["output_contract"]
        fs = audit["failure_signals"]
        self.assertEqual(audit["source"]["rows"], 480)
        self.assertEqual(audit["source"]["sha256"],
                         "88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8")
        self.assertEqual(oc["rows_valid"], 480)
        self.assertEqual(oc["subcategory_exact_normalized"], 39)
        self.assertEqual(oc["strict_correct_total"], 180)
        self.assertEqual(fs["failed_rows"], 300)
        self.assertEqual(len(fs["by_cell"]), 12)
        self.assertEqual(sum(c["failed"] for c in fs["by_cell"]), 300)
        self.assertEqual(fs["signal_totals_on_failed_rows"], {
            "API_OR_PARSE_ERROR": 0,
            "STATIC_DIAGNOSIS_MISMATCH": 46,
            "BUDGET_EXHAUSTED": 220,
            "EARLY_STOP_MISDIAGNOSIS": 34,
            "REPEATED_IDENTICAL_TOOL_CALL": 91,
            "GROUND_TRUTH_DEVICE_NOT_PROBED": 48,
            "VERIFIER_ACCEPTED_WRONG_DIAGNOSIS": 36,
        })
        # Interactive failures partition into budget exhausted vs early stop.
        self.assertEqual(
            fs["signal_totals_on_failed_rows"]["BUDGET_EXHAUSTED"]
            + fs["signal_totals_on_failed_rows"]["EARLY_STOP_MISDIAGNOSIS"]
            + fs["signal_totals_on_failed_rows"]["STATIC_DIAGNOSIS_MISMATCH"],
            300,
        )


if __name__ == "__main__":
    unittest.main()
