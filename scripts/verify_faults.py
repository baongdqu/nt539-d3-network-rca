import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import RESULTS_DIR
from src.faults import get_all_fault_cases
from src.lab_exec import docker_exec, lab_health_check, lab_redeploy
from src.tools import (
    tool_check_interface_status,
    tool_ping,
    tool_show_ip_bgp_summary,
    tool_show_ip_ospf_neighbor,
    tool_show_ip_route,
    tool_show_running_config,
    tool_traceroute,
)


def check_7_tools() -> None:
    print("=== Checking 7 CLI Tools ===")
    print(tool_ping.invoke({"src": "H1", "dst": "10.2.2.20"}).splitlines()[0])
    print(tool_traceroute.invoke({"src": "H1", "dst": "10.2.2.20"}).splitlines()[0])
    print(tool_show_ip_route.invoke({"node": "R1"}).splitlines()[0])
    print(tool_show_ip_ospf_neighbor.invoke({"node": "R1"}).splitlines()[0])
    print(tool_show_ip_bgp_summary.invoke({"node": "R2"}).splitlines()[0])
    print(tool_show_running_config.invoke({"node": "R2", "section": "bgp"}).splitlines()[0])
    print(tool_check_interface_status.invoke({"node": "R1", "iface": "eth1"}).splitlines()[0])


def export_ground_truth(cases) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for c in cases:
        out.append({
            "case_id": c.case_id,
            "category": c.category,
            "subcategory": c.subcategory,
            "symptom": c.symptom,
            "faulty_device": c.faulty_device,
            "ground_truth_explanation": c.ground_truth_explanation,
            "evidence_commands": c.evidence_commands,
            "recommended_fix": c.recommended_fix,
        })
    path = RESULTS_DIR / "ground_truth_40.json"
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Exported {len(out)} ground truth cases to {path}")


def verify_all_faults(cases, start: int = 1, end: int = 40) -> None:
    print(f"\n=== Verifying Fault Injection Cases {start}..{end} ===")
    if not lab_health_check(wait_sec=10):
        print("Lab not healthy, redeploying Containerlab...")
        if not lab_redeploy():
            raise RuntimeError("Lab redeploy failed!")

    passed = 0
    failed = []
    subset = cases[start - 1:end]
    for idx, c in enumerate(subset, start):
        c.inject_fn()
        time.sleep(2.5 if c.category in ("OSPF_Error", "BGP_Error") else 1.0)

        node, cmd, exp_rc = c.verify_cmd
        rc, out = docker_exec(node, cmd, timeout=15)

        if c.verify_mode == "loss_high":
            m = re.search(r"(\d+)% packet loss", out)
            loss = int(m.group(1)) if m else 0
            ok_broken = loss >= 20
        else:
            ok_broken = (rc != 0) if exp_rc != 0 else (rc == 0)

        c.revert_fn()
        ok_reverted = lab_health_check(wait_sec=35)
        if not ok_reverted:
            print(f"  [!] {c.case_id} revert failed health-check, redeploying...")
            ok_reverted = lab_redeploy()

        status = "OK" if (ok_broken and ok_reverted) else "FAIL"
        print(f"[{idx:02d}/40] {c.case_id:<10} broken={ok_broken} reverted={ok_reverted} -> {status}", flush=True)
        if ok_broken and ok_reverted:
            passed += 1
        else:
            failed.append((c.case_id, ok_broken, ok_reverted))

    print(f"\nSummary ({start}..{end}): {passed}/{len(subset)} passed.")
    if failed:
        print("Failed cases:", failed)
        sys.exit(1)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, default=40)
    args = p.parse_args()
    cases = get_all_fault_cases()
    export_ground_truth(cases)
    if args.start == 1:
        check_7_tools()
    verify_all_faults(cases, args.start, args.end)
