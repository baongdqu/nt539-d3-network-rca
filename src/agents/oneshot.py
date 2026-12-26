import subprocess
import time
from typing import Optional
from src.config import CLAB_PREFIX, ROUTER_RANGE, VALID_ROUTERS, WSL_DISTRO
from src.faults import FaultCase
from src.lab_exec import IS_WINDOWS
from src.llm import chat_completion, load_topology_meta_str, parse_diagnosis_json
from src.schemas import AgentRunResult

SYSTEM_PROMPT = """You are a senior Network Operations (NetOps) engineer performing Root Cause Analysis (RCA).
You are given an incident symptom, the network topology metadata, and a full snapshot of router states and configs.
Identify the SINGLE faulty router (__RANGE__) and the root cause category from:
- Physical_Link (link down, packet loss via tc netem)
- OSPF_Error (missing network, passive-interface, MTU mismatch, wrong area, timer mismatch, missing redistribute bgp)
- BGP_Error (wrong remote-as, neighbor shutdown, TCP 179 blocked, missing advertisement, wrong neighbor IP)
- ACL_Error (iptables FORWARD drop ICMP/HTTP/host/subnet)
- Interface_IP_Error (wrong IP, duplicate IP, wrong subnet mask, admin shutdown)

Taxonomy Disambiguation:
- If an interface is DOWN in `ip link` AND `shutdown` appears in FRR `show running-config`, classify as `Interface_IP_Error` (Admin_Shutdown).
- If an interface is DOWN in `ip link` WITHOUT `shutdown` in `running-config` (or has `tc netem` packet loss), classify as `Physical_Link`.
- If a router interface has a wrong IP, duplicate IP, or `shutdown` causing BGP/OSPF to drop, classify as `Interface_IP_Error` (not `BGP_Error`/`OSPF_Error`).

Respond ONLY with valid JSON:
{
  "faulty_device": "single router name in __RANGE__, e.g. R2",
  "fault_category": "Physical_Link|OSPF_Error|BGP_Error|ACL_Error|Interface_IP_Error",
  "fault_subcategory": "short_name",
  "root_cause_explanation": "concise technical explanation",
  "evidence_commands": ["cmd1", "cmd2"],
  "recommended_fix": "concise fix"
}"""
SYSTEM_PROMPT = SYSTEM_PROMPT.replace("__RANGE__", ROUTER_RANGE)


def _collect_full_dump() -> str:
    # At large scale, one `docker exec` per command per router is dominated by
    # container-exec startup (7xN calls). Batch the read-only probe inside a
    # single shell per router and gather a bounded number of routers in
    # parallel; concatenate in R1..RN order so the resulting dump is
    # deterministic and semantically identical to the sequential collector.
    router_list = " ".join(VALID_ROUTERS)
    script = (
        f'echo "=== H1 PROBES ==="\n'
        f'echo "[ping]"\n'
        f'timeout 8 docker exec {CLAB_PREFIX}H1 ping -c 3 -W 1 10.2.2.20 2>&1 || true\n'
        f'echo "[traceroute]"\n'
        f'timeout 12 docker exec {CLAB_PREFIX}H1 traceroute -n -m 8 -w 1 -q 1 10.2.2.20 2>&1 || true\n'
        f'echo "[http]"\n'
        f'timeout 5 docker exec {CLAB_PREFIX}H1 wget -qO- -T 2 http://10.2.2.20:80 2>&1 | head -c 200 || true\n'
        f'tmp=$(mktemp -d)\n'
        f'trap \'rm -rf "$tmp"\' EXIT\n'
        f'export tmp CLAB_PREFIX="{CLAB_PREFIX}"\n'
        f'for r in {router_list}; do\n'
        f'  (\n'
        f'    docker exec "${{CLAB_PREFIX}}$r" sh -c \'\n'
        f'      echo "[ip addr]"; ip -o addr show 2>&1\n'
        f'      echo "[ip link]"; ip -o link show 2>&1\n'
        f'      echo "[tc]"; tc qdisc show 2>&1\n'
        f'      echo "[iptables]"; iptables -L -n -v 2>&1\n'
        f'      echo "[ospf neighbor]"; vtysh -c "show ip ospf neighbor" 2>&1\n'
        f'      echo "[bgp summary]"; vtysh -c "show ip bgp summary" 2>&1\n'
        f'      echo "[ip route]"; vtysh -c "show ip route" 2>&1 | head -c 1200\n'
        f'      echo "[running-config]"; vtysh -c "show running-config" 2>&1 | head -c 2500\n'
        f'    \' > "$tmp/$r" 2>&1\n'
        f'  ) &\n'
        f'  while [ "$(jobs -rp | wc -l)" -ge 8 ]; do wait -n || true; done\n'
        f'done\n'
        f'wait\n'
        f'for r in {router_list}; do\n'
        f'  echo "=== $r ==="\n'
        f'  cat "$tmp/$r"\n'
        f'done\n'
    )
    cmd = ["wsl", "-d", WSL_DISTRO, "-u", "root", "--", "bash", "-s"] if IS_WINDOWS else ["bash", "-s"]
    # Pass raw LF bytes so Windows never injects CR (\r) into bash
    dump_timeout = max(180, 120 + 2 * len(VALID_ROUTERS))
    proc = subprocess.run(cmd, input=script.encode("utf-8"), capture_output=True, timeout=dump_timeout)
    out = proc.stdout.decode("utf-8", errors="replace").strip()
    if f"=== {VALID_ROUTERS[-1]} ===" not in out:
        err = proc.stderr.decode("utf-8", errors="replace")
        raise RuntimeError(f"Incomplete full dump (len={len(out)}): {err[:300]}")
    return out


def run_oneshot(case: FaultCase, model_name: str, precomputed_dump: Optional[str] = None) -> AgentRunResult:
    t0 = time.perf_counter()
    res = AgentRunResult(
        case_id=case.case_id,
        category=case.category,
        subcategory=case.subcategory,
        gt_device=case.faulty_device,
        system="oneshot",
        model=model_name,
    )
    try:
        dump = precomputed_dump if precomputed_dump is not None else _collect_full_dump()
        topo = load_topology_meta_str()
        user_msg = f"Incident Symptom: {case.symptom}\n\nTopology:\n{topo}\n\nFull Network Dump:\n{dump}"
        content, _, pt, ct, tt = chat_completion(
            model_name,
            [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_msg}],
        )
        res.prompt_tokens = pt
        res.completion_tokens = ct
        res.total_tokens = tt
        res.raw_output = content
        res.prediction = parse_diagnosis_json(content)
    except Exception as e:
        res.error = str(e)
    res.latency_s = round(time.perf_counter() - t0, 3)
    return res
