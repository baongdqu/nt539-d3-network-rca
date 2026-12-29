"""Mã hoá lại video từ concat_list.txt hiện có với -t 287.81s (cắt phần đuôi dư 14s),
rồi chạy QA và tạo lại manifest/README."""
import json
import subprocess
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parent
FINAL = WORK.parent / "final" / "NT539_D3_live_demo_6arch_app_1080p.mp4"
total = round(sum(s["duration_s"] for s in json.loads((WORK / "video_timeline.json").read_text(encoding="utf-8"))), 3)
print("PLAN_TOTAL=", total, flush=True)

cmd = [
    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
    "-f", "concat", "-safe", "0", "-i", str(WORK / "concat_list.txt"),
    "-vf", "fps=30,format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an",
    "-t", f"{total:.3f}",
    str(FINAL),
]
r = subprocess.run(cmd, capture_output=True, text=True)
print("ffmpeg rc=", r.returncode, r.stderr[-1200:], flush=True)
if r.returncode != 0:
    sys.exit(r.returncode)
p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=nb_frames,duration", "-of", "json", str(FINAL)], capture_output=True, text=True)
print("FINAL_FFPROBE=", p.stdout.strip(), flush=True)

for script in ["qa_video.py", "build_manifest.py"]:
    r2 = subprocess.run([sys.executable, "-u", "-X", "utf8", str(WORK / script)], capture_output=True, text=True)
    print(f"=== {script} rc={r2.returncode} ===", flush=True)
    print(r2.stdout[-5000:], flush=True)
    if r2.stderr.strip():
        print("[stderr]", r2.stderr[-1000:], flush=True)
