"""Khóa hồi quy artifact full40: hash, nguồn nối byte, độ phủ 480 ô và đầu ra phân tích.

Chỉ đọc tệp; không gọi model, proxy, WSL hay lab. Chạy: python tests/test_full40_artifacts.py -v
"""
from __future__ import annotations

import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "results" / "arch_compare"
MODELS = {"openai/gpt-5.4-nano-2026-03-17", "google/gemini-3.5-flash-lite"}
SYSTEMS = {"oneshot", "single_agent", "multi_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"}
EXPECTED_SHA = {
    "final_holdout20_v1.jsonl": "dbe9fca1a279ea58bef10cfbc3deaa364a9b226d09fe31d1dc561aedbc55612d",
    "final_extension_remaining20_v1.jsonl": "4d3e9474ae295e184dc646797a20da036f91a37fe8465d7d02f3a3f79b7a6f04",
    "legacy_full40_v1.jsonl": "af803eba32c8b51a4998aeddb54b4aea80f0248409ca6535af94b4626f2c35ce",
    "full40_six_systems_v1.jsonl": "88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8",
    "full40_six_systems_v1.csv": "ad9c0311c4f8689368c16df69fedb3d43c48d4721b8651464c68898a4cb22964",
}
HOLM_ALL_GT_005 = True


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class TestFull40Artifacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads((ARCH / "full40_six_systems_v1_manifest.json").read_text(encoding="utf-8"))
        cls.rows = jsonl(ARCH / "full40_six_systems_v1.jsonl")
        cls.summary = json.loads((ARCH / "full40_six_systems_v1_analysis" / "summary.json").read_text(encoding="utf-8"))
        cls.extra = json.loads((ARCH / "full40_extra_stats.json").read_text(encoding="utf-8"))
        cls.status = json.loads((ARCH / "full40_orchestrator_status.json").read_text(encoding="utf-8"))

    def test_hashes_bytes_and_bytewise_concatenation(self) -> None:
        for name, expected in EXPECTED_SHA.items():
            self.assertEqual(sha(ARCH / name), expected, name)
        sources = self.manifest["sources"]
        self.assertEqual([s["file"] for s in sources], [
            "final_holdout20_v1.jsonl", "final_extension_remaining20_v1.jsonl", "legacy_full40_v1.jsonl"])
        blob = b""
        for s, n in zip(sources, (160, 160, 160), strict=True):
            data = (ARCH / s["file"]).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), s["sha256"])
            self.assertEqual(len(data), s["bytes"])
            self.assertEqual(s["rows"], n)
            blob += data
        self.assertEqual(blob, (ARCH / "full40_six_systems_v1.jsonl").read_bytes())
        self.assertEqual(len(blob), self.manifest["combined_raw"]["bytes"])
        csv_bytes = (ARCH / "full40_six_systems_v1.csv").read_bytes()
        self.assertEqual(len(csv_bytes), self.manifest["combined_csv"]["bytes"])
        self.assertEqual(len(csv_bytes.decode("utf-8-sig").splitlines()), 481)
        self.assertFalse((ROOT / "results" / "final_extension_remaining20_v1.jsonl").exists())
        self.assertFalse((ROOT / "results" / "legacy_full40_v1.jsonl").exists())

    def test_coverage_uniqueness_and_no_errors(self) -> None:
        self.assertEqual(len(self.rows), 480)
        keys = [(r["case_id"], r["system"], r["model"]) for r in self.rows]
        self.assertEqual(len(set(keys)), 480)
        gt = json.loads((ROOT / "results" / "ground_truth_40.json").read_text(encoding="utf-8"))
        cases = {g["case_id"] for g in gt}
        self.assertEqual(len(cases), 40)
        self.assertEqual(set(keys), {(c, s, m) for c in cases for s in SYSTEMS for m in MODELS})
        counts = Counter((r["system"], r["model"]) for r in self.rows)
        self.assertEqual(len(counts), 12)
        self.assertTrue(all(n == 40 for n in counts.values()))
        self.assertFalse(any(r.get("error") for r in self.rows))
        self.assertEqual(sum(bool(r.get("abstention")) for r in self.rows), 0)

    def test_truth_scores_and_invariants(self) -> None:
        gt = {g["case_id"]: g for g in json.loads((ROOT / "results" / "ground_truth_40.json").read_text(encoding="utf-8"))}
        for r in self.rows:
            g = gt[r["case_id"]]
            self.assertEqual(r["category"], g["category"])
            self.assertEqual(r["gt_device"], g["faulty_device"])
            pred = r["prediction"]
            expect_top1 = pred.get("faulty_device") == g["faulty_device"]
            expect_root = pred.get("fault_category") == g["category"]
            self.assertIs(bool(r["top1_device_correct"]), expect_top1)
            self.assertIs(bool(r["root_cause_correct"]), expect_root)
            self.assertIs(bool(r["strict_joint_correct"]), expect_top1 and expect_root)
            if r["system"] == "oneshot":
                self.assertIs(bool(r["evidence_backed_correct"]), bool(r["strict_joint_correct"]))
            else:
                self.assertFalse(bool(r["evidence_backed_correct"]) and not bool(r["strict_joint_correct"]))
            self.assertEqual(int(r["total_tokens"]), int(r["prompt_tokens"]) + int(r["completion_tokens"]))
            self.assertGreaterEqual(float(r["cost_usd"]), 0.0)
            self.assertGreaterEqual(float(r["latency_s"]), 0.0)
            self.assertGreaterEqual(int(r["tool_calls_count"]), 0)

    def test_costs_tokens_and_analyzer_consistency(self) -> None:
        total_cost = round(sum(float(r["cost_usd"]) for r in self.rows), 6)
        total_tokens = sum(int(r["total_tokens"]) for r in self.rows)
        self.assertEqual(total_cost, 6.345362)
        self.assertEqual(total_tokens, 20_639_795)
        self.assertEqual(self.manifest["raw_cost_sum_usd"], total_cost)
        self.assertEqual(self.manifest["new_raw_cost_sum_usd"], 3.804903)
        self.assertEqual(self.summary["source_sha256"], EXPECTED_SHA["full40_six_systems_v1.jsonl"])
        self.assertEqual(self.extra["source_sha256"], EXPECTED_SHA["full40_six_systems_v1.jsonl"])
        self.assertEqual(self.summary["n_rows"], 480)
        self.assertEqual(self.summary["n_unique_keys"], 480)
        self.assertEqual(self.summary["duplicates"], [])
        self.assertEqual(self.summary["unknown_systems"], [])
        self.assertEqual(self.summary["error_details"], [])
        self.assertEqual(self.extra["summary_sha256"], sha(ARCH / "full40_six_systems_v1_analysis" / "summary.json"))
        self.assertEqual(self.extra["cost_total_sum_usd"], total_cost)
        self.assertEqual(self.extra["token_total_sum"], total_tokens)
        self.assertEqual(self.extra["new_extension_cost_sum_usd"], 3.804903)
        self.assertEqual(self.summary["title"], "Phân tích sáu hệ RCA trên đủ 40 ca × 2 model")
        self.assertEqual(len(self.extra["wilson_cells"]), 12)
        self.assertEqual(len(self.extra["paired_strict_n40"]), 10)
        self.assertEqual(len(self.extra["resources_and_status"]), 12)

    def test_exploratory_statistics_reported_conservatively(self) -> None:
        for c in self.extra["wilson_cells"]:
            w = c["strict_joint_correct"]
            self.assertEqual((w["n"], w["k"]), (40, sum(r["strict_joint_correct"] for r in self.rows if r["model"] == c["model"] and r["system"] == c["system"])))
            self.assertLessEqual(w["low_pct"], w["pct"])
            self.assertLessEqual(w["pct"], w["high_pct"])
        pairs = self.extra["paired_strict_n40"]
        self.assertTrue(all(p["n_pairs"] == 40 and sum((p["candidate_only"], p["single_only"], p["both_correct"], p["both_wrong"])) == 40 for p in pairs))
        self.assertEqual(sum(p["holm_reject_fwer_0_05"] for p in pairs), 0)
        self.assertTrue(all(p["bonferroni_p"] >= 0.05 and p["holm_p"] >= 0.05 for p in pairs))
        for model in MODELS:
            strict_by_system = {s: sum(r["strict_joint_correct"] for r in self.rows if r["model"] == model and r["system"] == s) for s in SYSTEMS}
            self.assertEqual(max(strict_by_system, key=strict_by_system.get), "multi_agent_v4_relay")
        self.assertEqual(self.extra["slices"]["final20_main_only_n20"][4]["candidate_correct"], 10)  # Gemini V3

    def test_status_registration_and_deliverables(self) -> None:
        self.assertEqual(self.status["schema"], "arch-compare-full40-orchestrator-v1-resume-v4")
        self.assertEqual(self.status["stage"], "all_chunks_complete")
        self.assertFalse(self.status.get("error"))
        self.assertEqual(len(self.status["chunks"]), 10)
        self.assertEqual([c["expected_total"] for c in self.status["chunks"]], [160] * 5 + [32, 64, 96, 128, 160])
        self.assertTrue(all(c["returncode"] == 0 and c["summary"]["errors"] == 0 for c in self.status["chunks"]))
        self.assertEqual(self.manifest["execution_status"]["sha256"], sha(ARCH / "full40_orchestrator_status.json"))
        self.assertEqual(sha(ARCH / "full40_extension_preregistration_v1.json"), self.manifest["extension_prereg"]["sha256"])
        self.assertEqual(self.manifest["new_rows"], 320)
        self.assertEqual(self.manifest["new_raw_cost_sum_usd"], 3.804903)
        self.assertEqual(self.manifest["raw_cost_sum_usd"], 6.345362)
        report = (ARCH / "REPORT_FULL40_SIX_SYSTEMS.md").read_text(encoding="utf-8")
        self.assertIn("480/480", report)
        self.assertIn("không phải một holdout mù mới", report)
        self.assertIn("Không có so sánh nào trong 10 so sánh khám phá đạt sau hiệu chỉnh", report)
        self.assertIn("REPORT_FULL40_SIX_SYSTEMS.md", (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
