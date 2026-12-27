#!/usr/bin/env python3
"""Hợp nhất và kiểm định toàn vẹn 480 ô từ ba nguồn, không gọi model/lab.

Chỉ đọc raw đã khóa + hai phần mở rộng, ghi các dẫn xuất mới:
- full40_six_systems_v1.jsonl / .csv
- full40_six_systems_v1_manifest.json
Không sửa ba nguồn hoặc bất kỳ mã suy luận nào.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARCH = ROOT / "results" / "arch_compare"
sys.path.insert(0, str(ROOT))

from scripts.run_benchmark import export_csv  # noqa: E402

MODELS = ["openai/gpt-5.4-nano-2026-03-17", "google/gemini-3.5-flash-lite"]
MAIN = ["single_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"]
LEGACY = ["oneshot", "multi_agent"]
ALL_SYSTEMS = ["oneshot", "single_agent", "multi_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        obj = json.loads(line)
        if not isinstance(obj, dict):
            raise AssertionError(f"{path.name}:{lineno}: dòng không phải JSON object")
        rows.append(obj)
    return rows


def validate_source(path: Path, expected_rows: int, expected_systems: set[str], expected_cases: set[str], label: str) -> list[dict]:
    rows = load_jsonl(path)
    keys = [(r["case_id"], r["system"], r["model"]) for r in rows]
    assert len(rows) == expected_rows, (label, "rows", len(rows), expected_rows)
    assert len(set(keys)) == expected_rows, (label, "duplicate keys", len(set(keys)), expected_rows)
    assert all(not r.get("error") for r in rows), (label, "error rows", [r["case_id"] for r in rows if r.get("error")])
    assert {r["system"] for r in rows} == expected_systems, (label, "systems")
    assert {r["model"] for r in rows} == set(MODELS), (label, "models")
    assert {r["case_id"] for r in rows} == expected_cases, (label, "cases")
    expected_keys = {(c, s, m) for c in expected_cases for s in expected_systems for m in MODELS}
    assert set(keys) == expected_keys, (label, "coverage mismatch")
    for r in rows:
        assert isinstance(r.get("prediction"), dict), (label, r["case_id"], "prediction type")
        top1 = bool(r["top1_device_correct"])
        root = bool(r["root_cause_correct"])
        strict = bool(r["strict_joint_correct"])
        evidence = bool(r["evidence_backed_correct"])
        assert strict == (top1 and root), (label, r["case_id"], r["system"], r["model"], "strict != top1 AND root")
        if r["system"] == "oneshot":
            assert evidence == strict, (label, "oneshot evidence definition", r["case_id"], r["model"])
        else:
            assert not evidence or strict, (label, "evidence but not strict")
        assert float(r["total_tokens"]) >= 0 and int(r["total_tokens"]) == int(r["prompt_tokens"]) + int(r["completion_tokens"])
        assert float(r["cost_usd"]) >= 0 and float(r["latency_s"]) >= 0 and int(r["tool_calls_count"]) >= 0
    return rows


def validate_truth(rows: list[dict]) -> None:
    gt = json.loads((ROOT / "results" / "ground_truth_40.json").read_text(encoding="utf-8"))
    lookup = {g["case_id"]: g for g in gt}
    assert len(lookup) == 40
    for r in rows:
        g = lookup[r["case_id"]]
        assert r["category"] == g["category"] and r["gt_device"] == g["faulty_device"], (r["case_id"], "truth metadata mismatch")
        pred = r["prediction"]
        expect_top1 = pred.get("faulty_device") == g["faulty_device"]
        expect_root = pred.get("fault_category") == g["category"]
        assert bool(r["top1_device_correct"]) == expect_top1, (r["case_id"], r["system"], r["model"], "top1 score mismatch")
        assert bool(r["root_cause_correct"]) == expect_root, (r["case_id"], r["system"], r["model"], "root score mismatch")


def main() -> int:
    ext_prereg_path = ARCH / "full40_extension_preregistration_v1.json"
    ext = json.loads(ext_prereg_path.read_text(encoding="utf-8"))
    old_prereg = json.loads((ARCH / "final_preregistration_v1.json").read_text(encoding="utf-8"))
    original = ARCH / "final_holdout20_v1.jsonl"
    main_out = ARCH / "final_extension_remaining20_v1.jsonl"
    legacy_out = ARCH / "legacy_full40_v1.jsonl"
    gt_path = ROOT / "results" / "ground_truth_40.json"
    # Prereg cũ ghi hash HEX hoa; SHA-256 là cùng giá trị sau chuẩn hóa chữ thường.
    assert sha(gt_path) == ext["ground_truth_sha256"] == old_prereg["ground_truth_sha256"].lower()
    assert sha(original) == ext["predecessor"]["final_holdout20_v1_jsonl"]["sha256"]
    assert sha(ARCH / "final_holdout20_v1.csv") == ext["predecessor"]["final_holdout20_v1_csv"]["sha256"]
    assert sha(ARCH / "final_preregistration_v1.json") == ext["predecessor"]["final_preregistration_v1"]["sha256"]
    assert sha(ARCH / "REPORT_FINAL_HOLDOUT20.md") == ext["predecessor"]["report_final_holdout20"]["sha256"]
    # Mã suy luận phải khớp đúng registry trước khi hợp nhất.
    for rel, expected in ext["code_sha256"].items():
        assert sha(ROOT / rel) == expected, ("extension frozen code mismatch", rel)
    for rel, expected in old_prereg["code_sha256"].items():
        assert sha(ROOT / rel) == expected.lower(), ("original frozen code mismatch", rel)
    assert sha(ARCH / "full40_orchestrator.py") == ext["orchestrator_sha256"]
    v2_path = ARCH / "full40_orchestrator_resume_v2.py"
    v3_path = ARCH / "full40_orchestrator_resume_v3.py"
    v4_path = ARCH / "full40_orchestrator_resume_v4.py"
    v2_reg = json.loads((ARCH / "full40_resume_v2_registration.json").read_text(encoding="utf-8"))
    v3_reg = json.loads((ARCH / "full40_resume_v3_registration.json").read_text(encoding="utf-8"))
    v4_reg = json.loads((ARCH / "full40_resume_v4_registration.json").read_text(encoding="utf-8"))
    assert sha(v2_path) == v2_reg["new_resume_orchestrator_sha256"]
    assert sha(v3_path) == v3_reg["v3_sha256"]
    assert sha(v4_path) == v4_reg["v4_sha256"]
    assert v2_reg["original_orchestrator_sha256"] == ext["orchestrator_sha256"]
    assert v3_reg["original_orchestrator_sha256"] == ext["orchestrator_sha256"]
    assert v4_reg["original_orchestrator_sha256"] == ext["orchestrator_sha256"]
    assert v3_reg["v2_sha256"] == sha(v2_path)
    assert v4_reg["v3_sha256"] == sha(v3_path)
    assert v4_reg["v2_sha256"] == sha(v2_path)
    status_path = ARCH / "full40_orchestrator_status.json"
    status = json.loads(status_path.read_text(encoding="utf-8"))
    assert status["script_sha256"] == sha(v4_path), "status không do resume v4 thực thi"
    assert status["schema"] == "arch-compare-full40-orchestrator-v1-resume-v4"
    assert status["resume_v2_sha256"] == sha(v2_path) and status["resume_v3_sha256"] == sha(v3_path)
    assert status["initial_budget_gate"]["existing_checkpoint_rows"] == 192
    assert status["initial_budget_gate"]["required_remaining_usd"] == 0.8
    assert status["stage"] == "all_chunks_complete", status.get("stage")
    assert len(status["chunks"]) == 10
    assert all(c["returncode"] == 0 and c["summary"]["errors"] == 0 for c in status["chunks"])
    assert [c["label"] for c in status["chunks"]] == [
        "PHY-remaining", "OSPF-remaining", "BGP-remaining", "ACL-remaining", "IFACE-remaining",
        "PHY-all40", "OSPF-all40", "BGP-all40", "ACL-all40", "IFACE-all40",
    ]

    all_cases = {g["case_id"] for g in json.loads(gt_path.read_text(encoding="utf-8"))}
    final_cases = {r["case_id"] for r in load_jsonl(original)}
    remaining_cases = all_cases - final_cases
    old_rows = validate_source(original, 160, set(MAIN), final_cases, "final20")
    main_rows = validate_source(main_out, 160, set(MAIN), remaining_cases, "main_extension")
    legacy_rows = validate_source(legacy_out, 160, set(LEGACY), all_cases, "legacy_extension")
    assert not (final_cases & remaining_cases)
    validate_truth(old_rows + main_rows + legacy_rows)

    combined_path = ARCH / "full40_six_systems_v1.jsonl"
    csv_path = ARCH / "full40_six_systems_v1.csv"
    # Giữ nguyên từng byte của ba nguồn; chỉ nối các dòng thành tệp phân tích mới.
    parts = []
    for path in (original, main_out, legacy_out):
        data = path.read_bytes()
        assert data and data.endswith(b"\n")
        parts.append(data)
    combined_bytes = b"".join(parts)
    combined_path.write_bytes(combined_bytes)
    export_csv(combined_path, csv_path)
    rows = load_jsonl(combined_path)
    assert len(rows) == 480
    keys = [(r["case_id"], r["system"], r["model"]) for r in rows]
    expected_keys = {(c, s, m) for c in all_cases for s in ALL_SYSTEMS for m in MODELS}
    assert len(set(keys)) == 480 and set(keys) == expected_keys and len(rows) == len(expected_keys)
    validate_truth(rows)
    counts = Counter((r["system"], r["model"]) for r in rows)
    assert all(n == 40 for n in counts.values()) and len(counts) == 12
    csv_lines = len(csv_path.read_text(encoding="utf-8-sig").splitlines())
    assert csv_lines == 481, csv_lines

    now_local = datetime.now(timezone(timedelta(hours=7)))
    manifest = {
        "schema": "arch-compare-full40-integrity-manifest-v1",
        "generated_at_local": now_local.isoformat(),
        "generated_at_utc": now_local.astimezone(timezone.utc).isoformat(),
        "extension_prereg": {"file": ext_prereg_path.name, "sha256": sha(ext_prereg_path), "bytes": ext_prereg_path.stat().st_size},
        "orchestrator": {"file": "full40_orchestrator.py", "sha256": sha(ARCH / "full40_orchestrator.py")},
        "execution_status": {
            "file": status_path.name, "sha256": sha(status_path), "schema": status["schema"],
            "stage": status["stage"], "chunk_count": len(status["chunks"]), "script_sha256": status["script_sha256"],
        },
        "resume_chain": [
            {"file": "full40_orchestrator.py", "sha256": sha(ARCH / "full40_orchestrator.py"), "role": "orchestrator gốc đã đăng ký; giữ nguyên, không tham gia lần chạy hoàn tất"},
            {"file": v2_path.name, "sha256": sha(v2_path), "registration_sha256": sha(ARCH / "full40_resume_v2_registration.json"), "role": "sửa đường dẫn đầu ra tuyệt đối và resume checkpoint; hoàn tất main160"},
            {"file": v3_path.name, "sha256": sha(v3_path), "registration_sha256": sha(ARCH / "full40_resume_v3_registration.json"), "role": "sửa riêng kỳ vọng legacy thành32 dòng/chunk; nạp checkpoint192 dòng nhưng dừng ở cổng ngân sách8 USD, chưa inference"},
            {"file": v4_path.name, "sha256": sha(v4_path), "registration_sha256": sha(ARCH / "full40_resume_v4_registration.json"), "role": "kế thừa v3, chỉ hạ cổng khởi động resume xuống0,8 USD; chạy hoàn tất10 chunk"},
        ],
        "sources": [],
        "combined_raw": {"file": combined_path.name, "rows": 480, "unique_keys": 480, "errors": 0, "sha256": sha(combined_path), "bytes": combined_path.stat().st_size},
        "combined_csv": {"file": csv_path.name, "data_rows": 480, "lines_with_header": csv_lines, "sha256": sha(csv_path), "bytes": csv_path.stat().st_size},
        "cells": [{"system": s, "model": m, "n": counts[(s, m)]} for s in ALL_SYSTEMS for m in MODELS],
        "raw_cost_sum_usd": round(sum(float(r["cost_usd"]) for r in rows), 6),
        "new_rows": 320,
        "new_raw_cost_sum_usd": round(sum(float(r["cost_usd"]) for r in main_rows + legacy_rows), 6),
        "source_rule": "original final20 rows + new main remaining20 rows + new legacy full40 rows; no historical/pilot row pooled",
        "frozen_code_files_verified": len(ext["code_sha256"]),
        "original_frozen_code_files_verified": len(old_prereg["code_sha256"]),
    }
    for label, path, n in [("old_final20", original, 160), ("new_main_remaining20", main_out, 160), ("new_legacy_full40", legacy_out, 160)]:
        manifest["sources"].append({"label": label, "file": path.name, "rows": n, "sha256": sha(path), "bytes": path.stat().st_size})
    (ARCH / "full40_six_systems_v1_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FULL40_INTEGRITY_OK", json.dumps({
        "rows": len(rows), "unique_keys": len(set(keys)), "errors": sum(bool(r.get("error")) for r in rows),
        "cells": len(counts), "per_cell": sorted(set(counts.values())),
        "combined_sha256": manifest["combined_raw"]["sha256"], "csv_sha256": manifest["combined_csv"]["sha256"],
        "total_cost_usd": manifest["raw_cost_sum_usd"], "new_rows": 320,
        "new_cost_usd": manifest["new_raw_cost_sum_usd"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
