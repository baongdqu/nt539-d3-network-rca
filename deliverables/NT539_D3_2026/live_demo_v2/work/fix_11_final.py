"""Chốt câu 11: thử câu ngắn T1 với Edge (vài lượt), cắt khoảng lặng đầu/cuối để ≤ 4.0s.
Nếu Edge không hợp tác -> gọi fallback_11_trim.py (dùng bản cũ +32% đã có sẵn)."""
import asyncio
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import edge_tts

WORK = Path(__file__).resolve().parent
VO_DIR = WORK / "voiceover"
TTS = VO_DIR / "tts"
TMP = VO_DIR / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
VOICE = "vi-VN-NamMinhNeural"
PITCH = "-2Hz"
T1 = "Chọn OSPF-06, Gemini Flash-Lite."
LIMIT = 4.0
SR = 48000


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(p: Path):
    try:
        out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).stdout.strip()
        return float(out) if out else None
    except Exception:  # noqa: BLE001
        return None


def trim_and_encode(src: Path, out_mp3: Path):
    wav = TMP / "fix11_in.wav"
    r = run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(wav)])
    if r.returncode != 0:
        raise RuntimeError("decode: " + r.stderr[-200:])
    x, sr = sf.read(str(wav), dtype="float32")
    thr = 10 ** (-40 / 20)
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        raise RuntimeError("silent")
    a = max(0, idx[0] - int(0.03 * SR))
    b = min(len(x), idx[-1] + int(0.08 * SR))
    y = x[a:b].astype(np.float32)
    dur0 = len(y) / SR
    interval = 1.0
    if dur0 > LIMIT:
        interval = dur0 / (LIMIT - 0.03)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0"]
    if interval > 1.001:
        cmd += ["-filter:a", f"atempo={interval:.4f}"]
    cmd += ["-c:a", "libmp3lame", "-b:a", "128k", str(out_mp3)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    _, err = p.communicate(y.tobytes())
    if p.returncode != 0:
        raise RuntimeError("encode: " + err.decode("utf-8", "ignore")[-200:])
    return round(len(y) / SR, 3), round(interval, 4), probe(out_mp3)


async def try_t1():
    cand = TMP / "11_t1.mp3"
    attempts = 4
    for k in range(attempts):
        try:
            if cand.exists():
                cand.unlink()
            comm = edge_tts.Communicate(T1, VOICE, rate="+0%", pitch=PITCH)
            await comm.save(str(cand))
            d = probe(cand) if cand.exists() and cand.stat().st_size > 5000 else None
            if d is not None and d > 0.5:
                print(f"T1 attempt {k+1}: OK raw dur={d:.2f}s", flush=True)
                return cand
            print(f"T1 attempt {k+1}: invalid audio", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"T1 attempt {k+1} FAIL: {type(exc).__name__}: {str(exc)[:160]}", flush=True)
        await asyncio.sleep(4.0 + 2.0 * k)
    return None


async def main():
    cand = await try_t1()
    if cand is not None:
        try:
            raw_d, interval, d = trim_and_encode(cand, TTS / "11.mp3")
            print(f"T1 trimmed raw={raw_d}s atempo={interval} final={d}s", flush=True)
            if d is not None and d <= LIMIT + 0.03:
                (TTS / "11.json").write_text(json.dumps({
                    "rate": "+0%", "text_sha": hashlib.sha1(T1.encode("utf-8")).hexdigest()[:12],
                    "voice": VOICE, "pitch": PITCH, "note": "live: selected", "text": T1,
                    "trim_note": f"silence trimmed, atempo={interval}",
                }, ensure_ascii=False), encoding="utf-8")
                (VO_DIR / "chosen_11.json").write_text(json.dumps({"text": T1, "dur": d}, ensure_ascii=False), encoding="utf-8")
                print("CHOSEN_T1:", T1, "dur=", d, flush=True)
                return
        except Exception as exc:  # noqa: BLE001
            print("trim T1 failed:", exc, flush=True)
    print("T1_UNAVAILABLE -> fallback_11_trim.py", flush=True)
    r = subprocess.run([sys.executable, "-u", "-X", "utf8", str(WORK / "fallback_11_trim.py")], text=True, capture_output=True)
    print(r.stdout[-3000:], flush=True)
    if r.stderr.strip():
        print("[stderr]", r.stderr[-1000:], flush=True)
    print("fallback rc=", r.returncode, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
