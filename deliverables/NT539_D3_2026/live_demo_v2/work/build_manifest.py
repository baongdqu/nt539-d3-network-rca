"""Tạo manifest.json + README.md trong final/ từ dữ liệu thật (hash, timeline, qa)."""
import hashlib
import json
import time
from pathlib import Path

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[3]  # workspace root
FINAL_DIR = WORK.parent / "final"
VIDEO = FINAL_DIR / "NT539_D3_live_demo_6arch_app_1080p.mp4"
VOICE_MP4 = FINAL_DIR / "NT539_D3_live_demo_6arch_app_1080p_voice.mp4"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fsize(n: int) -> str:
    return f"{n/1024/1024:.2f} MB" if n >= 1 << 20 else f"{n/1024:.1f} KB"


def mmss(t: float) -> str:
    return f"{int(t)//60:02d}:{int(t)%60:02d}"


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

DESC = {
    "slide S0": "Slide 00 · Tiêu đề: 6 kiến trúc AI Agent chẩn đoán gốc lỗi mạng thật",
    "slide S1": "Slide 01 · Kịch bản & lỗi thật OSPF-06 (R4 cấu hình sai OSPF area)",
    "slide S2": "Slide 02 · Input cho AI: alert, 7 read-only tool, contract 6 trường",
    "slide S3": "Slide 03 · Sáu kiến trúc & luồng chạy (One-Shot → V4 Relay)",
    "slide S4": "Slide 04 · Luồng chạy thực tế — tool trace thật từ live_6arch_results.json",
    "slide S5": "Slide 05 · Giới thiệu đoạn demo giao diện app.py chạy live",
    "live: title card": "LIVE · Thẻ tiêu đề đoạn demo app.py trên web",
    "live: Full40 top": "LIVE · Ảnh chụp tab Full40 (480 ô đã khóa)",
    "live: Full40 benchmark": "LIVE · Ảnh chụp phần benchmark & tài nguyên tab Full40",
    "live: Live tab": "LIVE · Ảnh chụp tab Live Lab Experiment",
    "live: select open": "LIVE · Mở danh sách kịch bản, chọn OSPF-06",
    "live: selected": "LIVE · Đã chọn OSPF-06 + google/gemini-3.5-flash-lite + đủ 6 kiến trúc (One-Shot → V4 Relay)",
    "live: before click": "LIVE · Alert ca OSPF-06, sẵn sàng bấm chạy",
    "live: running": "LIVE · Vừa bấm Inject Fault & Run Live Diagnosis",
    "live: timelapse": "LIVE · Timelapse 235 ảnh JPEG thật của phần chờ ~443 giây (tua ~28×)",
    "live: results top": "LIVE · Kết quả thật lượt này: Ground Truth + cặp đầu tiên (Single-Agent vs V4 Relay)",
    "live: results pair1": "LIVE · Cặp 1/3: Single-Agent ReAct (FAIL) vs Multi-Agent V4 Relay (PASS)",
    "live: results pair2": "LIVE · Cặp 2/3: One-Shot Full Dump (FAIL) vs Multi-Agent V1 LangGraph (PASS)",
    "live: results pair3": "LIVE · Cặp 3/3: Multi-Agent V2 (PASS) vs Multi-Agent V3 Parallel Panel (FAIL)",
    "live: trace": "LIVE · Multi-Agent Coordination Trace (V4 Relay: Surveyor → Analyst → Red-Team)",
    "live: honest note": "GHI CHÚ · Hai lượt gọi độc lập: kết quả web (3/6 PASS) vs CLI (4/6 PASS), báo cáo trung thực",
    "slide S6": "Slide 06 · Output AI trả về trên lượt live CLI (JSON V4 Relay đúng strict)",
    "slide S7": "Slide 07 · Tổng hợp chạy live 6 kiến trúc (bảng thật, 4/6 strict PASS)",
    "slide S8": "Slide 08 · Benchmark full40: 6 × 40 × 2 model = 480 ô đã khóa",
    "slide S9": "Slide 09 · Tài nguyên & kiểm toán đầu ra",
    "slide S10": "Slide 10 · Kết luận & phạm vi (0/10 so sánh sống sót hiệu chỉnh Holm/Bonferroni)",
}

t = 0.0
rows = []
for g in groups:
    start, end = t, t + g["duration_s"]
    rows.append({"start": round(start, 2), "end": round(end, 2), "duration_s": round(g["duration_s"], 2), "note": g["note"], "desc": DESC.get(g["note"], g["note"])})
    t = end
total = t

qa_path = WORK / "qa" / "qa_report.json"
qa = json.loads(qa_path.read_text(encoding="utf-8")) if qa_path.exists() else None

key_files = [
    VIDEO,
    VOICE_MP4,
    FINAL_DIR / "VOICEOVER_PLAN.md",
    WORK / "voiceover" / "narration_script.json",
    WORK / "voiceover" / "voiceover_mix.wav",
    WORK / "voiceover" / "qa_voice_report.json",
    WORK / "build_voiceover.py",
    WORK / "qa_voiceover.py",
    WORK / "tts_voice_samples.py",
    WORK / "voiceover_plan.py",
    WORK / "voice_samples" / "00_nghe_thu_tat_ca_giong.mp3",
    WORK / "live_6arch_results.json",
    WORK / "live_6arch_terminal.log",
    ROOT / "results" / "arch_compare" / "full40_six_systems_v1.jsonl",
    WORK / "shots" / "app_run_text.txt",
    WORK / "shots" / "app_run_page.html",
    WORK / "shots" / "timeline.json",
    WORK / "run1_ok" / "shots" / "app_run_text.txt",
    WORK / "slides" / "slides_meta.json",
    WORK / "build_slides.py",
    WORK / "record_app_live.py",
    WORK / "build_video.py",
    WORK / "qa_video.py",
    WORK / "qa" / "qa_report.json",
]
files_info = []
for f in key_files:
    if f.exists():
        files_info.append({"path": str(f.relative_to(ROOT)).replace("\\", "/"), "size_bytes": f.stat().st_size, "sha256": sha256(f)})
    else:
        files_info.append({"path": str(f.relative_to(ROOT)).replace("\\", "/"), "missing": True})

manifest = {
    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    "final_video": str(VIDEO.relative_to(ROOT)).replace("\\", "/"),
    "duration_s": round(total, 2),
    "specs": qa["format"] if qa else {},
    "video_stream": next(({k: v for k, v in s.items() if k in ("codec_name", "profile", "width", "height", "pix_fmt", "r_frame_rate", "avg_frame_rate", "nb_frames", "duration")} for s in qa["ffprobe_streams"] if s["codec_type"] == "video"), {}) if qa else {},
    "audio_streams": sum(1 for s in qa["ffprobe_streams"] if s["codec_type"] == "audio") if qa else None,
    "timeline": rows,
    "files": files_info,
}
(FINAL_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

# ── README ──────────────────────────────────────────────────────────────────
spec = manifest["specs"]
vs = manifest["video_stream"]
sha_video = next(f["sha256"] for f in files_info if f["path"].endswith(".mp4"))
md = []
md.append("# Video demo — 6 kiến trúc RCA trên ca lỗi thật OSPF-06 + giao diện app.py chạy live\n")
md.append(f"- **Tệp video:** `{VIDEO.name}` ({fsize(VIDEO.stat().st_size)})")
md.append(f"- **Thời lượng:** {mmss(total)} ({total:.1f} giây; ffprobe đo được {spec.get('duration','?')}s) · **Độ phân giải:** {vs.get('width')}×{vs.get('height')} · **FPS:** 30 · **Codec:** H.264 {vs.get('profile','')} · **Pixel format:** {vs.get('pix_fmt')}")
md.append(f"- **Âm thanh:** không có (audio streams = {manifest['audio_streams']}) — video **không thuyết minh**, chỉ có phụ đề/chú thích chữ tiếng Việt (overlay) và chữ sẵn có trên giao diện app")
md.append(f"- **SHA-256:** `{sha_video}`")
md.append("- **Ngày dựng:** 29/12/2026 (múi giờ Asia/Saigon)\n")
md.append("## 1. Mạch nội dung & mốc thời gian\n")
md.append("| Thời gian | Phân đoạn |")
md.append("|---|---|")
for r in rows:
    md.append(f"| {mmss(r['start'])} – {mmss(r['end'])} | {r['desc']} |")
md.append("")
md.append("Mạch kể: **Kịch bản & lỗi thật → Input cho AI → Luồng 6 kiến trúc → Demo app.py live trên web → Output có được → Bảng live 6 kiến trúc → Benchmark full40 480 ô → Tài nguyên/kiểm toán → Kết luận & phạm vi.**\n")
md.append("## 2. Nguồn dữ liệu và tính xác thực\n")
md.append("### 2.1. Live 6 kiến trúc trên ca OSPF-06 (CLI, Containerlab thật)")
md.append("- Script: `work/run_live_6arch.py` → `work/live_6arch_results.json` + `work/live_6arch_terminal.log` (SHA-256 ở mục 5).")
md.append("- Lab: 12 container FRRouting chạy trên WSL `Ubuntu-24.04` (Containerlab `clab-nt539-d3-lab`), model `google/gemini-3.5-flash-lite`, ca `OSPF-06` (ground truth `R4` · `OSPF_Error` / `Wrong_Area`).")
md.append("- Bằng chứng lab trước–sau: baseline `H1→H2` ping OK; sau khi tiêm lỗi `ping` 100% packet loss (`rc=1`); sau khi chạy xong app/script tự revert, `lab_health_check=True`.\n")
md.append("| Kiến trúc | Dự đoán | Strict Joint | Tool calls | Tokens | Chi phí (ước tính) | Latency |")
md.append("|---|---|---:|---:|---:|---:|---:|")
md.append("| One-Shot | R5 / Physical_Link | FAIL | 0 | 26.981 | $0.008926 | 5.511 s |")
md.append("| Single-Agent ReAct | R4 / OSPF_Error | PASS | 11 | 60.788 | $0.019427 | 29.410 s |")
md.append("| Multi-Agent V1 (LangGraph) | R4 / OSPF_Error | PASS | 12 | 26.064 | $0.011944 | 21.397 s |")
md.append("| Multi-Agent V2 (Evidence) | R6 / OSPF_Error | FAIL | 8 | 32.333 | $0.012525 | 24.638 s |")
md.append("| Multi-Agent V3 (Panel) | R4 / OSPF_Error | PASS | 12 | 65.450 | $0.023454 | 21.458 s |")
md.append("| Multi-Agent V4 (Relay) | R4 / OSPF_Error | PASS | 10 | 73.541 | $0.025349 | 32.291 s |\n")
md.append("### 2.2. App.py chạy live trên web (http://localhost:8501) — ảnh chụp & timelapse thật (đủ 6 kiến trúc)")
md.append("- Công cụ: `work/record_app_live.py` (Playwright + Microsoft Edge headless, viewport 1920×1080) điều khiển app Streamlit thật, chọn `OSPF-06`, model `google/gemini-3.5-flash-lite`, chọn đủ cả **6 kiến trúc** (`One-Shot`, `Single-Agent`, `V1`, `V2`, `V3 Panel`, `V4 Relay`), bấm *Inject Fault & Run Live Diagnosis*.")
md.append("- **Lượt dùng trong video (`work/shots/`):** app kiểm tra lab, gieo lỗi `OSPF-06` thật, chạy lần lượt đủ 6 kiến trúc, chấm điểm và tự revert lab (log `work/lab_health_debug.log`: health `True` trước khi gieo; `True` lại sau revert). `Ground Truth Reference` hiện sau **~443 giây** (`486.24s - 42.93s`) kể từ lúc bấm; **235 ảnh JPEG** liên tiếp được chụp trong lúc chờ và dựng thành timelapse 16 giây.")
md.append("- **Kết quả thật hiển thị trên app lượt này:** Ground Truth `R4 · OSPF_Error / Wrong_Area`; **3/6 kiến trúc đạt `STRICT JOINT: PASS`**:")
md.append("  - Single-Agent ReAct: **FAIL** — ✗ Top-1 Device (`R6 / OSPF_Error / neighbor_down`); 65.865 tokens, 57.35s, 11/12 tool, $0.0207, Failure Mode `Context_Bloat`.")
md.append("  - Multi-Agent V4 (Hierarchical Relay): **PASS** (`UPHELD`) — ✓ `R4 / OSPF_Error / wrong_area`; 74.425 tokens, 104.50s, 10/12 tool, $0.0260.")
md.append("  - One-Shot Full Dump: **FAIL** — ✗ `R5 / Physical_Link / link_down`; 26.760 tokens, 27.10s, 0/12 tool, $0.0085, Failure Mode `Context_Bloat`.")
md.append("  - Multi-Agent V1 (LangGraph): **PASS** — ✓ `R4 / OSPF_Error / Area_Mismatch`; 33.337 tokens, 83.55s, 12/12 tool, $0.0137.")
md.append("  - Multi-Agent V2 (Evidence-Grounded): **PASS** (`APPROVED`) — ✓ `R4 / OSPF_Error / area_mismatch`; 54.016 tokens, 70.21s, 12/12 tool, $0.0192.")
md.append("  - Multi-Agent V3 (Parallel Panel): **FAIL** — ✗ `R2 / OSPF_Error / missing_redistribution`; 57.755 tokens, 45.88s, 12/12 tool, $0.0213, Failure Mode `Infinite_Loop`.")
md.append("- **Trung thực:** đây là kết quả thực của lần gọi model đó. Kết quả khác với bảng CLI (4/6 PASS) vì mỗi lần gọi LLM là một mẫu sinh ngẫu nhiên khác nhau — video **có thẻ ghi chú trung thực** giải thích rõ và không chọn lọc kết quả. Ảnh chụp trong video là nguyên trạng màn hình (`work/shots/07_results_top.png`, `08_results_pair1.png`, `09_results_pair2.png`, `10_results_pair3.png`, `11_results_trace.png`, text `app_run_text.txt`, HTML `app_run_page.html`).\n")
md.append("### 2.3. Benchmark full40 — 480 ô đã khóa (đọc tĩnh, không chạy lại model trong video)")
md.append("- Nguồn: `results/arch_compare/full40_six_systems_v1.jsonl` + `report_tables.md` (SHA-256 ở mục 5).")
md.append("- Strict Joint /40 (Gemini 3.5 Flash-Lite / Nano): One-Shot **52,5% / 32,5%** · Single **47,5% / 15,0%** · V1 **42,5% / 25,0%** · V2 **40,0% / 12,5%** · V3 **60,0% / 17,5%** · **V4 Relay 70,0% / 35,0%**.")
md.append("- V4 vs Single: Gemini +22,5 điểm %, p thô 0,0352 → p Holm 0,3516; Nano +20,0 điểm %, p thô 0,0574 → p Holm 0,4590. **Không có so sánh nào trong 10 so sánh đạt 0,05 sau hiệu chỉnh Holm/Bonferroni** → chỉ là tín hiệu khám phá, không kết luận nhân quả. Thông điệp này được giữ nguyên trong video (slide 08, 10).\n")
md.append("## 3. Cách dựng & tái lập\n")
md.append("```powershell")
md.append("python -u -X utf8 deliverables/NT539_D3_2026/live_demo_v2/work/build_slides.py      # 11 slide PNG 1920×1080 (Playwright/Edge headless)")
md.append("python -u -X utf8 deliverables/NT539_D3_2026/live_demo_v2/work/record_app_live.py    # quay app.py live (ảnh chụp PNG + chuỗi JPEG thật)")
md.append("python -u -X utf8 deliverables/NT539_D3_2026/live_demo_v2/work/build_video.py       # phủ caption tiếng Việt (PIL) + ghép + ffmpeg libx264")
md.append("python -u -X utf8 deliverables/NT539_D3_2026/live_demo_v2/work/qa_video.py          # ffprobe, giải mã toàn bộ, trích frame QA, SHA-256")
md.append("```\n")
md.append(f"- **Mã hoá:** `ffmpeg -f concat -i work/concat_list.txt -vf fps=30,format=yuv420p -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart -an -t {total:.3f}` → tổng {total:.1f} giây, không stream âm thanh. Tham số `-t {total:.3f}` cắt phần đuôi bị concat demuxer kéo dài thêm ở ảnh lặp cuối.")
md.append("- **Thay đổi kỹ thuật nhỏ trong `src/lab_exec.py`:** `lab_health_check()` nới timeout mỗi lệnh WSL `ping/wget/traceroute` từ 6/6/8 s → 15 s → **30 s**; thêm `_health_dbg()` chỉ ghi log khi biến môi trường `NT539_HEALTH_DEBUG_LOG` được đặt (mặc định tắt). Không thay đổi logic kiểm tra (ping H1→H2, wget HTTP 80, traceroute đủ 3 hop `10.12.0.2`, `10.24.0.2`, `10.46.0.2`). Lý do: khi máy bận (Edge ghi video VP8 1080p + render Streamlit), một lệnh `wsl docker exec` mất >30 s → app báo nhầm *Lab chưa sẵn sàng*. Giải pháp cuối: bỏ ghi VP8, thay bằng chụp ảnh JPEG thật theo thời gian (nhẹ CPU hơn nhiều), giữ timeout 30 s làm biên an toàn.\n")
md.append("## 4. Giới hạn & diễn giải\n")
md.append("- **Không thuyết minh/không tiếng:** đúng yêu cầu; chỉ chữ overlay tiếng Việt + nội dung sẵn có trên giao diện (tiếng Anh/tiếng Việt lẫn theo app).")
md.append("- **Đoạn demo app.py là ảnh chụp + timelapse, không phải bản ghi hình liên tục:** các thao tác được minh hoạ bằng ảnh chụp màn hình thật theo đúng thứ tự thực hiện; phần chờ ~443 s hiển thị dưới dạng 235 frame JPEG thật tua ~28× còn 16 s. Điều này được ghi rõ ngay trên slide 05 và trong caption của timelapse — không ngụ ý giữ nguyên thời gian thực.")
md.append("- **Khác biệt web vs CLI** đã được thẻ *Ghi chú trung thực* giải thích; không sửa kết quả, không chọn lọc.")
md.append("- **Chi phí** là ước tính từ usage metadata, không phải hóa đơn; chưa gồm công sức tạo dump cho One-Shot.")
md.append("- **Benchmark** chỉ là khám phá (0/10 so sánh sống sót hiệu chỉnh); không suy luận nhân quả, không khái quát ngoài 40 ca và 2 model.\n")
md.append("## 5. Kiểm toán tệp & SHA-256\n")
md.append("| Tệp | Kích thước | SHA-256 |")
md.append("|---|---:|---|")
for f in files_info:
    if f.get("missing"):
        md.append(f"| `{f['path']}` | (thiếu) | — |")
    else:
        md.append(f"| `{f['path']}` | {fsize(f['size_bytes'])} | `{f['sha256']}` |")
md.append("")
if qa:
    md.append("### Kết quả QA video (`work/qa/qa_report.json`)\n")
    md.append(f"- Giải mã toàn bộ bằng `ffmpeg -v error -i ... -f null -`: **rc={qa['decode_rc']}**, stderr: `{qa['decode_stderr'] or '(rỗng)'}`.")
    v = next(s for s in qa["ffprobe_streams"] if s["codec_type"] == "video")
    md.append(f"- Video stream: `{v.get('codec_name')}` / `{v.get('profile')}` / `{v.get('width')}×{v.get('height')}` / `{v.get('pix_fmt')}` / avg_frame_rate `{v.get('avg_frame_rate')}` / nb_frames `{v.get('nb_frames')}` / duration `{v.get('duration')}`.")
    md.append(f"- Số luồng audio: **{sum(1 for s in qa['ffprobe_streams'] if s['codec_type']=='audio')}** · Số luồng video: **{sum(1 for s in qa['ffprobe_streams'] if s['codec_type']=='video')}**.")
    md.append(f"- Frame QA trích tại midpoint từng phân đoạn: `work/qa/*.png` (xem bảng `timeline_frames` trong `qa_report.json`).\n")
if VOICE_MP4.exists():
    vsha = next((f["sha256"] for f in files_info if f["path"].endswith("_voice.mp4") and "sha256" in f), "")
    vqa_p = WORK / "voiceover" / "qa_voice_report.json"
    ns_p = WORK / "voiceover" / "narration_script.json"
    md.append("## 6. Bản lồng tiếng (voice-over) — giọng B · Nam, trầm ấm / tin tức\n")
    md.append(f"- **Tệp:** `{VOICE_MP4.name}` ({fsize(VOICE_MP4.stat().st_size)}) · **SHA-256:** `{vsha}`")
    if ns_p.exists():
        ns = json.loads(ns_p.read_text(encoding="utf-8"))
        ld = ns["loudness"]
        md.append(f"- **Giọng:** Edge Neural Nam Minh (`{ns['voice']}`), pitch `{ns['pitch']}`, tốc độ từng câu ở cột *Rate* bảng dưới (cao nhất +{max(s['rate_pct'] for s in ns['segments'])}%).")
        md.append(f"- **Track lời đọc:** {ns['total_s']:.1f}s, 48 kHz; mỗi câu bắt đầu sau đầu slot `{ns['lead_s']}`s; đệm nhỏ nhất trước cuối slot `{min(s['margin_s'] for s in ns['segments'])}`s. Đã cắt khoảng lặng đầu/cuối từng câu (`work/voiceover/trim_report.json`); câu 16 kéo nhịp cục bộ atempo 1.083 để khít slot. Chuẩn hoá: đo vào {ld['input_i_lufs']} LUFS / TP {ld['input_tp_dbtp']} dBTP → gain {ld['applied_gain_db']:+.2f} dB; do giới hạn đỉnh {ld['out_peak_dbfs']:.2f} dBFS nên mức tích hợp sau cùng ≈ **{ld['input_i_lufs'] + ld['applied_gain_db']:.1f} LUFS** (thấp hơn mục tiêu {ns['mix_lufs_target']} LUFS nhưng an toàn, không clip).")
        md.append("- **Nguồn lời đọc:** `work/voiceover/narration_script.json` (25 câu: text + mốc start/end/margin); TTS rời `work/voiceover/tts/00..24.mp3`; mix `work/voiceover/voiceover_mix.wav`; kế hoạch ban đầu `final/VOICEOVER_PLAN.md`.")
        md.append("- **Video stream không re-encode:** `ffmpeg -c:v copy` (MD5 luồng video kiểm chứng ở dưới); bản gốc không tiếng vẫn giữ nguyên (`NT539_D3_live_demo_6arch_app_1080p.mp4`).")
        md.append("- **Mux:** `ffmpeg -i <gốc> -i voiceover_mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -t 287.8 -movflags +faststart`.")
        md.append("- **Tái lập:** `python -u -X utf8 work/build_voiceover.py` (TTS + canh tốc độ + trộn + mux) rồi `python -u -X utf8 work/qa_voiceover.py`.\n")
        md.append("| # | Slot | Dài | Lời đọc | Rate | Tiếng bắt đầu → kết thúc | Đệm |")
        md.append("|---|---|---:|---|---:|---|---:|")
        for s in ns["segments"]:
            md.append(f"| {s['idx']:02d} | {mmss(s['slot_start'])}–{mmss(s['slot_end'])} | {s['slot_dur']:.1f}s | {s['text']} | {s['rate_pct']:+d}% | {s['start_s']:.2f}→{s['end_s']:.2f}s | {s['margin_s']:.2f}s |")
        md.append("")
    if vqa_p.exists():
        vq = json.loads(vqa_p.read_text(encoding="utf-8"))
        md.append(f"- **Kiểm chứng trên file cuối (`work/voiceover/qa_voice_report.json`):** video `{vq['ffprobe_video'].get('codec_name')}` {vq['ffprobe_video'].get('width')}×{vq['ffprobe_video'].get('height')} @ {vq['ffprobe_video'].get('r_frame_rate')} · {vq['ffprobe_video'].get('nb_frames')} frame · duration {vq['ffprobe_video'].get('duration')}s; audio `{vq['ffprobe_audio'].get('codec_name')}` {vq['ffprobe_audio'].get('sample_rate')} Hz {vq['ffprobe_audio'].get('channels')} kênh · {vq['ffprobe_audio'].get('bit_rate')} bps · duration {vq['ffprobe_audio'].get('duration')}s.")
        md.append(f"- **MD5 luồng video:** bản gốc `{vq['original_video_md5']}` · bản lồng tiếng `{vq['voice_video_md5']}` → **giống nhau: {'CÓ' if vq['checks'].get('video_bitstream_identical_to_original') else 'KHÔNG'}**.")
        md.append(f"- **Kiểm tra lời đọc:** không chồng câu: {vq['checks'].get('no_overlap')} · câu nào cũng kết thúc trước cuối slot: {vq['checks'].get('all_narrations_end_before_slot_end')} · đệm nhỏ nhất {vq['min_margin_s']}s · RMS câu nhỏ nhất {vq['min_segment_rms_dbfs']} dBFS · đỉnh khoảng lặng lớn nhất {vq['max_gap_peak_dbfs']} dBFS · đạt tất cả: **{all(vq['checks'].values())}**.\n")
md.append("Không nên can thiệp vào nhân quả của người khác.\n")

(FINAL_DIR / "README.md").write_text("\n".join(md), encoding="utf-8")
print("WROTE", FINAL_DIR / "README.md")
print("WROTE", FINAL_DIR / "manifest.json")
print("TOTAL", round(total, 2), "s ;", len(rows), "groups")
