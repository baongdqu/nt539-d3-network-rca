import os
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent / "probe_health.log"


def log(msg: str) -> None:
    with OUT.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")


OUT.write_text("", encoding="utf-8")
sys.path.insert(0, os.getcwd())
log(f"start pid={os.getpid()} cwd={os.getcwd()} stdin={sys.stdin!r}")
try:
    from src.lab_exec import _docker_exec_once, lab_health_check

    for label, args, to in [
        ("ping", ["ping", "-c", "1", "-W", "2", "10.2.2.20"], 6),
        ("wget", ["wget", "-qO-", "-T", "2", "http://10.2.2.20:80"], 6),
        ("traceroute", ["traceroute", "-n", "-m", "8", "-w", "1", "-q", "1", "10.2.2.20"], 8),
    ]:
        t0 = time.time()
        rc, out = _docker_exec_once("H1", args, to)
        log(f"{label} rc={rc} t={time.time()-t0:.1f} out={out[:160]!r}")
    t0 = time.time()
    h = lab_health_check(wait_sec=8)
    log(f"HEALTH8={h} t={time.time()-t0:.1f}")
    t0 = time.time()
    h2 = lab_health_check(wait_sec=8)
    log(f"HEALTH8_2={h2} t={time.time()-t0:.1f}")
except Exception as e:  # noqa: BLE001
    log(f"EXC {e!r}")
log("done")
