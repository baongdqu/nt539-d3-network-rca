"""Cắt khoảng lặng đầu/cuối cho tất cả câu TTS đã có (không cần gọi mạng), và nếu câu nào
vẫn dài hơn slot thì tăng tốc cục bộ bằng ffmpeg atempo vừa đủ (giữ cao độ). Nhờ đó mọi câu
khít slot mà không phải sinh lại TTS khi Edge đang giới hạn tần suất."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

WORK = Path(__file__).resolve().parent
VO_DIR = WORK / "voiceover"
TTS = VO_DIR / "tts"
TMP = VO_DIR / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
SR = 48000
LEAD = 0.30
MIN_MARGIN = 0.20

sys.path.insert(0, str(WORK))
# đọc timeline slot giống build_voiceover
tl = json.loads((WORK / "video_timeline.json").read_text(encoding="utf-8"))
groups = []
for seg in tl:
    if seg["note"].startswith("live: timelapse"):
        if groups and groups[-1]["note"].startswith("live: timelapse"):
            groups[-1]["duration_s"] += seg["duration_s"]
        else:
            groups.append({"note": "live: timelapse", "duration_s": seg["duration_s"]})
    else:
        groups.append({"note": seg["note"], "duration_s": seg["duration_s"]})
slots = []
for i, g in enumerate(groups):
    slots.append({"idx": i, "note": g["note"], "dur": round(g["duration_s"], 3)})

fb = VO_DIR / "fallback_11.json"
lead_override = {}
if fb.exists() and not (VO_DIR / "chosen_11.json").exists():
    try:
        lead_override[11] = float(json.loads(fb.read_text(encoding="utf-8")).get("lead_s", LEAD))
    except Exception:  # noqa: BLE001
        pass


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def decode(path: Path) -> np.ndarray:
    wav = TMP / (path.stem + "_trim_in.wav")
    r = run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(wav)])
    if r.returncode != 0:
        raise RuntimeError(f"decode {path.name}: {r.stderr[-200:]}")
    x, sr = sf.read(str(wav), dtype="float32")
    assert sr == SR
    return x


report = []
for s in slots:
    i = s["idx"]
    mp3 = TTS / f"{i:02d}.mp3"
    if not mp3.exists():
        print(f"!! thiếu {mp3.name}", flush=True)
        sys.exit(1)
    x = decode(mp3)
    d_before = len(x) / SR
    thr = 10 ** (-40 / 20)
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        print(f"!! im lặng {mp3.name}", flush=True)
        sys.exit(1)
    a = max(0, idx[0] - int(0.03 * SR))
    b = min(len(x), idx[-1] + int(0.06 * SR))
    y = x[a:b].astype(np.float32)
    d_trim = len(y) / SR
    lim = s["dur"] - lead_override.get(i, LEAD) - MIN_MARGIN
    interval = 1.0
    if d_trim > lim:
        interval = round(d_trim / (lim - 0.02), 4)
    tmp_out = TMP / f"trim_{i:02d}.mp3"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0"]
    if interval > 1.001:
        cmd += ["-filter:a", f"atempo={interval:.4f}"]
    cmd += ["-c:a", "libmp3lame", "-b:a", "128k", str(tmp_out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    _, err = p.communicate(y.tobytes())
    if p.returncode != 0:
        print("encode fail", err.decode("utf-8", "ignore")[-300:], flush=True)
        sys.exit(1)
    d_out = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(tmp_out)]).stdout.strip())
    mp3.write_bytes(tmp_out.read_bytes())
    # cập nhật meta (giữ nguyên rate/text_sha; ghi chú thêm)
    meta_p = TTS / f"{i:02d}.json"
    try:
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        meta = {}
    meta["processed"] = {"trimmed_before_s": round(d_before, 3), "trimmed_after_s": round(d_out, 3), "atempo": interval}
    meta_p.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    report.append({"idx": i, "note": s["note"], "slot_dur": s["dur"], "before_s": round(d_before, 3), "after_trim_s": round(d_trim, 3), "final_s": round(d_out, 3), "atempo": interval, "lim_s": round(lim, 3), "margin_s": round(s["dur"] - lead_override.get(i, LEAD) - d_out, 3)})
    print(f"{i:02d} before={d_before:5.2f}s trim={d_trim:5.2f}s final={d_out:5.2f}s atempo={interval:.3f} slot={s['dur']:5.2f}s margin={s['dur'] - lead_override.get(i, LEAD) - d_out:5.2f}s  {s['note']}", flush=True)

(VO_DIR / "trim_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("TRIM_ALL_DONE worst_margin=", min(r["margin_s"] for r in report), "atempo_max=", max(r["atempo"] for r in report), flush=True)
