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


def generate_charts(df: pd.DataFrame) -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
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
    g.fig.suptitle("Diagnostic Accuracy Comparison (Clean Benchmark v2)", y=1.03, fontweight="bold")
    g.savefig(CHARTS_DIR / "1_accuracy_comparison.png", dpi=240, bbox_inches="tight")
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
    g2.savefig(CHARTS_DIR / "2_accuracy_by_category.png", dpi=240, bbox_inches="tight")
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
    fig.savefig(CHARTS_DIR / "3_tokens_and_latency.png", dpi=240, bbox_inches="tight")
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
        fig.savefig(CHARTS_DIR / "4_tool_calls_distribution.png", dpi=240, bbox_inches="tight")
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
        fig.savefig(CHARTS_DIR / "5_failure_modes.png", dpi=240, bbox_inches="tight")
        plt.close(fig)


def write_summary(df: pd.DataFrame) -> None:
    agg = df.groupby(["model_label", "system_label"], as_index=False).agg(
        n=("case_id", "count"),
        top1_device_pct=("top1_device", lambda s: round(s.mean() * 100, 1)),
        root_cause_pct=("root_cause", lambda s: round(s.mean() * 100, 1)),
        strict_joint_pct=("strict_joint", lambda s: round(s.mean() * 100, 1)),
        evidence_backed_pct=("evidence_backed", lambda s: round(s.mean() * 100, 1)),
        avg_tokens=("total_tokens", lambda s: round(s.mean(), 0)),
        avg_cost_usd=("cost_usd", lambda s: round(s.mean(), 5)),
        avg_latency_s=("latency_s", lambda s: round(s.mean(), 2)),
        avg_tools=("tool_calls", lambda s: round(s.mean(), 2)),
    )
    (RESULTS_DIR / "summary_stats.json").write_text(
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
        (RESULTS_DIR / "mcnemar_stats.json").write_text(
            mcn_df.to_json(orient="records", indent=2, force_ascii=False), encoding="utf-8"
        )

    # Verifier Impact Analysis (Multi-Agent)
    ma_df = df[df["system"] == "multi_agent"].copy()
    if not ma_df.empty:
        ma_df["vr_bucket"] = ma_df["verifier_rounds"].apply(
            lambda v: "Round 1 Approved (vr=1)" if v <= 1 else "Rejected & Retried (vr>=2)"
        )
        ver_df = ma_df.groupby(["model_label", "vr_bucket"], as_index=False).agg(
            n=("case_id", "count"),
            strict_joint_pct=("strict_joint", lambda s: round(s.mean() * 100, 1)),
            avg_tokens=("total_tokens", lambda s: round(s.mean(), 0)),
            avg_latency_s=("latency_s", lambda s: round(s.mean(), 2)),
        )
        (RESULTS_DIR / "verifier_impact.json").write_text(
            ver_df.to_json(orient="records", indent=2, force_ascii=False), encoding="utf-8"
        )
    else:
        ver_df = pd.DataFrame()

    md = [
        "# Benchmark Summary (NT539.R11 - D3 Clean v2)\n",
        "## 1. Overall Metrics\n",
        agg.to_markdown(index=False),
        "\n## 2. Strict Joint Accuracy (%) by Category\n",
        cat_tbl.to_markdown(index=False),
        "\n## 3. Paired McNemar Comparison (Single-Agent vs Multi-Agent)\n",
        mcn_df.to_markdown(index=False) if not mcn_df.empty else "N/A",
        "\n## 4. Verifier Impact Analysis (Multi-Agent)\n",
        ver_df.to_markdown(index=False) if not ver_df.empty else "N/A",
        "\n",
    ]
    (RESULTS_DIR / "summary_tables.md").write_text("\n".join(md), encoding="utf-8")
    print(agg.to_string(index=False))
    if not mcn_df.empty:
        print("\n=== McNemar Paired Test ===")
        print(mcn_df.to_string(index=False))
    if not ver_df.empty:
        print("\n=== Verifier Impact ===")
        print(ver_df.to_string(index=False))


def main() -> None:
    in_file = Path(sys.argv[1]) if len(sys.argv) > 1 else (RESULTS_DIR / "benchmark_runs.jsonl")
    if not in_file.exists():
        print(f"File not found: {in_file}")
        sys.exit(1)
    df = load_dataframe(in_file)
    print(f"Loaded {len(df)} runs from {in_file}")
    write_summary(df)
    generate_charts(df)
    print(f"Charts saved to {CHARTS_DIR}")


if __name__ == "__main__":
    main()
