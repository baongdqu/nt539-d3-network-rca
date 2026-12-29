import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(PROJECT_ROOT))

from src.agents.multi_agent import run_multi_agent
from src.agents.multi_agent_v2 import run_multi_agent_v2
from src.agents.multi_agent_v3_panel import run_multi_agent_panel
from src.agents.multi_agent_v4_relay import run_multi_agent_relay
from src.agents.oneshot import _collect_full_dump, run_oneshot
from src.agents.single_agent import run_single_agent
from src.evaluator import evaluate_run
from src.faults import get_all_fault_cases
from src.lab_exec import (
    docker_exec,
    exec_stats_delta,
    lab_health_check,
    lab_redeploy,
    snapshot_exec_stats,
    start_wsl_keepalive,
    stop_wsl_keepalive,
    vtysh_exec,
)

MODEL = "google/gemini-3.5-flash-lite"
CASE_ID = "OSPF-06"
OUT_PATH = Path(__file__).resolve().parent / "live_6arch_results.json"

SYSTEMS = [
    ("oneshot", "One-Shot Dump", run_oneshot),
    ("single_agent", "Single-Agent ReAct", run_single_agent),
    ("multi_agent", "Multi-Agent V1", run_multi_agent),
    ("multi_agent_v2", "Multi-Agent V2 (Ledger+Verifier)", run_multi_agent_v2),
    ("multi_agent_v3_panel", "Multi-Agent V3 (Panel)", run_multi_agent_panel),
    ("multi_agent_v4_relay", "Multi-Agent V4 (Relay)", run_multi_agent_relay),
]


def main() -> None:
    keepalive = start_wsl_keepalive()
    try:
        print("[1/5] Checking Containerlab baseline health...", flush=True)
        healthy = lab_health_check(wait_sec=15)
        if not healthy:
            print("  -> Not healthy, redeploying lab...", flush=True)
            if not lab_redeploy():
                raise RuntimeError("lab_redeploy failed")
        rc_before, out_before = docker_exec("H1", ["ping", "-c", "2", "-W", "2", "10.2.2.20"])
        ping_before = {"returncode": rc_before, "output": out_before}
        print(f"  -> Baseline H1->H2 ping rc={rc_before}", flush=True)

        case = next(c for c in get_all_fault_cases() if c.case_id == CASE_ID)
        print(f"[2/5] Injecting real fault {case.case_id} ({case.category}/{case.subcategory}, GT={case.faulty_device})...", flush=True)
        case.inject_fn()
        time.sleep(3.0)

        rc_fault, out_fault = docker_exec("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"])
        ping_fault = {"returncode": rc_fault, "output": out_fault}
        rc_ospf, out_ospf = vtysh_exec("R4", "show ip ospf neighbor")
        r4_ospf = {"returncode": rc_ospf, "output": out_ospf}
        print(f"  -> Fault verified H1->H2 ping rc={rc_fault}", flush=True)

        record = {
            "case": {
                "case_id": case.case_id,
                "category": case.category,
                "subcategory": case.subcategory,
                "faulty_device": case.faulty_device,
                "symptom": case.symptom,
                "ground_truth_explanation": case.ground_truth_explanation,
            },
            "model": MODEL,
            "baseline_ping": ping_before,
            "fault_ping": ping_fault,
            "r4_ospf_during_fault": r4_ospf,
            "runs": [],
        }

        try:
            print("[3/5] Collecting full dump for One-Shot...", flush=True)
            cached_dump = _collect_full_dump()
            print(f"  -> Full dump length={len(cached_dump)} chars", flush=True)

            print("[4/5] Running all 6 architectures live against Containerlab...", flush=True)
            for sys_key, sys_label, fn in SYSTEMS:
                stats_before = snapshot_exec_stats()
                t0 = time.time()
                if sys_key == "oneshot":
                    res = fn(case, MODEL, precomputed_dump=cached_dump)
                else:
                    res = fn(case, MODEL)
                elapsed = round(time.time() - t0, 2)
                delta = exec_stats_delta(stats_before)
                res = evaluate_run(res)
                row = asdict(res)
                row["system_label"] = sys_label
                row["wall_s"] = elapsed
                row["infra_delta"] = delta
                record["runs"].append(row)
                pred = row.get("prediction") or {}
                print(
                    f"  -> {sys_key:<22} | pred=({pred.get('faulty_device')}, {pred.get('fault_category')}) | "
                    f"strict={row['strict_joint_correct']} | tools={row['tool_calls_count']} | "
                    f"tok={row['total_tokens']} | cost=${row['cost_usd']:.5f} | {row['latency_s']}s | err={row.get('error')}",
                    flush=True,
                )
        finally:
            print("[5/5] Reverting fault and verifying lab recovery...", flush=True)
            case.revert_fn()
            recovered = lab_health_check(wait_sec=40)
            record["recovered_healthy"] = recovered
            print(f"  -> Lab recovered healthy={recovered}", flush=True)

        OUT_PATH.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved live 6-arch record to {OUT_PATH}", flush=True)
    finally:
        stop_wsl_keepalive(keepalive)


if __name__ == "__main__":
    main()
