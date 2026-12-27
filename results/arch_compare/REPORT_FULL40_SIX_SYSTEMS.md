# 📊 Báo cáo kiểm chứng đủ 40 ca — Sáu hệ RCA × hai model (480 ô)

**Ngày lập:** 2026-12-27 (giờ Việt Nam). **Phạm vi:** 40 ca × 2 model × 6 hệ = **480/480 ô**, một lượt chạy ghi nhận mỗi ô. **Trạng thái:** dữ liệu mới đã đóng băng; báo cáo và các dẫn xuất chỉ đọc từ raw, không gọi model/lab bổ sung.

> **Một câu kết luận:** trên đủ 40 ca, **Multi-Agent V4 Relay** có strict accuracy cao nhất ở **cả hai** model (Gemini **28/40 = 70,0%**, Nano **14/40 = 35,0%**) và hướng ghép cặp với Single-Agent là dương; đây là **tín hiệu khám phá**, không phải bằng chứng xác nhận: cả 10 so sánh đều không đạt sau hiệu chỉnh đa kiểm định, riêng Nano-V4 thậm chí p McNemar thô còn lớn hơn 0,05. Đây là **bức tranh độ phủ 40 ca**, không phải một holdout mù mới.

## 1. Tóm tắt điều hành

- **Đủ ô, không lấp dữ liệu:** 480 dòng duy nhất cho 40 ca × 2 model × 6 hệ; 12 ô mỗi ô n = 40. Tất cả **0 lỗi ghi nhận, 0 abstention, 0 khóa trùng/thiếu**. Single-Agent và V2–V4 ở 20 ca còn lại được chạy mới 160 dòng; One-Shot và Multi-Agent V1 được chạy mới đủ 40 ca (160 dòng). Final20 cũ 160 dòng giữ nguyên từng byte và chỉ được dùng lại như lát cắt lịch sử.
- **Điểm chính (strict = đúng đồng thời thiết bị và nhóm nguyên nhân):**

| Hệ | Gemini 3.5 Flash-Lite | GPT-5.4 Nano | Vị trí theo strict |
|---|---:|---:|---|
| One-Shot Dump | 21/40 (52,5%) | 13/40 (32,5%) | Cao thứ hai ở cả hai model; so sánh bổ sung, không phải multi-agent |
| Single-Agent ReAct (đối chứng) | 19/40 (47,5%) | 6/40 (15,0%) | Chuẩn ghép cặp cùng ca × cùng model |
| Multi-Agent V1 (legacy) | 17/40 (42,5%) | 10/40 (25,0%) | Thấp hơn Single ở Gemini theo điểm; cao hơn ở Nano nhưng chưa rõ ràng |
| Multi-Agent V2 | 16/40 (40,0%) | 5/40 (12,5%) | Thấp hơn Single theo điểm ở cả hai model |
| Multi-Agent V3 Panel | 24/40 (60,0%) | 7/40 (17,5%) | Hơn Single ở cả hai theo điểm; mức hơn không được xác nhận thống kê |
| **Multi-Agent V4 Relay** | **28/40 (70,0%)** | **14/40 (35,0%)** | **Cao nhất trong bốn hệ chính ở cả hai model** |

- **V4 so với Single cùng ca:** Gemini **+22,5 điểm %** (KTC Newcombe 95% **+1,0 đến +41,3**, McNemar chính xác hai phía thô **p = 0,0352**); Nano **+20,0 điểm %** (KTC **+0,9 đến +37,4**, **p = 0,0574**). Gemini-V4 đạt p thô < 0,05; Nano-V4 thì không, dù KTC dương. Cả hai đều **không đạt sau Holm/Bonferroni** (Holm lần lượt **0,3516** và **0,4590**). Cách đọc đúng là tín hiệu dương lặp lại trên hai model nhưng mỏng, không đồng nhất về tiêu chí, chưa phải khẳng định nhân quả.
- **Các hệ khác:** V3 +12,5 pp ở Gemini (p = 0,3323; KTC chứa 0) và +2,5 pp ở Nano (p = 1,0). V2 −7,5 pp ở Gemini (p = 0,5078) và −2,5 pp ở Nano (p = 1,0). V1 −5,0 pp ở Gemini (p = 0,7539), +10,0 pp ở Nano (p = 0,2891). One-Shot +5,0 pp ở Gemini (p = 0,7744), +17,5 pp ở Nano (p = 0,0391 thô, KTC chứa 0, Holm 0,3516). Không có so sánh nào trong 10 so sánh khám phá đạt sau hiệu chỉnh đa kiểm định. **Không thấy khác biệt không có nghĩa là tương đương.**
- **Đánh đổi tài nguyên:** V4 Gemini tốn chi phí ước tính **1,10×** Single nhưng dùng ít công cụ hơn (0,83×) và hơi nhanh hơn theo điểm trung bình (0,99× độ trễ). V4 Nano tốn **1,84× chi phí**, **1,69× token**, **1,13× độ trễ** so Single; không phải lựa chọn tiết kiệm ở Nano. One-Shot rất rẻ/nhanh theo metadata dòng nhưng được cấp sẵn toàn bộ dump; thời gian/chi phí tạo dump không nằm trong số liệu của nó.
- **Tính khám phá và độ vững:** đã thấy final20 và một phần ca phát triển trước khi mở rộng. Trong 20 ca bổ sung cho bốn hệ chính, có **11 ca chưa từng xuất hiện** trong dev/final của arch-compare và **9 ca đã thấy trong pilot/smoke trước đây**. Mỗi ô chỉ một lần gọi nhà cung cấp, không có lặp seed. Vì vậy báo cáo mô tả toàn bộ tập 40 ca đã khóa, không suy rộng ra ngoài 40 ca, hai model, lab Containerlab N10 mô phỏng này.

## 2. Thiết kế, câu hỏi và tính hợp lệ thống kê

### 2.1 Prereg và những gì đã biết trước khi chạy phần mới

- Prereg mở rộng `full40_extension_preregistration_v1.json` đăng ký lúc **2026-12-26T23:21:30 +07:00** (16:21:30 UTC), trước khi sinh bất kỳ dòng mới nào; SHA-256 `e36cc40f1855c41fcf3d23b5f12abb80960eeb6b7a788cc0be4b9049a8b36a5a`, 13.778 byte. Biên nhận `full40_extension_registration_receipt.json` SHA-256 `a9fdeb030f9b376fbbccdd92cab16db242a920a567e0f4cba0645419f3e1886b`.
- **Không phải holdout sạch:** trước khi đăng ký đã biết kết quả final20 của bốn hệ chính và kết quả lịch sử N10 của One-Shot/Single/V1. Vì vậy phần mở rộng là **exploratory descriptive**, không phải xác nhận tiền nghiệm độc lập. Final20 cũ vẫn là báo cáo lịch sử riêng, không bị viết lại.
- **Độ phủ phần mới:** trong 20 ca còn lại (4 ca/nhóm × 5 nhóm), 11 ca chưa từng dùng trong dev/final của arch-compare: `PHY-05, PHY-06, OSPF-05, OSPF-08, BGP-04, BGP-05, ACL-01, ACL-06, ACL-08, IFACE-04, IFACE-07`; 9 ca đã xuất hiện trong pilot/smoke trước đây: `PHY-01, PHY-03, OSPF-03, OSPF-06, BGP-01, BGP-06, ACL-03, IFACE-01, IFACE-03`. V1–V4 được phát triển với các pilot/smoke đó; One-Shot/V1 còn có lịch sử N10 riêng. Các dòng lịch sử N10/6-router/N70/N150 không được trộn vào 480 dòng này.
- **Câu hỏi chính:** trên đủ 40 ca, mỗi hệ đạt strict joint accuracy nào theo model, và V1–V4 khác Single-Agent thế nào theo cặp? Năm ứng viên so với Single gồm One-Shot, V1, V2, V3, V4 × 2 model = **10 so sánh khám phá**. Trong đó V1–V4 là 8 so sánh multi-agent; One-Shot là comparator bổ sung. Prereg không cho phép tuyên bố toàn bộ 40 ca là holdout mù, không cho phép thay final20, không suy rộng ngoài hai model/lab/một lần chạy.

### 2.2 Cùng giao thức cho phần mới, cùng evaluator đã khóa

- Cùng runner `scripts/run_benchmark.py`, lab Containerlab FRR 10 router hai host mô phỏng, cùng topology, fault injection/revert, bộ công cụ đọc, hai model `google/gemini-3.5-flash-lite` và `openai/gpt-5.4-nano-2026-03-17`, temperature 0.0, trần **12** lượt gọi công cụ. Cùng bảng giá/token usage và evaluator hiện hành; 19 tệp mã đông cứng của prereg mở rộng và 10 tệp mã đông cứng của prereg cũ đều khớp hash trước khi hợp nhất.
- **Nhóm chạy chính:** Single, V2, V3, V4 trên 20 ca còn lại = 4 hệ × 20 ca × 2 model = 160 dòng mới. **Nhóm legacy:** One-Shot Dump và Multi-Agent V1 chạy mới trên đủ 40 ca = 2 × 40 × 2 = 160 dòng. Tổng mới **320 dòng**; cộng final20 cũ 160 = **480**.
- **Chỉ số chính:** `strict_joint_correct` = dự đoán đúng **đồng thời** `faulty_device` và `fault_category`. Chỉ đúng thiết bị hoặc chỉ đúng category đều không được tính strict. Không chấm điểm subcategory, giải thích hay khuyến nghị sửa.
- **Chỉ số phụ:** top-1 thiết bị, đúng category, evidence-backed, chênh lệch ghép cặp, token, cost metadata, độ trễ, số công cụ, `hit_cutoff`, trạng thái kiểm chứng. `evidence_backed_correct` là strict **và** tên thiết bị ground truth xuất hiện trong trường công cụ được ghi; riêng One-Shot định nghĩa bằng strict vì không có tool trace. Đây không phải xác nhận của chuyên gia rằng chuỗi lập luận đúng.
- **Đơn vị phân tích:** một quan sát cho mỗi `case_id × model × system`; so sánh ứng viên với Single trên cùng ca, cùng model. Mỗi ô n = 40; mỗi cặp n = 40. API không đảm bảo tất định: kết quả là mẫu một lần chạy, không phải trung bình nhiều seed.

### 2.3 Khoảng tin cậy, kiểm định và đa so sánh

- **Wilson 95%** cho từng tỷ lệ strict của 12 ô (n = 40), tính bổ sung từ tử/mẫu; analyzer gốc không xuất Wilson. Khoảng rộng phản ánh bất định lấy mẫu hữu hạn, không phản ánh phương sai lặp lại giữa các lần gọi API.
- **Ghép cặp:** chênh lệch = accuracy ứng viên − accuracy Single, đơn vị điểm %. KTC Newcombe 95% cho chênh lệch lấy đúng công thức analyzer gốc (dựa trên Wilson biên); **McNemar chính xác hai phía** chỉ dùng các cặp bất đồng, không hiệu chỉnh liên tục, báo p thô. Hai phương pháp có thể cho tín hiệu hơi khác nhau ở biên; báo cáo nêu cả hai, không chọn một để tuyên bố.
- **Đa so sánh:** họ 10 so sánh strict khám phá (5 ứng viên × 2 model, gồm One-Shot). Báo p thô, Bonferroni và Holm. Đây không phải kiểm định xác nhận. `p > 0,05` hoặc KTC chứa 0 **không chứng minh tương đương**; n nhỏ nên một vài ca đổi trạng thái có thể đổi kết luận. Các chỉ số phụ chỉ mô tả, chưa lập họ kiểm định xác nhận.
- Không đổi ca, model, prompt, mã suy luận, cách chấm hay luật dừng sau khi thấy kết quả. Các điều chỉnh chỉ ở tầng điều phối vận hành (đường dẫn ghi, kiểm đếm checkpoint, ngưỡng chờ ngân sách) được công khai ở Mục 6; không có dòng nào bị xóa, thay hay nội suy.

## 3. Kết quả độ chính xác trên 480 ô

### 3.1 Strict và các chỉ số thành phần — mỗi ô n = 40

| Model | Hệ | Strict đúng | Strict % | Wilson 95% strict | Top-1 thiết bị | Đúng category | Evidence-backed |
|---|---|---:|---:|---:|---:|---:|---:|
| Gemini | One-Shot | 21/40 | 52,5% | 37,5–67,1% | 25 | 23 | 21 |
| Gemini | Single | 19/40 | 47,5% | 32,9–62,5% | 23 | 25 | 19 |
| Gemini | V1 | 17/40 | 42,5% | 28,5–57,8% | 23 | 22 | 17 |
| Gemini | V2 | 16/40 | 40,0% | 26,3–55,4% | 25 | 22 | 16 |
| Gemini | V3 | 24/40 | 60,0% | 44,6–73,7% | 27 | 28 | 24 |
| **Gemini** | **V4** | **28/40** | **70,0%** | **54,6–81,9%** | **31** | **32** | **28** |
| Nano | One-Shot | 13/40 | 32,5% | 20,1–48,0% | 18 | 19 | 13 |
| Nano | Single | 6/40 | 15,0% | 7,1–29,1% | 11 | 13 | 6 |
| Nano | V1 | 10/40 | 25,0% | 14,2–40,2% | 17 | 15 | 10 |
| Nano | V2 | 5/40 | 12,5% | 5,5–26,1% | 13 | 11 | 5 |
| Nano | V3 | 7/40 | 17,5% | 8,7–32,0% | 17 | 12 | 6 |
| **Nano** | **V4** | **14/40** | **35,0%** | **22,1–50,5%** | **19** | **20** | **14** |

- **V4 dẫn đầu cả hai model** và là hệ duy nhất đồng thời có top-1, đúng category, evidence-backed cao nhất ở cả Gemini và Nano trong nhóm sáu hệ. Ở Gemini V4 hơn Single 8 ca strict; ở Nano hơn 8 ca strict. Tuy nhiên KTC của từng tỷ lệ vẫn rộng và chồng lấn nhiều với các hệ khác.
- **Top-1 thiết bị không đồng nghĩa strict tốt:** Nano V3 đúng thiết bị 17/40 nhưng strict chỉ 7/40 vì category chỉ đúng 12/40; Gemini V3/V4 đúng thiết bị 27/31 và category 28/32. Ở Gemini One-Shot đúng thiết bị 25 nhưng strict 21; V2 đúng thiết bị 25 mà strict chỉ 16 do category 22. Cần đủ cả hai trục.
- **Evidence-backed gần như trùng strict:** trên 480 dòng chỉ có **một** dòng lệch: Nano V3, ca `BGP-08`, strict đúng nhưng evidence-backed không tính vì thiết bị ground truth không xuất hiện trực tiếp trong đối số `node`/`src` được ghi. Ở One-Shot, evidence-backed bằng strict theo định nghĩa. Không suy diễn chất lượng lập luận từ trường này.
- **Không có dòng lỗi hay bỏ cuộc:** cả 12 ô có `error_count = 0`, `abstention_count = 0`, `infra_retries_total = 0`, `infra_timeouts_total = 0`. Vì vậy mọi mẫu số đều tròn 40; không có ô bị loại khỏi phân tích. `hit_cutoff` là cờ chạm ngân sách/vòng, không phải lỗi hay abstention (xem Mục 5).

### 3.2 So sánh ghép cặp strict với Single — 10 so sánh khám phá, n = 40 cặp

Chênh lệch dương = ứng viên cao hơn Single. Bốn cột đếm là số cặp: chỉ ứng viên đúng / chỉ Single đúng / cả hai cùng đúng / cả hai cùng sai. p McNemar chính xác hai phía là **p thô**; Bonferroni và Holm tính trên họ 10 so sánh khám phá.

| Model | Ứng viên | Ứng viên đúng | Single đúng | Δ strict (pp) | KTC Newcombe 95% Δ (pp) | Chỉ ứng viên / chỉ Single / cả hai / cả hai sai | p thô | Bonferroni | Holm |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|
| Nano | One-Shot | 13/40 | 6/40 | +17,5 | −1,3 đến +34,9 | 8 / 1 / 5 / 26 | 0,0391 | 0,3906 | 0,3516 |
| Nano | V1 | 10/40 | 6/40 | +10,0 | −7,7 đến +27,1 | 6 / 2 / 4 / 28 | 0,2891 | 1,0000 | 1,0000 |
| Nano | V2 | 5/40 | 6/40 | −2,5 | −18,2 đến +13,3 | 5 / 6 / 0 / 29 | 1,0000 | 1,0000 | 1,0000 |
| Nano | V3 | 7/40 | 6/40 | +2,5 | −14,1 đến +19,0 | 3 / 2 / 4 / 31 | 1,0000 | 1,0000 | 1,0000 |
| Nano | V4 | 14/40 | 6/40 | **+20,0** | **+0,9 đến +37,4** | 11 / 3 / 3 / 23 | 0,0574 | 0,5737 | 0,4590 |
| Gemini | One-Shot | 21/40 | 19/40 | +5,0 | −16,2 đến +25,6 | 7 / 5 / 14 / 14 | 0,7744 | 1,0000 | 1,0000 |
| Gemini | V1 | 17/40 | 19/40 | −5,0 | −25,5 đến +16,1 | 4 / 6 / 13 / 17 | 0,7539 | 1,0000 | 1,0000 |
| Gemini | V2 | 16/40 | 19/40 | −7,5 | −27,8 đến +13,7 | 3 / 6 / 13 / 18 | 0,5078 | 1,0000 | 1,0000 |
| Gemini | V3 | 24/40 | 19/40 | +12,5 | −9,0 đến +32,5 | 11 / 6 / 13 / 10 | 0,3323 | 1,0000 | 1,0000 |
| Gemini | V4 | 28/40 | 19/40 | **+22,5** | **+1,0 đến +41,3** | 12 / 3 / 16 / 9 | 0,0352 | 0,3516 | 0,3516 |

**Đọc bảng một cách thận trọng:**

- Chỉ **hai trong 10** so sánh có p thô < 0,05: Gemini-V4 (p = 0,0352) và Nano-One-Shot (p = 0,0391). Sau hiệu chỉnh gia đình 10, **không so sánh nào còn đạt 0,05**; Holm nhỏ nhất là 0,3516. Bonferroni và Holm cho cùng kết luận bảo thủ.
- **Nano-V4 cho tín hiệu không đồng nhất giữa hai tiêu chí:** KTC Newcombe dương (không chứa 0), nhưng p McNemar thô 0,0574 > 0,05. Cặp ghép có 11 ca V4 đúng/Single sai và 3 ca ngược lại trên 40 cặp; với n nhỏ, chỉ thêm bớt một cặp bất đồng có thể đổi p. Báo cáo không tuyên bố Nano-V4 có ý nghĩa thống kê. Gemini-V4 có p thô nhỏ nhưng không sống sót hiệu chỉnh. Tương tự Nano-One-Shot p thô < 0,05 nhưng KTC chứa 0 và Holm 0,3516; không thể xem là xác nhận.
- **Hướng theo điểm:** V4 là hệ duy nhất có chênh lệch dương ở cả hai model với biên độ lớn (+22,5 và +20,0 pp) và KTC cùng phía dương. V3 cũng dương cả hai nhưng nhỏ hơn nhiều ở Nano (+2,5 pp) và KTC rất rộng; đây là tín hiệu yếu, chưa thuyết phục. V1 dương ở Nano (+10,0 pp) nhưng âm ở Gemini (−5,0 pp). V2 âm ở cả hai. One-Shot dương cả hai nhưng chỉ Nano gần ngưỡng thô và KTC vẫn chứa 0.
- **Không nhân quả, không “tương đương”:** thiết kế quan sát một lần chạy, không có can thiệp ngẫu nhiên hay nhiều seed; p lớn chỉ nói dữ liệu hiện tại chưa đủ phân biệt. Không được viết “V4 thắng có ý nghĩa thống kê”, “V2/V3 tương đương Single” hay “multi-agent nói chung tốt hơn”.

**Chỉ số phụ (mô tả, chưa hiệu chỉnh đa kiểm định):** V4 so Single ở Gemini có Δ top-1 +20,0 pp (p thô 0,0768), category +17,5 pp (p 0,0654), evidence-backed +22,5 pp (p 0,0352); ở Nano Δ top-1 +20,0 pp (p 0,0386), category +17,5 pp (p 0,0923), evidence-backed +20,0 pp (p 0,0574). V3 Gemini: top-1 +10,0 pp (p 0,4545), category +7,5 pp (p 0,6072), evidence-backed +12,5 pp (p 0,3323); V3 Nano: top-1 +15,0 pp (p 0,1460), category −2,5 pp (p 1,0), evidence-backed 0,0 pp (p 1,0). V2 âm hoặc gần bằng ở các chỉ số phụ. Các so sánh phụ chỉ củng cố mô tả “V4 có hướng tốt hơn ở nhiều chỉ số”, không tạo thêm bằng chứng xác nhận. Toàn bộ 40 hàng ghép cặp bốn chỉ số nằm trong `full40_six_systems_v1_analysis/paired_vs_single.csv` và `full40_extra_stats.json`.

### 3.3 Tách 20 ca final cũ và 20 ca bổ sung — độ ổn định, không phải xác nhận độc lập

Bốn hệ chính, strict trên n = 20 mỗi lát cắt. Cột “tổng” là tổng hai lát cắt, không phải trung bình.

| Model | Hệ | Final20 cũ (đã công bố) | 20 ca bổ sung mới | Tổng /40 |
|---|---|---:|---:|---:|
| Gemini | Single | 8/20 | 11/20 | 19/40 |
| Gemini | V2 | 7/20 | 9/20 | 16/40 |
| Gemini | V3 | 10/20 | 14/20 | 24/40 |
| Gemini | V4 | 12/20 | 16/20 | 28/40 |
| Nano | Single | 3/20 | 3/20 | 6/40 |
| Nano | V2 | 3/20 | 2/20 | 5/40 |
| Nano | V3 | 3/20 | 4/20 | 7/40 |
| Nano | V4 | 5/20 | 9/20 | 14/40 |

- **Tái tạo lịch sử:** bốn hệ chính trên 20 ca final cũ cho lại đúng 8,7,10,12 (Gemini) và 3,3,3,5 (Nano), cùng các cặp bất đồng đã công bố. Đây là kiểm tra tính nhất quán của việc hợp nhất/tách lát cắt, **không phải xác nhận độc lập lần hai**. Báo cáo `REPORT_FINAL_HOLDOUT20.md` và phân tích cũ giữ nguyên.
- **V4 dương trên cả bốn lát cắt:** Gemini V4 hơn Single 4 ca ở final (12 so 8) và 5 ca ở phần mở rộng (16 so 11); Nano hơn 2 ca (5 so 3) và 6 ca (9 so 3). Đây là lý do tín hiệu V4 có vẻ lặp lại hơn, nhưng các so sánh lát cắt n = 20 chỉ để mô tả, không thay kiểm định chính n = 40.
- **V2 kém hơn theo điểm ở phần mở rộng cả hai model:** Gemini 9 so Single 11 (−10,0 pp; p thô 0,6875; Holm 1,0), Nano 2 so 3 (−5,0 pp; p 1,0). Ở final cũ V2 là −5,0 pp Gemini và 0,0 pp Nano. Gộp lại V2 −7,5 pp Gemini, −2,5 pp Nano; không có bằng chứng V2 cải thiện strict trong dữ liệu này.
- **V3 tăng ở phần mở rộng:** Gemini 14 so 11 (+15,0 pp; p thô 0,5488; Holm 1,0); Nano 4 so 3 (+5,0 pp; p 1,0). KTC đều rộng và p lớn; đây chỉ là hướng nhẹ, không phải khẳng định.
- **V4 phần mở rộng:** Gemini 16 so 11 (+25,0 pp; p thô 0,125; Holm 0,625; KTC −3,9 đến +49,0); Nano 9 so 3 (+30,0 pp; p thô 0,0703; Holm 0,4219; KTC +1,5 đến +53,0). Ngay trong lát cắt cũng thấy sự không đồng nhất p/KTC ở biên; không dùng lát cắt này để thay thế kết luận full40.

### 3.4 One-Shot và Multi-Agent V1 legacy — chạy mới đủ 40 ca

- **One-Shot Dump** nhận toàn bộ thông tin topology/trạng thái đã dựng sẵn trong một lần gọi, không gọi công cụ. Kết quả mới: Gemini **21/40 = 52,5%**, Nano **13/40 = 32,5%**; cao thứ hai sau V4 ở cả hai model. So Single: +5,0 pp Gemini (chưa rõ), +17,5 pp Nano (p thô 0,0391 nhưng KTC chứa 0, Holm 0,3516). Đây là baseline mạnh và rất tiết kiệm trong cách tính tài nguyên của dòng, nhưng **không** tính công sức thu thập dump/chi phí chuẩn bị, và không phải một kiến trúc multi-agent.
- **Multi-Agent V1 legacy** (Planner/Investigator/Verifier theo mã hiện hành): Gemini **17/40 = 42,5%**, Nano **10/40 = 25,0%**. So Single lần lượt −5,0 pp (p 0,7539) và +10,0 pp (p 0,2891), đều chưa đủ kết luận. Trạng thái nhiều vòng/telemetry mới để trống theo schema tương thích; không suy diễn cơ chế từ các trường thiếu. Các số N10 lịch sử không được trộn vào đây.
- Cả hai hệ đều là **quan sát mới độc lập theo mã/runner khóa hiện tại** trên đủ 40 ca, nhưng lịch sử phát triển kiến trúc của chúng đã biết; không tuyên bố chúng là baseline mù chưa từng thấy.

### 3.5 Theo nhóm lỗi — mô tả vì mỗi ô mỗi nhóm chỉ có 8 ca

Số strict đúng / 8 ca mỗi nhóm; thứ tự hệ trong mỗi dòng: **One-Shot, Single, V1, V2, V3, V4**.

| Model | Nhóm lỗi | Sáu hệ (số ca strict đúng / 8) |
|---|---|---|
| Gemini | ACL_Error | 8 / 7 / 5 / 5 / 5 / 8 |
| Gemini | BGP_Error | 3 / 5 / 5 / 4 / 6 / 7 |
| Gemini | Interface_IP_Error | 3 / 1 / 2 / 2 / 7 / 4 |
| Gemini | OSPF_Error | 2 / 1 / 1 / 1 / 2 / 5 |
| Gemini | Physical_Link | 5 / 5 / 4 / 4 / 4 / 4 |
| Nano | ACL_Error | 4 / 1 / 3 / 2 / 1 / 4 |
| Nano | BGP_Error | 0 / 0 / 1 / 2 / 1 / 1 |
| Nano | Interface_IP_Error | 4 / 0 / 0 / 1 / 0 / 2 |
| Nano | OSPF_Error | 0 / 0 / 1 / 0 / 0 / 2 |
| Nano | Physical_Link | 5 / 5 / 5 / 0 / 5 / 5 |

- **Không hệ nào trội toàn bộ nhóm:** V4 Gemini đúng 8/8 ACL, 7/8 BGP và 5/8 OSPF (cao nhất các nhóm này), nhưng chỉ 4/8 Interface (kém V3 7/8) và 4/8 Physical. Nano: V4 có ACL 4/8, Physical 5/8 (đồng hạng cao nhất) và OSPF 2/8 (cao nhất nhóm), nhưng BGP chỉ 1/8 trong khi V2 đúng 2/8; V2 lại sụp Physical 0/8 dù BGP 2/8.
- **V1/V2/V3/V4 cấu trúc khác nhau, không phải sáu tên gọi cùng một quy trình.** One-Shot là dump một lần; Single ReAct một vai; V1 legacy nhiều vai với mã cũ; V2 Planner/Investigator/Verifier có vòng phản biện; V3 Panel song song–phân xử; V4 Relay phân cấp tuần tự–Red-Team Review. Báo cáo chỉ đo hành vi đầu ra/tài nguyên của các mã hiện hành, không quy kết cơ chế nhân quả hay chất lượng nội bộ từ tên hệ.
- n = 8/nhóm quá nhỏ để kiểm định hay xếp hạng nhóm. Không chọn kiến trúc chỉ vì một nhóm, đặc biệt không ngoại suy từ ACL 8/8 sang bài toán khác.

## 4. Kiểm định chính xác: đọc đúng độ bất định

1. **Tỷ lệ:** Wilson 95% ở Bảng 3.1 đều rộng. Ví dụ Gemini V4 70,0% có KTC 54,6–81,9%, vẫn có thể thấp hơn nhiều mức điểm; Nano V4 35,0% có KTC 22,1–50,5%. Các KTC chồng lấn nhiều; đây là mô tả một mẫu, không phải phân hạng chắc chắn.
2. **Ghép cặp:** McNemar chỉ dùng số cặp bất đồng. V4 Gemini: 12 ứng viên đúng/Single sai, 3 ngược lại, 16 cùng đúng, 9 cùng sai. V4 Nano: 11/3/3/23. Với 15 và 14 cặp bất đồng, p hai phía rất nhạy: 0,0352 và 0,0574. Newcombe dựa trên Wilson biên cho cả hai KTC dương; hai cách suy luận không hoàn toàn đồng nhất ở biên Nano, nên không có cơ sở tuyên bố vững chắc.
3. **Đa so sánh:** 10 so sánh khám phá không có so sánh nào đạt Holm/Bonferroni ở 0,05. Nếu chỉ nhìn 8 so sánh multi-agent cũng không biến tín hiệu yếu thành xác nhận; prereg yêu cầu báo cả gia đình 10 và giữ tính exploratory.
4. **Bất định nhà cung cấp:** mỗi ô một lần gọi, không seed lặp; KTC/phản ánh biến thiên lấy mẫu hữu hạn giữa 40 ca, không phải độ ổn định giữa các lần chạy lại API hay phiên bản model. Không thể tách “ca dễ/khó” khỏi may mắn của một lần suy luận.
5. **Giới hạn ngoại suy:** 40 ca trong một lab N10 mô phỏng, hai model cụ thể, một bộ prompt/cấu hình. Kết quả không tự động đúng cho mạng thật, model khác, bộ lỗi khác, nhiều seed hay chi phí vận hành đầy đủ.

## 5. Tài nguyên, trạng thái và tín hiệu quá trình

### 5.1 Token, chi phí ước tính, độ trễ, công cụ

Số dưới là thống kê mỗi ô n = 40. Token là tổng prompt + completion do API báo; **cost USD là metadata ước tính từ token theo bảng giá cấu hình, không phải hóa đơn thực**. Độ trễ là thời gian tường ghi trong dòng; số công cụ là tổng lượt gọi được ghi nhận. Mỗi ô một lần chạy.

| Model | Hệ | Token TB/lượt | Tổng token ô | Cost TB/lượt (USD) | Tổng cost ô (USD) | Độ trễ TB (s) | Trung vị độ trễ (s) | Công cụ TB/lượt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini | One-Shot | 27.145 | 1.085.803 | 0,008598 | 0,343909 | 1,52 | 1,437 | 0,00 |
| Gemini | Single | 58.283 | 2.331.322 | 0,018479 | 0,739179 | 30,11 | 32,453 | 9,45 |
| Gemini | V1 | 24.341 | 973.637 | 0,010326 | 0,413042 | 24,95 | 24,242 | 10,10 |
| Gemini | V2 | 45.893 | 1.835.709 | 0,016930 | 0,677211 | 28,46 | 28,908 | 8,78 |
| Gemini | V3 | 49.542 | 1.981.695 | 0,018615 | 0,744590 | 21,34 | 22,959 | 12,00 |
| Gemini | V4 | 57.558 | 2.302.315 | 0,020320 | 0,812805 | 29,70 | 29,842 | 7,88 |
| Nano | One-Shot | 23.234 | 929.350 | 0,004917 | 0,196678 | 3,34 | 2,695 | 0,00 |
| Nano | Single | 28.542 | 1.141.685 | 0,006541 | 0,261644 | 32,46 | 31,112 | 11,75 |
| Nano | V1 | 27.472 | 1.098.864 | 0,008658 | 0,346324 | 48,42 | 46,103 | 12,00 |
| Nano | V2 | 83.645 | 3.345.786 | 0,021320 | 0,852812 | 42,62 | 41,052 | 10,68 |
| Nano | V3 | 42.055 | 1.682.193 | 0,011912 | 0,476498 | 24,62 | 25,901 | 12,00 |
| Nano | V4 | 48.286 | 1.931.436 | 0,012017 | 0,480670 | 36,78 | 36,470 | 11,35 |

- **Tổng của 480 dòng:** **20.639.795 token**, cost metadata **6,345362 USD**. Final20 cũ 160 dòng là **2,540459 USD**; 320 dòng mới là **3,804903 USD** (160 main còn thiếu 2,504950 USD + 160 legacy 1,299953 USD). Tổng nhất quán với raw và manifest; không có đơn giá hay lượt gọi bù nào ngoài các dòng đã khóa.
- **So với Single cùng model (tỷ số dùng chung tử/mẫu, chỉ mô tả):**
  - **Gemini:** V1 cost 0,559×, token 0,418×, độ trễ 0,829× nhưng strict −5,0 pp. V2 cost 0,916×, token 0,787×, độ trễ 0,945×, strict −7,5 pp. V3 cost 1,007×, token 0,850×, độ trễ **0,709×**, công cụ 1,27×, strict +12,5 pp chưa chắc. V4 cost **1,100×**, token 0,988×, độ trễ 0,986×, công cụ **0,833×**, strict +22,5 pp: đắt hơn khoảng 10% nhưng dùng ít công cụ hơn và cùng tốc độ.
  - **Nano:** V1 cost 1,324×, token 0,962×, độ trễ 1,492×, strict +10,0 pp chưa chắc. V2 cost **3,259×**, token **2,931×**, độ trễ 1,313×, strict −2,5 pp: đắt hơn nhiều mà không tăng strict. V3 cost 1,821×, token 1,473×, độ trễ **0,758×**, strict +2,5 pp: nhanh hơn nhưng tốn token/tiền hơn, lợi ích accuracy chưa rõ. V4 cost **1,837×**, token **1,692×**, độ trễ 1,133×, công cụ 0,966×, strict +20,0 pp: trả nhiều tiền/token hơn để lấy hướng accuracy tốt hơn; không phải lựa chọn tiết kiệm ở Nano.
  - **One-Shot:** metadata dòng rất rẻ/nhanh (Gemini cost 0,465× Single, độ trễ 0,050×; Nano cost 0,752×, độ trễ 0,103×) nhưng **chi phí/thời gian tạo full dump dùng chung không được phân bổ vào dòng**. Không so sánh trực tiếp như một hệ tự khám phá lab; đây là một baseline mạnh về accuracy với giả định dump đã có sẵn.
- **Chi phí không đồng nhất với quota:** quota proxy ngày ghi nhận lúc đăng ký prereg còn 0,4044 USD trước reset; sau reset, lúc v4 bắt đầu dùng 2,4713/10 USD, còn 7,5287. Ảnh chụp hoàn tất trong status (updated 07:24:59 UTC) ghi dùng **3,4607/10**, còn **6,5393 USD** ngày, monthly còn **26,1379 USD**. Chênh lệch quota ngày trong các chunk v4 quan sát được cộng lại 0,9894 USD; đây là bộ đếm dùng chung của proxy, không phải hóa đơn riêng và không ép bằng cost metadata 6,345362 USD của toàn bộ 480 dòng. Báo cáo không quy toàn bộ quota cho thí nghiệm và không dùng quota thay cost.

### 5.2 Trạng thái kiểm chứng và chạm ngân sách

Đây là trường quy trình nội bộ, **không phải điểm đánh giá độc lập**. `hit_cutoff` là cờ dòng báo chạm trần ngân sách/vòng ở ít nhất một giai đoạn hoặc dùng hết trần công cụ; nó không đồng nghĩa lỗi hạ tầng hay chẩn đoán sai. Không suy nhân quả từ các nhãn trạng thái.

| Model | Hệ nhiều vòng | Trạng thái cuối (số ca) | Terminal reason (số ca) | `hit_cutoff` |
|---|---|---|---|---:|
| Gemini | V2 | `APPROVED` 40 | `approved` 40 | 27/40 |
| Gemini | V3 | `PANEL_ARBITRATED` 40 | `judge_selected` 40 | 40/40 |
| Gemini | V4 | `UPHELD` 35; `REVISED` 5 | `red_team_upheld` 35; `red_team_revision` 5 | 36/40 |
| Nano | V2 | `REJECTED` 39; `APPROVED` 1 | `verifier_round_cap` 39; `approved` 1 | 40/40 |
| Nano | V3 | `PANEL_ARBITRATED` 40 | `judge_selected` 40 | 40/40 |
| Nano | V4 | `REVISED` 19; `INCONCLUSIVE_REVIEW_FALLBACK` 15; `UPHELD` 6 | `red_team_revision` 19; `red_team_inconclusive_fallback` 15; `red_team_upheld` 6 | 40/40 |

- One-Shot và V1 legacy không có trường trạng thái nhiều vòng theo schema tương thích (40/40 dòng để trống nhãn). `hit_cutoff`: Gemini One-Shot 0, Single 0, V1 17; Nano One-Shot 0, Single 33, V1, V2, V3, V4 đều 40. Single Nano chạm ngân sách 33/40 nhưng strict chỉ 6/40; V3 chạm trần 40/40 ở cả hai model nhưng strict 24 và 7; V4 chạm 36/40 Gemini và 40/40 Nano nhưng có điểm strict cao nhất. Vì vậy `hit_cutoff` không phải thất bại tuyệt đối hay thước đo accuracy.
- `APPROVED`/`REJECTED`/`REVISED`/`REVIEW_FALLBACK` là hành vi của quy trình, không phải chứng nhận đúng/sai ground truth. `failure_modes` là heuristic của evaluator gán trên các ca strict sai (mã như `Infinite_Loop`, `Budget_Exhausted`, `Context_Bloat`… không chứng minh cơ chế đó thực sự xảy ra); báo cáo không dùng nhãn này làm nguyên nhân hay để xếp hạng. Bảng đầy đủ có trong `summary.json`/`full40_extra_stats.json`.

## 6. Toàn vẹn dữ liệu, vận hành và tái lập

### 6.1 Artifact khóa và dẫn xuất kiểm định

| Artifact | Vai trò | SHA-256 |
|---|---|---|
| `final_holdout20_v1.jsonl` · 160 dòng · 4.461.506 byte | Final20 lịch sử, giữ nguyên từng byte | `dbe9fca1a279ea58bef10cfbc3deaa364a9b226d09fe31d1dc561aedbc55612d` |
| `final_extension_remaining20_v1.jsonl` · 160 dòng · 4.486.124 byte | Main extension mới, Single/V2/V3/V4 × 20 ca × 2 model | `4d3e9474ae295e184dc646797a20da036f91a37fe8465d7d02f3a3f79b7a6f04` |
| `legacy_full40_v1.jsonl` · 160 dòng · 1.085.868 byte | Legacy mới, One-Shot/V1 × 40 ca × 2 model | `af803eba32c8b51a4998aeddb54b4aea80f0248409ca6535af94b4626f2c35ce` |
| `full40_six_systems_v1.jsonl` · 480 dòng · 10.033.498 byte | Nối nguyên byte ba raw trên; nguồn phân tích duy nhất | `88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8` |
| `full40_six_systems_v1.csv` · 481 dòng kể header · 102.939 byte | CSV xuất bởi `export_csv` gốc từ raw 480 | `ad9c0311c4f8689368c16df69fedb3d43c48d4721b8651464c68898a4cb22964` |
| `full40_six_systems_v1_manifest.json` · 5.153 byte | Manifest hợp nhất, nguồn, 12 ô, cost, chuỗi resume | `e1b8cc53749884ce95a7586390bce90c6808e006c00f42657fd3631b03899ded` |

- **Kiểm định hợp nhất:** `python results/arch_compare/finalize_full40.py` trả về `FULL40_INTEGRITY_OK`: 480 dòng, 480 khóa duy nhất, 0 lỗi, 12 ô mỗi ô 40; đối chiếu từng dòng với ground truth 40 ca và đúng quy tắc strict = top-1 thiết bị AND đúng category; kiểm token = prompt + completion; kiểm cost/độ trễ/tool không âm; so khớp toàn bộ hash mã đông cứng và artifact cũ. Manifest ghi 19 tệp mã khóa của prereg mở rộng và 10 tệp của prereg cũ đều khớp. Log: `full40_finalize.log`.
- **Phân tích gốc:** `scripts/analyze_arch_compare.py` giữ nguyên hash trong prereg, chạy một lần read-only trên raw 480; xuất `full40_six_systems_v1_analysis/summary.json` (SHA `c4562f02795101d750cb8f39535e95a98cde6643687859e7bdbb8cf4416ce27c`), `report_tables.md`, `rows.json`, và ba CSV `per_model_system.csv`, `paired_vs_single.csv`, `predictions_matrix.csv`. Log `full40_analyzer.log`. Không có `error_details`, `duplicates = []`, `unknown_systems = []`.
- **Thống kê bổ sung:** `full40_extra_stats.py` chỉ đọc raw và summary, xuất `full40_extra_stats.json` SHA `39ccb3432165c54d86cc9de78b545e0677ea7fe313fc3ad9a7ef2f867a05980e`; Wilson 12 ô, 10 cặp strict, Bonferroni/Holm, lát cắt n = 20. Nó kiểm lại McNemar độc lập, tái tạo đúng các cặp của final20 cũ, và tổng tài nguyên bằng đúng raw. Log `full40_extra_stats.log`.
- **Chốt:** không commit; nhánh `main`, HEAD vẫn `66587f69e475e756e0b8ace927bc15df5f177631`. Raw cũ và báo cáo final20 không bị sửa. Các helper vận hành/hợp nhất/thống kê mới là mã phái sinh ngoài mã suy luận đã khóa; báo cáo này là tệp mới riêng.

### 6.2 Vận hành trung thực: dừng, sửa điều phối, không gọi bù hay thay ô

Phần dưới chỉ tóm tắt các sự kiện đã lập biên bản hash tại `results/arch_compare/`; không có dòng dữ liệu nào bị làm lại, xóa hay thay bằng nguồn khác.

- **Quota và ghi nhầm thư mục:** sau reset ngày, runner hoàn tất 32 ô PHY-remaining nhưng orchestrator gốc truyền tên trần nên runner ghi vào `results/` gốc thay vì `results/arch_compare/`. Hai tệp được chuyển nguyên byte bằng `os.replace` về thư mục chuẩn; biên bản `full40_output_path_incident_v1.json`. Không mất ô, không cần gọi lại.
- **Resume v2 và WSL nguội:** v2 chỉ sửa tầng điều phối (truyền `--out` tuyệt đối, preflight/checkpoint, chặn tệp lạc), mã inference/eval/runner không đổi. Một attempt đầu gặp lỗi WSL cold-start trước khi sinh dòng nào; đã dừng, redeploy sạch, health đạt rồi mới chạy lại. V2 nhận checkpoint 32 dòng, chạy trọn **160 dòng main** 5 chunk rc0/0 lỗi, rồi chạy **32 dòng legacy PHY-all40** rc0/0 lỗi. Biên bản `full40_lab_recovery_incident_v1.json`, `full40_lab_recovery_incident_v2.json`, trạng thái lỗi cũ được lưu riêng.
- **Dừng ở legacy thứ 32 do kỳ vọng số học vận hành:** v2 kế thừa công thức `expected=(i+1)*16` của bản gốc, trong khi legacy thực tế 8 ca × 2 hệ × 2 model = **32 dòng/chunk**. Sau khi runner ghi đủ 32 dòng hợp lệ, v2 tự báo “cần 16” và thoát mã 1. Không phải thiếu/trùng dữ liệu hay lỗi model. Trạng thái được lưu `full40_orchestrator_status_attempt_v2_legacy_arithmetic.json`; biên bản `full40_legacy_arithmetic_incident_v2_to_v3.json`.
- **V3 đăng ký trước khi dùng:** chỉ sửa kỳ vọng legacy 16→32 và hỗ trợ checkpoint lũy kế; đã compile/test số học, đăng ký `full40_resume_v3_registration.json` trước khi kích hoạt. Khi chạy, v3 nạp đúng checkpoint 160 main + 32 legacy (đúng hash) nhưng kế thừa cổng khởi động đòi ≥ 8,0 USD trong khi ngày còn **7,5312 USD**, nên chuyển `waiting_quota` và sẽ ngủ tới reset dù chỉ còn 128 legacy dòng. Nó chưa gọi inference/lab và chưa đổi raw. Đã dừng an toàn PID 17720, xác minh không còn tiến trình, gỡ khóa stale; lưu `full40_orchestrator_status_attempt_v3_resume_budget_gate.json` và `full40_budget_resume_gate_incident_v3.json`.
- **V4 — chỉ sửa cổng khởi động resume:** kế thừa v3, nếu đã có checkpoint hợp lệ thì ngưỡng remaining mở màn là **0,80 USD** thay vì 8,0; lượt chạy tươi vẫn đòi 8,0; các `wait_for_budget`/dự trữ trước từng chunk giữ nguyên; không đổi call site inference/runner/lab, model, prompt, chấm điểm. Đăng ký `full40_resume_v4_registration.json` SHA `c760641314c79f24b5016fa91853180d937da516a384f63b8fef58b553b0bab6` trước khi chạy. V4 bỏ qua đúng 192 khóa đã hoàn tất (bằng chứng: 5 chunk main đầu rc0, 160 dòng, SHA/mtime không đổi) rồi gọi tiếp các khóa còn thiếu. Đây là điều chỉnh vận hành hậu kiểm được công khai, không phải thay đổi giả thuyết/thiết kế khoa học hay chọn kết quả.
- **Trạng thái cuối:** `full40_orchestrator_status.json` schema `arch-compare-full40-orchestrator-v1-resume-v4`, SHA `aa6d1523f5bd517f00a9c6df15441410a7845f1777618850daa3c546931e018f`, `stage = all_chunks_complete`, 10 chunk, tất cả `returncode = 0`, 0 lỗi, 0 trùng; script SHA v4 `7170f7d2bb79199ede0cf1e388c6afac12580d4a8c555f853d090505c71fd128`. Log `full40_orchestrator.log` là bằng chứng nối tiếp; khóa `full40_orchestrator.lock` còn lại là dấu vết phiên đã bắt đầu.
- **Thời gian phần v4:** 06:24:51–07:25:44 UTC ngày 27/12 (13:24:51–14:25:44 giờ Việt Nam); legacy inference thực tế trong v4 gồm OSPF-all40, BGP-all40, ACL-all40, IFACE-all40, mỗi chunk rc0/0 lỗi. Có cảnh báo health-check tạm thời trong lúc legacy và runner tự redeploy; các dòng cuối vẫn 0 lỗi ghi nhận và 0 infra retry/timeout trong telemetry dòng. Không dòng nào bị loại vì sự kiện hạ tầng này.
- **Không gọi bù/không đổi nguồn:** toàn bộ qua Kaggle proxy local đã chốt; không chuyển sang nhà cung cấp/model khác, không lấy kết quả lịch sử thay ô mới. Các dòng đã ghi là quan sát duy nhất của ô đó; không có seed thứ hai hay cherry-pick ca. Chi phí/quota ở Mục 5 là quan sát thực, không ép khớp.

### 6.3 Đường dẫn tái lập và kiểm định

Từ thư mục gốc dự án, các lệnh read-only/derived (không bắt buộc chạy lại nếu chỉ đọc báo cáo):

```powershell
python results/arch_compare/finalize_full40.py
python scripts/analyze_arch_compare.py results/arch_compare/full40_six_systems_v1.jsonl --out-dir results/arch_compare/full40_six_systems_v1_analysis --title "Phân tích sáu hệ RCA trên đủ 40 ca × 2 model"
python results/arch_compare/full40_extra_stats.py
python -m py_compile results/arch_compare/finalize_full40.py results/arch_compare/full40_extra_stats.py
```

Các tệp cùng thư mục `results/arch_compare/`: `full40_six_systems_v1.jsonl` (nguồn phân tích), `.csv`, `_manifest.json`, `full40_six_systems_v1_analysis/`, `full40_extra_stats.json`; toàn bộ trạng thái/incident/đăng ký vận hành nằm cạnh chúng. Báo cáo lịch sử và artifact cũ vẫn ở nguyên vị trí, không bị thay thế bởi báo cáo này.

**Kiểm thử cuối ngày 2026-12-27 (offline, không gọi API/lab):** đạt **45 test** gồm 5 test toán học analyzer gốc (`test_arch_compare_analysis.py`), 13 test giao thức V2/evidence ledger, 12 test V3 Panel/V4 Relay, 9 test project offline (parse/evaluator/topology/analyzer cũ) và 6 test hồi quy mới `tests/test_full40_artifacts.py` (SHA byte/nối nguồn/480 khóa/truth/cost/thống kê/manifest/báo cáo). `py_compile` 5 helper vận hành mới rc0. Hai kiểm thử project cần lab thật (`test_oneshot_collect_full_dump`, `test_tools_and_lab_health`) không chạy lại trong bước đóng gói read-only này; chúng không nằm trong 45 test đã nêu và không cần cho kiểm định artifact 480 ô. Dấu vân tay cuối của báo cáo, README, test và các tệp đầu ra được ghi riêng tại `full40_final_verification_v1.json`.

> **Ghi chú diễn giải cuối:** dữ liệu ủng hộ V4 là ứng viên nghiên cứu đáng theo dõi tiếp về strict accuracy, không ủng hộ tuyên bố nhân quả hay vượt trội được xác nhận thống kê. V3 cho thấy đánh đổi tốc độ–công cụ đáng nghiên cứu ở Gemini, V2 chưa cho thấy cải thiện strict, V1 và One-Shot là các baseline mạnh cần giữ trong so sánh. Giá trị lớn nhất của đợt này là **bộ đoàn hệ đủ 480 ô, toàn vẹn và minh bạch**, để mọi kết luận sau này có thể đối chiếu thay vì chọn lọc.
