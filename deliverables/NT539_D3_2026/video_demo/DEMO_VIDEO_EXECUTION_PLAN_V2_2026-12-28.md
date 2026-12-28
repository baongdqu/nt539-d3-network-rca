# 🎬 KẾ HOẠCH THI HÀNH QUAY VIDEO DEMO — BẢN V2
## NT539.R11 · Đề tài D3 · Nhóm 15

**Ngày lập:** 28/12/2026  
**Trạng thái:** Chỉ mới lập kế hoạch; **chưa quay, chưa thu tiếng, chưa dựng, chưa có MP4**.  
**Quan hệ với bản cũ:** Thay thế các phần đã lỗi thời của [kế hoạch 27/12](DEMO_VIDEO_PLAN_2026.md), đặc biệt Mục 2.2 (cấm dùng app), Mục 3.4 (ca minh họa chưa thẩm định), Mục 5 (dựng viewer mới từ đầu) và lịch triển khai. Các nguyên tắc khoa học, bảo mật, thông số xuất file vẫn giữ hiệu lực.

---

## 1. 🎯 Chốt mục tiêu và cách làm

### 1.1. Video này thuyết phục bằng gì?

> Trong **08:45** (chấp nhận 08:30–09:15, trần cứng 09:30 nếu đúng giới hạn lớp đã ghi nhận), người xem thấy được: bài toán RCA là gì → sáu kiến trúc cùng được đo ra sao → **mở chính thức app full40** → **phát lại một ca thật từ raw đã khóa** → hiểu vì sao V4 dẫn điểm nhưng chỉ là tín hiệu khám phá → thấy luôn phần kiểm toán hợp đồng đầu ra/failure modes và các giới hạn.

Video là **bản demo học thuật có bằng chứng**, không phải quảng cáo. Mục tiêu không phải “chứng minh V4 vô địch”, mà là cho hội đồng thấy:

1. **Thiết kế công bằng:** cùng 40 ca, 7 CLI read-only, trần 12 tool, 2 model; sáu cách phối hợp khác nhau.
2. **Bằng chứng mở lại được:** app đọc raw khóa 480 dòng; ca minh họa đối chiếu được ground truth, dự đoán và trạng thái xử lý.
3. **Trung thực khoa học:** kết quả khám phá, không sống sót hiệu chỉnh đa kiểm định, chưa chấm ngữ nghĩa bốn trường phụ.

### 1.2. Ba thay đổi so với kế hoạch cũ

| Việc | Kế hoạch cũ 27/12 | Quyết định V2 28/12 |
|---|---|---|
| Giao diện chính | Cấm app vì cho rằng chỉ có Live Lab/Benchmark v3; phải làm viewer mới | **Dùng tab đầu `🏁 Full40 · Sáu kiến trúc (chính thức)` của app hiện tại** — đã kiểm tra AppTest 0 exception, 6 tab, 8 bảng. Không cần dựng lại dashboard tổng hợp. |
| Ca minh họa | `PHY-02/Nano` chỉ là ứng viên, cần thẩm định | **Đã thẩm định từ raw:** V4 là hệ duy nhất strict đúng; xem bảng Mục 3.2. Vẫn phải duyệt riêng nội dung bằng chứng trước khi quay. |
| Phần trình diễn mới | Chưa có kiểm toán proposal | Thêm một cảnh ngắn về **hợp đồng đầu ra + failure signals** từ phụ lục V2/app; giảm phần lát cắt để giữ thời lượng. |

**Không làm lại thí nghiệm trước máy quay:** không gọi API/model, không deploy Containerlab, không bấm `Kiểm tra Lab`, `Dựng lại Lab`, `Inject Fault & Run Live Diagnosis` hay tab Benchmark v3. Video ghi nhận **phát lại artifact đã khóa**, không phải bằng chứng thực nghiệm mới.

### 1.3. Hai tuyến hình ảnh

- **Tuyến chính:** ghi màn hình app full40 mới cho phần tổng hợp/kiểm toán, kết hợp slide/báo cáo V2 cho phần khái niệm và kết quả.
- **Bổ sung bắt buộc cho ca minh họa:** một **trang HTML tĩnh read-only** sinh từ raw khóa, không server, không JavaScript gọi mạng, mở toàn màn hình. Đây là tuyến nhanh, đẹp và an toàn hơn quay terminal; không sửa `app.py`, raw hay tài liệu canonical.

---

## 2. 🔒 Phạm vi, thông số và điều không được nói

### 2.1. Thông số xuất bản

| Hạng mục | Chốt |
|---|---|
| Khung | 16:9, 1920×1080, 30 fps progressive |
| Thời lượng | Mục tiêu 08:45; nháp đầu tiên có thể 08:00–09:00, khóa final trong 08:30–09:15; trần cứng 09:30 |
| Lời thoại | Tiếng Việt, một giọng dẫn chính, khoảng 1.150–1.250 từ; thu rời từng cảnh, lưu WAV 48 kHz |
| Hình | Slide từ PDF đã duyệt, app full40 thật, HTML phát lại ca; không dùng số/ảnh baseline cũ |
| Phụ đề | Bắt buộc SRT tiếng Việt UTF-8; xuất thêm bản MP4 cháy phụ đề để nộp an toàn |
| Đóng gói | MP4 H.264 High/yuv420p + AAC-LC 192 kbps 48 kHz stereo, `+faststart`, khoảng 6–10 Mbps; kèm SRT, thumbnail, script, fact-check, QA, SHA-256 |
| Tên bản chính | `DEMO_NT539_D3_2026_1080p.mp4` trong `video_demo/final/` |

### 2.2. Bốn câu chốt phải xuất hiện đúng nghĩa

1. “V4 Relay dẫn strict trong mẫu khám phá: **28/40 = 70,0%** với Gemini, **14/40 = 35,0%** với Nano.”
2. “Sau Holm/Bonferroni, **0/10 so sánh** sống sót ở α = 0,05; p Holm nhỏ nhất **0,35156**. Đây là tín hiệu cần kiểm chứng, không phải kết luận xác nhận hay nhân quả.”
3. “**Cấu trúc JSON đạt 480/480**, nhưng nhãn con tự do chỉ khớp ground truth sau chuẩn hóa **39/480**; bốn trường giải thích, bằng chứng, khuyến nghị sửa **chưa được chấm ngữ nghĩa**.”
4. “Đây là **một ca minh họa có chọn lọc** từ raw đã khóa, không đại diện cho tỷ lệ chung; video không chạy lại mô hình hay lab.”

### 2.3. Không được nói hoặc ngụ ý

- Không nói V4 “đã được xác nhận vượt trội”, “chắc chắn tốt nhất”, “cải thiện nhân quả”, “tương đương” hay suy rộng sản xuất.
- Không gọi chi phí metadata là hóa đơn; không nói độ trễ là thuần suy luận; không nói One-Shot đã tính chi phí tạo dump.
- Không gọi 480 ca độc lập mới hay holdout mù: final20 đã quan sát; extension chỉ có 11 ca hoàn toàn mới; một lần chạy/ô, không nhiều seed.
- Không nói “sáu trường đều đạt ground truth”. Chỉ nói đúng mức: **cấu trúc hợp lệ**, còn ngữ nghĩa phụ chưa chấm.
- Không nói `APPROVED`, `REVISED`, `hit_cutoff` đồng nghĩa chẩn đoán đúng. Chúng là trạng thái quy trình.
- Không nói “V2 kém hơn” hay “các hệ tương đương” chỉ vì p > 0,05.
- Không gọi đây là “live demo” hay “tình huống production”. Có thể gọi “demo trên tình huống sự cố trong lab mô phỏng, phát lại từ raw đã khóa”.

---

## 3. 📌 Fact sheet ngắn và ca minh họa đã kiểm chứng

### 3.1. Số khóa dùng trên hình

| Hệ | Gemini strict | Nano strict |
|---|---:|---:|
| One-Shot Dump | 21/40 = 52,5% | 13/40 = 32,5% |
| Single-Agent ReAct | 19/40 = 47,5% | 6/40 = 15,0% |
| V1 legacy | 17/40 = 42,5% | 10/40 = 25,0% |
| V2 Evidence | 16/40 = 40,0% | 5/40 = 12,5% |
| V3 Panel | 24/40 = 60,0% | 7/40 = 17,5% |
| V4 Relay | **28/40 = 70,0%** | **14/40 = 35,0%** |

- Ma trận **6 hệ × 40 ca × 2 model = 480 ô**, 0 lỗi, 0 trùng, 0 abstention; mỗi ô đủ 40.
- Raw SHA-256: `88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8`.
- V4 so Single: Δ +22,5 điểm % (Gemini, p thô 0,0352, Holm 0,3516) và +20,0 điểm % (Nano, p thô 0,0574, Holm 0,4590). KTC Newcombe 95% lần lượt [+1,0; +41,3] và [+0,9; +37,4] điểm %.
- V4 vẫn sai **12/40** ca Gemini và **26/40** ca Nano.
- Tài nguyên V4/Single: token ×0,99 và ×1,69; chi phí ×1,10 và ×1,84; độ trễ ×0,99 và ×1,13. Chi phí là ước tính từ metadata.
- Audit: hợp lệ cấu trúc **480/480**; `fault_subcategory` khớp sau chuẩn hóa **39/480 = 8,12%**; strict đúng **180/480**; fail **300**.
- Tín hiệu trên 300 ca sai: `BUDGET_EXHAUSTED` **220**, `STATIC_DIAGNOSIS_MISMATCH` **46**, `EARLY_STOP_MISDIAGNOSIS` **34**, `REPEATED_IDENTICAL_TOOL_CALL` **91**, `GROUND_TRUTH_DEVICE_NOT_PROBED` **48**, `VERIFIER_ACCEPTED_WRONG_DIAGNOSIS` **36**, `API_OR_PARSE_ERROR` **0**. Đa nhãn, chồng lấn, không cộng thành 300.

### 3.2. `PHY-02` · Nano · đã đối chiếu trực tiếp từ raw ngày 28/12

Model raw: `openai/gpt-5.4-nano-2026-03-17`. Ground truth được chấm strict: **R6 · Physical_Link**. Có đúng một dòng cho mỗi cặp `(PHY-02, Nano, hệ)`.

| Hệ | Dự đoán thiết bị | Dự đoán nhóm lỗi | Thiết bị đúng? | Nhóm đúng? | Strict |
|---|---|---|---:|---:|---:|
| One-Shot | R6 | Interface_IP_Error | Đúng | Sai | Sai |
| Single-Agent | R1 | Physical_Link | Sai | Đúng | Sai |
| V1 legacy | R4 | Physical_Link | Sai | Đúng | Sai |
| V2 Evidence | R2 | OSPF_Error | Sai | Sai | Sai |
| V3 Panel | R2 | Physical_Link | Sai | Đúng | Sai |
| **V4 Relay** | **R6** | **Physical_Link** | **Đúng** | **Đúng** | **Đúng** |

**Dữ liệu V4 được phép dùng làm trọng tâm cảnh replay:**

- Trạng thái cuối `verification_status = REVISED`; kết quả cuối vẫn strict đúng.
- `11` tool call, `11` bản ghi evidence; `prediction.evidence_ids = [E1, E5, E6, E7, E10, E11]`.
- Dự đoán nêu R6 `eth3` hướng tới H2 ở trạng thái link-layer DOWN, khuyến nghị khôi phục link R6–H2 rồi kiểm tra lại ping/HTTP.
- Ground truth `subcategory = Link_Down`, còn V4 sinh nhãn tự do `eth3_link_layer_down_to_H2`. Đây không phải khớp nguyên văn; **không đưa nhãn con lên như “đã đúng”**, cảnh chỉ chấm hai trường proposal chấm. Nếu muốn minh họa nhãn con, phải đặt chú thích rõ đó là văn bản tự do của model, không phải nhãn chuẩn.
- Cảnh minh họa phải đóng khung: **“MỘT CA MINH HỌA CÓ CHỌN LỌC · KHÔNG THAY TỔNG HỢP 480 Ô · KHÔNG CHẠY LẠI MODEL/LAB”**. Cuối cảnh nhắc V4 còn sai 12/40 và 26/40.
- `hit_cutoff` của dòng này là `true`; nếu hiện trên hình phải để cạnh chú thích “nhãn quy trình, không phải chất lượng chẩn đoán”.

---

## 4. 🎞️ Storyboard thi hành — bản mục tiêu 08:45

Tổng thời lượng dựng: **525 giây**. Lời thoại dưới đây là ý bắt buộc; P1 mới viết câu đọc hoàn chỉnh và đếm từ.

| Mã | Timecode | Giây | Hình ảnh / thao tác | Ý lời bắt buộc | Chữ khóa trên hình |
|---|---|---:|---|---|---|
| **S0** | 0:00–0:20 | 20 | Nền navy, hook `H1 ✕ HTTP H2:80`; chuyển tiêu đề và dải `480 ô · 6 kiến trúc · 2 model` | Người dùng chỉ thấy H1 không vào được HTTP tới H2:80. Làm sao tìm đúng thiết bị, nguyên nhân và tổ chức agent? | Network RCA · NT539.R11 · D3 · Nhóm 15 |
| **S1** | 0:20–1:00 | 40 | Slide bài toán; zoom thẻ triệu chứng, 7 CLI, đầu ra sáu trường; công thức strict | Đầu vào là triệu chứng; agent chỉ đọc; đầu ra thiết bị + nhóm lỗi. Strict đúng khi cả hai đúng. Đây là nghiên cứu khám phá. | `Strict = đúng thiết bị ∧ đúng nhóm lỗi` · `KHÁM PHÁ` |
| **S2** | 1:00–1:45 | 45 | Slide nền tảng; nhấn N10/FRR/OSPF/eBGP/iptables → 7 CLI read-only, trần 12 → 40 ca = 5×8 | Lab mô phỏng N10, hai model, cùng bộ tool. 40 kịch bản gieo lỗi–revert–health-check. Thiết kế khám phá, không phải production. | `N10 · 7 CLI read-only · trần 12 · 40 ca` |
| **S3** | 1:45–2:45 | 60 | Slide sáu kiến trúc; sáng theo nhịp baseline → V2 Evidence → V3 Panel → V4 Relay | Ba baseline; V2 giữ bằng chứng gốc; V3 ba chuyên gia + Judge; V4 Surveyor → Mechanism → Red-Team. Khác cách phối hợp, cùng thước đo. | `Khác cách phối hợp · cùng bộ đo` |
| **S4** | 2:45–3:30 | 45 | Slide bản đồ 480 ô; nhịp 160+160+160; hiện raw SHA badge `OFFLINE · FROZEN RAW` | 480 dòng khóa từ ba nguồn; không lỗi/trùng. Final20 đã biết, chỉ 11 ca mới hoàn toàn. Chúng tôi không chạy lại thí nghiệm trước máy quay. | `480 ô khóa · KHÔNG PHẢI HOLDOUT MÙ` |
| **S5** | 3:30–4:20 | 50 | **Ghi app chính thức:** tab đầu Full40; hiện 4 thẻ metric, bảng strict 12 dòng, cuộn xuống tài nguyên; không bấm nút lab/live | Đây là giao diện chính thức đọc từ artifact khóa, không gọi mạng. V4 dẫn ở cả hai model; bảng giữ phân số gốc. Chuyển tiếp sang mở lại một ca. | `OFFLINE · ARTIFACT KHÓA · 480/480` |
| **S6** | 4:20–5:25 | 65 | **Replay HTML tĩnh:** mở PHY-02/Nano; hiện bảng sáu hệ; focus V4; ẩn/hiện phần bằng chứng chọn lọc; hiện caveat | Cùng một ca, chỉ V4 strict đúng. V4 được Red-Team xem lại, trạng thái REVISED; evidence liên kết tới các bước đọc. Một ca không đại diện: V4 vẫn sai 12/40 và 26/40. | `MỘT CA MINH HỌA · KHÔNG ĐẠI DIỆN · KHÔNG CHẠY LẠI` |
| **S7** | 5:25–6:25 | 60 | Slide kết quả: 70,0%/35,0% kèm 28/40,14/40; cắt sang bảng KTC/p thô rồi `0/10` sau Holm/Bonferroni | V4 cao nhất ở cả hai model, Δ dương. Nhưng p thô chỉ Gemini <0,05; sau hiệu chỉnh không so sánh nào đạt; p Holm nhỏ nhất 0,352. Tín hiệu khám phá, chưa xác nhận, không nhân quả. | `KTC dương ≠ xác nhận · 0/10 sau hiệu chỉnh` |
| **S8** | 6:25–7:10 | 45 | App tab tài nguyên hoặc slide đánh đổi; focus V4 cặp hệ số, V2 Nano ×2,93 token/×3,26 chi phí; thấy nhãn quy trình | V4 không miễn phí: chi phí ×1,10 và ×1,84. V2 Nano đắt hơn nhưng strict thấp hơn Single. APPROVED hay hit_cutoff không nói chẩn đoán đúng. Chi phí là metadata, không phải hóa đơn. | `Metadata ≠ hóa đơn · nhãn quy trình ≠ chất lượng` |
| **S9** | 7:10–8:05 | 55 | App thật: mở sub-tab Failure signals và Hợp đồng đầu ra; hoặc slide backup A1/A2 nếu cần crop gọn. Hiện số kiểm toán. | Audit mới: cấu trúc480/480 nhưng nhãn con chỉ39/480; bốn trường phụ chưa chấm ngữ nghĩa. Trong300 ca sai:220 chạm trần,34 dừng sớm nhưng sai,91 gọi lặp,36 verifier vẫn duyệt sai. Là proxy, không nhân quả. | `ĐỦ CẤU TRÚC ≠ ĐỦ NGỮ NGHĨA · TÍN HIỆU LÀ PROXY` |
| **S10** | 8:05–8:45 | 40 | Slide kết luận; highlight ba bài học rồi lời cảm ơn trên nền navy | Giá trị là hạ tầng bằng chứng tái lập và sự minh bạch. V4 là ứng viên đáng kiểm chứng lại, không phải người thắng đã chốt. Tiếp theo: xác nhận độc lập/nhiều seed, chấm ngữ nghĩa có rubric. Cảm ơn hội đồng. | `Đủ dữ liệu để so sánh. Đủ minh bạch để không nói quá.` |

### 4.1. Nhịp hình bắt buộc

- Con số lớn luôn đi kèm phân số gốc; không chỉ hiện `%`.
- Sau câu “V4 dẫn đầu” phải có nhịp nghỉ ngắn rồi mới nói giới hạn; không lướt caveat.
- S6 dùng con trỏ lớn, zoom chữ tối thiểu tương đương 20–24 pt ở 1080p; không cuộn raw dài.
- Không nhạc hoành tráng, không confetti/âm thanh thắng lợi; fade tối đa 0,2–0,3 giây.
- S9 có thể bỏ nếu bị quá giờ? **Không bỏ hoàn toàn:** giữ tối thiểu một câu cấu trúc≠ngữ nghĩa trong S10. Ưu tiên cắt phần S8 chi tiết hoặc gộp S3 nếu buộc phải ngắn.

---

## 5. 🛠️ Các gói công việc và lịch thực hiện

### 5.1. Ước lượng và đầu ra kiểm đếm được

| Gói | Việc làm | Đầu ra | Thời lượng |
|---|---|---|---:|
| **P0 · Khóa nguồn & fact sheet** | Băm raw/manifest/report/slides trước quay; xác nhận lại số Mục 3; kiểm tra nguồn ca PHY-02; ghi trạng thái ffmpeg/OBS | `work/source_hashes_before.json`, `work/fact_check.csv` | 1,0 h |
| **P1 · Chốt lời thoại** | Viết từng lời đọc bám S0–S10; đếm từ/giây; duyệt câu nhạy cảm; tạo SRT nháp | `work/DEMO_SCRIPT_V2.md`, `work/storyboard_v2.csv` | 1,5 h |
| **P2 · Dựng replay HTML tĩnh** | Generator read-only chỉ từ raw/manifest; kiểm hash trước đọc; whitelist trường; sinh trang `PHY-02/Nano`; screenshot duyệt; test không network/không đường dẫn cá nhân | `work/build_case_replay.py`, `work/PHY-02_NANO_REPLAY.html`, `work/case_fixture.json`, ảnh duyệt | 2,0–2,5 h |
| **P3 · Chuẩn bị hiện trường & tổng duyệt** | Khởi động `python -m streamlit run app.py`; duyệt vị trí cuộn/crop; tắt thông báo; ghi thử 15–30 giây; duyệt nháp bằng thành viên khác | `work/preflight_checklist.md`, clip thử | 1,0–1,5 h |
| **P4 · Thu voiceover** | Một giọng, thu từng cảnh 2 take, chọn take; WAV 48 kHz; kiểm mic, hơi thở, tiếng ồn | 11 WAV + `work/voice_take_log.csv` | 1,0–1,5 h |
| **P5 · Ghi hình** | OBS hoặc công cụ ghi màn hình; từng clip rời theo shot list; ghi dư đầu/cuối; xem lại ngay | clip 1080p/30, `work/shot_log.csv`, ảnh kiểm chứng | 1,5–2,0 h |
| **P6 · Dựng** | Timeline theo storyboard; đồng bộ voice; lower-third, highlight, phụ đề; bản nháp v1 | project edit, bản dựng v1, SRT | 2,5–3,5 h |
| **P7 · QA & xuất** | Fact-check độc lập, xem một mạch, kiểm riêng tư, ffprobe, sửa, xuất final, hash, đóng gói | final MP4 + SRT + thumbnail + QA PASS + checksums | 1,5–2,0 h |

**Tổng:** khoảng **12–15 giờ người**, chưa kể buffer 1–2 giờ sửa. Với hai người làm song song nội dung/kỹ thuật, dự kiến **2–2,5 ngày làm việc**. App đã có sẵn nên tiết kiệm công dựng dashboard so với kế hoạch cũ.

### 5.2. Lịch đề xuất từ 28/12

**Ngày 1 — Khóa nội dung, dựng replay, thử máy**

- Sáng: P0 + P1; chốt lời đọc và dữ liệu PHY-02; một người độc lập soát sáu con số trọng tâm.
- Chiều: P2 dựng trang replay; chụp tĩnh tại 1920×1080; duyệt riêng tư/chữ/nghĩa. Sau đó P3 thử app và ghi test.
- Tối: P4 thu voiceover toàn bộ cảnh; backup ngay WAV và bản nháp script.

**Ngày 2 — Ghi hình chính, dựng nháp**

- Sáng: P5 ghi các clip app (S5,S8,S9), replay (S6), slide/ảnh tĩnh. Ghi cảnh khó trước; xem lại ngay, ghi lại nếu có popup/lỗi.
- Chiều: tiếp tục clip còn lại; nhập media, backup; bắt đầu P6 timeline/voice.
- Tối: xuất bản dựng v1 kèm SRT; xem một mạch, ghi log lỗi theo timecode.

**Ngày 3 — Sửa, QA, phát hành**

- Sáng: sửa lỗi nặng; khóa bản v2; chạy fact-check độc lập và kiểm riêng tư từng clip.
- Chiều: QA kỹ thuật, xem trên hai màn hình/trình phát; sửa lỗi cuối; xuất MP4 cháy phụ đề và bản clean nếu cần.
- Cuối ngày: băm file, kiểm hash nguồn không đổi, tick checklist, đóng gói. Chỉ đánh dấu final khi tất cả cổng Mục 8 đạt.

### 5.3. Vai trò mẫu cho hai người

| Vai | Người 1 | Người 2 |
|---|---|---|
| Nội dung | Chốt lời thoại, số liệu, giọng dẫn chính | Fact-check độc lập, theo dõi take/timecode |
| Kỹ thuật | Dựng replay HTML, điều khiển cảnh app | Thẩm định dữ liệu/riêng tư, ghi hình hoặc giữ shot log |
| Hậu kỳ | Dựng bản chính | QA hình–tiếng–phụ đề, duyệt final độc lập |

Nếu một người tự làm: giảm ưu tiên hiệu ứng, không cần webcam/nhạc; vẫn bắt buộc tự xem lại toàn bộ một mạch và kiểm tra riêng tư hai lượt.

---

## 6. 🧰 Hiện trường, lệnh và thiết lập ghi

### 6.1. Đã kiểm tra trên máy ngày 28/12

- `ffmpeg.exe`, `ffprobe.exe` có trên PATH.
- OBS Studio có tại `C:\Program Files\obs-studio\bin\64bit\obs64.exe` (không có trên PATH — mở bằng đường dẫn này).
- Có Chrome và Edge để mở app/HTML tĩnh.
- Python hệ thống đã chạy `streamlit.testing.v1.AppTest` với app: 0 exception. Lệnh Streamlit dùng `python -m streamlit` để không phụ thuộc PATH.

### 6.2. Mở app đúng bản chính thức

```powershell
python -m streamlit run app.py --server.port 8765
```

- Đợi trang tải xong hẳn; F11 toàn màn hình; zoom trình duyệt khoảng 100–110%, kiểm tra chữ nhỏ nhất đọc được ở 1080p.
- Chỉ dùng **tab đầu `🏁 Full40 · Sáu kiến trúc (chính thức)`** cùng các sub-tab của nó.
- Không bấm ba nút phía trên `Kiểm tra Lab`, `Dựng lại Lab`, hay bất kỳ nút live. Nếu vô tình bấm, dừng take, không dùng clip đó.
- Thanh địa chỉ chỉ là localhost, không mở DevTools/terminal. Nếu dùng Streamlit làm cảnh nền, tránh quay Windows Explorer/đường dẫn có email.

### 6.3. Trang replay tĩnh cho S6

Generator sẽ đọc đúng một dòng theo khóa `(PHY-02, Nano, system)` từ raw, kiểm hash nguồn, xuất HTML tự chứa CSS inline; không cần server. Nội dung theo thứ tự:

1. Nhãn `OFFLINE · FROZEN RAW` + `MỘT CA MINH HỌA CÓ CHỌN LỌC`.
2. Bảng sáu hệ như Mục 3.2: chỉ thiết bị, nhóm lỗi, hai dấu đúng/sai, strict. Tô rất nhẹ hàng V4, chú thích rõ không phải bảng xếp hạng chung.
3. Khoang V4: dự đoán `R6 · Physical_Link`, trạng thái `REVISED`; dòng “Đã đối chiếu hai trường proposal chấm strict”.
4. Ba thẻ bằng chứng chọn lọc từ ledger, ví dụ trạng thái `eth3` của R6 hướng H2, liên kết evidence ID tương ứng; không hiện suy luận nội bộ. Mỗi thẻ ghi nguồn `E…` khớp danh sách raw.
5. Dải caveat cố định: “Không chạy lại model/lab · không đại diện 480 ô · V4 còn sai 12/40 Gemini, 26/40 Nano”.

**Whitelist trường được hiện:** `case_id`, model alias, hệ, `gt_device`, `category`, hai dự đoán được chấm, các cờ đúng/sai strict, `verification_status`, `evidence_ids`, trích đoạn ledger đã duyệt, các đếm tool/evidence. **Không đưa:** `raw_output`, `dialogue_log`, prompt hệ thống, khóa, env, suy nghĩ nội bộ, đường dẫn tuyệt đối hay thông tin tài khoản. Trang phải mở được offline, không tài nguyên ngoài, không JS mạng; có ảnh chụp duyệt riêng tư trước khi quay.

### 6.4. OBS / máy quay màn hình

- Cấu hình Settings → Video: Base/Output **1920×1080**, FPS **30**; Output dùng recording chất lượng cao, định dạng phù hợp để hậu kỳ (ưu tiên MP4/MOV; nếu OBS cảnh báo MP4 khi crash thì ghi MKV rồi remux).
- Đặt scene theo cụm: `APP_full40`, `REPLAY_PHY-02`, `SLIDES`. Tắt mic hệ thống trong OBS nếu thu voiceover rời để tránh đúp tiếng; không quay âm thanh thông báo Windows.
- Ghi từng cảnh thành clip rời, dư 1–2 giây đầu/cuối; chụp ảnh trạng thái trước khi ghi. Kiểm tra ngay bằng mắt và `ffprobe`.
- Không có OBS cũng không chặn kế hoạch: dùng PowerPoint Record Slide Show cho cảnh slide hoặc công cụ quay màn hình sẵn có, vẫn xuất/kiểm bằng ffmpeg/ffprobe. Không lấy điện thoại quay màn hình mờ làm bản chính.

### 6.5. Thu âm

- Tai nghe có mic hoặc mic gần, phòng yên tĩnh; tắt quạt/điều hòa/điện thoại; cách mic 10–15 cm.
- Ghi thử 30 giây, xuất WAV 48 kHz; thu từng cảnh, 2 take, chọn take tốt. Không đọc nguyên văn bảng; đọc chậm các số và tên riêng.
- Mục tiêu giọng khoảng −16 LUFS integrated, true peak ≤ −1 dBTP; không dùng nhạc hoặc ambient cực nhỏ, không che phụ âm cuối.

---

## 7. ✂️ Dựng, phụ đề và chia sẻ nội bộ

1. Nhập voice từng cảnh; đặt hình theo đúng timecode Mục 4. Cắt bỏ take hỏng, phần thừa; không cắt câu caveat.
2. Slide không quay nguyên trang chữ nhỏ: zoom/crop vùng trọng tâm hoặc dùng ảnh tĩnh xuất từ PDF. Tuyệt đối không dùng slide cũ 3 hệ làm số liệu chính.
3. Cảnh app/replay dùng nhịp cắt chậm; chữ khóa/lower-third dùng navy `#12284C`, teal `#0D9488`, vàng nhấn `#D97706`; không dùng xanh=đúng/đỏ=sai cho nhãn quy trình.
4. SRT: UTF-8 có BOM nếu cần cho trình phát Windows; mỗi cue tối đa khoảng 12–20 từ/1–6 giây; kiểm dấu tiếng Việt, tên model, `Holm/Bonferroni`, `Physical_Link`.
5. Nghe thử trên tai nghe và loa; xem lại trên màn hình thứ hai. Không xuất final trước khi hết lỗi nặng.
6. Bản chính ưu tiên MP4 cháy phụ đề; có thể giữ thêm bản sạch không cháy nếu người dùng cần nộp riêng SRT. Tên phân biệt rõ `_burned` nếu có hai bản. Không publish YouTube/công khai nếu chưa được phép.

---

## 8. ✅ Cổng nghiệm thu — chỉ gọi “xong video” khi đủ hết

### 8.1. Nội dung học thuật

- [ ] Lời thoại chốt, đếm từ và thời lượng thực tế trong đích; bản cuối 08:30–09:15, không quá 09:30.
- [ ] Tên trường UIT, mã NT539.R11, D3, Nhóm 15 đúng; không lẫn báo cáo cũ ba hệ.
- [ ] Mọi số trên hình đối chiếu fact sheet ít nhất hai lượt độc lập; sáu số trọng tâm: 480/480, 0 lỗi, 28/40=70,0%, 14/40=35,0%, p Holm nhỏ nhất 0,35156, chi phí metadata không phải hóa đơn.
- [ ] Mỗi lần nhấc V4 dẫn điểm đều kèm giới hạn khám phá; có 0/10 sau hiệu chỉnh; không nói xác nhận/nhân quả/tương đương.
- [ ] S6 ghi rõ một ca có chọn lọc, không đại diện; V4 vẫn sai 12/40 và 26/40; không hậu xử lý raw.
- [ ] S9 phát biểu đúng 480/480 cấu trúc ≠ bốn trường ngữ nghĩa đã đúng; nhãn con39/480 không bị che.
- [ ] Không có câu “chạy live”, “thực nghiệm mới”, “holdout mù”, “hóa đơn thực tế”.

### 8.2. Hình, âm, phụ đề

- [ ] Toàn bộ video một mạch không tua: không popup, thông báo, con trỏ che chữ, khung chữ tràn, ảnh mờ.
- [ ] Ảnh app/replay thực ghi từ bản hiện tại; không giả mạo ảnh tĩnh thành giao diện chạy lại.
- [ ] Giọng rõ, không vỡ/ méo, không lệch hình–tiếng quá 120–150 ms; âm lượng đo được theo mục tiêu, không có tiếng lạ.
- [ ] SRT khớp lời đọc, dấu tiếng Việt, tên riêng; phụ đề hiện in đủ, không tràn hai bên.
- [ ] `ffprobe` xác nhận MP4 H.264/yuv420p 1920×1080 30 fps + AAC 48 kHz; `+faststart`; phát được trên ít nhất hai trình phát/thiết bị.

### 8.3. Riêng tư và toàn vẹn

- [ ] Rà từng clip gốc lẫn final: không có email/username, đường dẫn tài khoản, API key/token, `.env`, proxy, lịch sử trình duyệt/chat, thông báo hệ điều hành. F11 hoặc crop che thanh địa chỉ file; không quay Explorer.
- [ ] Chỉ dữ liệu whitelist của PHY-02 được hiện; ảnh chụp replay được duyệt trước khi bật ghi.
- [ ] Không bấm gọi lab/API/model; nếu có bằng chứng nhật ký tiến trình cho thấy không phát sinh chi phí thì đính kèm; không bịa log.
- [ ] Hash raw `88a978b7…811f8`, manifest, báo cáo/slide canonical trước và sau giống hệt. Đối chiếu `proposal_completion_validation_v1.json`.
- [ ] Không ghi đè tài liệu cũ. Video/dự án nháp chỉ nằm trong `video_demo/`; **không commit/push MP4 hay bản nháp lên GitHub nếu người dùng chưa yêu cầu** (file lớn/dữ liệu nội bộ). Bản bàn giao có thể nằm ngoài Git hoặc trong thư mục được loại trừ.
- [ ] Hai thành viên duyệt; người không viết kịch bản kiểm độc lập các số trọng tâm và câu giới hạn.

### 8.4. Điều kiện “xong”

Video chỉ được gọi hoàn thành khi có đủ: `final/DEMO_NT539_D3_2026_1080p.mp4`, `final/DEMO_NT539_D3_2026_vi.srt`, `final/thumbnail_1920x1080.png`, `final/SHA256SUMS.txt`, script cuối có timecode, fact-check đã duyệt, QA checklist tick hết mục bắt buộc, `ffprobe_final.json`; và **cảnh báo rõ đây là video demo phát lại dữ liệu khóa, không phải thí nghiệm mới hay bài báo đã xác nhận**.

---

## 9. 🛟 Rủi ro và phương án xử lý ngay

| Rủi ro | Phòng ngừa / xử lý |
|---|---|
| Streamlit khởi động chậm, cảnh app nhìn không mượt | Khởi động/warm trước; ghi từng clip rời; nếu sự cố kéo dài dùng phụ lục báo cáo/slide A1/A2 đã render, **không quay tab cũ thay thế** |
| Bấm nhầm nút lab trên app | Tắt mạng ngoài nếu có thể; chỉ thao tác tab đầu; thao tác chậm, chuẩn bị vị trí cuộn; bỏ ngay take có click nhầm |
| HTML lộ đường dẫn tài khoản trên thanh địa chỉ | F11/ app mode toàn màn hình, crop; kiểm tra từng frame; có thể render ảnh sạch rồi quay nhưng ghi rõ là ảnh sinh từ replay |
| Replay lộ suy luận nội bộ | Chỉ whitelist; duyệt text từng thẻ evidence, ảnh tĩnh trước khi quay; không dùng `raw_output`/`dialogue_log` |
| Nói quá hoặc sai số | Khóa lời đọc; fact-check hai người; câu giới hạn hiện cả chữ và lời; p thô không đứng một mình |
| Quá dài do thêm audit S9 | Đếm từ từng cảnh; ưu tiên giữ caveat S6/S7/S9; cắt chi tiết V2 hoặc gộp S3, không cắt 0/10 hay “một ca không đại diện” |
| Giọng rè, vấp, tiếng ồn | Thu thử 30 giây; từng cảnh 2 take; không cứu bằng nhạc to; thu lại cảnh hỏng |
| Quên backup/hỏng file | Copy media gốc ra thư mục khác sau mỗi cụm cảnh; giữ WAV/project tối thiểu đến khi final được duyệt |
| Video thành tuyên bố thực nghiệm mới | Ghi nhãn `OFFLINE · FROZEN RAW`, không bấm chạy, lời thoại S4 nói rõ không chạy lại; hồ sơ ghi đây là phát lại mẫu đã khóa |

### Bản cắt ngắn nếu hết thời gian

- Ưu tiên bản 08:45 đúng kế hoạch; chỉ hạ xuống **5–6 phút** khi thật sự quá hạn. Khi đó giữ S0/S1 rút → S3 chỉ nêu khác biệt → S5 hoặc S6 (không bỏ cả hai) → S7 đủ caveat → S9 một câu → S10. Không gọi bản cắt là bản đầy đủ; vẫn phải giữ điều kiện S6 không đại diện và 0/10.

---

## 10. 📁 Thư mục làm việc và ba việc bắt đầu ngay

```text
deliverables/NT539_D3_2026/video_demo/
├── DEMO_VIDEO_PLAN_2026.md                    # kế hoạch cũ, giữ lịch sử
├── DEMO_VIDEO_EXECUTION_PLAN_V2_2026-12-28.md # tài liệu này
├── work/
│   ├── source_hashes_before.json
│   ├── fact_check.csv
│   ├── DEMO_SCRIPT_V2.md
│   ├── storyboard_v2.csv
│   ├── build_case_replay.py
│   ├── PHY-02_NANO_REPLAY.html
│   ├── case_fixture.json
│   ├── shot_log.csv
│   ├── voice_take_log.csv
│   └── preflight_checklist.md
├── captures/             # clip màn hình gốc, ảnh chụp, tài nguyên
├── audio/                # WAV từng cảnh và take tốt
├── project/              # project edit/media nếu cần
├── qa/
│   ├── QA_CHECKLIST_2026.md
│   └── ffprobe_final.json
└── final/
    ├── DEMO_NT539_D3_2026_1080p.mp4
    ├── DEMO_NT539_D3_2026_vi.srt
    ├── thumbnail_1920x1080.png
    └── SHA256SUMS.txt
```

**Ba việc mở máy là làm được ngay:**

1. **P0:** lưu hash nguồn, duyệt lại fact sheet và riêng tư ca PHY-02/Nano.
2. **P1:** viết lời thoại đầy đủ cho S0–S10, đếm từ theo ngân sách từng cảnh.
3. **P2:** sinh trang replay HTML tĩnh từ raw và chụp ảnh duyệt ở 1920×1080 trước khi thu tiếng/ghi hình.

> Mục tiêu cuối: người xem thấy **bằng chứng mở lại được** và **giới hạn được nói rõ**, không phải một video quảng cáo “AI thắng AI”.
