"""QA bản video lồng tiếng: ffprobe, MD5 luồng video (phải y hệt bản gốc), kiểm tra track audio
theo từng slot (có tiếng đúng chỗ, không tràn/chồng slot, khoảng lặng sạch)."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

WORK = Path(__file__).resolve().parent
VO_DIR = WORK / "voiceover"
FINAL_DIR = WORK.parent / "final"
ORIG = FINAL_DIR / "NT539_D3_live_demo_6arch_app_1080p.mp4"
VOICE = FINAL_DIR / "NT539_D3_live_demo_6arch_app_1080p_voice.mp4"
SR = 48000
TMP = VO_DIR / "tmp" / "qa_audio.wav"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def ffprobe(path: Path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    return json.loads(r.stdout)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def video_md5(path: Path) -> str:
    r = run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "md5", "-"])
    out = (r.stdout or "") + (r.stderr or "")
    for line in out.splitlines():
        if "MD5=" in line:
            return line.strip()
    return "ERR:" + out[-200:]


def db(x: float) -> float:
    return float(20.0 * np.log10(max(1e-12, x)))


checks = {}
fails = []

print("== ffprobe bản lồng tiếng ==", flush=True)
info = ffprobe(VOICE)
streams = info["streams"]
fmt = info["format"]
for s in streams:
    keys = ["codec_type", "codec_name", "profile", "width", "height", "pix_fmt", "r_frame_rate", "avg_frame_rate", "nb_frames", "duration", "bit_rate", "sample_rate", "channels", "channel_layout"]
    print({k: s.get(k) for k in keys if k in s}, flush=True)
print("FORMAT:", {k: fmt.get(k) for k in ["format_name", "duration", "size", "bit_rate", "nb_streams"]}, flush=True)

vstreams = [s for s in streams if s["codec_type"] == "video"]
astreams = [s for s in streams if s["codec_type"] == "audio"]
checks["one_video_stream"] = len(vstreams) == 1
checks["one_audio_stream"] = len(astreams) == 1
if not vstreams or not astreams:
    fails.append("missing video/audio stream")
    v = vstreams[0] if vstreams else {}
    a = astreams[0] if astreams else {}
else:
    v, a = vstreams[0], astreams[0]

checks["video_1920x1080_30_h264_yuv420p"] = bool(v) and v.get("codec_name") == "h264" and v.get("width") == 1920 and v.get("height") == 1080 and v.get("r_frame_rate") == "30/1" and v.get("pix_fmt") == "yuv420p"
checks["video_nb_frames_8634"] = bool(v) and str(v.get("nb_frames")) == "8634"
checks["audio_aac_48k"] = bool(a) and a.get("codec_name") == "aac" and int(a.get("sample_rate", 0)) == 48000
checks["format_duration_287.8"] = abs(float(fmt.get("duration", 0)) - 287.8) <= 0.12
checks["audio_duration_matches_video"] = bool(a) and abs(float(a.get("duration", 0)) - 287.8) <= 0.15

md5_orig = video_md5(ORIG)
md5_voice = video_md5(VOICE)
checks["video_bitstream_identical_to_original"] = md5_orig == md5_voice

print("== decode audio ==", flush=True)
r = run(["ffmpeg", "-y", "-v", "error", "-i", str(VOICE), "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(TMP)])
if r.returncode != 0:
    fails.append("cannot decode audio: " + r.stderr[-300:])
    pcm = np.zeros(1, dtype=np.float32)
else:
    pcm, sr = sf.read(str(TMP), dtype="float32")
audio_dur = round(len(pcm) / SR, 3)
overall_rms = db(float(np.sqrt(np.mean(pcm ** 2))))
overall_peak = db(float(np.max(np.abs(pcm))))
print(f"decoded: {audio_dur}s rms={overall_rms:.2f} dBFS peak={overall_peak:.2f} dBFS", flush=True)
checks["audio_overall_rms_reasonable"] = -35.0 < overall_rms < -8.0
checks["audio_peak_below_-0.5dbfs"] = overall_peak < -0.5

print("== kiểm tra từng slot lời đọc ==", flush=True)
script = json.loads((VO_DIR / "narration_script.json").read_text(encoding="utf-8"))
segs = script["segments"]
rows = []
overlap = False
prev_end = -1.0
for i, s in enumerate(segs):
    st, en, slot_end = float(s["start_s"]), float(s["end_s"]), float(s["slot_end"])
    seg_pcm = pcm[int(st * SR): int(en * SR)]
    seg_rms = db(float(np.sqrt(np.mean(seg_pcm ** 2)))) if len(seg_pcm) else -999.0
    seg_peak = db(float(np.max(np.abs(seg_pcm)))) if len(seg_pcm) else -999.0
    # khoảng lặng TRƯỚC câu này (từ hết câu trước tới đầu câu này)
    gap_start = prev_end if prev_end > 0 else 0.0
    gap_end = st - 0.06
    if gap_end - gap_start > 0.10:
        gap = pcm[int(gap_start * SR): int(gap_end * SR)]
        gap_peak = db(float(np.max(np.abs(gap)))) if len(gap) else -999.0
    else:
        gap_peak = None
    overlaps_prev = prev_end > st + 0.001
    if overlaps_prev:
        overlap = True
    row = {
        "idx": s["idx"], "note": s["note"], "slot": [s["slot_start"], s["slot_end"]],
        "narration": [st, en], "tts_dur": s["tts_dur"], "rate_pct": s["rate_pct"],
        "margin_s": round(slot_end - en, 3), "rms_dbfs": round(seg_rms, 2), "peak_dbfs": round(seg_peak, 2),
        "gap_before_peak_dbfs": None if gap_peak is None else round(gap_peak, 2),
        "overlaps_prev": overlaps_prev, "inside_slot": en <= slot_end,
    }
    rows.append(row)
    flag = "OK" if (seg_rms > -45 and en <= slot_end and not overlaps_prev) else "CHECK"
    print(f"{s['idx']:02d} slot {s['slot_start']:6.1f}–{s['slot_end']:6.1f} | nói {st:7.2f}→{en:7.2f} | đệm {slot_end - en:5.2f}s | rms {seg_rms:6.1f} dB | gap {'' if gap_peak is None else f'{gap_peak:6.1f}'} | {flag} {s['note']}", flush=True)
    prev_end = en

min_margin = min(float(s["margin_s"]) for s in segs)
min_rms = min(r["rms_dbfs"] for r in rows)
gap_vals = [r["gap_before_peak_dbfs"] for r in rows if r["gap_before_peak_dbfs"] is not None]
max_gap_peak = max(gap_vals) if gap_vals else None
checks["no_overlap"] = not overlap
checks["all_narrations_end_before_slot_end"] = all(r["inside_slot"] for r in rows)
checks["min_margin_ge_0.15s"] = min_margin >= 0.15
checks["all_segments_have_voice"] = min_rms > -45.0
checks["gaps_clean_below_-55dbfs"] = (max_gap_peak is None) or (max_gap_peak < -55.0)

for k, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + k, flush=True)
    if not ok:
        fails.append(k)

report = {
    "file": str(VOICE), "sha256": sha256(VOICE), "size_bytes": VOICE.stat().st_size,
    "original": str(ORIG), "original_video_md5": md5_orig, "voice_video_md5": md5_voice,
    "ffprobe_format": fmt,
    "ffprobe_video": {k: v.get(k) for k in ["codec_name", "profile", "width", "height", "pix_fmt", "r_frame_rate", "avg_frame_rate", "nb_frames", "duration", "bit_rate"]},
    "ffprobe_audio": {k: a.get(k) for k in ["codec_name", "profile", "sample_rate", "channels", "channel_layout", "bit_rate", "duration"]},
    "decoded_audio_duration_s": audio_dur, "decoded_audio_rms_dbfs": round(overall_rms, 2), "decoded_audio_peak_dbfs": round(overall_peak, 2),
    "narration": {k: script[k] for k in ["voice", "voice_label", "pitch", "lead_s", "min_margin_s", "total_s", "mix_lufs_target", "loudness"]},
    "min_margin_s": min_margin, "min_segment_rms_dbfs": min_rms, "max_gap_peak_dbfs": max_gap_peak,
    "checks": checks, "fails": fails, "segments": rows,
}
(VO_DIR / "qa_voice_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("SHA256_VOICE=", report["sha256"], flush=True)
print("QA report ->", VO_DIR / "qa_voice_report.json", flush=True)
sys.exit(0 if not fails else 2)
