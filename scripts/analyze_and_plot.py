import json
import math
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import CHARTS_DIR, RESULTS_DIR

sns.set_theme(style="whitegrid", font_scale=1.05)

SYSTEM_LABELS = {
    "oneshot": "One-Shot Dump",
    "single_agent": "Single-Agent (ReAct)",
    "multi_agent": "Multi-Agent (LangGraph)",
}
MODEL_LABELS = {
    "openai/gpt-5.4-nano-2026-03-17": "GPT-5.4-Nano",
    "openai/gpt-oss-120b": "GPT-OSS-120B",
    "google/gemini-3.5-flash-lite": "Gemini-3.5-Flash-Lite",
}

VERIFIER_NOT_VERIFIED = "Not Verified (vr=0)"
VERIFIER_APPROVED_FIRST = "Round 1 Approved (vr=1)"
VERIFIER_RETRIED = "Rejected & Retried (vr>=2)"
VERIFIER_BUCKETS = [VERIFIER_NOT_VERIFIED, VERIFIER_APPROVED_FIRST, VERIFIER_RETRIED]


def classify_verifier_bucket(rounds: int) -> str:
    """Map actual verifier rounds to three mutually exclusive states.

    ``vr=0`` means the Multi-Agent run never reached the Verifier: the Planner
    exhausted its tool/turn budget first, produced a FORCE_FINAL diagnosis and
    routed straight to END. It must never be reported as a round-1 approval.
    """
    value = int(rounds)
    if value <= 0:
        return VERIFIER_NOT_VERIFIED
    if value == 1:
        return VERIFIER_APPROVED_FIRST
    return VERIFIER_RETRIED


def summarize_verifier_impact(df: pd.DataFrame) -> pd.DataFrame:
    """Descriptive Verifier statistics for Multi-Agent, kept in a stable order."""
    ma_df = df[df["system"] == "multi_agent"].copy()
    if ma_df.empty:
        return pd.DataFrame()
    ma_df["vr_bucket"] = ma_df["verifier_rounds"].map(classify_verifier_bucket)
    ver_df = ma_df.groupby(["model_label", "vr_bucket"], as_index=False).agg(
        n=("case_id", "count"),
        strict_joint_pct=("strict_joint", lambda s: round(s.mean() * 100, 1)),
        avg_tokens=("total_tokens", lambda s: round(s.mean(), 0)),
        avg_latency_s=("latency_s", lambda s: round(s.mean(), 2)),
    )
    order = {bucket: index for index, bucket in enumerate(VERIFIER_BUCKETS)}
    ver_df = (
        ver_df.assign(_bucket_order=ver_df["vr_bucket"].map(order))
        .sort_values(["model_label", "_bucket_order"], kind="stable")
        .drop(columns="_bucket_order")
        .reset_index(drop=True)
    )
    return ver_df


def load_dataframe(jsonl_path: Path) -> pd.DataFrame:
    latest = {}
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        latest[(obj["case_id"], obj["system"], obj["model"])] = obj
    rows = []
    for r in latest.values():
        pred = r.get("prediction") or {}
        rows.append({
            "case_id": r["case_id"],
            "category": r["category"],
            "subcategory": r["subcategory"],
            "gt_device": r["gt_device"],
            "system": r["system"],
            "system_label": SYSTEM_LABELS.get(r["system"], r["system"]),
            "model": r["model"],
            "model_label": MODEL_LABELS.get(r["model"], r["model"]),
            "pred_device": pred.get("faulty_device", ""),
            "pred_category": pred.get("fault_category", ""),
            "top1_device": int(bool(r["top1_device_correct"])),
            "root_cause": int(bool(r["root_cause_correct"])),
            "strict_joint": int(bool(r["strict_joint_correct"])),
            "evidence_backed": int(bool(r.get("evidence_backed_correct", r["strict_joint_correct"]))),
            "prompt_tokens": r["prompt_tokens"],
            "completion_tokens": r["completion_tokens"],
            "total_tokens": r["total_tokens"],
            "cost_usd": float(r.get("cost_usd", 0.0)),
            "latency_s": r["latency_s"],
            "tool_calls": r["tool_calls_count"],
            "verifier_rounds": r["verifier_rounds"],
            "hit_cutoff": int(bool(r["hit_cutoff"])),
            "failure_modes": r.get("failure_modes") or [],
            "error": r.get("error") or "",
        })
    return pd.DataFrame(rows)


def mcnemar_exact_p(b: int, c: int) -> float:
    """Two-sided exact binomial McNemar p-value for discordant pairs (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1))
    return min(1.0, round(2.0 * p, 4))


def generate_charts(df: pd.DataFrame, charts_dir: Path = CHARTS_DIR, label: str = "Final Benchmark v3, 240 clean runs") -> None:
    charts_dir.mkdir(parents=True, exist_ok=True)
    order_sys = ["One-Shot Dump", "Single-Agent (ReAct)", "Multi-Agent (LangGraph)"]

    # 1. Accuracy comparison (Top-1 Device, Root Cause, Strict Joint, Evidence-Backed)
    acc_melt = df.melt(
        id_vars=["system_label", "model_label"],
        value_vars=["top1_device", "root_cause", "strict_joint", "evidence_backed"],
        var_name="metric",
        value_name="score",
    )
    acc_melt["score_pct"] = acc_melt["score"] * 100
    acc_melt["metric"] = acc_melt["metric"].map({
        "top1_device": "Top-1 Device (%)",
        "root_cause": "Root Cause (%)",
        "strict_joint": "Strict Joint (%)",
        "evidence_backed": "Evidence-Backed (%)",
    })
    g = sns.catplot(
        data=acc_melt, x="system_label", y="score_pct", hue="metric", col="model_label",
        kind="bar", order=order_sys, height=4.6, aspect=1.2, palette="viridis", errorbar=None
    )
    g.set_axis_labels("", "Accuracy (%)")
    g.set(ylim=(0, 108))
    for ax in g.axes.flat:
        ax.tick_params(axis="x", rotation=14)
        for c in ax.containers:
            ax.bar_label(c, fmt="%.1f", fontsize=7.5, padding=2)
    g.fig.suptitle(f"Diagnostic Accuracy Comparison ({label})", y=1.03, fontweight="bold")
    g.savefig(charts_dir / "1_accuracy_comparison.png", dpi=240, bbox_inches="tight")
    plt.close(g.fig)

    # 2. Strict Joint Accuracy by Fault Category
    cat_df = df.groupby(["model_label", "category", "system_label"], as_index=False)["strict_joint"].mean()
    cat_df["strict_joint_pct"] = cat_df["strict_joint"] * 100
    g2 = sns.catplot(
        data=cat_df, x="category", y="strict_joint_pct", hue="system_label", col="model_label",
        hue_order=order_sys, kind="bar", height=4.5, aspect=1.25, palette="Set2", errorbar=None
    )
    g2.set_axis_labels("Fault Category", "Strict Joint Accuracy (%)")
    g2.set(ylim=(0, 108))
    for ax in g2.axes.flat:
        ax.tick_params(axis="x", rotation=20)
    g2.fig.suptitle("Strict Joint Accuracy by Fault Category", y=1.03, fontweight="bold")
    g2.savefig(charts_dir / "2_accuracy_by_category.png", dpi=240, bbox_inches="tight")
    plt.close(g2.fig)

    # 3. Token Consumption & Latency Tradeoff
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    sns.barplot(data=df, x="system_label", y="total_tokens", hue="model_label", order=order_sys, ax=axes[0], palette="mako")
    axes[0].set_title("Mean Total Tokens per Incident")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Tokens")
    axes[0].tick_params(axis="x", rotation=12)

    sns.barplot(data=df, x="system_label", y="latency_s", hue="model_label", order=order_sys, ax=axes[1], palette="rocket")
    axes[1].set_title("Mean Diagnosis Latency (seconds)")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Latency (s)")
    axes[1].tick_params(axis="x", rotation=12)
    plt.tight_layout()
    fig.savefig(charts_dir / "3_tokens_and_latency.png", dpi=240, bbox_inches="tight")
    plt.close(fig)

    # 4. Tool Calls Distribution (Single vs Multi)
    agent_df = df[df["system"] != "oneshot"]
    if not agent_df.empty:
        fig, ax = plt.subplots(figsize=(7.5, 4.2))
        sns.boxplot(data=agent_df, x="system_label", y="tool_calls", hue="model_label", ax=ax, palette="pastel")
        ax.set_title("CLI Tool Calls per Incident (Equal Max Budget = 12)")
        ax.set_xlabel("")
        ax.set_ylabel("Number of Tool Calls")
        plt.tight_layout()
        fig.savefig(charts_dir / "4_tool_calls_distribution.png", dpi=240, bbox_inches="tight")
        plt.close(fig)

    # 5. Failure Mode Breakdown (Failed cases only)
    fm_rows = []
    for _, row in df.iterrows():
        if row["strict_joint"] == 0:
            for fm in row["failure_modes"]:
                fm_rows.append({"system_label": row["system_label"], "model_label": row["model_label"], "failure_mode": fm})
    if fm_rows:
        fm_df = pd.DataFrame(fm_rows)
        counts = fm_df.groupby(["system_label", "failure_mode"]).size().reset_index(name="count")
        fig, ax = plt.subplots(figsize=(9.5, 4.5))
        sns.barplot(data=counts, x="failure_mode", y="count", hue="system_label", hue_order=order_sys, ax=ax, palette="Set1")
        ax.set_title("Failure Mode Distribution (Failed Cases Only)")
        ax.set_xlabel("Failure Mode")
        ax.set_ylabel("Occurrences")
        ax.tick_params(axis="x", rotation=15)
        plt.tight_layout()
        fig.savefig(charts_dir / "5_failure_modes.png", dpi=240, bbox_inches="tight")
        plt.close(fig)


def write_summary(df: pd.DataFrame, out_dir: Path = RESULTS_DIR, label: str = "Benchmark Summary (NT539.R11 - D3 Final v3)") -> None:
    # Keep API/context-limit failures in the denominator (counted as failed
    # runs), while also exposing how many runs actually returned a diagnosis.
    # This prevents an erroring configuration from being read as a measured 0%.
    df = df.copy()
    df["answered"] = (df["error"].astype(str) == "").astype(int)
    df["strict_joint_if_answered"] = df["strict_joint"].where(df["answered"] == 1)
    agg = df.groupby(["model_label", "system_label"], as_index=False).agg(
        n=("case_id", "count"),
        n_answered=("answered", "sum"),
        n_errors=("answered", lambda s: int((s == 0).sum())),
        top1_device_pct=("top1_device", lambda s: round(s.mean() * 100, 1)),
        root_cause_pct=("root_cause", lambda s: round(s.mean() * 100, 1)),
        strict_joint_pct=("strict_joint", lambda s: round(s.mean() * 100, 1)),
        strict_joint_answered_pct=("strict_joint_if_answered", lambda s: round(s.mean() * 100, 1) if s.notna().any() else None),
        evidence_backed_pct=("evidence_backed", lambda s: round(s.mean() * 100, 1)),
        avg_tokens=("total_tokens", lambda s: round(s.mean(), 0)),
        avg_cost_usd=("cost_usd", lambda s: round(s.mean(), 5)),
        avg_latency_s=("latency_s", lambda s: round(s.mean(), 2)),
        avg_tools=("tool_calls", lambda s: round(s.mean(), 2)),
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "summary_stats.json").write_text(
        agg.to_json(orient="records", indent=2, force_ascii=False), encoding="utf-8"
    )

    cat_tbl = df.groupby(["model_label", "category", "system_label"], as_index=False).agg(
        strict_joint_pct=("strict_joint", lambda s: round(s.mean() * 100, 1))
    ).pivot(index=["model_label", "category"], columns="system_label", values="strict_joint_pct").reset_index()

    # McNemar paired comparison Single vs Multi
    mcnemar_rows = []
    for m_label, m_df in df.groupby("model_label"):
        piv = m_df.pivot(index="case_id", columns="system", values="strict_joint").dropna()
        if "single_agent" in piv and "multi_agent" in piv:
            both_ok = int(((piv["single_agent"] == 1) & (piv["multi_agent"] == 1)).sum())
            both_fail = int(((piv["single_agent"] == 0) & (piv["multi_agent"] == 0)).sum())
            multi_wins = int(((piv["single_agent"] == 0) & (piv["multi_agent"] == 1)).sum())
            single_wins = int(((piv["single_agent"] == 1) & (piv["multi_agent"] == 0)).sum())
            mcnemar_rows.append({
                "model": m_label,
                "both_pass": both_ok,
                "multi_wins": multi_wins,
                "single_wins": single_wins,
                "both_fail": both_fail,
                "mcnemar_p": mcnemar_exact_p(multi_wins, single_wins),
            })
    mcn_df = pd.DataFrame(mcnemar_rows)
    if not mcn_df.empty:
        (out_dir / "mcnemar_stats.json").write_text(
            mcn_df.to_json(orient="records", indent=2, force_ascii=False), encoding="utf-8"
        )

    # Verifier Impact Analysis (Multi-Agent). Keep vr=0 (never reached the
    # Verifier because of budget cutoff) separate from real round-1 approvals.
    ver_df = summarize_verifier_impact(df)
    if not ver_df.empty:
        (out_dir / "verifier_impact.json").write_text(
            ver_df.to_json(orient="records", indent=2, force_ascii=False), encoding="utf-8"
        )

    total_runs = len(df)
    n_errors = int((df["error"].astype(str) != "").sum())
    md = [
        f"# {label}\n",
        f"Tổng hợp từ {total_runs} bản ghi mới nhất theo khóa (case_id, system, model); "
        f"{n_errors} bản ghi có trường `error` khác rỗng. "
        "Các ca có lỗi API/khung thời gian vẫn được giữ lại và tính là thất bại, không bị loại khỏi mẫu.\n",
        "## 1. Overall Metrics\n",
        agg.to_markdown(index=False),
        "\n## 2. Strict Joint Accuracy (%) by Category\n",
        cat_tbl.to_markdown(index=False),
        "\n## 3. Paired McNemar Comparison (Single-Agent vs Multi-Agent)\n",
        mcn_df.to_markdown(index=False) if not mcn_df.empty else "N/A",
        "\n## 4. Verifier Impact Analysis (Multi-Agent)\n",
        "Chỉ số dưới đây chỉ có ý nghĩa với các lượt **thực sự đến Verifier**. "
        "`Not Verified (vr=0)` là các lượt Planner hết ngân sách tool/lượt trước khi `FINALIZE`, "
        "phải đi thẳng nhánh `FORCE_FINAL` và kết thúc nên **chưa từng được Verifier kiểm chứng**; "
        "không được gộp các lượt này vào nhóm `Round 1 Approved (vr=1)`.\n",
        ver_df.to_markdown(index=False) if not ver_df.empty else "N/A",
        "\nLưu ý: đây là thống kê mô tả có điều kiện trên các lượt đến được Verifier. "
        "Việc chỉ các ca dễ/kết luận sớm mới đến được Verifier tạo ra selection bias, "
        "nên không thể diễn giải là bằng chứng nhân quả rằng Verifier làm tăng độ chính xác.\n",
        "\n",
    ]
    (out_dir / "summary_tables.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")
    print(agg.to_string(index=False))
    if not mcn_df.empty:
        print("\n=== McNemar Paired Test ===")
        print(mcn_df.to_string(index=False))
    if not ver_df.empty:
        print("\n=== Verifier Impact ===")
        print(ver_df.to_string(index=False))


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default=str(RESULTS_DIR / "benchmark_runs.jsonl"))
    ap.add_argument("--out-dir", default=None, help="Directory for summary JSON/MD and charts (default: results/)")
    ap.add_argument("--label", default=None, help="Human-readable benchmark title, e.g. 'Lab 10 router (240 clean runs)'")
    args = ap.parse_args()
    in_file = Path(args.input)
    if not in_file.exists():
        print(f"File not found: {in_file}")
        sys.exit(1)
    df = load_dataframe(in_file)
    print(f"Loaded {len(df)} runs from {in_file}")
    out_dir = Path(args.out_dir) if args.out_dir else RESULTS_DIR
    charts_dir = out_dir / "charts" if args.out_dir else CHARTS_DIR
    is_legacy = in_file.resolve() == (RESULTS_DIR / "benchmark_runs.jsonl").resolve() and not args.out_dir
    label = args.label or (
        "Benchmark Summary (NT539.R11 - D3 Final v3)"
        if is_legacy else f"Benchmark Summary — {in_file.stem} ({len(df)} runs)"
    )
    chart_label = f"{label} · {len(df)} runs" if not label.startswith("Final Benchmark") else label
    if is_legacy:
        chart_label = "Final Benchmark v3, 240 clean runs"
    write_summary(df, out_dir, label)
    generate_charts(df, charts_dir, chart_label)
    print(f"Charts saved to {charts_dir}")


if __name__ == "__main__":
    main()
