# Kế hoạch lồng tiếng (voice-over) cho video demo NT539 D3

## 1. Mục tiêu & sản phẩm

- Video gốc: `final/NT539_D3_live_demo_6arch_app_1080p.mp4` (04:47 ≈ 287.8s, 1080p30, không audio). **Giữ nguyên bản gốc** làm đối chứng.
- Sản phẩm mới: `final/NT539_D3_live_demo_6arch_app_1080p_voice.mp4` — cùng video + track lời đọc tiếng Việt (AAC 192 kbps, 48 kHz), không ghi đè video gốc.
- Kèm: `work/narration_script.json` (lời đọc + mốc thời gian từng câu), `work/tts/*.mp3` (từng câu), `work/voiceover_mix.wav`, cập nhật `README.md`/`manifest.json` (thêm hash bản lồng tiếng).

## 2. Chọn giọng (bước 0 — cần anh/chị quyết)

| Mã | Giọng | Loại | Đặc điểm | Khuyến nghị |
|---|---|---|---|---|
| **A** | Edge Neural **Hoài My** (`vi-VN-HoaiMyNeural`, nữ) | Online (Microsoft) | Tự nhiên nhất, trong trẻo, kể chuyện tốt | ⭐ Ưu tiên cho video học thuật/demo |
| **B** | Edge Neural **Nam Minh** (`vi-VN-NamMinhNeural`, nam) | Online (Microsoft) | Trầm ấm, chững chạc, như bản tin | ⭐ Phù hợp nếu thích giọng nam |
| **C** | **Microsoft An** (`vi-VN`) | Offline (Windows SAPI) | Cổ điển, hơi máy, đọc từ tiếng Anh kém hơn | Phương án dự phòng khi không có mạng |
| **D** | **Google Dịch** (gTTS, nữ) | Online (Google) | Nhanh, rõ nhưng đơn điệu (ngắt câu theo dấu phẩy) | Dự phòng |

- File nghe thử: `work/voice_samples/` — `A_edge_nu_hoai_my.mp3`, `B_edge_nam_nam_minh.mp3`, `C_windows_microsoft_an.mp3`, `D_google_gtts_nu.mp3`, và bản nghe liên tục `00_nghe_thu_tat_ca_giong.mp3`.
- Với A/B (Edge Neural) có thể chỉnh thêm **tốc độ** (−10%…+15%) và **cao độ** (±5 Hz) để khớp nhịp video. Có thể tạo thêm biến thể cùng giọng nếu anh/chị muốn (ví dụ A chậm −8% để đọc số liệu).

## 3. Nguyên tắc viết lời đọc

- Mỗi phân đoạn có **slot cố định** (bảng dưới). Lời đọc phải **kết thúc trước khi slot kết thúc** ≥ 0.3s (không chồng câu).
- Giọng đọc **bổ sung** cho caption, không đọc lại nguyên văn từng chữ trên màn hình.
- Số liệu đọc dạng lời nói (ví dụ `OSPF-06` → “ô-ét-pê-ép không sáu”, `10.46.0.0/30` → “mười chấm bốn mươi sáu chấm không chấm không trên ba mươi”); với tên tiếng Anh như `Containerlab`, `One-Shot`, `Single-Agent ReAct`, `Gemini 3.5 Flash-Lite` giữ nguyên cách đọc tự nhiên mà Edge Neural phát tốt.
- Trung thực: mọi lời đọc phản ánh đúng kết quả (web lượt này FAIL cả 2; CLI 4/6 PASS; benchmark 0/10 Holm không kết luận nhân quả).

## 4. Kịch bản theo 25 phân đoạn (lời đọc gợi ý + ngân sách)

| # | Slot | Dài | Phân đoạn | Ngân sách ~âm tiết | Lời đọc gợi ý |
|---|---|---:|---|---:|---|
| 00 | 00:00–00:08 | 8.0s | Slide 00 · Tiêu đề | 30 | Sáu kiến trúc AI Agent cùng chẩn đoán gốc lỗi mạng thật. Video minh chứng hoạt động thực tế trên ca lỗi OSPF-06. |
| 01 | 00:08–00:30 | 22.0s | Slide 01 · Kịch bản & lỗi OSPF-06 | 84 | Ca lỗi OSPF-06: trên router R4 thật, mạng 10.46.0.0 trên ba mươi bị cấu hình nhầm vào vùng OSPF số một, trong khi R6 dùng vùng số không. Hệ quả là láng giềng OSPF không hình thành, tuyến đường chính tới H2 bị đứt. Trong khi đó, tuyến backup R5 tới R6 đang bảo trì theo kịch bản. |
| 02 | 00:30–00:50 | 20.0s | Slide 02 · Input cho AI | 76 | AI nhận một alert duy nhất, cùng bảy công cụ chỉ đọc như ping, traceroute, xem bảng định tuyến và cấu hình đang chạy, cùng một hợp đồng đầu ra sáu trường. Khác biệt duy nhất là cách tổ chức suy luận của từng kiến trúc. |
| 03 | 00:50–01:10 | 20.0s | Slide 03 · Sáu kiến trúc | 76 | Sáu kiến trúc: One-Shot đọc thẳng toàn bộ dump; Single-Agent ReAct gọi công cụ theo vòng lặp; V1 điều phối Planner, Investigator và Verifier; V2 tách lập bằng chứng; V3 ghép ba chuyên gia song song; còn V4 Relay chuyền tiếp giữa các vai trò. |
| 04 | 01:10–01:32 | 22.0s | Slide 04 · Tool trace | 84 | Nhìn vào tool trace thật: One-Shot không gọi công cụ nào. Single-Agent gọi mười một lần, tới tận R6. V4 Relay gọi mười lần, khéo léo đối chiếu cấu hình OSPF của R4 và R6 để chốt đúng nguyên nhân. |
| 05 | 01:32–01:44 | 12.0s | Slide 05 · Giới thiệu demo web | 46 | Phần tiếp theo là giao diện app chạy thật trên web. Chúng tôi không dựng lại giao diện: đây là ảnh chụp màn hình thật, kèm timelapse phần chờ. |
| 06 | 01:44–01:50 | 6.0s | Thẻ tiêu đề LIVE | 23 | Chạy thật trên web: tiêm lỗi OSPF-06 và chẩn đoán bằng agent. |
| 07 | 01:50–01:55 | 5.0s | Full40 · đầu trang | 19 | Tab Full40: ma trận bốn trăm tám mươi ô đã khóa. |
| 08 | 01:55–02:00 | 5.0s | Full40 · benchmark | 19 | Sáu hệ, bốn mươi ca, hai mô hình. |
| 09 | 02:00–02:04 | 4.0s | Tab Live Lab | 15 | Chuyển sang tab Live Lab Experiment. |
| 10 | 02:04–02:06 | 2.8s | Mở danh sách ca | 11 | Mở danh sách chọn ca. |
| 11 | 02:06–02:11 | 4.5s | Chọn OSPF-06 + model | 17 | Chọn ca OSPF-06, model Gemini 3.5 Flash-Lite và hai kiến trúc mặc định. |
| 12 | 02:11–02:14 | 3.2s | Trước khi bấm chạy | 12 | Alert đã hiện, sẵn sàng chạy. |
| 13 | 02:14–02:19 | 4.8s | Vừa bấm chạy | 18 | Bấm Inject Fault. Lab thật bắt đầu gieo lỗi. |
| 14 | 02:19–02:33 | 14.0s | Timelapse phần chờ ~142s | 53 | App gieo lỗi thật, gọi công cụ vào mười hai container rồi tự revert lab. Phần chờ một trăm bốn mươi hai giây được tua nhanh gấp mười. |
| 15 | 02:33–02:41 | 8.0s | Kết quả · Ground Truth + 2 thẻ | 30 | Kết quả thật lượt này: ground truth là R4, lỗi OSPF, sai vùng. Cả hai kiến trúc đều trượt strict joint. |
| 16 | 02:41–02:50 | 9.0s | Kết quả · thẻ điểm | 34 | Single-Agent đúng thiết bị R4 nhưng đoán sai bản chất lỗi. V1 đoán thành link vật lý ở R6. Token và độ trễ hiển thị nguyên trạng. |
| 17 | 02:50–02:56 | 6.5s | Kết quả · giải thích & fix | 25 | Phần giải thích và khuyến nghị do mô hình tự sinh. |
| 18 | 02:56–03:03 | 6.5s | Multi-Agent trace | 25 | Và đây là nhật ký điều phối của Multi-Agent. |
| 19 | 03:03–03:11 | 8.5s | Thẻ ghi chú trung thực | 32 | Lượt web này khác lượt CLI: đó là biến thiên của mô hình ngôn ngữ, không phải lỗi hiển thị. |
| 20 | 03:11–03:29 | 18.0s | Slide 06 · Output JSON | 68 | Ở lượt chạy CLI, V4 Relay trả về đúng R4, đúng OSPF Error, sai vùng. Đây là JSON thật: giải thích nguyên nhân, bằng chứng gồm lệnh show ip ospf neighbor, và khuyến nghị đổi area một về area không. |
| 21 | 03:29–03:49 | 20.0s | Slide 07 · Tổng hợp live 6 kiến trúc | 76 | Tổng hợp sáu kiến trúc trên cùng ca OSPF-06: bốn kiến trúc đạt strict joint là Single-Agent, V1, V3 và V4. One-Shot và V2 chưa đạt. Mỗi kết quả là một lần gọi mô hình thật. |
| 22 | 03:49–04:11 | 22.0s | Slide 08 · Benchmark full40 | 84 | Bốn trăm tám mươi ô benchmark đã khóa. V4 Relay dẫn đầu với bảy mươi phần trăm trên Gemini và ba mươi lăm phần trăm trên Nano. Nhưng không so sánh nào sống sót sau hiệu chỉnh Holm hay Bonferroni. Đây chỉ là tín hiệu khám phá, không phải kết luận nhân quả. |
| 23 | 04:11–04:33 | 22.0s | Slide 09 · Tài nguyên & kiểm toán | 84 | Về tài nguyên: One-Shot rẻ và nhanh nhưng không đáng tin; V4 Relay tốn token nhất. Chi phí là ước tính từ usage metadata. Video không chạy lại mô hình cho benchmark. |
| 24 | 04:33–04:47 | 14.0s | Slide 10 · Kết luận & phạm vi | 53 | Điều minh chứng được: một ca lỗi thật, lab thật, sáu kiến trúc thật. Điều không nên suy rộng: chỉ một ca, và tín hiệu benchmark chưa đủ mạnh. |

> Ngân sách: thực đo Edge Neural ~3.6–4.2 âm tiết/giây ở tốc độ mặc định. Sau khi chọn giọng, em sẽ sinh thử từng câu, đo độ dài thật và rút gọn/nới tốc độ đến khi vừa khít slot.

## 5. Quy trình thực hiện (sau khi chọn giọng)

| Bước | Việc | Công cụ / cách làm | Thời gian ước tính |
|---|---|---|---|
| 1 | Chốt giọng + tốc độ; rà soát kịch bản lời đọc (có thể sửa lời) | Anh/chị duyệt `VOICEOVER_PLAN.md` | — |
| 2 | Sinh TTS từng phân đoạn từ `narration_script.json` | `work/build_voiceover.py` → `edge_tts` (hoặc SAPI/gTTS), file `work/tts/<id>.mp3` | ~1–2 phút |
| 3 | Đo độ dài từng câu; tự động canh: nếu tràn slot → sinh lại với rate nhanh hơn / rút lời; nếu thiếu → khoá trước + chèn khoảng lặng | ffprobe + vòng lặp tự động | ~1–2 phút |
| 4 | Ghép track âm thanh 287,8s: khoảng lặng đúng mốc từng slot, mỗi câu bắt đầu tại `slot_start + 0.25s` | Python (numpy + soundfile) → `work/voiceover_mix.wav` 48 kHz mono | ~10 giây |
| 5 | Chuẩn hoá âm lượng giọng (≈ −16 LUFS, peak ≤ −1.5 dBTP) | `ffmpeg loudnorm` 2 pass | ~10 giây |
| 6 | Mux: `ffmpeg -i video.mp4 -i voice.wav -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out.mp4` | giữ nguyên luồng video (không re-encode → không giảm chất lượng hình) | ~5 giây |
| 7 | QA: ffprobe (audio stream, AAC, duration = 287,8s), kiểm tra mốc bắt đầu/kết thúc từng câu không chồng, nghe thử 4–5 mốc | `work/qa_voiceover.py` + mở nghe | ~5 phút |
| 8 | Cập nhật `README.md`, `manifest.json` (hash bản voice), báo cáo anh/chị | script manifest hiện có mở rộng | ~1 phút |

**Tổng thời gian sau khi anh/chị chọn giọng: khoảng 10–15 phút**, trong đó phần canh lời có thể lặp 1–2 vòng để mọi câu khớp slot.

## 6. Kiểm tra chất lượng dự kiến

- [ ] Video stream **không re-encode**: giữ y nguyên H.264 1920×1080 30fps, hash phần video so khớp packet count/duration.
- [ ] Có đúng **1 luồng audio** AAC 48 kHz, stereo/mono, duration ≈ 287,8s; A/V không lệch.
- [ ] Không có câu nào tràn sang slot sau (chênh lệch mỗi slot ≥ 0,3s trước khi câu kế bắt đầu).
- [ ] Nghe thử: phát âm tên riêng (OSPF, R4, R6, Containerlab, One-Shot, V2, V3, V4, Gemini, Nano, Holm, Bonferroni) rõ và nhất quán.
- [ ] Âm lượng ổn định giữa các câu, không clip (peak ≤ −1 dBFS).
- [ ] Bản không tiếng gốc vẫn còn nguyên; bản có tiếng đặt tên `..._voice.mp4`.

## 7. Ghi chú kỹ thuật & phạm vi

- Engine khả dụng đã kiểm tra trên máy: `edge_tts` (có, 2 giọng Việt neural), `gtts` (có), SAPI Windows (có `Microsoft An` vi-VN); không có khóa Gemini/ElevenLabs/OpenAI TTS. Vì vậy 4 giọng ở mục 2 là toàn bộ lựa chọn hiện có; nếu anh/chị muốn giọng khác (ElevenLabs, Gemini TTS, Azure…) cần cung cấp khóa qua cơ chế cấu hình bí mật, không dán vào chat.
- Edge Neural là dịch vụ online của Microsoft: chất lượng cao nhất trong 4 lựa chọn; khi không có mạng sẽ tự chuyển phương án offline Microsoft An (C).
- Không chèn nhạc nền ở bản đề xuất đầu tiên (video đang có nhiều chữ số liệu, nhạc nền dễ lấn giọng). Nếu anh/chị muốn, có thể thêm nhạc nền rất nhỏ (−32 dB) hoặc jingle mở đầu/riêng kết.
