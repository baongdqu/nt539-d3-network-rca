#!/usr/bin/env python3
"""Thống kê bổ sung chỉ đọc từ hợp nhất 480 ô và output analyzer gốc.

Không sửa analyzer hoặc raw. Ghi full40_extra_stats.json:
- Wilson 95% cho strict và các metric thành phần của 12 cell (n=40);
- 10 so sánh cặp strict candidate−Single (n=40), p McNemar chính xác hai phía,
  Newcombe 95% CI lấy từ analyzer, Bonferroni và Holm (khám phá);
- lát cắt riêng 20 ca bổ sung của bốn hệ chính (n=20) và 20 ca final cũ, để
  thấy mức ổn định thay vì chỉ nhìn tổng gộp.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

ARCH = Path(__file__).resolve().parent
MODEL_ORDER = ["openai/gpt-5.4-nano-2026-03-17", "google/gemini-3.5-flash-lite"]
SYSTEM_ORDER = ["oneshot", "single_agent", "multi_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"]
CANDIDATES = ["oneshot", "multi_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"]
Z = 1.959963984540054
METRICS = ["strict_joint_correct", "top1_device_correct", "root_cause_correct", "evidence_backed_correct"]


def wilson(k: int, n: int) -> dict:
    assert n > 0 and 0 <= k <= n
    p = k / n
    den = 1 + Z * Z / n
    center = (p + Z * Z / (2 * n)) / den
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return {"k": k, "n": n, "pct": round(100 * p, 4), "low_pct": round(100 * max(0.0, center - half), 4), "high_pct": round(100 * min(1.0, center + half), 4)}


def mcnemar_two_sided(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def difference_ci_newcombe(c1: int, n1: int, c2: int, n2: int) -> tuple[float, float]:
    """Newcombe (1998) method 10, cùng công thức analyzer gốc; đơn vị điểm %."""
    w1 = wilson(c1, n1)
    w2 = wilson(c2, n2)
    p1, p2 = 100.0 * c1 / n1, 100.0 * c2 / n2
    diff = p1 - p2
    lo = diff - math.sqrt((p1 - w1["low_pct"]) ** 2 + (w2["high_pct"] - p2) ** 2)
    hi = diff + math.sqrt((w1["high_pct"] - p1) ** 2 + (p2 - w2["low_pct"]) ** 2)
    return (max(-100.0, lo), min(100.0, hi))


def multiplicity(rows: list[dict]) -> None:
    m = len(rows)
    ordered = sorted(range(m), key=lambda i: rows[i]["mcnemar_exact_p"])
    adj = [0.0] * m
    prev = 0.0
    for rank, idx in enumerate(ordered):
        val = min(1.0, (m - rank) * rows[idx]["mcnemar_exact_p"])
        prev = max(prev, val)
        adj[idx] = prev
    for i, r in enumerate(rows):
        r["bonferroni_p"] = min(1.0, m * r["mcnemar_exact_p"])
        r["holm_p"] = adj[i]
        r["ci95_excludes_zero"] = bool(r["delta_ci_low_pp"] > 0 or r["delta_ci_high_pp"] < 0)
        r["holm_reject_fwer_0_05"] = bool(r["holm_p"] < 0.05)
        if r["delta_pp"] > 0:
            r["direction"] = "candidate_cao_hon"
        elif r["delta_pp"] < 0:
            r["direction"] = "candidate_thap_hon"
        else:
            r["direction"] = "bang"


def paired_subset(rows: list[dict], candidate: str, model: str) -> dict:
    # Khóa phải gồm cả hệ: mỗi ca×model có bốn dòng Single/V2/V3/V4.
    lookup = {(r["case_id"], r["system"]): r for r in rows if r["model"] == model}
    cases = sorted({r["case_id"] for r in rows if r["model"] == model})
    assert len(cases) > 0 and len(lookup) == 4 * len(cases)
    counts = Counter()
    for cid in cases:
        base = lookup[(cid, "single_agent")]
        cand = lookup[(cid, candidate)]
        a = bool(cand["strict_joint_correct"])
        b0 = bool(base["strict_joint_correct"])
        counts["both_correct" if a and b0 else "candidate_only" if a else "single_only" if b0 else "both_wrong"] += 1
    n = sum(counts.values())
    b, c = counts["candidate_only"], counts["single_only"]
    candidate_correct, single_correct = b + counts["both_correct"], c + counts["both_correct"]
    ci_low, ci_high = difference_ci_newcombe(candidate_correct, n, single_correct, n)
    return {
        "model": model, "candidate": candidate, "baseline": "single_agent", "metric": "strict_joint_correct", "n_pairs": n,
        "candidate_correct": candidate_correct, "single_correct": single_correct,
        "candidate_acc": round(candidate_correct / n, 6),
        "single_acc": round(single_correct / n, 6),
        "candidate_pct": round(100 * candidate_correct / n, 3),
        "single_pct": round(100 * single_correct / n, 3),
        "delta_pp": round(100 * (b - c) / n, 3),
        "delta_ci_low_pp": round(ci_low, 4), "delta_ci_high_pp": round(ci_high, 4),
        "candidate_only": b, "single_only": c, "both_correct": counts["both_correct"], "both_wrong": counts["both_wrong"],
        "mcnemar_exact_p": mcnemar_two_sided(b, c),
    }


def main() -> int:
    raw_path = ARCH / "full40_six_systems_v1.jsonl"
    rows = [json.loads(line) for line in raw_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    summary_path = ARCH / "full40_six_systems_v1_analysis" / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert len(rows) == 480 and summary["n_rows"] == 480 and summary["n_unique_keys"] == 480
    cells = []
    for model in MODEL_ORDER:
        for system in SYSTEM_ORDER:
            rr = [r for r in rows if r["model"] == model and r["system"] == system]
            assert len(rr) == 40
            entry = {"model": model, "system": system, "n": 40}
            for metric in METRICS:
                entry[metric] = wilson(sum(1 for r in rr if r[metric]), 40)
            cells.append(entry)
    pairs = [dict(p) for p in summary["paired"] if p["metric"] == "strict_joint_correct"]
    assert len(pairs) == 10 and {(p["model"], p["candidate"]) for p in pairs} == {(m, c) for m in MODEL_ORDER for c in CANDIDATES}
    for p in pairs:
        recomputed = mcnemar_two_sided(p["candidate_only"], p["single_only"])
        assert abs(recomputed - p["mcnemar_exact_p"]) < 1e-12, p
        p["mcnemar_recomputed_independently"] = recomputed
        p["mcnemar_alpha_0_05"] = p["mcnemar_exact_p"] < 0.05
    multiplicity(pairs)
    by_model_order = {m: i for i, m in enumerate(MODEL_ORDER)}
    by_cand_order = {c: i for i, c in enumerate(CANDIDATES)}
    pairs.sort(key=lambda p: (by_model_order[p["model"]], by_cand_order[p["candidate"]]))

    # Chia lát cắt theo danh sách 20 ca final đã khóa; không suy ra từ thứ tự dòng.
    final_ids = {json.loads(l)["case_id"] for l in (ARCH / "final_holdout20_v1.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    assert len(final_ids) == 20
    extension_main_rows = [r for r in rows if r["system"] in {"single_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"} and r["case_id"] not in final_ids]
    assert len(extension_main_rows) == 160
    extension_pairs = [paired_subset(extension_main_rows, c, m) for m in MODEL_ORDER for c in ["multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"]]
    multiplicity(extension_pairs)
    final_main_rows = [r for r in rows if r["system"] in {"single_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"} and r["case_id"] in final_ids]
    assert len(final_main_rows) == 160
    final_pairs = [paired_subset(final_main_rows, c, m) for m in MODEL_ORDER for c in ["multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"]]
    multiplicity(final_pairs)
    # Kiểm tra lát cắt final tái tạo đúng số cặp đã khóa trong report cũ.
    old_summary = json.loads((ARCH / "final_holdout20_v1_analysis" / "summary.json").read_text(encoding="utf-8"))
    old_lookup = {(p["model"], p["candidate"]): p for p in old_summary["paired"] if p["metric"] == "strict_joint_correct"}
    for p in final_pairs:
        q = old_lookup[(p["model"], p["candidate"])]
        assert p["candidate_only"] == q["candidate_only"] and p["single_only"] == q["single_only"] and p["both_correct"] == q["both_correct"] and p["both_wrong"] == q["both_wrong"]

    # Đếm thực thể cuối cho báo cáo: trạng thái, cutoff, error, abstention, token/cost/time.
    resources = []
    for model in MODEL_ORDER:
        for system in SYSTEM_ORDER:
            c = summary["cells"][model][system]
            resources.append({k: c[k] for k in ["n", "strict_joint_correct", "strict_joint_correct_pct", "error_count", "abstention_count", "hit_cutoff_count", "total_tokens_avg", "total_tokens_total", "cost_usd_avg", "cost_usd_total", "latency_s_avg", "latency_s_median", "tool_calls_count_avg", "infra_retries_total", "infra_timeouts_total", "verification_status_counts", "terminal_reason_counts", "failure_mode_counts"] if k in c} | {"model": model, "system": system})
    out = {
        "schema": "arch-compare-full40-extra-stats-v1",
        "source_sha256": summary["source_sha256"],
        "summary_sha256": __import__("hashlib").sha256(summary_path.read_bytes()).hexdigest(),
        "n_rows": 480, "n_pairs_main_strict_each": 40, "multiplicity_family_strict": 10,
        "method_notes": [
            "Wilson score 95% cho từng tỷ lệ độc lập (12 cell, n=40).",
            "Khác biệt cặp candidate−Single trên cùng ca và model; p McNemar chính xác hai phía, không hiệu chỉnh; Newcombe 95% CI lấy từ analyzer hiện hành.",
            "Bonferroni và Holm trên 10 so sánh strict khám phá (gồm One-Shot); đây không phải kiểm định xác nhận vì đã thấy final20 và một phần ca dev.",
            "Lát cắt 20 ca mở rộng của bốn hệ chính và lát cắt final20 cũ chỉ để mô tả độ ổn định; không thay thế phân tích chính full40.",
            "Mỗi ô một lần chạy; CI và p chỉ phản ánh bất định thống kê hữu hạn, không phải bất định lặp lại của nhà cung cấp."
        ],
        "wilson_cells": cells, "paired_strict_n40": pairs,
        "slices": {"extension_remaining20_main_only_n20": extension_pairs, "final20_main_only_n20": final_pairs},
        "resources_and_status": resources,
        "cost_total_sum_usd": round(sum(r["cost_usd_total"] for r in resources), 6),
        "token_total_sum": int(round(sum(r["total_tokens_total"] for r in resources))),
        "new_extension_cost_sum_usd": round(sum(float(r["cost_usd"]) for r in rows if r["system"] in {"oneshot", "multi_agent"} or r["case_id"] not in final_ids), 6),
    }
    out_path = ARCH / "full40_extra_stats.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("EXTRA_STATS_OK", out_path.name, "cells", len(cells), "pairs", len(pairs))
    for p in pairs:
        print(f"{p['model']} {p['candidate']}: {p['candidate_only']}/{p['single_only']} delta={p['delta_pp']:+.1f}pp CI=({p['delta_ci_low_pp']:.1f},{p['delta_ci_high_pp']:.1f}) p={p['mcnemar_exact_p']:.6g} Holm={p['holm_p']:.6g}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
