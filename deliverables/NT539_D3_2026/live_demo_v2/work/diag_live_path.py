# -*- coding: utf-8 -*-
"""Chẩn đoán trực tiếp đường chạy live (không qua Streamlit) để tách nguyên nhân treo."""
import faulthandler
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(PROJECT_ROOT))
faulthandler.dump_traceback_later(220, exit=True)

from src.agents.single_agent import run_single_agent
from src.evaluator import evaluate_run
from src.faults import get_all_fault_cases
from src.lab_exec import (
    docker_exec,
    lab_health_check,
    lab_redeploy,
    start_wsl_keepalive,
    stop_wsl_keepalive,
)

MODEL = "google/gemini-3.5-flash-lite"
OUT = Path(__file__).resolve().parent / "diag_live_path.json"


def main() -> None:
    keepalive = start_wsl_keepalive()
    try:
        print("[1/6] health check...", flush=True)
        healthy = lab_health_check(wait_sec=10)
        print("   healthy =", healthy, flush=True)
        if not healthy:
            print("[1b] redeploying...", flush=True)
            t0 = time.time()
            print("   redeploy =", lab_redeploy(), "in", round(time.time() - t0, 1), flush=True)
        rc0, _ = docker_exec("H1", ["ping", "-c", "2", "-W", "2", "10.2.2.20"])
        print("[2/6] baseline ping rc =", rc0, flush=True)
        case = next(c for c in get_all_fault_cases() if c.case_id == "OSPF-06")
        t0 = time.time()
        print("[3/6] injecting...", flush=True)
        case.inject_fn()
        print("   inject done in", round(time.time() - t0, 1), "s", flush=True)
        time.sleep(3.0)
        rcf, _ = docker_exec("H1", ["ping", "-c", "2", "-W", "1", "10.2.2.20"])
        print("   fault ping rc =", rcf, "(expect 1)", flush=True)
        try:
            t0 = time.time()
            print("[4/6] run_single_agent (live containerlab tools + LLM)...", flush=True)
            res = run_single_agent(case, MODEL)
            res = evaluate_run(res)
            print("   done in", round(time.time() - t0, 1), "s", flush=True)
            p = res.prediction or {}
            print("   pred =", p.get("faulty_device"), "/", p.get("fault_category"), "| strict =", res.strict_joint_correct,
                  "| tools =", res.tool_calls_count, "| tokens =", res.total_tokens, "| err =", res.error, flush=True)
            OUT.write_text(json.dumps(asdict(res), ensure_ascii=False, indent=2), encoding="utf-8")
        finally:
            print("[5/6] reverting...", flush=True)
            t0 = time.time()
            case.revert_fn()
            rec = lab_health_check(wait_sec=40)
            print("   reverted in", round(time.time() - t0, 1), "s | recovered healthy =", rec, flush=True)
        print("[6/6] DONE", flush=True)
    finally:
        stop_wsl_keepalive(keepalive)


if __name__ == "__main__":
    main()
