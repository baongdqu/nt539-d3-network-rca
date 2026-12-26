import os
import subprocess
import time
from typing import List, Tuple
from src.config import (
    CLAB_PREFIX,
    DEFAULT_TIMEOUT_SEC,
    LAB_DIR,
    ROUTER_COUNT,
    VALID_NODES,
    VALID_ROUTERS,
    WSL_DISTRO,
)

IS_WINDOWS = os.name == "nt"


def _validate_node(node: str) -> str:
    node = node.strip()
    if node not in VALID_NODES:
        raise ValueError(f"Invalid node '{node}'. Must be one of {VALID_NODES}")
    return node


def docker_exec(node: str, cmd_args: List[str], timeout: int = DEFAULT_TIMEOUT_SEC) -> Tuple[int, str]:
    """Execute a command inside a Containerlab container (supports Windows WSL2 and Linux native)."""
    node = _validate_node(node)
    container = f"{CLAB_PREFIX}{node}"
    if IS_WINDOWS:
        full_cmd = ["wsl", "-d", WSL_DISTRO, "-u", "root", "--", "docker", "exec", container] + cmd_args
    else:
        full_cmd = ["docker", "exec", container] + cmd_args
    try:
        proc = subprocess.run(
            full_cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        out = (proc.stdout or "") + (f"\n{proc.stderr}" if proc.stderr and proc.returncode != 0 else "")
        return proc.returncode, out.strip()
    except subprocess.TimeoutExpired:
        return 124, f"[TIMEOUT after {timeout}s]"
    except Exception as e:
        return 1, f"[ERROR: {e}]"


def vtysh_exec(node: str, vtysh_cmd: str, timeout: int = DEFAULT_TIMEOUT_SEC) -> Tuple[int, str]:
    """Run a FRR vtysh command on a router node."""
    node = _validate_node(node)
    if node not in VALID_ROUTERS:
        return 1, f"Node {node} is a host, not an FRR router."
    return docker_exec(node, ["vtysh", "-c", vtysh_cmd], timeout=timeout)


def lab_health_check(wait_sec: int = 25, check_primary_path: bool = True) -> bool:
    """Verify H1 can ping H2, reach HTTP port 80 on H2, and follow the 5-hop primary path."""
    deadline = time.time() + wait_sec
    while time.time() < deadline:
        rc1, _ = docker_exec("H1", ["ping", "-c", "1", "-W", "2", "10.2.2.20"], timeout=6)
        if rc1 == 0:
            rc2, _ = docker_exec("H1", ["wget", "-qO-", "-T", "2", "http://10.2.2.20:80"], timeout=6)
            if rc2 == 0:
                if not check_primary_path:
                    return True
                rc3, tr = docker_exec("H1", ["traceroute", "-n", "-m", "8", "-w", "1", "-q", "1", "10.2.2.20"], timeout=8)
                if rc3 == 0 and "10.12.0.2" in tr and "10.24.0.2" in tr and "10.46.0.2" in tr:
                    return True
        time.sleep(2)
    return False


def lab_redeploy() -> bool:
    """Destroy and redeploy the Containerlab topology, then wait for convergence."""
    # A fresh clean redeploy is more reliable than --reconfigure on a partially
    # running large lab (observed to hang with 72 containers already present).
    bash_cmd = (
        "service docker status >/dev/null 2>&1 || service docker start; "
        "containerlab destroy -t topology.clab.yml --cleanup >/dev/null 2>&1 || true; "
        "containerlab deploy -t topology.clab.yml --reconfigure"
    )
    if IS_WINDOWS:
        cmd = ["wsl", "-d", WSL_DISTRO, "-u", "root", "--cd", str(LAB_DIR), "--", "bash", "-c", bash_cmd]
    else:
        # Dùng cùng quy trình destroy sạch rồi deploy lại như trên Windows;
        # chỉ chạy --reconfigure trên lab đang dở dang đã từng bị treo ở quy mô lớn.
        cmd = ["bash", "-c", f"cd '{LAB_DIR}' && {bash_cmd}"]
    deploy_timeout = max(360, 300 + 8 * ROUTER_COUNT)
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=deploy_timeout)
    if proc.returncode != 0:
        return False
    return lab_health_check(wait_sec=max(90, 90 + 2 * ROUTER_COUNT), check_primary_path=True)
