import argparse
import atexit
import csv
import json
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _preset_lab_from_argv() -> None:
    """Allow --lab-dir without requiring the caller to export env vars."""
    argv = sys.argv[1:]
    for i, arg in enumerate(argv):
        if arg == "--lab-dir" and i + 1 < len(argv):
            os.environ["NT539_LAB_DIR"] = argv[i + 1]
        elif arg.startswith("--lab-dir="):
            os.environ["NT539_LAB_DIR"] = arg.split("=", 1)[1]


_preset_lab_from_argv()

from src.agents.multi_agent import run_multi_agent
from src.agents.multi_agent_v2 import run_multi_agent_v2
from src.agents.multi_agent_v3_panel import run_multi_agent_panel
from src.agents.multi_agent_v4_relay import run_multi_agent_relay
from src.agents.oneshot import _collect_full_dump, run_oneshot
from src.agents.single_agent import run_single_agent
from src.config import LAB_DIR, MODELS, RESULTS_DIR, ROUTER_COUNT
from src.evaluator import evaluate_run
from src.faults import get_all_fault_cases
from src.lab_exec import (
    LabInfrastructureError,
    exec_stats_delta,
    lab_health_check,
    lab_redeploy,
    snapshot_exec_stats,
    start_wsl_keepalive,
    stop_wsl_keepalive,
)

RUNNERS = {
    "oneshot": run_oneshot,
    "single_agent": run_single_agent,
    "multi_agent": run_multi_agent,
    "multi_agent_v2": run_multi_agent_v2,
    "multi_agent_v3_panel": run_multi_agent_panel,
    "multi_agent_v4_relay": run_multi_agent_relay,
}


def load_completed_keys(jsonl_path: Path) -> set[tuple[str, str, str]]:
    done = set()
    if not jsonl_path.exists():
        return done
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
            if not obj.get("error"):
                done.add((obj["case_id"], obj["system"], obj["model"]))
        except Exception:
            continue
    return done


def export_csv(jsonl_path: Path, csv_path: Path) -> None:
    if not jsonl_path.exists():
        return
    rows = []
    # Keep latest entry per (case_id, system, model)
    latest = {}
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
            latest[(obj["case_id"], obj["system"], obj["model"])] = obj
        except Exception:
            continue
    rows = list(latest.values())
    if not rows:
        return
    fields = [
        "case_id", "category", "subcategory", "gt_device", "system", "model",
        "pred_device", "pred_category", "top1_device_correct", "root_cause_correct",
        "strict_joint_correct", "evidence_backed_correct", "prompt_tokens", "completion_tokens",
        "total_tokens", "cost_usd", "latency_s", "tool_calls_count", "verifier_rounds",
        "hit_cutoff", "failure_modes", "error",
        # V2 telemetry is appended so existing column names/order remain stable.
        "architecture_version", "verification_status", "terminal_reason",
        "discovery_tool_calls", "verifier_tool_calls", "verifier_local_reads", "evidence_count",
        "infra_retries", "infra_timeouts",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in rows:
            pred = r.get("prediction") or {}
            writer.writerow({
                "case_id": r["case_id"],
                "category": r["category"],
                "subcategory": r["subcategory"],
                "gt_device": r["gt_device"],
                "system": r["system"],
                "model": r["model"],
                "pred_device": pred.get("faulty_device", ""),
                "pred_category": pred.get("fault_category", ""),
                "top1_device_correct": r["top1_device_correct"],
                "root_cause_correct": r["root_cause_correct"],
                "strict_joint_correct": r["strict_joint_correct"],
                "evidence_backed_correct": r.get("evidence_backed_correct", False),
                "prompt_tokens": r["prompt_tokens"],
                "completion_tokens": r["completion_tokens"],
                "total_tokens": r["total_tokens"],
                "cost_usd": r.get("cost_usd", 0.0),
                "latency_s": r["latency_s"],
                "tool_calls_count": r["tool_calls_count"],
                "verifier_rounds": r["verifier_rounds"],
                "hit_cutoff": r["hit_cutoff"],
                "failure_modes": "|".join(r.get("failure_modes") or []),
                "error": r.get("error") or "",
                "architecture_version": r.get("architecture_version", ""),
                "verification_status": r.get("verification_status", ""),
                "terminal_reason": r.get("terminal_reason", ""),
                "discovery_tool_calls": r.get("discovery_tool_calls", 0),
                "verifier_tool_calls": r.get("verifier_tool_calls", 0),
                "verifier_local_reads": r.get("verifier_local_reads", 0),
                "evidence_count": r.get("evidence_count", 0),
                "infra_retries": r.get("infra_retries", 0),
                "infra_timeouts": r.get("infra_timeouts", 0),
            })


def main() -> None:
    parser = argparse.ArgumentParser(description="Run NT539 D3 RCA Benchmark")
    parser.add_argument("--cases", type=str, default="all", help="Comma-separated case_ids or 'all'")
    parser.add_argument("--start", type=int, default=1, help="1-based start index (when --cases=all)")
    parser.add_argument("--end", type=int, default=40, help="1-based end index (when --cases=all)")
    parser.add_argument("--models", type=str, default=",".join(MODELS), help="Comma-separated model names")
    parser.add_argument("--systems", type=str, default="oneshot,single_agent,multi_agent")
    parser.add_argument("--out", type=str, default="benchmark_runs.jsonl")
    parser.add_argument("--lab-dir", type=str, default=None,
                        help="Lab directory relative to project root, e.g. lab/scales/n70")
    parser.add_argument("--no-resume", action="store_true")
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    keepalive = start_wsl_keepalive()
    atexit.register(stop_wsl_keepalive, keepalive)
    print(f"[Benchmark] Lab: {LAB_DIR} | N={ROUTER_COUNT} routers", flush=True)
    jsonl_path = RESULTS_DIR / args.out
    csv_path = RESULTS_DIR / args.out.replace(".jsonl", ".csv")

    all_cases = get_all_fault_cases()
    gt_out = [
        {
            "case_id": c.case_id, "category": c.category, "subcategory": c.subcategory,
            "symptom": c.symptom, "faulty_device": c.faulty_device,
            "ground_truth_explanation": c.ground_truth_explanation,
            "evidence_commands": c.evidence_commands, "recommended_fix": c.recommended_fix,
        }
        for c in all_cases
    ]
    (RESULTS_DIR / "ground_truth_40.json").write_text(json.dumps(gt_out, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.cases != "all":
        wanted = {c.strip() for c in args.cases.split(",")}
        selected_cases = [c for c in all_cases if c.case_id in wanted]
    else:
        selected_cases = all_cases[args.start - 1:args.end]

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    systems = [s.strip() for s in args.systems.split(",") if s.strip()]
    if args.no_resume and jsonl_path.exists():
        jsonl_path.unlink()
    done_keys = set() if args.no_resume else load_completed_keys(jsonl_path)

    if not lab_health_check(wait_sec=10):
        print("[Lab] Not healthy, redeploying Containerlab...", flush=True)
        if not lab_redeploy():
            raise RuntimeError("Failed to deploy healthy Containerlab.")

    for idx, case in enumerate(selected_cases, 1):
        pending_runs = [
            (sys_name, model)
            for model in models
            for sys_name in systems
            if (case.case_id, sys_name, model) not in done_keys
        ]
        if not pending_runs:
            print(f"[{idx}/{len(selected_cases)}] {case.case_id} already completed, skipping.", flush=True)
            continue

        print(f"\n[{idx}/{len(selected_cases)}] Injecting {case.case_id} ({case.category}/{case.subcategory}, GT={case.faulty_device})...", flush=True)
        case.inject_fn()
        time.sleep(2.5 if case.category in ("OSPF_Error", "BGP_Error") else 1.0)

        try:
            cached_dump = None
            if any(s == "oneshot" for s, _ in pending_runs):
                try:
                    cached_dump = _collect_full_dump()
                except Exception as dump_err:
                    print(f"  [!] Full dump warning: {dump_err}", flush=True)
            for sys_name, model in pending_runs:
                stats_before = snapshot_exec_stats()
                if sys_name == "oneshot":
                    res = run_oneshot(case, model, precomputed_dump=cached_dump)
                else:
                    res = RUNNERS[sys_name](case, model)
                delta = exec_stats_delta(stats_before)
                if delta["failures"] > 0:
                    raise LabInfrastructureError(
                        f"{case.case_id}/{sys_name}/{model}: {delta['failures']} unrecovered transport failure(s); run is invalid"
                    )
                res = evaluate_run(res)
                row = asdict(res)
                row["infra_retries"] = delta["retries"]
                row["infra_timeouts"] = delta["timeouts"]
                with jsonl_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                if not res.error:
                    done_keys.add((case.case_id, sys_name, model))
                pred_dev = (res.prediction or {}).get("faulty_device", "?")
                pred_cat = (res.prediction or {}).get("fault_category", "?")
                print(
                    f"  -> {sys_name:<12} | {model:<28} | pred=({pred_dev},{pred_cat}) | "
                    f"joint={res.strict_joint_correct} | tok={res.total_tokens} | "
                    f"tools={res.tool_calls_count} | verify={res.verification_status or '-'} | "
                    f"{res.latency_s}s | err={res.error}",
                    flush=True,
                )
        finally:
            case.revert_fn()
            if not lab_health_check(wait_sec=max(40, 20 + 2 * ROUTER_COUNT)):
                print(f"  [!] Health check failed after {case.case_id} revert, redeploying...", flush=True)
                if not lab_redeploy():
                    raise RuntimeError(f"Failed to recover healthy lab after {case.case_id}")

    export_csv(jsonl_path, csv_path)
    print(f"\nSaved results to {jsonl_path} and {csv_path}")


if __name__ == "__main__":
    main()
