"""Phương án dự phòng cho slot 11 (nếu probe Edge TTS thất bại):
dùng bản cũ đã sinh (câu đầy đủ ở rate +32%, 4.32s) — cắt khoảng lặng đầu/cuối,
nếu vẫn dài hơn 3.98s thì tăng atempo vừa đủ; sau đó ghi đè tts/11.mp3 + meta + fallback_11.json."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

WORK = Path(__file__).resolve().parent
VO_DIR = WORK / "voiceover"
TTS = VO_DIR / "tts"
SR = 48000
OLD_TEXT = "Chọn OSPF-06, Gemini Flash-Lite, hai kiến trúc mặc định."
LIMIT = 4.0  # slot 4.5 - lead 0.30 - min margin 0.20


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


src = TTS / "11.mp3"
if not src.exists():
    sys.exit("no tts/11.mp3 to fall back on")
bak = VO_DIR / "11_before_trim.mp3"
if not bak.exists():
    bak.write_bytes(src.read_bytes())
src = bak

# decode
wav = VO_DIR / "tmp" / "fallback11.wav"
wav.parent.mkdir(parents=True, exist_ok=True)
r = run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(wav)])
if r.returncode != 0:
    sys.exit("decode fail: " + r.stderr[-300:])
x, sr = sf.read(str(wav), dtype="float32")
assert sr == SR
# cắt khoảng lặng: ngưỡng -40 dBFS
thr = 10 ** (-40 / 20)
idx = np.where(np.abs(x) > thr)[0]
if len(idx) == 0:
    sys.exit("silent audio?")
a = max(0, idx[0] - int(0.03 * SR))
b = min(len(x), idx[-1] + int(0.10 * SR))
y = x[a:b].copy()
trim_dur = len(y) / SR
print(f"original={len(x)/SR:.3f}s trimmed={trim_dur:.3f}s (head_cut={a/SR:.3f}s tail_cut={(len(x)-b)/SR:.3f}s)", flush=True)

interval = 1.0
if trim_dur > LIMIT:
    interval = (trim_dur / (LIMIT - 0.02))
    print(f"need atempo={interval:.3f}", flush=True)

# encode wav -> mp3 (qua ffmpeg, áp atempo nếu cần)
tmp_out = VO_DIR / "tmp" / "fallback11_out.mp3"
cmd = ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0"]
if interval > 1.001:
    cmd += ["-filter:a", f"atempo={interval:.4f}"]
cmd += ["-c:a", "libmp3lame", "-b:a", "128k", str(tmp_out)]
p = subprocess.run(cmd, input=y.astype(np.float32).tobytes(), capture_output=True)
if p.returncode != 0:
    sys.exit("encode fail: " + p.stderr.decode("utf-8", "ignore")[-400:])

d = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(tmp_out)]).stdout.strip())
print(f"final fallback dur={d:.3f}s", flush=True)
if d > LIMIT + 0.02:
    sys.exit(f"still too long: {d}")

src_orig = TTS / "11.mp3"
src_orig.write_bytes(tmp_out.read_bytes())
meta = {
    "rate": "+32%", "text_sha": hashlib.sha1(OLD_TEXT.encode("utf-8")).hexdigest()[:12],
    "voice": "vi-VN-NamMinhNeural", "pitch": "-2Hz", "note": "live: selected", "text": OLD_TEXT,
    "fallback": "trimmed silence + atempo %.3f" % interval,
}
(TTS / "11.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
(VO_DIR / "fallback_11.json").write_text(json.dumps({"text": OLD_TEXT, "rate_pct": 32, "lead_s": 0.30, "dur": d}, ensure_ascii=False, indent=2), encoding="utf-8")
print("FALLBACK_11_READY text=%r rate=+32%% dur=%.3f" % (OLD_TEXT, d), flush=True)
