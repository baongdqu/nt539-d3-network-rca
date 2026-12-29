"""Lồng tiếng (voice-over) giọng B — Edge Neural Nam Minh cho video demo.

- Sinh TTS từng phân đoạn theo đúng 25 slot của video (video_timeline.json).
- Tự canh tốc độ: nếu câu dài hơn slot thì tăng rate (đồng nhất toàn bộ, hoặc riêng câu quá dài).
- Trộn track 48 kHz dài 287,8 s, chuẩn hoá -16 LUFS, mux vào video (video stream copy).
"""
import asyncio
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import edge_tts

WORK = Path(__file__).resolve().parent
FINAL_DIR = WORK.parent / "final"
VO_DIR = WORK / "voiceover"
TTS_DIR = VO_DIR / "tts"
TMP_DIR = VO_DIR / "tmp"
for d in (VO_DIR, TTS_DIR, TMP_DIR):
    d.mkdir(parents=True, exist_ok=True)

VIDEO = FINAL_DIR / "NT539_D3_live_demo_6arch_app_1080p.mp4"
OUT = FINAL_DIR / "NT539_D3_live_demo_6arch_app_1080p_voice.mp4"
MIX_WAV = VO_DIR / "voiceover_mix.wav"
MIX_RAW = VO_DIR / "voiceover_mix_raw.wav"

VOICE = "vi-VN-NamMinhNeural"
PITCH = "-2Hz"
SR = 48000
LEAD = 0.30          # giây: câu bắt đầu sau đầu slot
MIN_MARGIN = 0.20    # giây: đệm tối thiểu trước cuối slot
TARGET_LUFS = -16.0
MAX_TRUE_PEAK_DB = -1.5

TEXTS = {
    "slide S0": "Sáu kiến trúc AI Agent cùng chẩn đoán gốc lỗi mạng thật, trên ca lỗi OSPF-06.",
    "slide S1": "Ca lỗi OSPF-06: trên router R4 thật, mạng 10.46 bị đặt nhầm vào vùng OSPF số một, thay vì vùng số không như R6. Láng giềng OSPF không hình thành, tuyến chính tới H2 đứt. Tuyến backup R5 tới R6 đang bảo trì.",
    "slide S2": "AI nhận một alert duy nhất, bảy công cụ chỉ đọc như ping, traceroute, xem bảng định tuyến và cấu hình đang chạy, cùng một hợp đồng đầu ra sáu trường. Khác biệt chỉ là cách tổ chức suy luận.",
    "slide S3": "Sáu kiến trúc: One-Shot đọc thẳng toàn bộ dump; Single-Agent gọi công cụ theo vòng lặp; V1 điều phối Planner, Investigator, Verifier; V2 tách lập bằng chứng; V3 ghép ba chuyên gia song song; V4 Relay chuyền tiếp giữa các vai trò.",
    "slide S4": "Nhìn vào tool trace thật: One-Shot không gọi công cụ nào. Single-Agent gọi mười một lần, tới tận R6. V4 Relay gọi mười lần, khéo léo đối chiếu cấu hình OSPF của R4 và R6 để chốt đúng nguyên nhân.",
    "slide S5": "Phần tiếp theo là giao diện app chạy thật trên web. Đây là ảnh chụp màn hình thật, kèm timelapse phần chờ.",
    "live: title card": "Chạy thật trên web: tiêm lỗi OSPF-06 và chẩn đoán bằng agent.",
    "live: Full40 top": "Tab Full40: bốn trăm tám mươi ô đã khóa.",
    "live: Full40 benchmark": "Sáu hệ, bốn mươi ca, hai mô hình.",
    "live: Live tab": "Chuyển sang tab Live Lab Experiment.",
    "live: select open": "Mở danh sách chọn ca.",
    "live: selected": "Chọn OSPF-06, Gemini Flash-Lite.",
    "live: before click": "Alert đã hiện, sẵn sàng chạy.",
    "live: running": "Bấm Inject Fault. Lab thật bắt đầu gieo lỗi.",
    "live: timelapse": "App gieo lỗi thật, gọi công cụ vào mười hai container rồi tự revert lab. Phần chờ một trăm bốn mươi hai giây được tua nhanh gấp mười.",
    "live: results top": "Ground truth là R4, lỗi OSPF, sai vùng. Cả hai kiến trúc đều trượt strict joint.",
    "live: results metrics": "Single-Agent đúng R4 nhưng sai bản chất lỗi. V1 đoán thành link vật lý ở R6. Token và độ trễ giữ nguyên trạng.",
    "live: results detail": "Phần giải thích và khuyến nghị do mô hình tự sinh.",
    "live: trace": "Và đây là nhật ký điều phối của Multi-Agent.",
    "live: honest note": "Lượt web này khác lượt CLI: đó là biến thiên của mô hình ngôn ngữ, không phải lỗi hiển thị.",
    "slide S6": "Ở lượt chạy CLI, V4 Relay trả về đúng R4, đúng OSPF Error, sai vùng. Đây là JSON thật: giải thích nguyên nhân, bằng chứng gồm lệnh show ip ospf neighbor, và khuyến nghị đổi area một về area không.",
    "slide S7": "Tổng hợp sáu kiến trúc trên cùng ca OSPF-06: bốn kiến trúc đạt strict joint là Single-Agent, V1, V3 và V4. One-Shot và V2 chưa đạt. Mỗi kết quả là một lần gọi mô hình thật.",
    "slide S8": "Bốn trăm tám mươi ô benchmark đã khóa. V4 Relay dẫn đầu: bảy mươi phần trăm trên Gemini, ba mươi lăm trên Nano. Nhưng không so sánh nào sống sót hiệu chỉnh Holm hay Bonferroni. Đây chỉ là tín hiệu khám phá, không kết luận nhân quả.",
    "slide S9": "Về tài nguyên: One-Shot rẻ và nhanh nhưng không đáng tin; V4 Relay tốn token nhất. Chi phí chỉ là ước tính từ usage metadata, không phải hóa đơn. Video không chạy lại mô hình cho benchmark.",
    "slide S10": "Điều minh chứng được: một ca lỗi thật, lab thật, sáu kiến trúc thật. Điều không nên suy rộng: chỉ một ca, và tín hiệu benchmark chưa đủ mạnh.",
}
# Nếu probe đã chọn được cách diễn đạt cho slot 11 (tts_probe_11.py), dùng đúng câu đó để meta khớp
_chosen = VO_DIR / "chosen_11.json"
if _chosen.exists():
    try:
        TEXTS["live: selected"] = json.loads(_chosen.read_text(encoding="utf-8"))["text"]
    except Exception:  # noqa: BLE001
        pass
_fb = VO_DIR / "fallback_11.json"
if _fb.exists() and not _chosen.exists():
    try:
        TEXTS["live: selected"] = json.loads(_fb.read_text(encoding="utf-8"))["text"]
    except Exception:  # noqa: BLE001
        pass


def load_slots():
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
    t = 0.0
    slots = []
    for i, g in enumerate(groups):
        slots.append({"idx": i, "note": g["note"], "start": round(t, 3), "dur": round(g["duration_s"], 3), "end": round(t + g["duration_s"], 3)})
        t += g["duration_s"]
    return slots


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def ffprobe_dur(path: Path) -> float:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    out = (r.stdout or "").strip()
    if not out:
        raise RuntimeError(f"ffprobe không đọc được duration của {path} (size={path.stat().st_size if path.exists() else 0})")
    return float(out)


def probe_or_none(path: Path):
    try:
        r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
        out = (r.stdout or "").strip()
        return float(out) if out else None
    except Exception:  # noqa: BLE001
        return None


def mp3_path(idx: int) -> Path:
    return TTS_DIR / f"{idx:02d}.mp3"


def meta_path(idx: int) -> Path:
    return TTS_DIR / f"{idx:02d}.json"


async def synth(text: str, out: Path, rate_pct: int) -> None:
    rate = f"{rate_pct:+d}%"
    last = None
    for attempt in range(8):
        tmp = out.with_name(out.stem + f".try{attempt}.mp3")
        try:
            if tmp.exists():
                tmp.unlink()
            comm = edge_tts.Communicate(text, VOICE, rate=rate, pitch=PITCH)
            await comm.save(str(tmp))
            d = probe_or_none(tmp) if (tmp.exists() and tmp.stat().st_size > 5000) else None
            if d is not None and d > 0.5:
                os.replace(tmp, out)
                return
            last = f"audio rỗng/không hợp lệ (size={tmp.stat().st_size if tmp.exists() else 0})"
        except Exception as exc:  # noqa: BLE001
            last = f"{type(exc).__name__}: {exc}"
        try:
            if tmp.exists():
                tmp.unlink()
        except Exception:  # noqa: BLE001
            pass
        # giãn cách tăng dần: 2.5, 5.5, 8, 10, 12, 14, 16, 18 giây (dịch vụ Edge giới hạn tần suất / đóng kết nối tạm thời)
        await asyncio.sleep(2.5 * (attempt + 1) + 0.5 * attempt)
    raise RuntimeError(f"TTS failed [{rate}]: {last}")


def decode_pcm(path: Path) -> np.ndarray:
    tmp = TMP_DIR / (path.stem + ".48k.wav")
    r = run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(tmp)])
    if r.returncode != 0:
        raise RuntimeError(f"decode {path}: {r.stderr[-300:]}")
    data, sr = sf.read(str(tmp), dtype="float32")
    assert sr == SR and data.ndim == 1
    return data


async def main():
    slots = load_slots()
    total = round(sum(s["dur"] for s in slots), 3)
    print(f"slots={len(slots)} total={total}s voice={VOICE} pitch={PITCH}", flush=True)
    missing = [s["note"] for s in slots if s["note"] not in TEXTS]
    if missing:
        raise SystemExit(f"Missing TEXTS for: {missing}")

    rate = {s["idx"]: 0 for s in slots}
    lead_override = {}
    if _fb.exists() and not _chosen.exists():
        try:
            _fbj = json.loads(_fb.read_text(encoding="utf-8"))
            rate[11] = int(_fbj.get("rate_pct", 32))
            lead_override[11] = float(_fbj.get("lead_s", LEAD))
        except Exception:  # noqa: BLE001
            pass
    def lead_for(idx: int) -> float:
        return lead_override.get(idx, LEAD)
    dur = {}

    # backfill sidecar cho các file đã sinh ở lần chạy trước (đều ở rate +0%)
    for s in slots:
        mp3, meta = mp3_path(s["idx"]), meta_path(s["idx"])
        if mp3.exists() and not meta.exists():
            text_sha = hashlib.sha1(TEXTS[s["note"]].encode("utf-8")).hexdigest()[:12]
            meta.write_text(json.dumps({"rate": "+0%", "text_sha": text_sha, "voice": VOICE, "pitch": PITCH, "note": s["note"], "backfilled": True}, ensure_ascii=False), encoding="utf-8")

    async def synth_one(s) -> None:
        mp3, meta = mp3_path(s["idx"]), meta_path(s["idx"])
        rate_s = f"{rate[s['idx']]:+d}%"
        text_sha = hashlib.sha1(TEXTS[s["note"]].encode("utf-8")).hexdigest()[:12]
        reused = False
        if mp3.exists() and meta.exists():
            try:
                m = json.loads(meta.read_text(encoding="utf-8"))
                d_old = probe_or_none(mp3)
                if m.get("rate") == rate_s and m.get("text_sha") == text_sha and d_old is not None and d_old > 0.5:
                    reused = True
            except Exception:  # noqa: BLE001
                reused = False
        if not reused:
            await synth(TEXTS[s["note"]], mp3, rate[s["idx"]])
            meta.write_text(json.dumps({"rate": rate_s, "text_sha": text_sha, "voice": VOICE, "pitch": PITCH, "note": s["note"]}, ensure_ascii=False), encoding="utf-8")
            await asyncio.sleep(1.5)  # giãn cách giữa các lời gọi để tránh bị Edge ngắt kết nối
        dur[s["idx"]] = ffprobe_dur(mp3)
        print(f"  {'reuse' if reused else 'synth'} {s['idx']:02d} rate={rate[s['idx']]:+d}% dur={dur[s['idx']]:6.2f}s slot={s['dur']:5.2f}s  {s['note']}", flush=True)

    async def synth_all():
        for s in slots:
            await synth_one(s)

    print("== vòng 1: rate +0% ==", flush=True)
    await synth_all()

    # vòng 2: câu nào vượt slot -> tăng rate riêng câu đó theo bước +4% (giữ nguyên các câu đã khít)
    for s in slots:
        lim = s["dur"] - lead_for(s["idx"]) - MIN_MARGIN
        tries = 0
        while dur[s["idx"]] > lim and tries < 10:
            rate[s["idx"]] += 4
            tries += 1
            await synth_one(s)
        if dur[s["idx"]] > lim:
            raise SystemExit(f"KHÔNG KHÍT SLOT: {s['idx']} {s['note']} dur={dur[s['idx']]:.2f} lim={lim:.2f} rate={rate[s['idx']]} — cần rút gọn lời")

    print("== trộn track ==", flush=True)
    n_total = int(round(287.8 * SR))
    mix = np.zeros(n_total, dtype=np.float32)
    segs = []
    for s in slots:
        i = s["idx"]
        data = decode_pcm(mp3_path(i))
        # fade 12 ms đầu/cuối để tránh click
        f = min(int(0.012 * SR), len(data) // 4)
        if f > 0:
            ramp = np.linspace(0.0, 1.0, f, dtype=np.float32)
            data[:f] *= ramp
            data[-f:] *= ramp[::-1]
        start = s["start"] + lead_for(i)
        s0 = int(round(start * SR))
        s1 = min(s0 + len(data), n_total)
        piece = data[: s1 - s0]
        # nếu chồng nhau (không được phép) thì báo lỗi
        if np.any(mix[s0:s1] != 0):
            raise SystemExit(f"OVERLAP at segment {i} ({s['note']}) start={start:.2f}")
        mix[s0:s1] = piece
        t_dur = round(len(data) / SR, 3)
        end = round(start + t_dur, 3)
        margin = round(s["end"] - end, 3)
        segs.append({
            "idx": i, "note": s["note"], "slot_start": s["start"], "slot_end": s["end"], "slot_dur": s["dur"],
            "text": TEXTS[s["note"]], "voice": VOICE, "pitch": PITCH, "rate_pct": rate[i],
            "tts_file": str(mp3_path(i).relative_to(WORK)).replace("\\", "/"),
            "tts_dur": t_dur, "start_s": round(start, 3), "end_s": end, "margin_s": margin,
        })
        print(f"  mix {i:02d} {start:7.2f} → {end:7.2f} (slot {s['start']:6.1f}–{s['end']:6.1f}) margin={margin:5.2f}s rate={rate[i]:+d}%  {s['note']}", flush=True)

    # ghi raw, đo loudness, áp gain tuyến tính tới -16 LUFS, giới hạn peak -1.5 dBFS
    sf.write(str(MIX_RAW), mix, SR, subtype="FLOAT")
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(MIX_RAW), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise SystemExit("loudnorm measure failed:\n" + r.stderr[-1500:])
    lm = json.loads(m.group(0))
    in_i = float(lm["input_i"]); in_tp = float(lm["input_tp"]); in_lra = float(lm["input_lra"])
    gain_db = TARGET_LUFS - in_i
    peak_db = 20.0 * np.log10(max(1e-9, float(np.max(np.abs(mix)))))
    peak_after = peak_db + gain_db
    if peak_after > MAX_TRUE_PEAK_DB:
        gain_db = MAX_TRUE_PEAK_DB - peak_db
    out = np.clip(mix * (10.0 ** (gain_db / 20.0)), -1.0, 1.0)
    sf.write(str(MIX_WAV), out, SR, subtype="PCM_16")
    peak_out_db = 20.0 * np.log10(max(1e-9, float(np.max(np.abs(out)))))
    print(f"loudness in: I={in_i} LUFS TP={in_tp} dBTP LRA={in_lra} | gain={gain_db:+.2f} dB | out peak={peak_out_db:.2f} dBFS", flush=True)

    # lưu kịch bản
    script = {
        "voice": VOICE, "voice_label": "B · Nam, trầm ấm / tin tức — Edge Neural Nam Minh",
        "pitch": PITCH, "sample_rate": SR, "lead_s": LEAD, "min_margin_s": MIN_MARGIN,
        "total_s": total, "mix_lufs_target": TARGET_LUFS,
        "loudness": {"input_i_lufs": in_i, "input_tp_dbtp": in_tp, "input_lra": in_lra, "applied_gain_db": round(gain_db, 2), "out_peak_dbfs": round(float(peak_out_db), 2)},
        "segments": segs,
    }
    (VO_DIR / "narration_script.json").write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")
    print("WORST margin:", min(x["margin_s"] for x in segs), "| max rate:", max(x["rate_pct"] for x in segs), flush=True)

    # mux
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(VIDEO), "-i", str(MIX_WAV),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", "287.800", "-movflags", "+faststart",
        "-metadata", "title=NT539 D3 — 6 kien truc AI Agent RCA (long tieng, giong B Nam Minh)",
        str(OUT),
    ]
    r = run(cmd)
    if r.returncode != 0:
        raise SystemExit("MUX FAILED:\n" + r.stderr[-1500:])
    print("MUX OK ->", OUT, OUT.stat().st_size, "bytes", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
