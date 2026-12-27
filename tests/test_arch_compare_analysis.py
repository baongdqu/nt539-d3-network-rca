"""Kiểm chứng toán học và ngữ nghĩa của script phân tích paired (offline)."""
from __future__ import annotations

import importlib.util
import math
import unittest
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "analyze_arch_compare.py"
_spec = importlib.util.spec_from_file_location("analyze_arch_compare", _SCRIPT)
ana = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ana)


def row(case: str, system: str, device: bool, category: bool, **extra):
    device = bool(device)
    category = bool(category)
    base = {
        "case_id": case, "model": "m", "system": system, "category": "Physical_Link",
        "gt_device": "R1", "prediction": {"faulty_device": "R1" if device else "R2",
                                           "fault_category": "Physical_Link" if category else "ACL_Error"},
        "top1_device_correct": device, "root_cause_correct": category,
        "strict_joint_correct": device and category,
        "evidence_backed_correct": device and category,
        "error": "", "infra_retries": 0, "infra_timeouts": 0,
        "prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120,
        "cost_usd": 0.01, "latency_s": 10.0, "tool_calls_count": 4,
        "hit_cutoff": False, "failure_modes": [],
    }
    base.update(extra)
    return base


class TestAnalysisMath(unittest.TestCase):
    def test_exact_mcnemar_two_sided_known_values(self):
        self.assertEqual(ana.mcnemar_exact_two_sided(0, 0), 1.0)
        self.assertAlmostEqual(ana.mcnemar_exact_two_sided(8, 0), 0.0078125)
        self.assertAlmostEqual(ana.mcnemar_exact_two_sided(3, 0), 0.25)
        self.assertEqual(ana.mcnemar_exact_two_sided(2, 1), 1.0)

    def test_wilson_and_newcombe_bounds(self):
        lo, hi = ana.wilson(8, 9)
        self.assertLess(lo, 100 * 8 / 9)
        self.assertGreater(hi, 100 * 8 / 9)
        self.assertTrue(0 <= lo <= hi <= 100)
        ci = ana.difference_ci_newcombe(8, 9, 3, 9)
        self.assertIsNotNone(ci)
        self.assertLess(ci[0], 100 * 5 / 9)
        self.assertGreater(ci[1], 100 * 5 / 9)

    def test_paired_cells_are_disjoint_and_sum_to_n(self):
        rows = []
        for i, (cand, single) in enumerate([(True, False), (True, False), (False, True), (True, True)], 1):
            rows.append(row(f"C{i}", "multi_agent_v4_relay", cand, cand))
            rows.append(row(f"C{i}", "single_agent", single, single))
        strict = [p for p in ana.paired_table(rows)
                  if p["candidate"] == "multi_agent_v4_relay" and p["metric"] == "strict_joint_correct"][0]
        self.assertEqual(strict["n_pairs"], 4)
        self.assertEqual((strict["candidate_only"], strict["single_only"], strict["both_correct"], strict["both_wrong"]), (2, 1, 1, 0))
        self.assertEqual(sum((strict[k] for k in ("candidate_only", "single_only", "both_correct", "both_wrong"))), 4)
        self.assertAlmostEqual(strict["delta_pp"], 25.0)
        self.assertEqual(strict["mcnemar_exact_p"], 1.0)
        self.assertLessEqual(strict["delta_ci_low_pp"], strict["delta_pp"])
        self.assertGreaterEqual(strict["delta_ci_high_pp"], strict["delta_pp"])

    def test_summary_preserves_evaluator_semantics(self):
        rows = [
            row("A", "single_agent", True, False),
            row("B", "single_agent", False, True),
            row("C", "single_agent", False, False, error="model timeout", **{"prediction": {"fault_category": "INCONCLUSIVE"}, "failure_modes": ["Tool_Or_Parse_Error"]}),
        ]
        s = ana.summarize(rows)
        self.assertEqual((s["top1_device_correct"], s["root_cause_correct"], s["strict_joint_correct"]), (1, 1, 0))
        self.assertEqual(s["error_count"], 1)
        self.assertEqual(s["abstention_count"], 1)
        self.assertAlmostEqual(s["cost_usd_total"], 0.03)
        self.assertAlmostEqual(s["total_tokens_avg"], 120)

    def test_zero_denominators_do_not_invent_accuracy(self):
        ci = None
        self.assertIsNone(ci)
        self.assertIsNone(ana.wilson(0, 0))
        self.assertIsNone(ana.mean([]))
        self.assertEqual(ana.mcnemar_exact_two_sided(0, 0), 1.0)
        self.assertTrue(math.isfinite(ana.difference_ci_newcombe(0, 4, 0, 4)[0]))


if __name__ == "__main__":
    unittest.main()
