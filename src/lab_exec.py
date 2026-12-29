import atexit
import os
import subprocess
import threading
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
WSL_MAX_ATTEMPTS = max(1, min(5, int(os.getenv("NT539_WSL_MAX_ATTEMPTS", "3") or "3")))
_STATS_LOCK = threading.Lock()
_EXEC_STATS = {"calls": 0, "retries": 0, "failures": 0, "timeouts": 0}
_KEEPALIVE = []


class LabInfrastructureError(RuntimeError):
    """The lab transport failed; a diagnosis made from this output would be invalid."""


def snapshot_exec_stats():
    with _STATS_LOCK:
        return dict(_EXEC_STATS)


def exec_stats_delta(before):
    after = snapshot_exec_stats()
    return {k: after[k] - before.get(k, 0) for k in after}


def _classify_transport(rc, out):
    clean = (out or "").replace("\x00", "")
    if rc == 124:
        return True, "timeout"
    if (
        rc in (4294967295, -1)
        or "Wsl/Service" in clean
        or "Catastrophic failure" in clean
        or "E_UNEXPECTED" in clean
        or clean.startswith("[ERROR:")
    ):
        return True, "wsl_transport"
    return False, ""


def _docker_exec_once(node, cmd_args, timeout):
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
        out = ((proc.stdout or "") + (f"\n{proc.stderr}" if proc.stderr and proc.returncode != 0 else "")).replace("\x00", "")
        return proc.returncode, out.strip()
    except subprocess.TimeoutExpired:
        return 124, f"[TIMEOUT after {timeout}s]"
    except Exception as e:
        return 1, f"[ERROR: {e}]"


def _validate_node(node: str) -> str:
    node = node.strip()
    if node not in VALID_NODES:
        raise ValueError(f"Invalid node '{node}'. Must be one of {VALID_NODES}")
    return node


def docker_exec(node: str, cmd_args: List[str], timeout: int = DEFAULT_TIMEOUT_SEC) -> Tuple[int, str]:
    """Execute a read/injection command, retrying transport failures only.

    WSL can transiently fail with E_UNEXPECTED or a timeout. Those are transport
    failures, never network fault evidence. Retries happen before returning to
    the agent. If all attempts fail we raise so the benchmark aborts instead of
    asking a model to diagnose garbage. Business return codes (1, 2, 127, ...)
    are not retried and remain visible to the caller.
    """
    node = _validate_node(node)
    attempts = WSL_MAX_ATTEMPTS
    with _STATS_LOCK:
        _EXEC_STATS["calls"] += 1
    for attempt in range(1, attempts + 1):
        rc, out = _docker_exec_once(node, cmd_args, timeout)
        transient, kind = _classify_transport(rc, out)
        if not transient:
            return rc, out
        if attempt < attempts:
            with _STATS_LOCK:
                _EXEC_STATS["retries"] += 1
                if kind == "timeout":
                    _EXEC_STATS["timeouts"] += 1
            time.sleep(0.25 * attempt)
            continue
        with _STATS_LOCK:
            _EXEC_STATS["failures"] += 1
            if kind == "timeout":
                _EXEC_STATS["timeouts"] += 1
        raise LabInfrastructureError(
            f"{node} transport failed after {attempts} attempts ({kind}, rc={rc}): {out[:300]}"
        )
    raise AssertionError("unreachable")


def start_wsl_keepalive():
    """Hold one WSL client open so the VM cannot idle-shutdown mid-benchmark."""
    if not IS_WINDOWS:
        return None
    proc = subprocess.Popen(
        ["wsl", "-d", WSL_DISTRO, "-u", "root", "--", "sleep", "infinity"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    _KEEPALIVE.append(proc)
    atexit.register(_stop_proc, proc)
    time.sleep(0.5)
    if proc.poll() is not None:
        raise LabInfrastructureError("Could not start WSL keepalive client")
    return proc


def _stop_proc(proc):
    try:
        if proc.poll() is None:
            proc.terminate()
    except Exception:
        pass


def stop_wsl_keepalive(proc=None):
    targets = [proc] if proc is not None else list(_KEEPALIVE)
    for p in targets:
        _stop_proc(p)


def vtysh_exec(node: str, vtysh_cmd: str, timeout: int = DEFAULT_TIMEOUT_SEC) -> Tuple[int, str]:
    """Run a FRR vtysh command on a router node."""
    node = _validate_node(node)
    if node not in VALID_ROUTERS:
        return 1, f"Node {node} is a host, not an FRR router."
    return docker_exec(node, ["vtysh", "-c", vtysh_cmd], timeout=timeout)


def _health_dbg(wait_sec: int, msg: str) -> None:
    path = os.getenv("NT539_HEALTH_DEBUG_LOG")
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%H:%M:%S')} wait={wait_sec} {msg}\n")
    except Exception:
        pass


def lab_health_check(wait_sec: int = 25, check_primary_path: bool = True) -> bool:
    """Verify H1 can ping H2, reach HTTP port 80 on H2, and follow the 5-hop primary path."""
    deadline = time.time() + wait_sec
    t_start = time.time()
    while time.time() < deadline:
        try:
            t0 = time.time()
            rc1, out1 = _docker_exec_once("H1", ["ping", "-c", "1", "-W", "2", "10.2.2.20"], 30)
            _health_dbg(wait_sec, f"ping rc={rc1} t={time.time()-t0:.1f} out={out1[:100]!r}")
            if rc1 == 0:
                t0 = time.time()
                rc2, out2 = _docker_exec_once("H1", ["wget", "-qO-", "-T", "2", "http://10.2.2.20:80"], 30)
                _health_dbg(wait_sec, f"wget rc={rc2} t={time.time()-t0:.1f}")
                if rc2 == 0:
                    if not check_primary_path:
                        _health_dbg(wait_sec, "return True (no path check)")
                        return True
                    t0 = time.time()
                    rc3, tr = _docker_exec_once("H1", ["traceroute", "-n", "-m", "8", "-w", "1", "-q", "1", "10.2.2.20"], 30)
                    _health_dbg(wait_sec, f"traceroute rc={rc3} t={time.time()-t0:.1f}")
                    if rc3 == 0 and "10.12.0.2" in tr and "10.24.0.2" in tr and "10.46.0.2" in tr:
                        _health_dbg(wait_sec, f"return True elapsed={time.time()-t_start:.1f}")
                        return True
                    _health_dbg(wait_sec, f"path missing hops out={tr[:240]!r}")
        except Exception as exc:  # noqa: BLE001
            _health_dbg(wait_sec, f"exc {exc!r}")
        time.sleep(2)
    _health_dbg(wait_sec, f"return False elapsed={time.time()-t_start:.1f}")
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
    for attempt in range(2):
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=deploy_timeout)
        except subprocess.TimeoutExpired:
            continue
        if proc.returncode == 0:
            if lab_health_check(wait_sec=max(90, 90 + 2 * ROUTER_COUNT), check_primary_path=True):
                return True
        time.sleep(2)
    return False
