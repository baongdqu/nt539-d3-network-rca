"""Audit the locked full40 predictions against the two-page D3 proposal.

Read-only with respect to the canonical raw. Produces a reproducible JSON/Markdown
report used in the proposal-completion addendum and the Streamlit viewer.

Run:
    python -X utf8 scripts/audit_full40_proposal_outputs.py
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import fields
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.evaluator import (  # noqa: E402
    FAILURE_SIGNAL_CODES,
    REQUIRED_PREDICTION_FIELDS,
    audit_prediction_contract,
    diagnose_failure_signals,
    normalize_subcategory,
)
from src.schemas import AgentRunResult  # noqa: E402

RAW_PATH = ROOT / "results/arch_compare/full40_six_systems_v1.jsonl"
OUT_JSON = ROOT / "results/arch_compare/proposal_completion_audit_v1.json"
OUT_MD = ROOT / "results/arch_compare/FAILURE_MODES_AND_OUTPUT_CONTRACT_AUDIT.md"

EXPECTED_RAW_SHA256 = "88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8"
SYSTEM_ORDER = (
    "oneshot",
    "single_agent",
    "multi_agent",
    "multi_agent_v2",
    "multi_agent_v3_panel",
    "multi_agent_v4_relay",
)
SYSTEM_LABELS = {
    "oneshot": "One-Shot Dump",
    "single_agent": "Single-Agent",
    "multi_agent": "V1 legacy",
    "multi_agent_v2": "V2 Evidence",
    "multi_agent_v3_panel": "V3 Panel",
    "multi_agent_v4_relay": "V4 Relay",
}
DATACLASS_FIELDS = {f.name for f in fields(AgentRunResult)}


def model_label(model: str) -> str:
    return "Gemini" if "gemini" in model.lower() else "Nano"


def _row_result(row: dict) -> AgentRunResult:
    """Rehydrate only dataclass fields; never mutate or rewrite the source row."""
    return AgentRunResult(**{k: v for k, v in row.items() if k in DATACLASS_FIELDS})


def _pct(numerator: int, denominator: int) -> float:
    return round(100.0 * numerator / denominator, 3) if denominator else 0.0


def build_audit(raw_path: Path = RAW_PATH) -> dict:
    raw_bytes = raw_path.read_bytes()
    raw_sha = hashlib.sha256(raw_bytes).hexdigest()
    if raw_sha != EXPECTED_RAW_SHA256:
        raise RuntimeError(f"Raw full40 hash changed: {raw_sha}")
    rows = [json.loads(line) for line in raw_bytes.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != 480:
        raise RuntimeError(f"Expected 480 rows, got {len(rows)}")

    audit_rows = []
    for row in rows:
        prediction = row.get("prediction")
        contract_ok, issues = audit_prediction_contract(prediction)
        result = _row_result(row)
        exact_sub = (
            normalize_subcategory((prediction or {}).get("fault_subcategory", ""))
            == normalize_subcategory(row.get("subcategory", ""))
        )
        signals = diagnose_failure_signals(result)
        audit_rows.append({
            "row": row,
            "contract_ok": contract_ok,
            "issues": issues,
            "exact_sub": exact_sub,
            "signals": signals,
        })

    # ---------- Structured output contract ----------
    present = Counter()
    nonempty = Counter()
    type_valid = Counter()
    issues = Counter()
    for item in audit_rows:
        row = item["row"]
        prediction = row.get("prediction") or {}
        issues.update(item["issues"])
        for name in REQUIRED_PREDICTION_FIELDS:
            if name in prediction:
                present[name] += 1
                if isinstance(prediction[name], str):
                    type_valid[name] += int(bool(prediction[name].strip()))
                    nonempty[name] += int(bool(prediction[name].strip()))
                elif isinstance(prediction[name], list):
                    clean = bool(prediction[name]) and all(isinstance(x, str) and x.strip() for x in prediction[name])
                    type_valid[name] += int(clean)
                    nonempty[name] += int(bool(prediction[name]))

    fields_summary = {}
    for name in REQUIRED_PREDICTION_FIELDS:
        values = [(item["row"].get("prediction") or {}).get(name) for item in audit_rows]
        fields_summary[name] = {
            "present": present[name],
            "nonempty": nonempty[name],
            "type_valid": type_valid[name],
        }
        if name in ("root_cause_explanation", "recommended_fix"):
            lengths = [len(v) for v in values if isinstance(v, str)]
            fields_summary[name].update({
                "chars_min": min(lengths),
                "chars_median": statistics.median(lengths),
                "chars_max": max(lengths),
            })
        if name == "evidence_commands":
            counts = [len(v) for v in values if isinstance(v, list)]
            fields_summary[name].update({
                "count_min": min(counts),
                "count_median": statistics.median(counts),
                "count_max": max(counts),
                "rows_with_evidence_ids_extra": sum(
                    "evidence_ids" in (item["row"].get("prediction") or {}) for item in audit_rows
                ),
            })

    by_cell_contract = []
    models = sorted({row["model"] for row in rows}, key=lambda m: (model_label(m) != "Gemini", m))
    for model in models:
        for system in SYSTEM_ORDER:
            block = [x for x in audit_rows if x["row"]["model"] == model and x["row"]["system"] == system]
            valid = sum(x["contract_ok"] for x in block)
            exact = sum(x["exact_sub"] for x in block)
            strict = sum(bool(x["row"]["strict_joint_correct"]) for x in block)
            exact_strict = sum(bool(x["row"]["strict_joint_correct"]) and x["exact_sub"] for x in block)
            by_cell_contract.append({
                "model": model_label(model),
                "system": system,
                "label": SYSTEM_LABELS[system],
                "n": len(block),
                "contract_valid": valid,
                "contract_rate_pct": _pct(valid, len(block)),
                "subcategory_exact_normalized": exact,
                "subcategory_exact_pct": _pct(exact, len(block)),
                "strict_correct": strict,
                "strict_and_subcategory_exact": exact_strict,
            })

    total_contract = sum(x["contract_ok"] for x in audit_rows)
    total_exact = sum(x["exact_sub"] for x in audit_rows)
    strict_total = sum(bool(x["row"]["strict_joint_correct"]) for x in audit_rows)
    both_total = sum(bool(x["row"]["strict_joint_correct"]) and x["exact_sub"] for x in audit_rows)

    # ---------- Failure-signal audit ----------
    failed = [x for x in audit_rows if not x["row"]["strict_joint_correct"]]
    signal_totals = Counter(sig for x in failed for sig in x["signals"])
    legacy_totals = Counter(m for x in failed for m in (x["row"].get("failure_modes") or []))
    by_cell_failure = []
    for model in models:
        for system in SYSTEM_ORDER:
            block = [
                x for x in failed
                if x["row"]["model"] == model and x["row"]["system"] == system
            ]
            sigs = Counter(sig for x in block for sig in x["signals"])
            statuses = Counter(
                x["row"].get("verification_status") or "(không ghi)"
                for x in block
            )
            by_cell_failure.append({
                "model": model_label(model),
                "system": system,
                "label": SYSTEM_LABELS[system],
                "failed": len(block),
                "signals": {code: sigs.get(code, 0) for code in FAILURE_SIGNAL_CODES if sigs.get(code, 0)},
                "legacy_label_counts": dict(Counter(
                    label for x in block for label in (x["row"].get("failure_modes") or [])
                )),
                "verification_status_in_failed_rows": dict(statuses),
            })

    # Legacy labels are single-label; collect them separately per cell without
    # clever dictionary tricks (keeps the generated JSON easy to audit).
    for entry in by_cell_failure:
        block = [
            x for x in failed
            if model_label(x["row"]["model"]) == entry["model"]
            and x["row"]["system"] == entry["system"]
        ]
        entry["legacy_label_counts"] = dict(Counter(
            label for x in block for label in (x["row"].get("failure_modes") or [])
        ))
        entry["legacy_labels"] = " | ".join(sorted(entry["legacy_label_counts"]))

    audit = {
        "schema": "nt539-d3-proposal-completion-audit-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "offline_read_only_audit_no_inference",
        "source": {
            "path": "results/arch_compare/full40_six_systems_v1.jsonl",
            "bytes": len(raw_bytes),
            "sha256": raw_sha,
            "rows": len(rows),
            "source_unchanged": True,
        },
        "output_contract": {
            "required_fields": list(REQUIRED_PREDICTION_FIELDS),
            "extra_fields_policy": "allowed for provenance (V2-V4 evidence_ids)",
            "rows_total": len(rows),
            "rows_valid": total_contract,
            "rows_invalid": len(rows) - total_contract,
            "valid_rate_pct": _pct(total_contract, len(rows)),
            "issues": dict(issues),
            "fields": fields_summary,
            "subcategory_exact_normalized": total_exact,
            "subcategory_exact_pct": _pct(total_exact, len(rows)),
            "strict_correct_total": strict_total,
            "strict_and_subcategory_exact": both_total,
            "strict_correct_with_subcategory_exact_pct": _pct(both_total, strict_total),
            "by_cell": by_cell_contract,
            "limits": [
                "Contract audit checks shape/non-empty text/types only; it does not prove semantic correctness.",
                "Only faulty_device and fault_category drive Top-1/Root-Cause/Strict metrics.",
                "fault_subcategory is free-form in locked raw; exact normalized match is reported as a diagnostic, not the primary endpoint.",
                "Explanation, cited evidence and recommended_fix were not scored against ground truth by the original evaluator; do not present structural coverage as semantic accuracy.",
            ],
        },
        "failure_signals": {
            "total_rows": len(rows),
            "strict_correct": strict_total,
            "failed_rows": len(failed),
            "signals_are_multilabel_not_mutually_exclusive": True,
            "signal_totals_on_failed_rows": {code: signal_totals.get(code, 0) for code in FAILURE_SIGNAL_CODES},
            "legacy_single_labels_on_failed_rows": dict(legacy_totals),
            "by_cell": by_cell_failure,
            "definitions": {
                "API_OR_PARSE_ERROR": "error non-empty or missing/empty prediction",
                "STATIC_DIAGNOSIS_MISMATCH": "One-Shot wrong: static dump, no interactive tool coverage to audit",
                "BUDGET_EXHAUSTED": "interactive wrong and hit_cutoff true",
                "EARLY_STOP_MISDIAGNOSIS": "interactive wrong and hit_cutoff false",
                "REPEATED_IDENTICAL_TOOL_CALL": "same tool name and canonical args appeared at least twice in tool_trace",
                "GROUND_TRUTH_DEVICE_NOT_PROBED": "interactive wrong and GT router absent from node/src tool arguments",
                "VERIFIER_ACCEPTED_WRONG_DIAGNOSIS": "V2 APPROVED or V4 UPHELD yet strict wrong",
            },
            "limits": [
                "Signals are observable proxies, not causal explanations or human-adjudicated hallucinations.",
                "A wrong answer can exhaust budget after probing the GT device and may still contain a repeated call; signals overlap and do not sum to failed rows.",
                "Cumulative prompt_tokens is not evidence of a single context overflow; it is not used as a causal signal here.",
                "Prompted binary-search/path-isolation is not deterministically enforced; these trace signals do not measure reasoning quality directly.",
            ],
        },
    }
    return audit


def render_markdown(audit: dict) -> str:
    oc = audit["output_contract"]
    fs = audit["failure_signals"]
    lines = [
        "# Kiểm toán đầu ra và failure modes — full40 khóa",
        "",
        f"- Nguồn: `{audit['source']['path']}`",
        f"- SHA-256: `{audit['source']['sha256']}`",
        f"- Chế độ: offline, chỉ đọc; không gọi API/model/lab, không sửa raw.",
        "- Đây là kiểm toán mô tả bổ sung; không thay thế strict joint hoặc phân tích chính.",
        "",
        "## 1. Hợp đồng đầu ra JSON",
        "",
        f"- Hợp lệ cấu trúc: **{oc['rows_valid']}/{oc['rows_total']} ({oc['valid_rate_pct']:.1f}%)**.",
        f"- `fault_subcategory` khớp ground truth sau chuẩn hóa hoa/thường: **{oc['subcategory_exact_normalized']}/{oc['rows_total']} ({oc['subcategory_exact_pct']:.2f}%)**.",
        f"- Trong số ca strict đúng: **{oc['strict_and_subcategory_exact']}/{oc['strict_correct_total']}** có subcategory tự do khớp nguyên văn sau chuẩn hóa.",
        "- Cả 480 dòng có đủ 6 trường, đúng kiểu và không rỗng. V2–V4 có thêm `evidence_ids`.",
        "- Kết luận đúng phạm vi: đủ cấu trúc, **không** phải đã chứng minh đúng ngữ nghĩa lời giải thích/lệnh bằng chứng/khuyến nghị sửa.",
        "",
        "| Model | Hệ | Hợp lệ | Subcategory khớp chuẩn hóa | Strict đúng |",
        "|---|---|---:|---:|---:|",
    ]
    for c in oc["by_cell"]:
        lines.append(f"| {c['model']} | {c['label']} | {c['contract_valid']}/{c['n']} | {c['subcategory_exact_normalized']}/{c['n']} | {c['strict_correct']}/{c['n']} |")
    lines += [
        "",
        "## 2. Failure modes — tín hiệu đa nhãn trên ca sai",
        "",
        f"Tổng ca sai: **{fs['failed_rows']}**; ca strict đúng không bị gán failure mode.",
        "",
        "| Tín hiệu | Số ca sai |",
        "|---|---:|",
    ]
    for code in FAILURE_SIGNAL_CODES:
        lines.append(f"| `{code}` | {fs['signal_totals_on_failed_rows'][code]} |")
    lines += [
        "",
        "Nhãn cũ (một nhãn/ca, giữ nguyên trong raw): " + ", ".join(f"`{k}`={v}" for k, v in fs["legacy_single_labels_on_failed_rows"].items()) + ".",
        "",
        "| Model | Hệ | Sai | Chạm trần | Lặp y hệt | GT chưa được gọi | Verifier duyệt sai |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for c in fs["by_cell"]:
        s = c["signals"]
        lines.append(f"| {c['model']} | {c['label']} | {c['failed']} | {s.get('BUDGET_EXHAUSTED', 0)} | {s.get('REPEATED_IDENTICAL_TOOL_CALL', 0)} | {s.get('GROUND_TRUTH_DEVICE_NOT_PROBED', 0)} | {s.get('VERIFIER_ACCEPTED_WRONG_DIAGNOSIS', 0)} |")
    lines += [
        "",
        "## 3. Giới hạn diễn giải",
        "",
        "- Tín hiệu là proxy quan sát được, không phải nguyên nhân nhân quả hay nhãn hallucination do người chấm.",
        "- Một ca sai có thể đồng thời chạm trần, lặp lệnh và chưa gọi đúng thiết bị; các tín hiệu không cộng thành tổng số ca.",
        "- `prompt_tokens` tích lũy qua các lượt không chứng minh một lần tràn cửa sổ ngữ cảnh; audit không dùng nó làm tín hiệu nhân quả.",
        "- Không có ca API/parse error trong raw khóa; One-Shot sai được tách riêng là `STATIC_DIAGNOSIS_MISMATCH`.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    audit = build_audit()
    OUT_JSON.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(audit), encoding="utf-8")
    oc = audit["output_contract"]
    fs = audit["failure_signals"]
    print(f"Wrote {OUT_JSON.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}")
    print(f"contract valid={oc['rows_valid']}/{oc['rows_total']} subcategory_exact={oc['subcategory_exact_normalized']}/{oc['rows_total']}")
    print(f"failed={fs['failed_rows']} signals={fs['signal_totals_on_failed_rows']}")


if __name__ == "__main__":
    main()
