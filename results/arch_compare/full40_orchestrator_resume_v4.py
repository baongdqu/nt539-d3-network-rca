#!/usr/bin/env python3
"""Orchestrator resume v4: kế thừa v3, chỉ sửa cổng ngân sách khởi động khi resume.

Bản gốc full40_orchestrator.py giữ nguyên làm prereg. Bản v2 truyền đường dẫn
TUYỆT ĐỐI cho scripts/run_benchmark.py --out, vì runner ghép RESULTS_DIR / out.
Bản gốc truyền tên trần nên runner ghi results/<tên> còn orchestrator kiểm tra
results/arch_compare/<tên>, dẫn tới báo thiếu dòng dù 32 ô đã hoàn tất.

Legacy mỗi chunk có 8 ca × 2 hệ × 2 model = 32 dòng; bản gốc/v2 đặt kỳ vọng
lũy kế (i+1)×16 nên sẽ báo thiếu dòng dù runner đã ghi đủ. V3 dùng (i+1)×32
và lấy max(kỳ vọng lý thuyết, số dòng hợp lệ đã có) để resume được checkpoint
lũy kế (main 160, legacy dở dang). Không sửa mã suy luận/raw/prereg đã khóa;
runner tự bỏ qua khóa hoàn tất (không gọi lại).

V3 đã nạp đúng checkpoint nhưng cổng khởi động kế thừa đòi ≥8.0 USD, trong khi
ngày còn 7.5312 USD, nên ngủ tới reset dù chỉ còn 128/320 dòng. V4 chỉ hạ cổng
khởi động xuống ≥0.80 USD KHI đã có checkpoint hợp lệ; lượt chạy tươi vẫn giữ
8.0 USD. Các wait_for_budget/reserve trước từng chunk và toàn bộ mã suy luận,
chấm điểm, model, hệ, ca, đường dẫn giữ nguyên như v3.
"""
from __future__ import annotations

import atexit
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import traceback
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[2]
ARCH_DIR = ROOT / "results" / "arch_compare"
sys.path.insert(0, str(ROOT))

from src.config import KAGGLE_PROXY_BASE_URL  # noqa: E402
from src.lab_exec import start_wsl_keepalive, stop_wsl_keepalive  # noqa: E402

LOG_PATH = ARCH_DIR / "full40_orchestrator.log"
STATUS_PATH = ARCH_DIR / "full40_orchestrator_status.json"
LOCK_PATH = ARCH_DIR / "full40_orchestrator.lock"

MODELS = ["openai/gpt-5.4-nano-2026-03-17", "google/gemini-3.5-flash-lite"]
MAIN_SYSTEMS = ["single_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"]
LEGACY_SYSTEMS = ["oneshot", "multi_agent"]

MAIN_OUT = "final_extension_remaining20_v1.jsonl"
LEGACY_OUT = "legacy_full40_v1.jsonl"

MAIN_CHUNKS = [
    ("PHY-remaining", "PHY-01,PHY-03,PHY-05,PHY-06"),
    ("OSPF-remaining", "OSPF-03,OSPF-05,OSPF-06,OSPF-08"),
    ("BGP-remaining", "BGP-01,BGP-04,BGP-05,BGP-06"),
    ("ACL-remaining", "ACL-01,ACL-03,ACL-06,ACL-08"),
    ("IFACE-remaining", "IFACE-01,IFACE-03,IFACE-04,IFACE-07"),
]
LEGACY_CHUNKS = [
    ("PHY-all40", ",".join(f"PHY-{i:02d}" for i in range(1, 9))),
    ("OSPF-all40", ",".join(f"OSPF-{i:02d}" for i in range(1, 9))),
    ("BGP-all40", ",".join(f"BGP-{i:02d}" for i in range(1, 9))),
    ("ACL-all40", ",".join(f"ACL-{i:02d}" for i in range(1, 9))),
    ("IFACE-all40", ",".join(f"IFACE-{i:02d}" for i in range(1, 9))),
]
PROTECTED = {
    "final20_raw": ARCH_DIR / "final_holdout20_v1.jsonl",
    "final20_csv": ARCH_DIR / "final_holdout20_v1.csv",
    "final20_prereg": ARCH_DIR / "final_preregistration_v1.json",
    "ground_truth": ROOT / "results" / "ground_truth_40.json",
}
UTC = timezone.utc
STARTED_AT = datetime.now(UTC).isoformat()
STATE: dict = {}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def log(message: str) -> None:
    line = f"{datetime.now(UTC).isoformat()} {message}"
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def persist(stage: str, **extra) -> None:
    STATE.update(extra)
    STATE["stage"] = stage
    STATE["updated_at"] = datetime.now(UTC).isoformat()
    STATE["pid"] = os.getpid()
    tmp = STATUS_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(STATE, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, STATUS_PATH)


def quota() -> dict:
    base = KAGGLE_PROXY_BASE_URL
    parts = urlsplit(base)
    root = urlunsplit((parts.scheme, parts.netloc, "", "", ""))
    with urllib.request.urlopen(root + "/quota.json", timeout=15) as r:
        data = json.loads(r.read().decode("utf-8"))
    k = data["kaggle"]
    if not k.get("ok"):
        raise RuntimeError("Proxy báo Kaggle không ok")
    daily = k["periods"]["daily"]
    return {
        "updatedAt": data.get("updatedAt"),
        "used": daily["used"],
        "total": daily["total"],
        "remaining": daily["remaining"],
        "resetsAt": daily["resetsAt"],
        "monthly_remaining": k["periods"]["monthly"]["remaining"],
    }


def parse_utc(value: str) -> datetime:
    # .NET có thể có 7 chữ số thập phân; fromisoformat xử lý được sau khi bỏ Z.
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def check_protected() -> None:
    for name, entry in STATE["protected_before"].items():
        path = PROTECTED[name]
        if not path.exists() or sha(path) != entry["sha256"]:
            raise RuntimeError(f"Tệp bảo vệ bị thay đổi: {name} ({path})")


def summarize_rows(path: Path) -> dict:
    if not path.exists():
        return {"rows": 0, "errors": 0, "unique_keys": 0, "systems": [], "cases": [], "models": [], "cost_usd": 0.0}
    rows = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict) or not all(k in row for k in ("case_id", "system", "model")):
            raise RuntimeError(f"{path.name}:{lineno} thiếu khóa bắt buộc")
        rows.append(row)
    keys = [(r["case_id"], r["system"], r["model"]) for r in rows]
    return {
        "rows": len(rows),
        "errors": sum(bool(r.get("error")) for r in rows),
        "unique_keys": len(set(keys)),
        "duplicate_keys": len(keys) - len(set(keys)),
        "systems": sorted({r["system"] for r in rows}),
        "cases": sorted({r["case_id"] for r in rows}),
        "models": sorted({r["model"] for r in rows}),
        "cost_usd": round(sum(float(r.get("cost_usd") or 0.0) for r in rows), 6),
        "total_tokens": sum(int(r.get("total_tokens") or 0) for r in rows),
    }


def preflight_existing(path: Path, systems: list[str], cases: set[str], label: str) -> dict | None:
    """Kiểm tra checkpoint do runner ghi; chỉ cho resume khi mọi dòng hợp lệ."""
    if not path.exists() or path.stat().st_size == 0:
        return None
    rows = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict) or not all(k in row for k in ("case_id", "system", "model")):
            raise RuntimeError(f"Checkpoint {label} dòng {lineno} thiếu khóa bắt buộc")
        rows.append(row)
    keys = [(r["case_id"], r["system"], r["model"]) for r in rows]
    errors = [r for r in rows if r.get("error")]
    if len(keys) != len(set(keys)):
        raise RuntimeError(f"Checkpoint {label} có khóa trùng")
    if errors:
        raise RuntimeError(f"Checkpoint {label} có {len(errors)} dòng lỗi; từ chối resume mù")
    got_systems = {r["system"] for r in rows}
    got_cases = {r["case_id"] for r in rows}
    got_models = {r["model"] for r in rows}
    if not got_systems <= set(systems) or not got_cases <= cases or not got_models <= set(MODELS):
        raise RuntimeError(f"Checkpoint {label} chứa hệ/ca/model ngoài phạm vi")
    info = {
        "label": label, "path": str(path), "rows": len(rows), "unique_keys": len(set(keys)),
        "errors": 0, "sha256": sha(path), "bytes": path.stat().st_size,
        "cases": sorted(got_cases), "systems": sorted(got_systems), "models": sorted(got_models),
        "cell_counts": {f"{s} | {m}": n for (s, m), n in sorted(Counter((r["system"], r["model"]) for r in rows).items())},
    }
    log(f"RESUME_CHECKPOINT {json.dumps(info, ensure_ascii=False)}")
    return info


def wait_for_budget(required: float, reason: str, deadline: datetime) -> dict:
    last_log = 0.0
    while True:
        now = datetime.now(UTC)
        if now > deadline:
            raise TimeoutError(f"Hết hạn chờ quota cho {reason}")
        try:
            q = quota()
            if q["remaining"] >= required:
                log(f"BUDGET_OK need>={required:.3f} remaining={q['remaining']} reason={reason} quota={json.dumps(q)}")
                return q
            reset = parse_utc(q["resetsAt"])
            seconds = max(0.0, (reset - now).total_seconds())
            persist("waiting_quota", wait_reason=reason, need_remaining=required, quota=q, next_reset_utc=q["resetsAt"])
            if time.time() - last_log >= 300:
                log(f"WAIT_QUOTA need={required:.3f} remaining={q['remaining']} reset={q['resetsAt']} sleep_until_reset plus grace")
                last_log = time.time()
        except Exception as exc:
            log(f"QUOTA_POLL_ERROR {type(exc).__name__}: {exc}")
            reset = now + timedelta(seconds=60)
            seconds = 60.0
        # Ngủ theo khối ngắn để không bỏ lỡ reset hoặc thay đổi quota.
        time.sleep(min(60.0, max(5.0, seconds + 12.0)) if seconds else 15.0)


def run_chunk(label: str, cases: str, systems: list[str], out_name: str, expected_total: int) -> None:
    # Tuyệt đối: scripts/run_benchmark.py ghép RESULTS_DIR / args.out; pathlib giữ
    # nguyên đường dẫn tuyệt đối thay vì ghép thành results/results/...
    out_path = (ARCH_DIR / out_name).resolve()
    stem = out_name[:-6]
    default_log = out_name.replace(".jsonl", ".log")
    stdout_log = ARCH_DIR / default_log
    stderr_log = ARCH_DIR / (stem + ".err.log")
    q_before = quota()
    cmd = [
        sys.executable, "-u", str(ROOT / "scripts" / "run_benchmark.py"),
        "--cases", cases,
        "--models", ",".join(MODELS),
        "--systems", ",".join(systems),
        "--out", str(out_path),
    ]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUNBUFFERED"] = "1"
    started = datetime.now(UTC).isoformat()
    log(f"CHUNK_START label={label} out={out_name} systems={systems} cases={cases} quota_before={json.dumps(q_before)}")
    persist("running_chunk", current_chunk=label, current_out=out_name, cmd=cmd)
    with stdout_log.open("ab") as fo, stderr_log.open("ab") as fe:
        rc = subprocess.run(cmd, cwd=str(ROOT), env=env, stdout=fo, stderr=fe).returncode
    after = summarize_rows(out_path)
    q_after = quota()
    spent_proxy = round(q_before["remaining"] - q_after["remaining"], 6)
    if spent_proxy < 0:
        spent_proxy = None  # có thể vừa qua mốc reset trong lúc chạy
    check_protected()
    rec = {
        "label": label, "out": out_name, "started_utc": started,
        "finished_utc": datetime.now(UTC).isoformat(), "returncode": rc,
        "expected_total": expected_total, "summary": after,
        "quota_before": q_before, "quota_after": q_after, "proxy_daily_units_spent": spent_proxy,
    }
    STATE.setdefault("chunks", []).append(rec)
    log(f"CHUNK_END {json.dumps(rec, ensure_ascii=False)}")
    persist("chunk_done", last_chunk=label)
    if rc != 0:
        raise RuntimeError(f"Runner exit {rc} ở chunk {label}; xem {stdout_log.name}/{stderr_log.name}")
    if after["rows"] != expected_total or after["unique_keys"] != expected_total:
        raise RuntimeError(f"Thiếu/trùng dòng ở {out_name}: {after}; cần {expected_total}")
    if after["errors"] != 0 or after["duplicate_keys"] != 0:
        raise RuntimeError(f"Có dòng lỗi/trùng ở {out_name}: {after}")
    expected_sets = (set(MAIN_SYSTEMS), set(LEGACY_SYSTEMS))
    if set(after["systems"]) not in expected_sets or set(after["models"]) != set(MODELS):
        raise RuntimeError(f"Hệ/model bất thường ở {out_name}: {after}")


def main() -> int:
    ARCH_DIR.mkdir(parents=True, exist_ok=True)
    # Khóa một tiến trình; lock còn lại là bằng chứng phiên đã bắt đầu/đã xong.
    try:
        fd = os.open(str(LOCK_PATH), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print("Orchestrator đã được khởi chạy trước đó; không chạy trùng.", file=sys.stderr)
        return 2
    os.write(fd, f"pid={os.getpid()} started={STARTED_AT}\n".encode())
    os.close(fd)

    main_allowed_cases = {c for _, csv_cases in MAIN_CHUNKS for c in csv_cases.split(",")}
    legacy_allowed_cases = {c for _, csv_cases in LEGACY_CHUNKS for c in csv_cases.split(",")}
    checkpoints = {}
    for label, name, systems, allowed_cases in (
        ("main", MAIN_OUT, MAIN_SYSTEMS, main_allowed_cases),
        ("legacy", LEGACY_OUT, LEGACY_SYSTEMS, legacy_allowed_cases),
    ):
        info = preflight_existing((ARCH_DIR / name).resolve(), systems, allowed_cases, label)
        if info is not None:
            checkpoints[label] = info
    # Tuyệt đối không để runner ghi nhầm vào results/ gốc một lần nữa.
    for name in (MAIN_OUT, LEGACY_OUT):
        stray = ROOT / "results" / name
        if stray.exists() and stray.stat().st_size:
            raise RuntimeError(f"Có tệp ngoài thư mục chuẩn, cần điều tra trước khi resume: {stray}")
    STATE.update({
        "schema": "arch-compare-full40-orchestrator-v1-resume-v4",
        "started_at_utc": STARTED_AT,
        "objective": "320 ô mới: 160 ô chính còn thiếu + 160 ô One-Shot/Multi-Agent V1; giữ nguyên artifact cũ",
        "protected_before": {name: {"path": str(path), "sha256": sha(path), "bytes": path.stat().st_size} for name, path in PROTECTED.items()},
        "script_sha256": sha(Path(__file__)),
        "preregistered_orchestrator_sha256": sha(ARCH_DIR / "full40_orchestrator.py"),
        "resume_v2_sha256": sha(ARCH_DIR / "full40_orchestrator_resume_v2.py"),
        "resume_v3_sha256": sha(ARCH_DIR / "full40_orchestrator_resume_v3.py"),
        "pre_existing_checkpoints": checkpoints,
        "output_path_mode": "absolute",
        "python": sys.executable,
        "chunks": [],
    })
    persist("starting")
    log(f"START sha={STATE['script_sha256']} protected={json.dumps(STATE['protected_before'], ensure_ascii=False)}")
    keepalive = None
    try:
        deadline = datetime.now(UTC) + timedelta(hours=36)
        # Lượt tươi cần ngân sách ngày gần đầy; resume đã có checkpoint chỉ cần
        # đủ mở màn, vì từng chunk vẫn qua wait_for_budget/reserve riêng bên dưới.
        existing_rows = sum(int(info["rows"]) for info in checkpoints.values())
        resume_with_checkpoint = bool(checkpoints) and existing_rows > 0
        initial_need = 0.80 if resume_with_checkpoint else 8.0
        initial_reason = (
            f"resume sau checkpoint hợp lệ ({existing_rows} dòng), đủ mức mở màn"
            if resume_with_checkpoint else "bắt đầu lại sau reset ngày"
        )
        STATE["initial_budget_gate"] = {
            "existing_checkpoint_rows": existing_rows,
            "required_remaining_usd": initial_need,
            "reason": initial_reason,
            "per_chunk_reserves_still_enforced": True,
        }
        q = wait_for_budget(initial_need, initial_reason, deadline)
        persist("budget_ready", quota=q)
        keepalive = start_wsl_keepalive()
        log(f"WSL_KEEPALIVE_STARTED pid_or_handle={bool(keepalive)}")
        main_spent_observed = []
        main_rows_before = summarize_rows(ARCH_DIR / MAIN_OUT)["rows"]
        for i, (label, cases) in enumerate(MAIN_CHUNKS):
            if i > 0:
                reserve = max(1.0, 1.40 * max(main_spent_observed)) if main_spent_observed else 1.0
                wait_for_budget(reserve, f"chính:{label}", deadline)
            expected_total = max((i + 1) * 32, main_rows_before)
            log(f"EXPECTED_MAIN label={label} theoretical={(i + 1) * 32} existing={main_rows_before} expected_total={expected_total}")
            run_chunk(label, cases, MAIN_SYSTEMS, MAIN_OUT, expected_total=expected_total)
            rec = STATE["chunks"][-1]
            if rec.get("proxy_daily_units_spent") is not None:
                main_spent_observed.append(rec["proxy_daily_units_spent"])
        main_summary = summarize_rows(ARCH_DIR / MAIN_OUT)
        if main_summary["rows"] != 160 or len(main_summary["cases"]) != 20 or set(main_summary["systems"]) != set(MAIN_SYSTEMS):
            raise RuntimeError(f"Main extension chưa đủ 160 ô: {main_summary}")
        persist("main_complete", main_summary=main_summary)
        log(f"MAIN_COMPLETE {json.dumps(main_summary, ensure_ascii=False)}")

        legacy_spent_observed = []
        legacy_rows_before = summarize_rows(ARCH_DIR / LEGACY_OUT)["rows"]
        for i, (label, cases) in enumerate(LEGACY_CHUNKS):
            if i == 0:
                reserve = max(0.80, 1.40 * max(main_spent_observed) * 0.45)
            else:
                reserve = max(0.60, 1.50 * max(legacy_spent_observed))
            wait_for_budget(reserve, f"legacy:{label}", deadline)
            # Đúng: 8 ca/chunk × 2 hệ (oneshot,multi_agent) × 2 model = 32 dòng/chunk.
            expected_total = max((i + 1) * 32, legacy_rows_before)
            log(f"EXPECTED_LEGACY label={label} theoretical={(i + 1) * 32} existing={legacy_rows_before} expected_total={expected_total}")
            run_chunk(label, cases, LEGACY_SYSTEMS, LEGACY_OUT, expected_total=expected_total)
            rec = STATE["chunks"][-1]
            if rec.get("proxy_daily_units_spent") is not None:
                legacy_spent_observed.append(rec["proxy_daily_units_spent"])
        legacy_summary = summarize_rows(ARCH_DIR / LEGACY_OUT)
        if legacy_summary["rows"] != 160 or len(legacy_summary["cases"]) != 40 or set(legacy_summary["systems"]) != set(LEGACY_SYSTEMS):
            raise RuntimeError(f"Legacy extension chưa đủ 160 ô: {legacy_summary}")
        persist("all_chunks_complete", main_summary=main_summary, legacy_summary=legacy_summary, final_quota=quota())
        log(f"ALL_CHUNKS_COMPLETE main={json.dumps(main_summary, ensure_ascii=False)} legacy={json.dumps(legacy_summary, ensure_ascii=False)} final_quota={json.dumps(quota())}")
        return 0
    except Exception:
        error_text = traceback.format_exc()
        log("ORCHESTRATOR_ERROR\n" + error_text)
        persist("failed", error=error_text)
        return 1
    finally:
        if keepalive is not None:
            try:
                stop_wsl_keepalive(keepalive)
            except Exception:
                log("STOP_KEEPALIVE_ERROR\n" + traceback.format_exc())
        log("ORCHESTRATOR_EXIT")


if __name__ == "__main__":
    raise SystemExit(main())
