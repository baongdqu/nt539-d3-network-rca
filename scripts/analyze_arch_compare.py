#!/usr/bin/env python3
"""Phân tích read-only cho so sánh kiến trúc RCA (Single-Agent với V1–V4).

Không gọi mạng, không chạm lab. Chỉ đọc JSONL và ghi các bảng dẫn xuất vào
out-dir riêng. Quy ước chấm lấy đúng evaluator của repo:
- top1/device đúng: ``top1_device_correct`` (pred.faulty_device == gt_device);
- category/root-cause đúng: ``root_cause_correct`` (pred.fault_category == category);
- strict: đồng thời đúng thiết bị và nhóm nguyên nhân;
- evidence-backed: strict và thiết bị GT thực sự xuất hiện trong tool_trace.

Usage:
  python scripts/analyze_arch_compare.py results/arch_compare/final_full_v1.jsonl \
      --out-dir results/arch_compare/final_analysis
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.evaluator import normalize_category, normalize_device  # noqa: E402

SYSTEM_ORDER = [
    "oneshot", "single_agent", "multi_agent", "multi_agent_v2",
    "multi_agent_v3_panel", "multi_agent_v4_relay",
]
SYSTEM_LABEL = {
    "oneshot": "One-Shot Dump",
    "single_agent": "Single-Agent ReAct",
    "multi_agent": "Multi-Agent V1",
    "multi_agent_v2": "Multi-Agent V2",
    "multi_agent_v3_panel": "Multi-Agent V3 Panel",
    "multi_agent_v4_relay": "Multi-Agent V4 Relay",
}
MODEL_LABEL = {
    "openai/gpt-5.4-nano-2026-03-17": "GPT-5.4-Nano",
    "google/gemini-3.5-flash-lite": "Gemini-3.5-Flash-Lite",
}
METRICS = ("strict_joint_correct", "top1_device_correct", "root_cause_correct", "evidence_backed_correct")
METRIC_LABEL = {
    "strict_joint_correct": "Strict Joint",
    "top1_device_correct": "Thiết bị (Top-1)",
    "root_cause_correct": "Nhóm nguyên nhân",
    "evidence_backed_correct": "Bằng chứng gắn thiết bị",
}


def read_rows(path: Path) -> list[dict[str, Any]]:
    rows = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{lineno}: JSON không hợp lệ: {exc}") from exc
        if not isinstance(row, dict) or not all(k in row for k in ("case_id", "system", "model")):
            raise ValueError(f"{path}:{lineno}: thiếu khóa bắt buộc")
        rows.append(row)
    if not rows:
        raise ValueError(f"{path}: không có bản ghi")
    return rows


def truthy(row: dict[str, Any], metric: str) -> bool:
    return bool(row.get(metric))


def is_abstained(row: dict[str, Any]) -> bool:
    pred = row.get("prediction") if isinstance(row.get("prediction"), dict) else {}
    return str(pred.get("fault_category") or "").strip().upper() == "INCONCLUSIVE"


def mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    out: dict[str, Any] = {"n": n}
    for metric in METRICS:
        correct = sum(truthy(r, metric) for r in rows)
        out[metric] = correct
        out[metric + "_pct"] = 100.0 * correct / n if n else None
    out["error_count"] = sum(bool(r.get("error")) for r in rows)
    out["abstention_count"] = sum(is_abstained(r) for r in rows)
    out["hit_cutoff_count"] = sum(bool(r.get("hit_cutoff")) for r in rows)
    for field in ("prompt_tokens", "completion_tokens", "total_tokens", "cost_usd", "latency_s", "tool_calls_count"):
        vals = [float(r.get(field) or 0.0) for r in rows]
        out[field + "_avg"] = mean(vals)
        out[field + "_median"] = statistics.median(vals) if vals else None
        out[field + "_total"] = sum(vals)
    for field in ("infra_retries", "infra_timeouts", "discovery_tool_calls", "verifier_tool_calls", "evidence_count"):
        vals = [float(r.get(field) or 0.0) for r in rows]
        out[field + "_total"] = sum(vals)
    out["error_rows"] = sum(bool(r.get("infra_retries") or r.get("infra_timeouts")) for r in rows)
    out["verification_status_counts"] = dict(Counter(str(r.get("verification_status") or "(không có)") for r in rows))
    out["terminal_reason_counts"] = dict(Counter(str(r.get("terminal_reason") or "(không có)") for r in rows))
    modes = Counter()
    for r in rows:
        for m in r.get("failure_modes") or []:
            modes[str(m)] += 1
    out["failure_mode_counts"] = dict(modes)
    return out


def wilson(correct: int, n: int, z: float = 1.959963984540054) -> tuple[float, float] | None:
    if n <= 0:
        return None
    p = correct / n
    den = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / den
    return (100.0 * max(0.0, center - half), 100.0 * min(1.0, center + half))


def mcnemar_exact_two_sided(candidate_only: int, single_only: int) -> float:
    """Exact McNemar hai phía, binomial(n=b+c, p=0.5), không hiệu chỉnh liên tục."""
    n = candidate_only + single_only
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(0, min(candidate_only, single_only) + 1)) / (2.0 ** n)
    return min(1.0, 2.0 * tail)


def difference_ci_newcombe(c1: int, n1: int, c2: int, n2: int) -> tuple[float, float] | None:
    """Newcombe (1998) method 10 cho khác biệt hai tỷ lệ độc lập, đơn vị điểm %."""
    w1, w2 = wilson(c1, n1), wilson(c2, n2)
    if w1 is None or w2 is None:
        return None
    p1, p2 = 100.0 * c1 / n1, 100.0 * c2 / n2
    diff = p1 - p2
    lo = diff - math.sqrt((p1 - w1[0]) ** 2 + (w2[1] - p2) ** 2)
    hi = diff + math.sqrt((w1[1] - p1) ** 2 + (p2 - w2[0]) ** 2)
    return (max(-100.0, lo), min(100.0, hi))


def pair_rows(rows: list[dict[str, Any]], baseline: str, candidate: str, model: str) -> tuple[list[dict], list[dict]]:
    base = {r["case_id"]: r for r in rows if r["system"] == baseline and r["model"] == model}
    cand = {r["case_id"]: r for r in rows if r["system"] == candidate and r["model"] == model}
    shared = sorted(set(base) & set(cand))
    return [base[k] for k in shared], [cand[k] for k in shared]


def paired_table(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    models = sorted({r["model"] for r in rows})
    present = {r["system"] for r in rows}
    if "single_agent" not in present:
        return out
    for model in models:
        for candidate in SYSTEM_ORDER:
            if candidate == "single_agent" or candidate not in present:
                continue
            base, cand = pair_rows(rows, "single_agent", candidate, model)
            if not base:
                continue
            for metric in METRICS:
                a = sum(truthy(c, metric) and not truthy(s, metric) for c, s in zip(cand, base))  # chỉ ứng viên đúng
                b = sum((not truthy(c, metric)) and truthy(s, metric) for c, s in zip(cand, base))
                c_both = sum(truthy(c, metric) and truthy(s, metric) for c, s in zip(cand, base))
                d_neither = len(base) - a - b - c_both
                ca, cb = sum(truthy(r, metric) for r in cand), sum(truthy(r, metric) for r in base)
                out.append({
                    "model": model, "candidate": candidate, "baseline": "single_agent",
                    "metric": metric, "n_pairs": len(base),
                    "candidate_acc": ca / len(base), "single_acc": cb / len(base),
                    "delta_pp": 100.0 * (ca - cb) / len(base),
                    "candidate_only": a, "single_only": b, "both_correct": c_both, "both_wrong": d_neither,
                    "mcnemar_exact_p": mcnemar_exact_two_sided(a, b),
                    "delta_ci_low_pp": (difference_ci_newcombe(ca, len(base), cb, len(base)) or (None, None))[0],
                    "delta_ci_high_pp": (difference_ci_newcombe(ca, len(base), cb, len(base)) or (None, None))[1],
                })
    return out


def write_csv(path: Path, records: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in records:
            w.writerow(r)


def fmt(value: Any, digits: int = 1) -> str:
    if value is None:
        return "—"
    return f"{value:.{digits}f}"


def pct(value: Any) -> str:
    return "—" if value is None else f"{value:.1f}%"


def markdown_tables(summary: dict[str, Any], paired: list[dict[str, Any]], matrix: list[dict[str, Any]],
                    title: str) -> str:
    out = [f"# {title}", ""]
    out += ["## Bảng 1 — Độ chính xác và chi phí theo model × kiến trúc", "",
            "| Model | Kiến trúc | n | Đúng thiết bị | Đúng nhóm nguyên nhân | Strict | Bằng chứng gắn thiết bị | Lỗi ghi nhận | Abstention | Token TB | Chi phí TB (USD) | Độ trễ TB (s) | Tool TB |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for model in summary["models"]:
        for system in SYSTEM_ORDER:
            if system not in summary["cells"].get(model, {}):
                continue
            s = summary["cells"][model][system]
            out.append(f"| {MODEL_LABEL.get(model, model)} | {SYSTEM_LABEL[system]} | {s['n']} | {pct(s['top1_device_correct_pct'])} | {pct(s['root_cause_correct_pct'])} | {pct(s['strict_joint_correct_pct'])} | {pct(s['evidence_backed_correct_pct'])} | {s['error_count']} | {s['abstention_count']} | {fmt(s['total_tokens_avg'], 0)} | {fmt(s['cost_usd_avg'], 5)} | {fmt(s['latency_s_avg'], 1)} | {fmt(s['tool_calls_count_avg'], 1)} |")
    out += ["", "## Bảng 2 — So sánh cặp cùng ca × cùng model với Single-Agent", "",
            "| Model | Ứng viên | Chỉ số | n cặp | Ứng viên | Single | Chênh (điểm %) | Ứng viên thắng / Single thắng / cùng đúng / cùng sai | McNemar chính xác hai phía p | KTC Newcombe 95% cho chênh lệch (điểm %) |",
            "|---|---|---|---:|---:|---:|---:|---|---:|---|"]
    for p in paired:
        out.append(f"| {MODEL_LABEL.get(p['model'], p['model'])} | {SYSTEM_LABEL[p['candidate']]} | {METRIC_LABEL[p['metric']]} | {p['n_pairs']} | {pct(100*p['candidate_acc'])} | {pct(100*p['single_acc'])} | {p['delta_pp']:+.1f} | {p['candidate_only']} / {p['single_only']} / {p['both_correct']} / {p['both_wrong']} | {p['mcnemar_exact_p']:.4f} | [{fmt(p['delta_ci_low_pp'])}; {fmt(p['delta_ci_high_pp'])}] |")
    out += ["", "Chênh lệch dương nghĩa là ứng viên cao hơn Single-Agent. McNemar chỉ dùng các cặp bất đồng; với n nhỏ, p > 0,05 không chứng minh hai kiến trúc tương đương. Các so sánh chưa hiệu chỉnh đa kiểm định.", ""]
    out += ["## Bảng 3 — Strict Joint theo nhóm lỗi × model × kiến trúc", ""]
    categories = summary["categories"]
    header = "| Nhóm lỗi | Model | " + " | ".join(SYSTEM_LABEL[s] for s in SYSTEM_ORDER if s in summary["present_systems"]) + " |"
    sep = "|---|---|" + "|".join("---:" for s in SYSTEM_ORDER if s in summary["present_systems"]) + "|"
    out += [header, sep]
    for cat in categories:
        for model in summary["models"]:
            vals = []
            for system in SYSTEM_ORDER:
                if system not in summary["present_systems"]:
                    continue
                cell = summary["category_cells"].get(cat, {}).get(model, {}).get(system)
                vals.append(f"{cell['strict_correct']}/{cell['n']} ({pct(cell['strict_pct'])})" if cell else "—")
            out.append(f"| {cat} | {MODEL_LABEL.get(model, model)} | " + " | ".join(vals) + " |")
    out += ["", "## Bảng 4 — Trạng thái kiểm chứng / lý do kết thúc", ""]
    for model in summary["models"]:
        for system in SYSTEM_ORDER:
            if system not in summary["cells"].get(model, {}):
                continue
            s = summary["cells"][model][system]
            out.append(f"- **{MODEL_LABEL.get(model, model)} · {SYSTEM_LABEL[system]}**: trạng thái {json.dumps(s['verification_status_counts'], ensure_ascii=False)}; kết thúc {json.dumps(s['terminal_reason_counts'], ensure_ascii=False)}; failure_modes {json.dumps(s['failure_mode_counts'], ensure_ascii=False)}.")
    out += ["", "## Ma trận strict chi tiết", ""]
    for model in summary["models"]:
        out += [f"### {MODEL_LABEL.get(model, model)}", "", "| Ca | Nhóm lỗi | GT | " + " | ".join(SYSTEM_LABEL[s] for s in SYSTEM_ORDER if s in summary["present_systems"]) + " |", "|---|---|---|" + "|".join("---" for s in SYSTEM_ORDER if s in summary["present_systems"]) + "|"]
        for m in matrix:
            if m["model"] != model:
                continue
            vals = []
            for system in SYSTEM_ORDER:
                if system not in summary["present_systems"]:
                    continue
                v = m.get(system)
                if v is None:
                    vals.append("—")
                else:
                    mark = "✓" if v["strict"] else "✗"
                    vals.append(f"{mark} {v['pred_device']}/{v['pred_category']}")
            out.append(f"| {m['case_id']} | {m['category']} | {m['gt_device']}/{m['gt_category']} | " + " | ".join(vals) + " |")
        out.append("")
    out += ["## Lỗi ghi nhận (model/parse/infra) và các dòng bị loại khỏi phân tích", ""]
    if summary["error_details"]:
        for e in summary["error_details"]:
            out.append(f"- `{e['case_id']}` · `{MODEL_LABEL.get(e['model'], e['model'])}` · `{SYSTEM_LABEL[e['system']]}` — {e['error']}")
    else:
        out.append("Không có bản ghi nào có trường `error` khác rỗng trong phạm vi tệp này.")
    out.append("")
    if summary["duplicates"]:
        out += [f"> CẢNH BÁO: có {len(summary['duplicates'])} khóa trùng lặp; không dùng bảng này cho kết luận cuối.", ""]
    out += [f"Bằng chứng nguồn: `{summary['source']}` · SHA-256 `{summary['source_sha256']}` · {summary['n_rows']} bản ghi, {summary['n_unique_keys']} khóa duy nhất.", ""]
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("jsonl")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--title", default="Phân tích so sánh kiến trúc RCA")
    args = parser.parse_args()
    import hashlib
    src = Path(args.jsonl)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = read_rows(src)
    out_dir_resolved = out_dir.resolve()
    if out_dir_resolved == src.resolve().parent:
        raise SystemExit("Từ chối ghi đè tệp nguồn: chọn --out-dir riêng.")
    keys = [(r["case_id"], r["model"], r["system"]) for r in rows]
    key_counts = Counter(keys)
    duplicates = [{"case_id": k[0], "model": k[1], "system": k[2], "count": v} for k, v in key_counts.items() if v > 1]
    present_systems = [s for s in SYSTEM_ORDER if any(r["system"] == s for r in rows)]
    unknown_systems = sorted({r["system"] for r in rows} - set(SYSTEM_ORDER))
    models = sorted({r["model"] for r in rows})
    grouped: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        grouped[r["model"]][r["system"]].append(r)
    cells = {m: {s: summarize(rs) for s, rs in sorted(d.items(), key=lambda x: SYSTEM_ORDER.index(x[0]) if x[0] in SYSTEM_ORDER else 999)} for m, d in grouped.items()}
    # Bổ sung các tỷ lệ so với Single trong từng model để đọc nhanh đánh đổi.
    for m in models:
        single = cells[m].get("single_agent")
        for s, cell in cells[m].items():
            if single:
                for f in ("total_tokens_avg", "cost_usd_avg", "latency_s_avg", "tool_calls_count_avg"):
                    cell["vs_single_" + f + "_ratio"] = (cell[f] / single[f]) if cell.get(f) and single.get(f) else None
                if cell.get("strict_joint_correct_pct") is not None and single.get("strict_joint_correct_pct") is not None:
                    cell["strict_delta_vs_single_pp"] = cell["strict_joint_correct_pct"] - single["strict_joint_correct_pct"]
    category_cells: dict[str, dict[str, dict[str, dict[str, Any]]]] = {}
    for cat in sorted({r["category"] for r in rows}):
        category_cells[cat] = {}
        for m in models:
            category_cells[cat][m] = {}
            for s in present_systems:
                rs = [r for r in rows if r["category"] == cat and r["model"] == m and r["system"] == s]
                if rs:
                    c = sum(truthy(r, "strict_joint_correct") for r in rs)
                    category_cells[cat][m][s] = {"n": len(rs), "strict_correct": c, "strict_pct": 100.0 * c / len(rs)}
    # Ma trận tra cứu (model × ca) → từng hệ.
    matrix = []
    for key in sorted({(r["model"], r["case_id"], r["category"], r["gt_device"]) for r in rows}):
        m, cid, cat, gt = key
        item: dict[str, Any] = {"model": m, "case_id": cid, "category": cat, "gt_device": gt, "gt_category": cat}
        for r in rows:
            if r["model"] == m and r["case_id"] == cid:
                pred = r.get("prediction") if isinstance(r.get("prediction"), dict) else {}
                item[r["system"]] = {
                    "strict": truthy(r, "strict_joint_correct"),
                    "device": truthy(r, "top1_device_correct"),
                    "category_correct": truthy(r, "root_cause_correct"),
                    "pred_device": pred.get("faulty_device", ""),
                    "pred_category": pred.get("fault_category", ""),
                    "error": r.get("error") or "",
                    "status": r.get("verification_status") or "",
                    "abstained": is_abstained(r),
                }
        matrix.append(item)
    paired = paired_table(rows)
    summary = {
        "title": args.title,
        "source": str(src), "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
        "n_rows": len(rows), "n_unique_keys": len(key_counts), "duplicates": duplicates,
        "present_systems": present_systems, "unknown_systems": unknown_systems, "models": models,
        "cells": cells, "categories": sorted(category_cells), "category_cells": category_cells,
        "paired": paired,
        "error_details": [{"case_id": r["case_id"], "model": r["model"], "system": r["system"], "error": r["error"]} for r in rows if r.get("error")],
        "matrix": matrix,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    # Bảng phẳng để dùng lại trong báo cáo/slide.
    flat = []
    for m in models:
        for s in present_systems:
            if s in cells[m]:
                flat.append({"model": m, "system": s, **cells[m][s]})
    write_csv(out_dir / "per_model_system.csv", flat, ["model", "system", "n", "strict_joint_correct", "strict_joint_correct_pct", "top1_device_correct", "top1_device_correct_pct", "root_cause_correct", "root_cause_correct_pct", "evidence_backed_correct", "evidence_backed_correct_pct", "error_count", "abstention_count", "prompt_tokens_avg", "completion_tokens_avg", "total_tokens_avg", "cost_usd_avg", "cost_usd_total", "latency_s_avg", "latency_s_median", "tool_calls_count_avg", "infra_retries_total", "infra_timeouts_total", "vs_single_total_tokens_avg_ratio", "vs_single_cost_usd_avg_ratio", "vs_single_latency_s_avg_ratio", "strict_delta_vs_single_pp"])
    write_csv(out_dir / "paired_vs_single.csv", paired, ["model", "candidate", "baseline", "metric", "n_pairs", "candidate_acc", "single_acc", "delta_pp", "delta_ci_low_pp", "delta_ci_high_pp", "candidate_only", "single_only", "both_correct", "both_wrong", "mcnemar_exact_p"])
    write_csv(out_dir / "predictions_matrix.csv", matrix, ["model", "case_id", "category", "gt_device", "gt_category", *present_systems])
    markdown = markdown_tables(summary, paired, matrix, args.title)
    (out_dir / "report_tables.md").write_text(markdown, encoding="utf-8")
    (out_dir / "rows.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    print(f"Rows: {len(rows)} | unique keys: {len(key_counts)} | duplicates: {len(duplicates)}")
    print(f"Systems: {', '.join(present_systems)} | models: {len(models)}")
    for m in models:
        for s in present_systems:
            if s not in cells[m]:
                continue
            c = cells[m][s]
            print(f"{MODEL_LABEL.get(m, m):24} {s:22} n={c['n']:2} strict={c['strict_joint_correct']:2}/{c['n']} ({c['strict_joint_correct_pct']:5.1f}%) device={c['top1_device_correct']:2} cat={c['root_cause_correct']:2} err={c['error_count']} abstain={c['abstention_count']} tok_avg={c['total_tokens_avg']:.0f} cost_avg={c['cost_usd_avg']:.5f} lat_avg={c['latency_s_avg']:.1f} tools_avg={c['tool_calls_count_avg']:.1f}")
    for p in paired:
        if p["metric"] == "strict_joint_correct":
            print(f"PAIR strict {MODEL_LABEL.get(p['model'], p['model'])} {p['candidate']} vs single n={p['n_pairs']}: {p['candidate_acc']*100:.1f}% vs {p['single_acc']*100:.1f}% | delta {p['delta_pp']:+.1f}pp | cand_only={p['candidate_only']} single_only={p['single_only']} both={p['both_correct']} neither={p['both_wrong']} | exact McNemar p={p['mcnemar_exact_p']:.4f}")
    print(f"Outputs: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
