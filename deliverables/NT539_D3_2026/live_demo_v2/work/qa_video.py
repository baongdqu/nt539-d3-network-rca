"""QA video cuối: ffprobe + giải mã toàn bộ + trích frame giữa từng phân đoạn + SHA-256."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

WORK = Path(__file__).resolve().parent
FINAL = WORK.parent / "final" / "NT539_D3_live_demo_6arch_app_1080p.mp4"
QA = WORK / "qa"
QA.mkdir(exist_ok=True)
for old in QA.glob("*.png"):
    old.unlink()


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


print("== ffprobe ==", flush=True)
p = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(FINAL)])
info = json.loads(p.stdout)
for s in info["streams"]:
    keys = ["codec_type", "codec_name", "profile", "width", "height", "pix_fmt", "r_frame_rate", "avg_frame_rate", "nb_frames", "duration", "bit_rate", "sample_rate", "channels"]
    print({k: s.get(k) for k in keys if k in s}, flush=True)
fmt = info["format"]
print("FORMAT:", {k: fmt.get(k) for k in ["format_name", "duration", "size", "bit_rate", "nb_streams"]}, flush=True)
streams = info["streams"]
kinds = [s["codec_type"] for s in streams]
print("AUDIO_STREAMS=", kinds.count("audio"), "VIDEO_STREAMS=", kinds.count("video"), flush=True)

print("== decode toàn bộ ==", flush=True)
d = run(["ffmpeg", "-v", "error", "-i", str(FINAL), "-f", "null", "-"])
print("decode rc=", d.returncode, "| stderr:", (d.stderr.strip() or "(rỗng)")[:500], flush=True)

print("== trích frame giữa từng phân đoạn ==", flush=True)
tl = json.loads((WORK / "video_timeline.json").read_text(encoding="utf-8"))
groups = []
for seg in tl:
    if seg["note"].startswith("live: timelapse"):
        if groups and groups[-1]["note"] == "live: timelapse":
            groups[-1]["duration_s"] += seg["duration_s"]
        else:
            groups.append({"note": "live: timelapse", "duration_s": seg["duration_s"]})
    else:
        groups.append({"note": seg["note"], "duration_s": seg["duration_s"]})
t = 0.0
rows = []
for i, g in enumerate(groups):
    start, end = t, t + g["duration_s"]
    mid = (start + end) / 2
    name = re.sub(r"[^a-z0-9]+", "_", g["note"].lower()).strip("_")
    out = QA / f"{i:02d}_{name}.png"
    r = run(["ffmpeg", "-y", "-v", "error", "-ss", f"{mid:.3f}", "-i", str(FINAL), "-frames:v", "1", str(out)])
    rows.append({"idx": i, "note": g["note"], "start_s": round(start, 2), "end_s": round(end, 2), "mid_s": round(mid, 2), "frame": out.name, "ok": r.returncode == 0 and out.exists()})
    print(f"{i:02d} {start:7.2f}–{end:7.2f}s  mid={mid:7.2f}  {g['note']:<28} -> {out.name} {'OK' if rows[-1]['ok'] else 'FAIL'}", flush=True)
    t = end
print("TOTAL_DURATION_FROM_TIMELINE=", round(t, 2), flush=True)

h = sha256(FINAL)
print("SHA256_MP4=", h, flush=True)
print("SIZE_BYTES=", FINAL.stat().st_size, flush=True)
(QA / "qa_report.json").write_text(json.dumps({
    "file": str(FINAL), "sha256": h, "size_bytes": FINAL.stat().st_size,
    "ffprobe_streams": streams, "format": fmt, "decode_rc": d.returncode,
    "decode_stderr": d.stderr.strip(), "timeline_frames": rows, "timeline_total_s": round(t, 2),
}, ensure_ascii=False, indent=2), encoding="utf-8")
print("QA report ->", QA / "qa_report.json", flush=True)
