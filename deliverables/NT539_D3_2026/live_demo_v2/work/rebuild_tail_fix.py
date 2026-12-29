"""Vá dòng lặp cuối của concat_list.txt (thêm duration nhỏ tường minh) rồi mã hoá lại video.

Lý do: ở bản trước, dòng `file '<S10>'` lặp lại cuối cùng không có duration đã kế thừa
duration 14s của dòng trước, khiến video dài 301.8s thay vì 287.8s.
"""
import json
import subprocess
from pathlib import Path

WORK = Path(__file__).resolve().parent
FINAL = WORK.parent / "final" / "NT539_D3_live_demo_6arch_app_1080p.mp4"
LIST = WORK / "concat_list.txt"

lines = LIST.read_text(encoding="utf-8").splitlines()
# Bỏ dòng `duration 0.0334` cũ (nếu có) và dòng `file` lặp cuối, rồi dựng lại đuôi chuẩn
while lines and (lines[-1].startswith("duration ") or lines[-1].startswith("file ")):
    last_line = lines.pop()
    if last_line.startswith("file "):
        last_file_line = last_line
        break
# đuôi gốc: dòng cuối trước khi pop là `duration <d>` của ảnh cuối -> giữ nguyên
lines.append(last_file_line)
lines.append("duration 0.0334")
LIST.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("Patched concat_list tail:", lines[-3:], flush=True)

cmd = [
    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
    "-f", "concat", "-safe", "0", "-i", str(LIST),
    "-vf", "fps=30,format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an",
    str(FINAL),
]
r = subprocess.run(cmd, capture_output=True, text=True)
print("ffmpeg rc=", r.returncode, r.stderr[-1500:], flush=True)
if r.returncode != 0:
    raise SystemExit(r.returncode)
p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "json", str(FINAL)], capture_output=True, text=True)
print("FINAL_FFPROBE=", p.stdout.strip(), flush=True)
