"""Kiểm tra toàn vẹn một bộ kết quả benchmark đầy đủ 40 ca × 2 model × 3 hệ.

Chỉ đọc dữ liệu thô, không sửa hay dedupe đầu vào. Dùng cho các bộ đầy đủ
N70/N150 (240 dòng mỗi bộ), tách biệt hoàn toàn với baseline/pilot.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import MODEL_PRICING_PER_1M  # noqa: E402
from src.faults import get_all_fault_cases  # noqa: E402

MODELS = ("openai/gpt-5.4-nano-2026-03-17", "google/gemini-3.5-flash-lite")
SYSTEMS = ("oneshot", "single_agent", "multi_agent")
PREDICTION_KEYS = {
    "faulty_device", "fault_category", "fault_subcategory",
    "root_cause_explanation", "evidence_commands", "recommended_fix",
}


def normalize_device(value: object) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip().upper()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--label", required=True)
    parser.add_argument("--routers", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--n10-baseline", type=Path, default=ROOT / "results/benchmark_runs_n10.jsonl")
    args = parser.parse_args()

    raw = args.input.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("utf-8-sig")
    lines = [line for line in text.splitlines() if line.strip()]
    rows, bad_json = [], []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
            if not isinstance(obj, dict):
                raise ValueError("not an object")
            rows.append((lineno, obj))
        except Exception as exc:
            bad_json.append((lineno, str(exc)))

    canonical = {c.case_id: c for c in get_all_fault_cases()}
    expected_keys = {(c.case_id, s, m) for c in canonical.values() for s in SYSTEMS for m in MODELS}
    key_count = collections.Counter((r.get("case_id"), r.get("system"), r.get("model")) for _, r in rows)
    duplicates = {k: n for k, n in key_count.items() if n > 1}
    actual_keys = set(key_count)
    missing = sorted(expected_keys - actual_keys)
    unexpected = sorted(actual_keys - expected_keys)
    cases = collections.Counter(r.get("case_id") for _, r in rows)
    categories = collections.Counter(r.get("category") for _, r in rows)
    cells = collections.Counter((r.get("model"), r.get("system")) for _, r in rows)

    errors, invalid_pred, metric_mismatch, cost_mismatch, metadata_mismatch = [], [], [], [], []
    bad_answered_tokens, out_of_range = [], []
    for lineno, r in rows:
        key = (r.get("case_id"), r.get("system"), r.get("model"))
        if key[0] in canonical:
            c = canonical[key[0]]
            if (r.get("category"), r.get("subcategory"), r.get("gt_device")) != (c.category, c.subcategory, c.faulty_device):
                metadata_mismatch.append((lineno, key))
        err = r.get("error")
        answered = not bool(err)
        pred = r.get("prediction")
        if not answered:
            errors.append((lineno, key, str(err)[:240]))
            if bool(r.get("strict_joint_correct")):
                metric_mismatch.append((lineno, key, "error row scored correct"))
            continue
        if not isinstance(pred, dict) or not PREDICTION_KEYS.issubset(pred) or not pred.get("faulty_device"):
            invalid_pred.append((lineno, key))
            continue
        top = normalize_device(pred.get("faulty_device")) == r.get("gt_device")
        root = str(pred.get("fault_category", "")).strip() == r.get("category")
        strict = top and root
        if top != bool(r.get("top1_device_correct")) or root != bool(r.get("root_cause_correct")) or strict != bool(r.get("strict_joint_correct")):
            metric_mismatch.append((lineno, key, "top/root/strict"))
        if bool(r.get("evidence_backed_correct")) and not strict:
            metric_mismatch.append((lineno, key, "evidence without strict"))
        pm = re.fullmatch(r"R([0-9]+)", normalize_device(pred.get("faulty_device")))
        if not pm or not (1 <= int(pm.group(1)) <= args.routers):
            out_of_range.append((lineno, key, pred.get("faulty_device")))
        pt = r.get("prompt_tokens", 0)
        ct = r.get("completion_tokens", 0)
        tt = r.get("total_tokens", 0)
        if not isinstance(pt, int) or not isinstance(ct, int) or not isinstance(tt, int) or pt + ct != tt or tt <= 0:
            bad_answered_tokens.append((lineno, key, pt, ct, tt))
        inp, outp = MODEL_PRICING_PER_1M.get(r.get("model"), (0.0, 0.0))
        expected_cost = round((pt * inp + ct * outp) / 1_000_000.0, 6)
        if abs(float(r.get("cost_usd", 0.0)) - expected_cost) > 0.000001:
            cost_mismatch.append((lineno, key, r.get("cost_usd"), expected_cost))

    n_rows, n_keys = len(rows), len(actual_keys)
    integrity_ok = (
        not bad_json and not duplicates and not missing and not unexpected
        and n_rows == 240 and n_keys == 240 and len(cases) == 40
        and all(cases[c.case_id] == 6 for c in canonical.values())
        and len(cells) == 6 and all(cells[(m, s)] == 40 for m in MODELS for s in SYSTEMS)
        and all(categories[name] == 48 for name in {c.category for c in canonical.values()})
        and not metadata_mismatch and not metric_mismatch and not cost_mismatch
        and not bad_answered_tokens and not invalid_pred
    )
    out = [
        f"=== {args.label} — KIỂM TRA TOÀN VẸN DỮ LIỆU THÔ ===",
        f"Tệp: {args.input.as_posix()} | routers={args.routers}",
        f"bytes {len(raw)} sha256 {hashlib.sha256(raw).hexdigest()}",
        f"rows {n_rows} unique_keys {n_keys} cases {len(cases)}",
        f"duplicates {len(duplicates)} missing_keys {len(missing)} unexpected_keys {len(unexpected)} bad_json_lines {len(bad_json)}",
        f"categories {dict(sorted(categories.items()))}",
        f"nonempty_errors {len(errors)} answered {n_rows - len(errors)} invalid_answered_prediction {len(invalid_pred)}",
        f"answered_tokens_mismatch {len(bad_answered_tokens)} cost_mismatch {len(cost_mismatch)} score_consistency_mismatch {len(metric_mismatch)} metadata_mismatch {len(metadata_mismatch)}",
        f"answered_predicted_device_outside_R1..R{args.routers} {len(out_of_range)}",
        f"INTEGRITY_OK {integrity_ok}",
        "",
    ]
    if errors:
        out.append("Các lượt lỗi API (vẫn nằm trong mẫu, không bị xoá):")
        for lineno, key, err in errors:
            hint = "context_length_exceeded" if ("context_length_exceeded" in err or "Input tokens exceed" in err) else err[:180]
            out.append(f"  line {lineno}: {key} | {hint}")
        if len(errors) > 25:
            out.append(f"  ... và {len(errors) - 25} lượt nữa")
        out.append("")
    for name, items in [("missing_keys", missing), ("unexpected_keys", unexpected), ("duplicates", list(duplicates.items())),
                        ("bad_json", bad_json), ("invalid_pred", invalid_pred), ("metric_mismatch", metric_mismatch),
                        ("cost_mismatch", cost_mismatch), ("metadata_mismatch", metadata_mismatch),
                        ("bad_answered_tokens", bad_answered_tokens), ("out_of_range", out_of_range)]:
        if items:
            out.append(f"CHI TIẾT {name}: {items[:12]}")
    models_by_system = collections.defaultdict(list)
    for _, r in rows:
        models_by_system[(r.get("model"), r.get("system"))].append(r)
    for m in MODELS:
        for s in SYSTEMS:
            group = models_by_system[(m, s)]
            err_n = sum(bool(r.get("error")) for r in group)
            ans = [r for r in group if not r.get("error")]
            top = sum(bool(r.get("top1_device_correct")) for r in group)
            root = sum(bool(r.get("root_cause_correct")) for r in group)
            strict = sum(bool(r.get("strict_joint_correct")) for r in group)
            ev = sum(bool(r.get("evidence_backed_correct")) for r in group)
            modes = collections.Counter(x for r in group for x in (r.get("failure_modes") or []))
            avg = lambda k: (sum(float(r.get(k, 0)) for r in ans) / len(ans)) if ans else float("nan")
            out += [
                f"{m} {s} n {len(group)} answered {len(ans)} errors {err_n}",
                f" strict {strict} strict_answered_pct {strict / len(ans) * 100 if ans else float('nan'):.1f} top1 {top} root {root} evidence {ev}",
                f" failure_modes {dict(modes)}",
                f" avg_answered_tokens {avg('total_tokens'):.1f} sum_answered_tokens {sum(r.get('total_tokens', 0) for r in ans)} sum_answered_cost_usd {sum(r.get('cost_usd', 0.0) for r in ans):.6f}",
                f" avg_answered_latency_s {avg('latency_s'):.2f} avg_answered_tools {avg('tool_calls_count'):.2f}",
                "",
            ]
    if args.n10_baseline.exists():
        base_bytes = args.n10_baseline.read_bytes()
        out += [
            "=== ĐỐI CHIẾU BASELINE N10 FULL ===",
            f"{args.n10_baseline.as_posix()} bytes {len(base_bytes)} sha256 {hashlib.sha256(base_bytes).hexdigest()}",
            "",
        ]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    print("\n".join(out[:12]))
    print(f"Saved {args.out}")
    if bad_json or duplicates or missing or unexpected or metadata_mismatch or metric_mismatch or cost_mismatch or bad_answered_tokens or invalid_pred:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
