> ⚠️ **BẢN LƯU LỊCH SỬ 27/12/2026 — KHÔNG DÙNG LÀM KẾ HOẠCH THI HÀNH HIỆN TẠI.**  
> App đã được cập nhật tab chính thức `Full40 · Sáu kiến trúc` và ca `PHY-02/Nano` đã được thẩm định lại từ raw ngày 28/12. Kế hoạch hiện hành là [DEMO_VIDEO_EXECUTION_PLAN_V2_2026-12-28.md](DEMO_VIDEO_EXECUTION_PLAN_V2_2026-12-28.md). Bản này giữ để truy vết; các chỗ “cấm dùng app”, “ứng viên chưa thẩm định” và đề xuất dựng viewer tổng hợp mới đã lỗi thời.

# KẾ HOẠCH SẢN XUẤT VIDEO DEMO
## NT539.R11 – Đồ án cuối kỳ – Đề tài D3 – Nhóm 15 – Bản 2026

**Ngày lập:** 27/12/2026  
**Trạng thái:** Kế hoạch để thực hiện; chưa quay, chưa dựng, chưa tạo video.  
**Nguồn sự thật:** báo cáo và slide full40 đã phát hành trong `deliverables/NT539_D3_2026/`, raw full40 và manifest đã khóa. Kế hoạch này không thay đổi bất kỳ artifact nguồn nào.

---

## 1. MỤC TIÊU VÀ ĐỊNH VỊ

### 1.1. Một câu mục tiêu

> Trong **8 phút 45 giây**, giúp giảng viên/hội đồng hiểu được bài toán RCA của D3, phân biệt sáu kiến trúc, **tận mắt thấy một ca thật trong raw đã khóa**, và hiểu vì sao kết quả được đọc là **tín hiệu khám phá chứ chưa phải bằng chứng xác nhận hay nhân quả**.

Đây là video bảo vệ/demo học thuật, không phải video quảng bá sản phẩm. Người xem phải nắm được cả ba thứ:

1. **Thiết kế khoa học:** cùng model, lab, bộ công cụ read-only và ngân sách thì sáu cách phối hợp khác nhau ở đâu.
2. **Bằng chứng:** 480 ô được hợp nhất đúng từ ba nguồn raw, kiểm định offline bằng hash/manifest/test; có thể mở lại một ca để đối chiếu.
3. **Ranh giới kết luận:** V4 Relay dẫn điểm strict trong mẫu khám phá, nhưng không so sánh nào sống sót hiệu chỉnh Holm/Bonferroni; không nói nhân quả, không nói tương đương, không suy rộng ngoài dữ liệu.

### 1.2. Khán giả và giọng điệu

- **Khán giả chính:** giảng viên phụ trách NT539.R11 và hội đồng chấm đồ án.
- **Giọng điệu:** bình tĩnh, chính xác, tự tin nhưng không cường điệu; ưu tiên giải thích “bằng gì, đo thế nào, giới hạn ở đâu”.
- **Ngôn ngữ:** tiếng Việt; giữ nguyên thuật ngữ/định danh kỹ thuật phổ biến như `strict joint`, `Evidence Ledger`, `V4 Relay`, `Holm`, `Bonferroni`, tên model.
- **Nhịp:** hình ảnh dẫn dắt, lời nói không đọc nguyên văn bảng. Mọi con số quan trọng phải hiện trên màn hình và được đọc chậm, rõ.

### 1.3. Định dạng chốt trước khi sản xuất

| Hạng mục | Khuyến nghị chốt |
|---|---|
| Thời lượng | Mục tiêu **08:45**; chấp nhận **08:30–09:15**; trần cứng **09:30** để không chạm giới hạn 10 phút của lớp |
| Khung hình | 16:9, **1920×1080**, 30 fps, progressive |
| Lời thoại | Một giọng dẫn tiếng Việt xuyên suốt, khoảng **1.150–1.250 từ**; thu rời từng cảnh |
| Phụ đề | Bắt buộc có **SRT tiếng Việt**; xuất thêm bản MP4 có phụ đề khắc trên hình để nộp an toàn |
| Hình ảnh | Slide 2026, bốn biểu đồ gốc, cảnh phát lại bằng chứng offline; hạn chế hiệu ứng động |
| Âm thanh | Voiceover mono/stereo 48 kHz; nền nhạc rất nhỏ nếu dùng; ưu tiên giọng nói rõ |
| Đóng gói | MP4 H.264/AAC; kèm SRT, script có timecode, storyboard, thumbnail, biên bản QA và SHA-256 |
| Màu sắc | Dùng lại navy/xanh/teal/vàng đồng nhất với báo cáo/slide; tránh màu gây hiểu sai “xanh = đúng, đỏ = sai” trên nhãn quy trình |

---

## 2. BỐN NGUYÊN TẮC BẤT BIẾN KHI LÀM VIDEO

### 2.1. Không chạy lại thí nghiệm trước máy quay

- Video sử dụng **artifact đã khóa**; không bấm chạy benchmark, không gọi API/model, không deploy Containerlab, không dùng quota thật.
- Không quay cảnh “Live Lab Experiment” hay cảnh deploy mới để tránh phát sinh chi phí, thời gian và rủi ro môi trường. Nếu muốn minh họa giao thức lab, dùng sơ đồ và một đoạn `tool_trace` đã có trong raw, ghi nhãn **“DỮ LIỆU DIỄN GIẢI OFFLINE”**.
- Raw và manifest phải giữ nguyên hash trước/sau khi quay và dựng.

### 2.2. Không dùng nguyên trạng Streamlit cũ cho số liệu mới

- `app.py` hiện có màn hình **Live Lab Experiment / Benchmark v3** theo baseline cũ; tài liệu README còn ghi nhận đây là giao diện N10 với banner baseline cũ.
- Vì vậy **không đưa tab benchmark cũ lên video dưới nhãn full40**; cũng không bấm nút chạy live.
- Nếu muốn có giao diện đẹp: dựng **viewer offline riêng**, chỉ đọc raw full40, không động vào `app.py` và không sửa báo cáo/slide đã phát hành. Nếu thiếu thời gian: dùng terminal/HTML tĩnh tối giản làm “evidence playback”. Không lấy giao diện cũ thay cho viewer mới.

### 2.3. Nói đúng giới hạn khoa học ở ba thời điểm

Ít nhất ba lần trên hình và trong lời thoại: mở đầu định vị đây là nghiên cứu khám phá; sau biểu đồ kết quả chính; và ở phần giới hạn/kết luận.

**Cách nói được phê duyệt:**

- “Trong bộ 480 ô đã khóa, V4 Relay có điểm strict cao nhất ở cả hai model: 70,0% với Gemini và 35,0% với Nano.”
- “Đây là tín hiệu khám phá cần kiểm chứng lại. Sau hiệu chỉnh Holm/Bonferroni, không so sánh nào trong họ 10 kiểm định đạt ngưỡng 0,05.”
- “Chi phí là ước tính từ usage metadata, không phải hóa đơn hay quota thực tế.”
- “480 ô không phải holdout mù: final20 đã được quan sát; trong 20 ca bổ sung chỉ 11 ca mới hoàn toàn, 9 ca đã gặp ở pilot/smoke.”

**Không được nói:**

- “V4 đã được xác nhận vượt trội”, “V4 chắc chắn tốt nhất”, “V4 cải thiện đúng 22,5 điểm phần trăm theo nguyên nhân”.
- “V2 kém hơn”, “các hệ tương đương” chỉ vì p > 0,05 hay KTC chứa 0; không tuyên bố tương đương.
- “Chi phí thực tế/hóa đơn”, “latency thuần suy luận”, “480 ca độc lập mới”, “holdout mù”.
- “One-Shot đã bao gồm chi phí tạo dump”, hoặc lấy số cũ N6/N70/N150/pilot trộn vào bảng full40.
- Không dùng từ tuyệt đối, giật gân hoặc suy rộng ra sản xuất thực tế.

### 2.4. Bảo mật, sạch dữ liệu và không làm lộ đường dẫn cá nhân

- Không hiển thị `.env`, API key, token, proxy credential, biến môi trường, lịch sử trình duyệt, email/tên người dùng trên thanh địa chỉ hay đường dẫn corpus.
- Khi quay terminal: dùng cửa sổ sạch, prompt trung tính như `PS NT539-D3>`, chỉ chạy lệnh tương đối trong thư mục repo; tắt title bar/breadcrumb chứa ổ đĩa nếu cần. Không quay Windows Explorer ở thư mục cha có email.
- Không đọc đầy đủ `raw_output`, `dialogue_log`, chain-of-thought nội bộ. Chỉ hiển thị các trường đã chọn để trình diễn: `case_id`, `gt_device`, `gt_category` (nếu cần), `gt_subcategory` (nếu cần), `system`, `model`, `prediction`, `tool_trace`, `evidence_ledger`, `verification_status`, `terminal_reason`, các cờ chấm điểm.
- Dùng fixture đã khử/nén từ raw, ghi rõ provenance và hash raw nguồn. Không sửa raw gốc để “cho đẹp”.
- Không commit/push video, bản nháp hay tài liệu mới nếu người dùng chưa yêu cầu.

---

## 3. BẢNG SỐ VÀ CÂU CHUYỆN ĐÃ KHÓA – FACT SHEET CHO NGƯỜI DỰNG

Chỉ dùng các giá trị sau; mọi biểu đồ, lower-third và lời thoại phải khớp nguồn `full40_extra_stats.json`, manifest và báo cáo 2026.

### 3.1. Kết quả chính

| Hệ | Gemini strict | Nano strict |
|---|---:|---:|
| V4 Relay | **28/40 = 70,0%** | **14/40 = 35,0%** |
| V3 Panel | 24/40 = 60,0% | 7/40 = 17,5% |
| One-Shot Dump | 21/40 = 52,5% | 13/40 = 32,5% |
| Single-Agent ReAct | 19/40 = 47,5% | 6/40 = 15,0% |
| V1 legacy | 17/40 = 42,5% | 10/40 = 25,0% |
| V2 Evidence | 16/40 = 40,0% | 5/40 = 12,5% |

- Ma trận: **6 hệ × 40 ca × 2 model = 480 ô khóa duy nhất**, 0 lỗi, 0 trùng, 0 abstention; 12 ô đều đủ 40 ca.
- Nguồn: 160 dòng final20 cũ nguyên byte + 160 dòng extension20 mới + 160 dòng legacy One-Shot/V1 trên đủ 40 ca.
- Tổng metadata: **20.639.795 token**, **6,345362 USD** ước tính; 320 dòng mới chiếm **3,804903 USD**; không phải hóa đơn/quota.
- **Một ô lệch strict/evidence-backed:** Nano V3 strict 7/40 nhưng evidence-backed 6/40; các ô khác bằng nhau. Nếu nhắc, gọi là cảnh báo chất lượng truy vết, không suy ra cơ chế nhân quả.

### 3.2. Ghép cặp V4 so với Single-Agent – điểm phải nói kèm nhau

| Model | Δ strict | KTC Newcombe 95% cho Δ | p thô McNemar chính xác | Holm | Bonferroni |
|---|---:|---|---:|---:|---:|
| Gemini | +22,5 điểm % | [+1,0; +41,3] điểm % | 0,0352 | 0,3516 | 0,3516 |
| Nano | +20,0 điểm % | [+0,9; +37,4] điểm % | 0,0574 | 0,4590 | 0,5737 |

- Họ khám phá có **10 so sánh**; **0/10 sống sót Holm/Bonferroni ở α = 0,05**; p Holm nhỏ nhất **0,35156**.
- Chỉ hai p thô < 0,05: V4 Gemini và One-Shot Nano; không dùng p thô làm kết luận xác nhận.
- Ở V4 so với Single: Gemini thắng riêng 12 ca / Single thắng riêng 3; Nano 11 / 3. V4 còn sai **12/40** ca Gemini và **26/40** ca Nano.
- Không kết luận tương đương khi KTC rộng hay p lớn.

### 3.3. Tài nguyên, quy trình, lát cắt

- V4 so với Single:
  - Gemini: token ×0,99; chi phí ×1,10; độ trễ ×0,99; tool ×0,83.
  - Nano: token ×1,69; chi phí ×1,84; độ trễ ×1,13; tool ×0,97.
- V2 trên Nano: token ×2,93 và chi phí ×3,26 so với Single, strict 5/40 thấp hơn 6/40.
- V3 trên Gemini: chi phí ×1,01, độ trễ trung bình 21,34 s so với 30,11 s, strict 24 so với 19.
- `hit_cutoff`: V4 Gemini 36/40, Nano 40/40; V3 cả hai 40/40; V2 Gemini 27/40, Nano 40/40. Đây là mô tả quy trình, không phải accuracy hay nhân quả.
- Theo lát cắt strict /20, V4 dương so với Single ở cả bốn phần: Gemini **12 vs 8** (+4, final20) và **16 vs 11** (+5, extension20); Nano **5 vs 3** (+2) và **9 vs 3** (+6). n=20/lát, không phải hai lần xác nhận độc lập.
- Raw SHA-256: `88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8`; manifest `e1b8cc53749884ce95a7586390bce90c6808e006c00f42657fd3631b03899ded`.

### 3.4. Ứng viên cảnh minh họa một ca

- **Ứng viên cần thẩm định lại trước khi quay:** `PHY-02`, model Nano, nhánh V4 Relay; so sánh với Single/V2/V3 cùng ca. Trong raw đã kiểm tra sơ bộ: V4 đạt strict, trong khi Single và V3 chỉ đúng root cause, V2 sai cả hai; đây là ca thuận lợi để giải thích “đúng thiết bị và đúng nhóm lỗi”.
- Chỉ dùng làm **ví dụ minh họa có chọn lọc**, không đại diện cho tỷ lệ chung. Trên hình phải ghi: “MỘT CA MINH HỌA · KHÔNG THAY THẾ TỔNG HỢP 480 Ô”. Cuối cảnh phải nhắc V4 vẫn sai 12/40 với Gemini và 26/40 với Nano.
- Khi chuẩn bị, khóa vào biên bản: dòng raw nguồn, ground truth, prediction V4, số tool, các trường được phép quay; kiểm tra không có bí mật/đường dẫn cá nhân trước khi đưa lên hình.

---

## 4. STORYBOARD CHI TIẾT – BẢN 08:45

Quy ước: thời lượng là mục tiêu dựng; lời thoại ghi ý chính, chưa phải script đọc nguyên văn. Tổng ngân sách lời khoảng 1.190 từ, chừa khoảng trống thở và chuyển cảnh.

| Mã | Thời gian | Thời lượng | Mục tiêu | Hình ảnh / thao tác dựng | Ý lời thoại bắt buộc | Câu chốt/caveat trên hình |
|---|---|---|---:|---|---|---|
| **S0** | 0:00–0:20 | 20 s | Hook bằng triệu chứng thật | Nền navy như bìa; chữ lớn `H1 ✕ HTTP H2:80`; chuyển nhanh sang tiêu đề đồ án và dải `480 ô · 6 kiến trúc · 2 model` | “Người dùng chỉ thấy H1 không vào được HTTP H2:80. Làm sao tìm đúng thiết bị và nguyên nhân gốc — và tổ chức agent ra sao?” | `Network RCA · NT539.R11 · D3 · Nhóm 15` |
| **S1** | 0:20–1:05 | 45 s | Chốt bài toán và thước đo | Slide “Bài toán: từ triệu chứng đến nguyên nhân gốc”; zoom nhẹ thẻ tình huống và ba thẻ đúng cả hai / chi phí / độ tin cậy | Đầu vào chỉ là mô tả triệu chứng; agent có 7 CLI đọc; đầu ra thiết bị + nhóm lỗi; chấm strict joint; cùng model, lab và trần tool | `Strict = đúng thiết bị ∧ đúng nhóm lỗi` |
| **S2** | 1:05–1:55 | 50 s | Tin cậy dữ liệu và lab | Slide “Nền tảng thí nghiệm có kiểm soát”; nhấn lần lượt N10/FRR/OSPF/eBGP/iptables → 7 CLI read-only + trần 12 → 40 ca = 5 nhóm × 8 | Lab N10, hai AS; 7 công cụ chỉ đọc, trần 12 lượt; 40 ca có ground truth, gieo lỗi rồi revert và health-check; thiết kế không gợi ý đáp án | `7 CLI read-only · trần 12 tool · 40 ca sạch` |
| **S3** | 1:55–3:10 | 75 s | Hiểu sáu kiến trúc trong một mạch | Slide “Sáu kiến trúc…”. Dựng theo ba nhịp: (1) sáng ba baseline One-Shot/Single/V1; (2) sáng V2 Evidence; (3) sáng V3 Panel; (4) sáng V4 Relay. Có thể dùng dissolve/box đơn giản, không bay lượn | Ba baseline trả lời ba mức phối hợp; V2 giữ bằng chứng gốc append-only để chống bóp méo; V3 chia ba lát chuyên gia rồi Judge phân xử; V4 chuyển Surveyor → Mechanism → Red-Team, vai sau được sửa và không quay lại | `Khác cách phối hợp · cùng bộ đo` |
| **S4** | 3:10–3:55 | 45 s | Giải thích đủ 480 ô và độ trong | Slide “Bản đồ 480 ô…”; lần lượt đếm 160 + 160 + 160; có thể chèn 4 giây terminal `sha256sum` hoặc badge hash kiểm tra đã quay sẵn | Giữ 160 dòng final20 cũ, bổ sung 160 dòng extension cho bốn hệ và 160 dòng legacy cho One-Shot/V1; tổng 480 khóa, 0 lỗi; nhưng final20 đã biết, chỉ 11 ca mới hoàn toàn, 9 ca đã gặp pilot/smoke | `KHÁM PHÁ / ĐỘ PHỦ · KHÔNG PHẢI HOLDOUT MÙ` |
| **S5** | 3:55–4:55 | 60 s | Demo giá trị thật: mở lại bằng chứng của một ca | **Cảnh quay chính.** Viewer offline hoặc terminal sạch: mở `PHY-02 · Nano`; hiện 1 dòng tổng hợp strict của Single/V2/V3/V4; mở V4: prediction thiết bị + nhóm lỗi, 2–3 bước tool đọc và evidence ID liên kết, trạng thái kết thúc. Không gọi mạng. Có logo góc `OFFLINE · FROZEN RAW` | “Đây không phải mô hình đang chạy lại; đây là raw đã khóa. Cùng ca này, V4 đối chiếu bằng chứng gốc rồi sửa/giữ kết luận. Nhưng một ca không chứng minh xếp hạng: V4 vẫn sai 12/40 và 26/40 ca.” | `MỘT CA MINH HỌA · KHÔNG THAY TỔNG HỢP 480 Ô` |
| **S6** | 4:55–6:05 | 70 s | Kết quả chính + ranh giới xác nhận | Nửa đầu slide “V4 Relay dẫn điểm strict…”, zoom hai ô 70,0%/35,0% và ba gạch đầu dòng; nửa sau chuyển sang slide “Tín hiệu V4 dương…”, nhấn KTC dương rồi cắt sang bảng sau hiệu chỉnh `0/10` | V4 cao nhất strict cả hai model: 28/40 và 14/40. Delta ghép cặp dương với KTC đều trên 0. Nhưng p thô chỉ Gemini < 0,05; Nano 0,0574; sau Holm/Bonferroni không so sánh nào đạt, p Holm nhỏ nhất 0,352. Đây là tín hiệu khám phá, chưa xác nhận, không nhân quả | `KTC dương ≠ đã xác nhận · 0/10 sau Holm/Bonferroni` |
| **S7** | 6:05–6:55 | 50 s | Đánh đổi tài nguyên và nhãn quy trình | Slide “Lợi thế điểm đi kèm chi phí và độ trễ”; zoom V4 cặp hệ số; cắt nhanh card V2 trên Nano. Nếu kịp, 6–8 giây highlight `APPROVED 40/40` của V2 Gemini cạnh `strict 16/40` trên slide “Chạm trần…” | V4 không miễn phí: chi phí ×1,10 ở Gemini, ×1,84 ở Nano. V2 Nano đắt ×3,26 mà strict còn thấp hơn một ca. Nhãn APPROVED hay hit_cutoff chỉ nói quy trình, không nói chẩn đoán đúng. Chi phí là metadata, không phải hóa đơn | `Chi phí metadata ≠ hóa đơn · nhãn quy trình ≠ chất lượng` |
| **S8** | 6:55–7:40 | 45 s | Độ vững và giới hạn diễn giải | Ghép gọn slide “V4 dương ở cả bốn lát cắt…” (chỉ giữ phần chart + bốn số tăng) rồi slide “Bốn giới hạn…”. Không đưa quá nhiều chữ cùng lúc | V4 dương ở cả bốn lát cắt: +4, +5, +2, +6 ca trên nền 20 ca — nhưng hai lát không độc lập. Cỡ mẫu hữu hạn, một lần chạy/ô, thiết kế khám phá, chỉ hai model và một lab | `nhất quán mô tả ≠ nhân đôi xác nhận` |
| **S9** | 7:40–8:25 | 45 s | Chốt ba bài học và bước kiểm chứng | Slide “Ba điều mang về…”; lần lượt highlight ba dải KỸ THUẬT / KHOA HỌC / ĐÁNH ĐỔI rồi khối bước tiếp theo | Giá trị lớn nhất là hạ tầng bằng chứng tái lập được; khoa học là V4 đáng kiểm chứng lại chứ chưa vô địch; hiệu năng phải đọc cùng chi phí. Tiếp theo: prereg mới, mẫu độc lập/nhiều seed, đo đủ chi phí, ablation cơ chế | `V4 = ứng viên đáng kiểm chứng lại, không phải người thắng đã chốt` |
| **S10** | 8:25–8:45 | 20 s | Kết bằng thông điệp và lời cảm ơn | Nền navy như slide cuối; hai câu lớn `Đủ dữ liệu để so sánh. Đủ minh bạch để không nói quá.`; dòng nhỏ mã nguồn/raw `github.com/baongdqu/nt539-d3-network-rca · efd93dc`; miễn phí | “Đủ dữ liệu để so sánh, đủ minh bạch để không nói quá. Cảm ơn thầy/cô và hội đồng.” | `NT539.R11 · D3 · Nhóm 15` |

### 4.1. Điểm nhấn bắt buộc trong dựng

- Khi đọc các tỷ lệ, trên hình phải có **phân số gốc** (`28/40`, `14/40`) để người xem kiểm tra lại được, không chỉ hiện phần trăm.
- Chuyển từ “dương” sang “chưa xác nhận” phải có nhịp nghỉ và đổi màu/đổi vùng rõ; không lồng tiếng lướt qua caveat.
- Cảnh demo dùng con trỏ kích thước lớn, zoom 110–125%, thao tác chậm; không cuộn raw dài. Các vùng dữ liệu được highlight bằng hộp viền.
- Không dùng nhạc nền hoành tráng hay âm thanh “thắng lợi” khi nói V4 dẫn điểm; nếu dùng nhạc chỉ là ambient rất nhỏ dưới giọng.
- Không dùng hiệu ứng “confetti”, giật/nảy, zoom nhanh gây mỏi mắt. Tối đa fade 0,2–0,3 s hoặc cắt thẳng sạch.

### 4.2. Phương án cắt ngắn nếu bị giới hạn thời lượng

- **Bản 5–6 phút:** giữ S0/S1/S2 rút gọn → S3 chỉ nêu đặc trưng khác biệt của V2/V3/V4 → S4 → S5 → S6 → S9/S10; bỏ S7 và gộp giới hạn vào một dòng ở S6/S9.
- **Bản trailer 1–2 phút:** chỉ dùng S0, một câu mỗi hệ ở S3, kết quả + caveat ở S6, câu kết S10; không gọi là bản demo đầy đủ.
- Không cắt phần hiệu chỉnh đa kiểm định, điều kiện holdout hay câu “một ca không đại diện”.

---

## 5. CẢNH DEMO OFFLINE – THIẾT KẾ TỐI THIỂU ĐỂ QUAY ĐƯỢC

### 5.1. Sản phẩm cần dựng

Đề xuất thư mục làm việc mới `deliverables/NT539_D3_2026/video_demo/` hoặc nơi làm việc tạm riêng; **không ghi đè** báo cáo, slide, manifest hiện có. Có thể dựng một trong hai tuyến:

- **Tuyến A – khuyến nghị mặc định (nhanh, ít rủi ro):** `scripts/demo_case_viewer_2026.py` chạy CLI read-only, in bảng gọn màu/không màu; quay terminal phóng to. Không cần web server.
- **Tuyến B – nếu có thêm thời gian:** viewer HTML/Streamlit **riêng**, mới hoàn toàn, read-only, trình bày đẹp hơn; cần thêm 3–5 giờ so với tuyến A. Không tái sử dụng tab Live Lab của app cũ.

Thông số chung của viewer:

1. Chỉ đọc `full40_six_systems_v1.jsonl`, manifest và extra stats; kiểm tra hash raw trước khi mở.
2. Chọn dòng theo khóa `(case_id, model, system)`; nếu thiếu/trùng/nhiều hơn một dòng thì báo lỗi rõ.
3. Màn hình 1 – **bao phủ:** 480 khóa, 6 hệ, 2 model, 12 ô × n=40, 0 lỗi; trạng thái `OFFLINE`.
4. Màn hình 2 – **ca minh họa:** nhãn ca, model, các hệ; ban đầu ẩn đáp án; khi nhấn “reveal” mới hiện ground truth và pred; với V4 hiện final structured output, vài bước tool + evidence ID tương ứng; không in toàn bộ raw suy luận.
5. Màn hình 3 – **nhắc phạm vi:** “Một ca minh họa; không đại diện. V4 còn sai 12/40 ca Gemini, 26/40 ca Nano. Đây là dữ liệu đã khóa, không phải suy luận trực tiếp.”
6. Không import thư viện gọi mạng, không đọc biến môi trường, không thực thi lệnh lab/LLM. Kiểm thử bằng mắt và bằng test read-only offline; có fixture JSON đã khử thông tin và hash.

### 5.2. Những gì tuyệt đối không quay ở cảnh demo

- Không hiện toàn bộ `raw_output`, `dialogue_log`, prompt hệ thống dài, dữ liệu suy nghĩ nội bộ; không cuộn qua màn hình có email/tên tài khoản.
- Không mở DevTools/Network Tab có token; không mở `.env`, file cấu hình proxy, lịch sử terminal; tắt thông báo hệ điều hành và cửa sổ chat.
- Không ghi hình cảnh nhập API key hay bấm gọi model; không dùng số liệu N70/N150/pilot cũ trong viewer full40.
- Không quay màn hình có thông tin cá nhân khác; nếu có webcam người dẫn thì dùng góc nhỏ ở 180–220 px cạnh dưới, không che chữ, không bắt buộc.

### 5.3. Bằng chứng cần lưu cho cảnh demo

- Đường dẫn raw + hash; dòng/khóa ca được chọn; script lệnh viewer; kết quả kiểm tra bằng tay ground truth/pred.
- Ảnh chụp tĩnh các màn hình trước khi quay để duyệt nội dung nhạy cảm/câu chữ.
- Danh sách `tool_trace`/evidence ID sẽ hiện trên hình; note rõ đã lược bỏ gì. Lưu `case_fixture.json` và hash của raw gốc.

---

## 6. KẾ HOẠCH TRIỂN KHAI, PHÂN CÔNG VÀ THỜI GIAN

### 6.1. Các gói công việc

| Giai đoạn | Việc cần làm | Đầu ra kiểm đếm được | Thời lượng ước tính |
|---|---|---|---:|
| **P0 · Khóa nguồn & audit** | Băm raw/manifest/report; đối chiếu bảng số vàng; xác nhận không sửa nguồn; ghi nhận app cũ không dùng cho full40 | `demo_source_hashes.json`, ghi chú audit | 1,0 giờ |
| **P1 · Chốt script & storyboard** | Viết lời thoại đầy đủ theo 11 cảnh, đếm từ, timecode; duyệt từng câu nhạy cảm; chốt ca minh họa | `DEMO_SCRIPT_2026.md`, `storyboard.csv`, fact-check sheet | 1,5–2,0 giờ |
| **P2 · Dựng viewer offline** | Tuyến A script CLI hoặc tuyến B giao diện read-only; fixture PHY-02/Nano đã thẩm định; test không gọi mạng | viewer + fixture + ảnh duyệt | 2–3 giờ (A) hoặc 4–6 giờ (B) |
| **P3 · Chuẩn bị hình ảnh** | Xuất slide/đồ thị sắc nét; cắt vùng zoom; chuẩn bị title/lower-third, nhãn khám phá; tách hình cho từng cảnh | thư mục `captures/`, `overlays/` | 1,5–2,0 giờ |
| **P4 · Thu voiceover** | Thu thử 30 s kiểm mic; thu từng cảnh 2 take; chọn take sạch; lưu WAV từng cảnh | 11 file WAV + bảng chọn take | 1,0–1,5 giờ |
| **P5 · Ghi hình** | Ghi slide/demo/keynote; tắt thông báo, dùng profile sạch; quay dư 1–2 s đầu/cuối mỗi cảnh; chụp ảnh kiểm tra | video nguồn 1080p/30fps, shot log | 1,5–2,0 giờ |
| **P6 · Dựng hình & âm** | Ghép theo timeline; đồng bộ tiếng; lower-third; zoom/highlight; nhạc nền mức thấp; xuất subtitle | bản dựng v1, SRT | 3,0–4,0 giờ |
| **P7 · QA & xuất bản** | Soát số, chính tả, riêng tư, âm lượng, frame; sửa; xuất final; băm file; đóng gói | MP4 cuối, SRT, thumbnail, QA PASS, manifest video | 1,5–2,0 giờ; buffer sửa 1–2 giờ |

**Tổng người-giờ:** khoảng **13–17 giờ** cho tuyến A, chưa tính buffer sửa; tuyến B cộng thêm 2–3 giờ. Với nhóm hai người, có thể làm trong **2,5–3 ngày làm việc**; riêng edit/QA nên làm sau khi đã khóa hình.

### 6.2. Lịch đề xuất trong 3 ngày

**Ngày 1 – Khóa nội dung và dựng công cụ demo**

- Sáng: P0 + chốt fact sheet + thẩm định ca `PHY-02/Nano`; viết script.
- Chiều: dựng viewer offline, chụp ảnh duyệt; xuất slide/đồ thị sẵn sàng; test thiết bị mic/quay.
- Cuối ngày: duyệt script lần 1, kiểm tra câu chữ số liệu bằng file fact check; chưa thu chính thức nếu chưa khóa.

**Ngày 2 – Thu và ghi hình**

- Sáng: thu voiceover từng cảnh; sửa ngay các từ khó/đọc sai; chọn take.
- Chiều: ghi hình màn hình theo shot list; chụp shot log; kiểm tra file ghi được ngay sau mỗi cụm cảnh.
- Cuối ngày: backup toàn bộ capture/audio; bắt đầu ráp timeline.

**Ngày 3 – Dựng, QA, xuất bản**

- Sáng: dựng hình/âm, phụ đề, lower-third, hiệu ứng tiết chế; xuất bản v1.
- Chiều: QA kỹ thuật + QA học thuật + xem trên loa/màn hình khác; sửa; xuất final.
- Cuối ngày: duyệt cả nhóm, băm file, đóng gói và ghi biên bản.

### 6.3. Phân công mẫu cho nhóm hai người

| Vai | Nguyễn Duy Quốc Bảo | Huỳnh Vũ Khánh Hưng |
|---|---|---|
| Nội dung khoa học | Chốt số, script, câu chữ caveat | Fact-check độc lập từng số/câu |
| Kỹ thuật demo | Dựng viewer offline/fixture | Thẩm định ca, kiểm tra không lộ dữ liệu |
| Thu âm | Giọng dẫn chính (hoặc thỏa thuận đổi vai) | Theo dõi lỗi phát âm/take, đánh dấu timecode |
| Ghi hình | Điều khiển cảnh demo | Ghi hình/giữ shot log |
| Dựng & QA | Dựng bản chính | QA kỹ thuật/riêng tư, duyệt final độc lập |

Khuyến nghị một giọng dẫn chính để nhất quán; nếu hai người thay phiên thì chia theo khối rõ (ví dụ Bảo dẫn kỹ thuật, Hưng dẫn giới hạn/kết luận) và cùng chuẩn giọng/timecode.

---

## 7. THIẾT BỊ, PHẦN MỀM VÀ THÔNG SỐ KỸ THUẬT

### 7.1. Hiện trạng đã kiểm tra

- Máy đã có `ffmpeg.exe` và `ffprobe.exe`; có Chrome/Edge để mở viewer HTML offline nếu chọn tuyến B.
- Dự án **chưa có video demo nào** trong `deliverables/`; đây là sản phẩm mới.
- Không giả định OBS hoặc phần mềm dựng chuyên dụng đã cài; nếu dùng cần kiểm tra riêng. Có thể ghi bằng PowerPoint Record Slide Show/công cụ quay màn hình sẵn có; dựng bằng công cụ phù hợp, xuất bằng ffmpeg.

### 7.2. Thiết lập ghi hình

- 1920×1080, khung 16:9, 30 fps; tắt thông báo hệ điều hành, cập nhật tự động, chat; tắt âm thanh hệ thống ngoài ý muốn.
- Con trỏ lớn hơn bình thường, di chuyển chậm; không rung/lắc; click vào vùng quan trọng sau khi đã dừng nhẹ.
- Ghi từng cảnh riêng, giữ 1–2 s padding đầu/cuối để cắt; chụp clip 5 s kiểm tra mic/hình/tiếng trước khi ghi chính.
- Voiceover thu bằng tai nghe có mic khuếch đại tốt, phòng yên tĩnh, cách mic 10–15 cm, tắt quạt/điện thoại; lưu WAV chưa nén cho từng cảnh.

### 7.3. Chuẩn xuất và lưu trữ

- **Video chính:** MP4, H.264 High, pixel format `yuv420p`, 1920×1080, 30 fps, khoảng 6–10 Mbps, AAC-LC 192 kbps 48 kHz stereo, `+faststart`.
- **Phụ đề:** SRT UTF-8, timecode `HH:MM:SS,mmm`, tối đa khoảng 18–20 từ/dòng, mỗi cue 1–6 s; giữ dấu tiếng Việt đầy đủ; XP.
- **Âm lượng:** voice rõ, không vỡ tiếng; mục tiêu voice khoảng −16 LUFS integrated, true peak ≤ −1 dBTP; nhạc nền (nếu có) thấp hơn voice 20–24 dB và không che phụ âm cuối.
- **Tên file đề xuất:** `DEMO_NT539_D3_2026_1080p.mp4`; `DEMO_NT539_D3_2026_vi.srt`; `thumbnail_1920x1080.png`; đặt trong `deliverables/NT539_D3_2026/video_demo/final/`.
- **Bàn giao kèm:** script bản cuối có timecode, storyboard, fact-check sheet, QA checklist đã ký tên, SHA-256 tất cả file cuối, ghi chú nguồn raw hash. Có thể có bản mp4 không cháy phụ đề và bản có cháy phụ đề.

---

## 8. CHECKLIST KIỂM ĐỊNH TRƯỚC KHI PHÁT HÀNH

### 8.1. Cổng nội dung học thuật – bắt buộc 100%

- [ ] Tên đề tài, UIT, mã môn NT539.R11, D3, Nhóm 15, họ tên đúng chính tả; không lẫn số liệu báo cáo cũ 3 hệ với báo cáo mới 6 hệ.
- [ ] Mọi con số trên hình đọc lại được từ fact sheet; kiểm chứng độc lập ít nhất hai lượt (người nói và người khác duyệt).
- [ ] Mọi lần nhắc V4 dẫn điểm đều có ngữ cảnh **khám phá/độ phủ** và nói rõ chưa sống sót Holm/Bonferroni; hiển thị đủ `0/10`.
- [ ] Không có câu “xác nhận/nhân quả/tương đương/tốt nhất chắc chắn”; không suy rộng ra N70/N150/ngoài dữ liệu.
- [ ] Chi phí ghi rõ “ước tính từ metadata, không phải hóa đơn”; One-Shot không bị ngụ ý đã gồm chi phí dump.
- [ ] Cảnh một ca có nhãn không đại diện, không cắt ghép để tạo cảm giác mọi ca đều như vậy.
- [ ] Tổng thời lượng trong đích; không cắt mất các câu caveat quan trọng.

### 8.2. Cổng hình ảnh, âm thanh, phụ đề

- [ ] Xem toàn bộ một mạch không tua, ghi danh sách lỗi theo timecode; sửa hết lỗi nặng, quyết định lỗi nhẹ có chấp nhận.
- [ ] Chữ nhỏ nhất trên hình đọc được ở 1080p; các bảng/biểu đồ được zoom, không bắt người xem đọc chữ 6–8 pt nguyên bản.
- [ ] Không overlap/cắt chữ, không lộ thanh scrollbar xấu, không có thông báo popup; con trỏ không che số/tiêu đề.
- [ ] Giọng rõ, tốc độ vừa; không vấp âm cuối, không méo tiếng, không lệch hình–tiếng quá 120–150 ms; không có nhạc chèn át lời.
- [ ] Phụ đề khớp chính tả/dấu, không sai tên riêng, không có cue quá ngắn khó đọc hoặc quá dài tràn màn hình.
- [ ] Export test trên ít nhất hai trình phát/màn hình; màu tối vẫn đủ tương phản; kiểm tra bằng ffprobe.

### 8.3. Cổng riêng tư, toàn vẹn và pháp lý nội bộ

- [ ] Rà từng clip gốc và final: không có API key/token, `.env`, email/username/đường dẫn cá nhân, ố quay, thông báo riêng tư, cửa sổ chat khác.
- [ ] Không có thông tin nội bộ ngoài phạm vi đồ án; dùng nhạc pixel/royalty-free hoặc không nhạc; giấy phép âm thanh lưu kèm.
- [ ] Hash raw/manifest/extra/báo cáo/slide trước và sau quay/dựng giống hệt; chứng minh video không sửa nguồn.
- [ ] Toàn bộ artifact nguồn và final nằm trong repo/workspace; không commit/push nếu người dùng không yêu cầu.
- [ ] Lưu bản gốc project edit + proxy/voice gốc tối thiểu trong ngày; chỉ final được đánh dấu phát hành.

---

## 9. RỦI RO VÀ PHƯƠNG ÁN DỰ PHÒNG

| Rủi ro | Dấu hiệu | Phòng ngừa / xử lý |
|---|---|---|
| Quay nhầm giao diện cũ, số baseline khác full40 | Viewer hiện “Benchmark v3”, Live Lab hoặc số 6 router | Cấm dùng app cũ; chỉ viewer full40 mới; P0 đối chiếu screenshot trước khi quay |
| Viết sai số hoặc nói quá kết quả | Script có “xác nhận”, “vô địch”, p thô bị dùng kết luận | Fact sheet có sẵn; khóa câu chữ; mỗi cảnh QA hai người; cắt bỏ nếu nghi ngờ |
| Cảnh demo không đủ thời gian hoặc rối | Quá nhiều dòng raw, viewer khó nhìn | Tuyến A CLI tối giản; chỉ 2–3 bước tool + 1 evidence; quay dư thời gian và cắt sít |
| Lộ email/tên máy/khóa | Thanh tiêu đề, terminal, browser, file picker | Cửa sổ sạch, prompt giả lập, crop title; xem lại từng clip trước khi đưa vào timeline |
| Chất lượng âm thanh kém | Rè, vọng, tiếng quạt, vấp nhiều | Thu thử 30 s, chọn phòng yên tĩnh, thu từng cảnh, làm lại take; không cứu bằng nhạc to |
| Video quá dài | Tổng narration >9:15 hoặc cảnh S5/S6 too slow | Đếm từ ngân sách từng cảnh; cắt lặp ý; ưu tiên giữ caveat và demo; dùng phương án cắt ngắn |
| Lệch đồng bộ tiếng–hình, lỗi codec | ffprobe/SA notify | Dựng theo clap/mốc rõ; xuất thử 15 s kiểm tra; final chạy ffprobe và xem lại toàn bộ |
| Hết thời gian làm UI đẹp | đang cài/streamlit quá lâu | Timebox tuyến B tối đa 4–6 giờ; quá hạn chuyển tuyến A ngay, không lấy app cũ thay thế |
| Quên khóa nguồn / sửa nhầm | Hash thay đổi, git dirty | Chỉ đọc nguồn; nếu cần fixture thì ghi file mới trong video_demo; so sánh hash trước/sau |
| Lộ thông tin từ raw | `raw_output` dài chứa prompt/credentials | Không quay raw thô; chỉ trường trắng đã chọn; kiểm tra ảnh tĩnh trước khi ghi |

---

## 10. DANH SÁCH ĐẦU VIỆC BÀN GIAO VÀ TIÊU CHÍ “XONG”

### 10.1. Thư mục làm việc đề xuất

```text
deliverables/NT539_D3_2026/video_demo/
├── DEMO_VIDEO_PLAN_2026.md          # tài liệu này
├── work/
│   ├── DEMO_SCRIPT_2026.md           # lời thoại đầy đủ có timecode/cảnh
│   ├── fact_check_2026.csv           # từng số/câu -> nguồn -> người duyệt
│   ├── case_fixture.json             # trường được phép hiện từ raw, có provenance/hash
│   └── shot_log.csv                  # clip, take, thời lượng, ghi chú
├── captures/                         # ảnh/clip màn hình gốc
├── audio/                            # WAV voice từng cảnh
├── project/                          # project edit (nếu có) + asset
├── qa/
│   ├── QA_CHECKLIST_2026.md          # tick đầy đủ, ghi lỗi/cách sửa
│   └── ffprobe_final.json
└── final/
    ├── DEMO_NT539_D3_2026_1080p.mp4  # bản chính có phụ đề khắc trên hình (nếu đồng ý)
    ├── DEMO_NT539_D3_2026_vi.srt
    ├── thumbnail_1920x1080.png
    └── SHA256SUMS.txt
```

### 10.2. Điều kiện bàn giao

Video được gọi là **hoàn thành** khi:

1. `ffprobe` xác nhận MP4 đúng 1920×1080, 30 fps, H.264/yuv420p, có AAC; thời lượng trong đích; `+faststart` và phát được trên ít nhất hai thiết bị/trình phát.
2. File MP4 + SRT + thumbnail + script cuối + fact-check + QA checklist tồn tại, mở được, hash ghi đủ.
3. Cả hai thành viên duyệt nội dung; riêng người không phải người viết kịch bản kiểm tra độc lập tối thiểu sáu số trọng tâm: 480/480, 0 lỗi, 28/40–70,0%, 14/40–35,0%, p Holm nhỏ nhất 0,3516, chi phí là metadata/không phải hóa đơn.
4. Không còn lỗi riêng tư/khóa, không còn câu chữ trái caveat; mọi checklist bắt buộc ở Mục 8 đã tick.
5. Không sửa nguồn đã khóa; manifest/video ghi rõ đây là sản phẩm demo mới, không thay thế báo cáo/slide 2026 và không phải bằng chứng thực nghiệm mới.

### 10.3. Ba việc bắt đầu ngay khi triển khai

1. **Khóa fact sheet + thẩm định ca `PHY-02/Nano`:** in trường ground truth/dự đoán/tool/evidence dự kiến, duyệt câu chữ S5 trước khi viết giao diện.
2. **Viết lời thoại bản 08:45:** bám bảng S0–S10, đếm từ; duyệt các câu về Holm/Bonferroni và một ca minh họa.
3. **Dựng tuyến A trước:** CLI viewer read-only chạy được từ raw, chụp màn hình duyệt; chỉ mở tuyến B/UI đẹp khi tuyến A đã đạt và còn thời gian.

> **Tinh thần dựng video:** cho người xem thấy cả chất lượng công việc lẫn sự trung thực của kết luận. Thành tựu của đồ án không phải “chọn ra người thắng cuối cùng”, mà là xây được ma trận bằng chứng đủ rộng để so sánh, đủ chặt để tái lập và đủ minh bạch để không nói quá điều dữ liệu cho phép.
