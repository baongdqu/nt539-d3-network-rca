"""Sinh kế hoạch lồng tiếng chi tiết (VOICEOVER_PLAN.md) theo đúng 25 phân đoạn của video."""
import json
from pathlib import Path

WORK = Path(__file__).resolve().parent
FINAL_DIR = WORK.parent / "final"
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

# Lời đọc gợi ý (sẽ chốt lại và đo độ dài sau khi chọn giọng)
SUGGEST = {
    "slide S0": "Sáu kiến trúc AI Agent cùng chẩn đoán gốc lỗi mạng thật. Video minh chứng hoạt động thực tế trên ca lỗi OSPF-06.",
    "slide S1": "Ca lỗi OSPF-06: trên router R4 thật, mạng 10.46.0.0 trên ba mươi bị cấu hình nhầm vào vùng OSPF số một, trong khi R6 dùng vùng số không. Hệ quả là láng giềng OSPF không hình thành, tuyến đường chính tới H2 bị đứt. Trong khi đó, tuyến backup R5 tới R6 đang bảo trì theo kịch bản.",
    "slide S2": "AI nhận một alert duy nhất, cùng bảy công cụ chỉ đọc như ping, traceroute, xem bảng định tuyến và cấu hình đang chạy, cùng một hợp đồng đầu ra sáu trường. Khác biệt duy nhất là cách tổ chức suy luận của từng kiến trúc.",
    "slide S3": "Sáu kiến trúc: One-Shot đọc thẳng toàn bộ dump; Single-Agent ReAct gọi công cụ theo vòng lặp; V1 điều phối Planner, Investigator và Verifier; V2 tách lập bằng chứng; V3 ghép ba chuyên gia song song; còn V4 Relay chuyền tiếp giữa các vai trò.",
    "slide S4": "Nhìn vào tool trace thật: One-Shot không gọi công cụ nào. Single-Agent gọi mười một lần, tới tận R6. V4 Relay gọi mười lần, khéo léo đối chiếu cấu hình OSPF của R4 và R6 để chốt đúng nguyên nhân.",
    "slide S5": "Phần tiếp theo là giao diện app chạy thật trên web. Chúng tôi không dựng lại giao diện: đây là ảnh chụp màn hình thật, kèm timelapse phần chờ.",
    "live: title card": "Chạy thật trên web: tiêm lỗi OSPF-06 và chẩn đoán bằng agent.",
    "live: Full40 top": "Tab Full40: ma trận bốn trăm tám mươi ô đã khóa.",
    "live: Full40 benchmark": "Sáu hệ, bốn mươi ca, hai mô hình.",
    "live: Live tab": "Chuyển sang tab Live Lab Experiment.",
    "live: select open": "Mở danh sách chọn ca.",
    "live: selected": "Chọn ca OSPF-06, model Gemini 3.5 Flash-Lite và hai kiến trúc mặc định.",
    "live: before click": "Alert đã hiện, sẵn sàng chạy.",
    "live: running": "Bấm Inject Fault. Lab thật bắt đầu gieo lỗi.",
    "live: timelapse": "App gieo lỗi thật, gọi công cụ vào mười hai container rồi tự revert lab. Phần chờ một trăm bốn mươi hai giây được tua nhanh gấp mười.",
    "live: results top": "Kết quả thật lượt này: ground truth là R4, lỗi OSPF, sai vùng. Cả hai kiến trúc đều trượt strict joint.",
    "live: results metrics": "Single-Agent đúng thiết bị R4 nhưng đoán sai bản chất lỗi. V1 đoán thành link vật lý ở R6. Token và độ trễ hiển thị nguyên trạng.",
    "live: results detail": "Phần giải thích và khuyến nghị do mô hình tự sinh.",
    "live: trace": "Và đây là nhật ký điều phối của Multi-Agent.",
    "live: honest note": "Lượt web này khác lượt CLI: đó là biến thiên của mô hình ngôn ngữ, không phải lỗi hiển thị.",
    "slide S6": "Ở lượt chạy CLI, V4 Relay trả về đúng R4, đúng OSPF Error, sai vùng. Đây là JSON thật: giải thích nguyên nhân, bằng chứng gồm lệnh show ip ospf neighbor, và khuyến nghị đổi area một về area không.",
    "slide S7": "Tổng hợp sáu kiến trúc trên cùng ca OSPF-06: bốn kiến trúc đạt strict joint là Single-Agent, V1, V3 và V4. One-Shot và V2 chưa đạt. Mỗi kết quả là một lần gọi mô hình thật.",
    "slide S8": "Bốn trăm tám mươi ô benchmark đã khóa. V4 Relay dẫn đầu với bảy mươi phần trăm trên Gemini và ba mươi lăm phần trăm trên Nano. Nhưng không so sánh nào sống sót sau hiệu chỉnh Holm hay Bonferroni. Đây chỉ là tín hiệu khám phá, không phải kết luận nhân quả.",
    "slide S9": "Về tài nguyên: One-Shot rẻ và nhanh nhưng không đáng tin; V4 Relay tốn token nhất. Chi phí là ước tính từ usage metadata. Video không chạy lại mô hình cho benchmark.",
    "slide S10": "Điều minh chứng được: một ca lỗi thật, lab thật, sáu kiến trúc thật. Điều không nên suy rộng: chỉ một ca, và tín hiệu benchmark chưa đủ mạnh.",
}

NAMES = {
    "slide S0": "Slide 00 · Tiêu đề",
    "slide S1": "Slide 01 · Kịch bản & lỗi OSPF-06",
    "slide S2": "Slide 02 · Input cho AI",
    "slide S3": "Slide 03 · Sáu kiến trúc",
    "slide S4": "Slide 04 · Tool trace",
    "slide S5": "Slide 05 · Giới thiệu demo web",
    "live: title card": "Thẻ tiêu đề LIVE",
    "live: Full40 top": "Full40 · đầu trang",
    "live: Full40 benchmark": "Full40 · benchmark",
    "live: Live tab": "Tab Live Lab",
    "live: select open": "Mở danh sách ca",
    "live: selected": "Chọn OSPF-06 + model",
    "live: before click": "Trước khi bấm chạy",
    "live: running": "Vừa bấm chạy",
    "live: timelapse": "Timelapse phần chờ ~142s",
    "live: results top": "Kết quả · Ground Truth + 2 thẻ",
    "live: results metrics": "Kết quả · thẻ điểm",
    "live: results detail": "Kết quả · giải thích & fix",
    "live: trace": "Multi-Agent trace",
    "live: honest note": "Thẻ ghi chú trung thực",
    "slide S6": "Slide 06 · Output JSON",
    "slide S7": "Slide 07 · Tổng hợp live 6 kiến trúc",
    "slide S8": "Slide 08 · Benchmark full40",
    "slide S9": "Slide 09 · Tài nguyên & kiểm toán",
    "slide S10": "Slide 10 · Kết luận & phạm vi",
}


def mmss(t: float) -> str:
    return f"{int(t)//60:02d}:{int(t)%60:02d}"


t = 0.0
rows = []
for g in groups:
    start, end = t, t + g["duration_s"]
    text = SUGGEST.get(g["note"], "")
    budget = int(round(g["duration_s"] * 3.8))  # âm tiết ước tính (Edge TTS ~3.6–4.2 âm tiết/giây)
    rows.append((mmss(start), mmss(end), g["duration_s"], NAMES.get(g["note"], g["note"]), budget, text))
    t = end
total = t

md = []
md.append("# Kế hoạch lồng tiếng (voice-over) cho video demo NT539 D3\n")
md.append("## 1. Mục tiêu & sản phẩm\n")
md.append(f"- Video gốc: `final/NT539_D3_live_demo_6arch_app_1080p.mp4` ({mmss(total)} ≈ {total:.1f}s, 1080p30, không audio). **Giữ nguyên bản gốc** làm đối chứng.")
md.append("- Sản phẩm mới: `final/NT539_D3_live_demo_6arch_app_1080p_voice.mp4` — cùng video + track lời đọc tiếng Việt (AAC 192 kbps, 48 kHz), không ghi đè video gốc.")
md.append("- Kèm: `work/narration_script.json` (lời đọc + mốc thời gian từng câu), `work/tts/*.mp3` (từng câu), `work/voiceover_mix.wav`, cập nhật `README.md`/`manifest.json` (thêm hash bản lồng tiếng).\n")
md.append("## 2. Chọn giọng (bước 0 — cần anh/chị quyết)\n")
md.append("| Mã | Giọng | Loại | Đặc điểm | Khuyến nghị |")
md.append("|---|---|---|---|---|")
md.append("| **A** | Edge Neural **Hoài My** (`vi-VN-HoaiMyNeural`, nữ) | Online (Microsoft) | Tự nhiên nhất, trong trẻo, kể chuyện tốt | ⭐ Ưu tiên cho video học thuật/demo |")
md.append("| **B** | Edge Neural **Nam Minh** (`vi-VN-NamMinhNeural`, nam) | Online (Microsoft) | Trầm ấm, chững chạc, như bản tin | ⭐ Phù hợp nếu thích giọng nam |")
md.append("| **C** | **Microsoft An** (`vi-VN`) | Offline (Windows SAPI) | Cổ điển, hơi máy, đọc từ tiếng Anh kém hơn | Phương án dự phòng khi không có mạng |")
md.append("| **D** | **Google Dịch** (gTTS, nữ) | Online (Google) | Nhanh, rõ nhưng đơn điệu (ngắt câu theo dấu phẩy) | Dự phòng |")
md.append("")
md.append("- File nghe thử: `work/voice_samples/` — `A_edge_nu_hoai_my.mp3`, `B_edge_nam_nam_minh.mp3`, `C_windows_microsoft_an.mp3`, `D_google_gtts_nu.mp3`, và bản nghe liên tục `00_nghe_thu_tat_ca_giong.mp3`.")
md.append("- Với A/B (Edge Neural) có thể chỉnh thêm **tốc độ** (−10%…+15%) và **cao độ** (±5 Hz) để khớp nhịp video. Có thể tạo thêm biến thể cùng giọng nếu anh/chị muốn (ví dụ A chậm −8% để đọc số liệu).\n")
md.append("## 3. Nguyên tắc viết lời đọc\n")
md.append("- Mỗi phân đoạn có **slot cố định** (bảng dưới). Lời đọc phải **kết thúc trước khi slot kết thúc** ≥ 0.3s (không chồng câu).")
md.append("- Giọng đọc **bổ sung** cho caption, không đọc lại nguyên văn từng chữ trên màn hình.")
md.append("- Số liệu đọc dạng lời nói (ví dụ `OSPF-06` → “ô-ét-pê-ép không sáu”, `10.46.0.0/30` → “mười chấm bốn mươi sáu chấm không chấm không trên ba mươi”); với tên tiếng Anh như `Containerlab`, `One-Shot`, `Single-Agent ReAct`, `Gemini 3.5 Flash-Lite` giữ nguyên cách đọc tự nhiên mà Edge Neural phát tốt.")
md.append("- Trung thực: mọi lời đọc phản ánh đúng kết quả (web lượt này FAIL cả 2; CLI 4/6 PASS; benchmark 0/10 Holm không kết luận nhân quả).\n")
md.append("## 4. Kịch bản theo 25 phân đoạn (lời đọc gợi ý + ngân sách)\n")
md.append("| # | Slot | Dài | Phân đoạn | Ngân sách ~âm tiết | Lời đọc gợi ý |")
md.append("|---|---|---:|---|---:|---|")
for i, (a, b, d, name, budget, text) in enumerate(rows):
    md.append(f"| {i:02d} | {a}–{b} | {d:.1f}s | {name} | {budget} | {text} |")
md.append("")
md.append("> Ngân sách: thực đo Edge Neural ~3.6–4.2 âm tiết/giây ở tốc độ mặc định. Sau khi chọn giọng, em sẽ sinh thử từng câu, đo độ dài thật và rút gọn/nới tốc độ đến khi vừa khít slot.\n")
md.append("## 5. Quy trình thực hiện (sau khi chọn giọng)\n")
md.append("| Bước | Việc | Công cụ / cách làm | Thời gian ước tính |")
md.append("|---|---|---|---|")
md.append("| 1 | Chốt giọng + tốc độ; rà soát kịch bản lời đọc (có thể sửa lời) | Anh/chị duyệt `VOICEOVER_PLAN.md` | — |")
md.append("| 2 | Sinh TTS từng phân đoạn từ `narration_script.json` | `work/build_voiceover.py` → `edge_tts` (hoặc SAPI/gTTS), file `work/tts/<id>.mp3` | ~1–2 phút |")
md.append("| 3 | Đo độ dài từng câu; tự động canh: nếu tràn slot → sinh lại với rate nhanh hơn / rút lời; nếu thiếu → khoá trước + chèn khoảng lặng | ffprobe + vòng lặp tự động | ~1–2 phút |")
md.append("| 4 | Ghép track âm thanh 287,8s: khoảng lặng đúng mốc từng slot, mỗi câu bắt đầu tại `slot_start + 0.25s` | Python (numpy + soundfile) → `work/voiceover_mix.wav` 48 kHz mono | ~10 giây |")
md.append("| 5 | Chuẩn hoá âm lượng giọng (≈ −16 LUFS, peak ≤ −1.5 dBTP) | `ffmpeg loudnorm` 2 pass | ~10 giây |")
md.append("| 6 | Mux: `ffmpeg -i video.mp4 -i voice.wav -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out.mp4` | giữ nguyên luồng video (không re-encode → không giảm chất lượng hình) | ~5 giây |")
md.append("| 7 | QA: ffprobe (audio stream, AAC, duration = 287,8s), kiểm tra mốc bắt đầu/kết thúc từng câu không chồng, nghe thử 4–5 mốc | `work/qa_voiceover.py` + mở nghe | ~5 phút |")
md.append("| 8 | Cập nhật `README.md`, `manifest.json` (hash bản voice), báo cáo anh/chị | script manifest hiện có mở rộng | ~1 phút |")
md.append("")
md.append("**Tổng thời gian sau khi anh/chị chọn giọng: khoảng 10–15 phút**, trong đó phần canh lời có thể lặp 1–2 vòng để mọi câu khớp slot.\n")
md.append("## 6. Kiểm tra chất lượng dự kiến\n")
md.append("- [ ] Video stream **không re-encode**: giữ y nguyên H.264 1920×1080 30fps, hash phần video so khớp packet count/duration.")
md.append("- [ ] Có đúng **1 luồng audio** AAC 48 kHz, stereo/mono, duration ≈ 287,8s; A/V không lệch.")
md.append("- [ ] Không có câu nào tràn sang slot sau (chênh lệch mỗi slot ≥ 0,3s trước khi câu kế bắt đầu).")
md.append("- [ ] Nghe thử: phát âm tên riêng (OSPF, R4, R6, Containerlab, One-Shot, V2, V3, V4, Gemini, Nano, Holm, Bonferroni) rõ và nhất quán.")
md.append("- [ ] Âm lượng ổn định giữa các câu, không clip (peak ≤ −1 dBFS).")
md.append("- [ ] Bản không tiếng gốc vẫn còn nguyên; bản có tiếng đặt tên `..._voice.mp4`.\n")
md.append("## 7. Ghi chú kỹ thuật & phạm vi\n")
md.append("- Engine khả dụng đã kiểm tra trên máy: `edge_tts` (có, 2 giọng Việt neural), `gtts` (có), SAPI Windows (có `Microsoft An` vi-VN); không có khóa Gemini/ElevenLabs/OpenAI TTS. Vì vậy 4 giọng ở mục 2 là toàn bộ lựa chọn hiện có; nếu anh/chị muốn giọng khác (ElevenLabs, Gemini TTS, Azure…) cần cung cấp khóa qua cơ chế cấu hình bí mật, không dán vào chat.")
md.append("- Edge Neural là dịch vụ online của Microsoft: chất lượng cao nhất trong 4 lựa chọn; khi không có mạng sẽ tự chuyển phương án offline Microsoft An (C).")
md.append("- Không chèn nhạc nền ở bản đề xuất đầu tiên (video đang có nhiều chữ số liệu, nhạc nền dễ lấn giọng). Nếu anh/chị muốn, có thể thêm nhạc nền rất nhỏ (−32 dB) hoặc jingle mở đầu/riêng kết.")
md.append("")
(FINAL_DIR / "VOICEOVER_PLAN.md").write_text("\n".join(md), encoding="utf-8")
print("WROTE", FINAL_DIR / "VOICEOVER_PLAN.md", "| segments:", len(rows), "| total:", round(total, 2), flush=True)
