# 📊 Báo cáo cuối — So sánh Single-Agent với ba kiến trúc multi-agent trên final holdout20

**Ngày lập:** 2026-12-26 (giờ Việt Nam). **Phạm vi:** 20 ca giữ riêng × 4 hệ × 2 model = **160/160 lượt hoàn tất**, một lượt mỗi ô. **Trạng thái:** dữ liệu đã đóng băng; báo cáo này không chạy thêm, không thay ca, không sửa kết quả.

## 1. Tóm tắt điều hành

Câu hỏi là liệu ba cơ chế multi-agent khác nhau có cải thiện độ chính xác chẩn đoán so với một ReAct agent đơn lẻ hay không. Kết quả trung thực là **có tín hiệu tích cực rõ nhất ở V4, một tín hiệu tiết kiệm chi phí–độ trễ ở V3, còn V2 không cải thiện strict accuracy**; tuy nhiên **không so sánh nào đạt ý nghĩa thống kê** và khoảng tin cậy đều rộng.

| Hệ | Gemini 3.5 Flash-Lite: strict | So với Single | GPT-5.4 Nano: strict | So với Single | Nhận định ngắn |
|---|---:|---:|---:|---:|---|
| Single-Agent (đối chứng) | 8/20 (40.0%) | — | 3/20 (15.0%) | — | Chuẩn so sánh cùng ca, cùng model |
| V2 — Planner/Investigator + Evidence Verifier | 7/20 (35.0%) | −5.0 pp | 3/20 (15.0%) | 0.0 pp | Kém hơn về điểm ở Gemini, hòa ở Nano; chưa thuyết phục |
| V3 — Parallel Specialist Panel + Adjudicator | 10/20 (50.0%) | +10.0 pp | 3/20 (15.0%) | 0.0 pp | Tăng điểm Gemini, hòa Nano; rẻ và nhanh hơn ở Gemini |
| V4 — Hierarchical Diagnostic Relay | **12/20 (60.0%)** | **+20.0 pp** | **5/20 (25.0%)** | **+10.0 pp** | Điểm tốt nhất cả hai model; bằng chứng thống kê còn yếu, Nano tốn kém hơn |

- **V4** là ứng viên có điểm strict cao nhất ở **cả hai model**, với paired risk difference lần lượt **+20.0 pp** (KTC Newcombe 95% cho chênh lệch: **−10.2 đến +45.6 pp**, McNemar chính xác hai phía **p = 0.2891**) và **+10.0 pp** (KTC **−15.2 đến +34.0 pp**, **p = 0.6875**). Cả hai KTC đều chứa 0: đây là hướng có lợi, chưa phải bằng chứng thống kê để khẳng định V4 thắng.
- **V3** tăng **+10.0 pp** ở Gemini (KTC **−19.3 đến +37.0 pp**, **p = 0.6875**) và hòa strict ở Nano. Với Gemini, V3 dùng ít token hơn, chi phí ước tính **0.938× Single**, độ trễ **0.732× Single**; đổi lại luôn dùng hết trần 12 lượt gọi công cụ. Đây là lựa chọn tiết kiệm đáng thử nếu ưu tiên chi phí/độ trễ, nhưng lợi ích accuracy chưa được xác nhận thống kê.
- **V2** thấp hơn Single **−5.0 pp** ở Gemini (KTC **−32.2 đến +23.3 pp**, **p = 1.0000**) và hòa **0.0 pp** ở Nano (**p = 1.0000**). V2 tiết kiệm token/chi phí cho Gemini nhưng ở Nano lại tốn khoảng **3.022× chi phí Single** mà không tăng strict. Dữ liệu final không ủng hộ V2 như một cải tiến accuracy hay hiệu quả chi phí.
- Kết luận thực dụng: **V4 là ứng viên nghiên cứu số một nếu mục tiêu là accuracy**; **V3 là phương án nhẹ hơn đáng cân nhắc cho Gemini**; **V2 chưa nên chọn cho mục tiêu strict accuracy** dựa trên mẫu này. Không kiến trúc nào vừa vượt trội có ý nghĩa thống kê vừa rẻ hơn trên mọi model. Single-Agent vẫn là baseline mạnh và tiết kiệm ở Nano.
- **Quy mô bằng chứng:** 20 ca/model/hệ là mẫu nhỏ; đây là **subset holdout20 của bộ 40 ca, không phải ước lượng đầy đủ 40 ca**. Mọi kiểm định là exploratory, chưa hiệu chỉnh đa so sánh. Các trạng thái duyệt nội bộ như `APPROVED` hay `REVISED` không đồng nghĩa chẩn đoán đúng.

## 2. Thiết kế đo lường và tính hợp lệ thống kê

### 2.1 Câu hỏi, đối tượng và đối chứng

- **Giả thuyết đã đăng ký trước khi tạo bất kỳ dòng final nào:** ba kiến trúc multi-agent có cấu trúc khác nhau cải thiện strict joint RCA accuracy so với một ReAct agent đơn lẻ trên cùng ca, model, lab và ngân sách công cụ; multi-agent có thể tốn kém hơn.
- **Hai model:** `google/gemini-3.5-flash-lite` và `openai/gpt-5.4-nano-2026-03-17`.
- **Bốn hệ:** `single_agent` (đối chứng), `multi_agent_v2`, `multi_agent_v3_panel`, `multi_agent_v4_relay`.
- **Kiểm soát:** cùng 20 ca, cùng topology Containerlab FRR 10 router và hai host H1/H2, cùng bộ công cụ đọc và lab injection/revert, nhiệt độ cấu hình 0.0, trần gọi công cụ 12. Mỗi ô được chạy một lần theo prereg; kết quả là quan sát của một lần chạy nhà cung cấp, không phải trung bình nhiều seed.
- **Đơn vị phân tích:** một quan sát ghép cặp theo `case_id × model × hệ`; so sánh mỗi ứng viên với Single trên cùng ca, cùng model. Mỗi so sánh có n = 20 cặp.

### 2.2 Chọn ca, thời điểm khóa và tính độc lập tương đối

Prereg có `schema = "arch-compare-final-preregistration-v1"`, ghi lúc **2026-12-26T20:26:32.654790+07:00** (tức **13:26:32.654790 UTC**), trạng thái *fixed before any final-subset row was generated*. Toàn bộ nội dung và hash được lưu tại [final_preregistration_v1.json](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_preregistration_v1.json>).

- Bể chọn gồm **31 ca chưa từng dùng trong pilot/dev** của bộ 40 ca. Không dùng 9 ca đã thấy trong phát triển.
- Trong từng nhóm trong 5 nhóm, xếp hạng các ca chưa dùng theo 12 ký tự hex đầu của `SHA256("arch-compare-final-v1|" + case_id)` và lấy **4 ca nhỏ nhất**, không xem kết quả của các ca này trước khi chốt. Cách này cho **20 ca cân bằng, 4 ca/nhóm**, không thiên theo outcome.
- Danh sách ca đã khóa: `ACL-02, ACL-04, ACL-05, ACL-07`; `BGP-02, BGP-03, BGP-07, BGP-08`; `IFACE-02, IFACE-05, IFACE-06, IFACE-08`; `OSPF-01, OSPF-02, OSPF-04, OSPF-07`; `PHY-02, PHY-04, PHY-07, PHY-08`.
- Prereg ghi rõ **không claim toàn bộ 40 ca**; lý do chọn subset là quota API còn lại trong ngày không đủ cho 320 ô của bộ đầy đủ (40 × 4 × 2). Pilot, smoke, và các lần chạy cũ chỉ dùng phát triển và **không được trộn** vào bất kỳ con số hay kiểm định nào dưới đây.
- Dù 20 ca final chưa từng được quan sát, việc chọn kiến trúc, rubric và một số siêu tham số đã diễn ra sau pilot/dev trên cùng benchmark. Vì vậy đây là **holdout nội bộ có nguy cơ overfit lựa chọn**, không phải xác nhận ngoài trên phân phối mới.

### 2.3 Chỉ số, kiểm định và đa so sánh

- **Chỉ số chính:** `strict_joint_correct` = dự đoán đúng **đồng thời** thiết bị lỗi chính xác và nhóm nguyên nhân (`fault_category`). Chỉ đúng thiết bị hoặc chỉ đúng category đều tính là strict sai. Không chấm điểm subcategory, giải thích nguyên nhân hay khuyến nghị sửa trong điểm chính.
- **Chỉ số phụ:** `top1_device_correct`; `root_cause_correct` (chỉ đúng category); `evidence_backed_correct`; chênh lệch nguy cơ ghép cặp, KTC; token, chi phí ước tính, độ trễ, số công cụ, lỗi/abstention và trạng thái kiểm chứng.
- **Kiểm định chính:** McNemar chính xác hai phía trên số cặp bất đồng; KTC Newcombe 95% cho paired risk difference (phương pháp 10 trong analyzer). KTC Wilson 95% cho từng tỷ lệ strict được tính bổ sung chỉ từ tử/mẫu trong báo cáo này; analyzer gốc không xuất Wilson.
- **Đa so sánh:** 6 so sánh chính ứng viên × model được chỉ định trước; báo cáo p thô, không hiệu chỉnh. Cả 6 p đều **> 0.05**; nếu áp Holm/Bonferroni thì kết luận càng bảo thủ. Cộng thêm 18 so sánh phụ cũng đều **p ≥ 0.2890625** khi chưa hiệu chỉnh. Vì vậy toàn bộ đọc là **exploratory**, không có tuyên bố khác biệt có ý nghĩa thống kê.
- **Không diễn giải p lớn là tương đương:** n = 20, độ phân giải kém, KTC rất rộng. “Không thấy khác biệt” ở đây chỉ có nghĩa dữ liệu chưa đủ để kết luận khác biệt.
- **Không sửa sau khi thấy kết quả:** không đổi ca, model, code, rubric hay luật dừng sau prereg; không thêm ô, không thay ô lỗi bằng ô khác. Prereg nêu luật dừng: nếu quota ngắt giữa chừng chỉ báo các ô ghép cặp đã quan sát đủ và nêu phần thiếu, không nội suy. Final đã đủ 160 ô.

## 3. Ba kiến trúc khác nhau thực sự khác ở cơ chế phối hợp

| Hệ | Cơ chế và luồng quyết định | Khác biệt cốt lõi so với hai hệ còn lại | Mã / giới hạn |
|---|---|---|---|
| **Single-Agent** | Một ReAct agent tự gọi công cụ đọc, tự tổng hợp và kết luận. | Đối chứng không có vai trò khác, không kiểm chứng chéo. | `src/agents/single_agent.py`; trần 12 công cụ, kết thúc có thể bị ép trả JSON. |
| **V2 — Planner/Investigator + Evidence Verifier** | Planner điều phối và mở dữ liệu thô thay vì tin tóm tắt; Investigator thu thập; ứng viên được chuyển **bắt buộc** qua Verifier independent để phê duyệt hay từ chối. Có vòng phản biện–sửa: Planner → Investigator → Verifier; Evidence Ledger chỉ ghi nối tiếp. | **Phản biện tuần tự có vòng lặp sửa**; tổng ngân sách 12 chia tối đa 10 lượt khám phá và 2 lượt dự trữ cho kiểm chứng, việc đọc ledger cục bộ không tốn lượt gọi lab. | `src/agents/multi_agent_v2.py`, `src/agents/evidence.py`; trạng thái `APPROVED` / `REJECTED`, có thể dừng do `verifier_round_cap`; tài liệu `docs/MULTI_AGENT_V2.md`. |
| **V3 — Parallel Specialist Panel + Adjudicator** | Ba chuyên gia **độc lập, chạy song song** với ba lăng kính: data-plane/interface (đường đi), routing control-plane (giao thức), forwarding policy/edge (chính sách). Trong lúc khám phá họ không thấy bằng chứng của nhau; bằng chứng được gắn neo vào ledger chung theo actor. Chief Adjudicator đọc ledger thô hợp nhất và ba đề xuất tạm để phân xử. | **Đa dạng bằng phân công song song**, không có planner chung lúc khám phá và không có vòng reject–retry như V2; tổng ngân sách công cụ của cả nhóm là 12, phân bổ cho các specialist. | `src/agents/multi_agent_v3_panel.py`, `src/agents/team_common.py`; kết thúc `PANEL_ARBITRATED` / `judge_selected`. |
| **V4 — Hierarchical Diagnostic Relay** | Ba vai **tuần tự một chiều**: Field Surveyor khảo sát rộng và đưa working thesis → Mechanism Analyst thừa hưởng ledger, giải thích cơ chế và có thể probe để sửa giả thuyết → Red-Team Reviewer thừa hưởng raw evidence + đề xuất, tìm phản ví dụ, được gọi kiểm tra đọc thêm tối đa 2 lượt, rồi giữ, sửa hoặc báo không đủ cơ sở. | **Phân cấp tuần tự + phản biện đỏ**, không có kênh quay lại Surveyor như V2 và không phải ba nhánh song song như V3. Ngân sách giai đoạn mặc định (5, 5, 2), tổng 12; reviewer chỉ `REVISE` khi raw evidence chứng minh khẳng định thay thế cụ thể, nghi ngờ thì không phán bừa. | `src/agents/multi_agent_v4_relay.py`, `src/agents/team_common.py`; trạng thái `UPHELD` / `REVISED` / báo review không đủ cơ sở. |

Điểm chung: cả bốn hệ dùng cùng lab, cùng công cụ đọc và cùng ground truth; khác biệt được so sánh là **cách tổ chức vai trò và kiểm chứng**, không phải cấp thêm model mạnh hơn hay thêm dữ liệu. V4 không phải V3 đổi tên: V3 song song–phân xử, V4 tuần tự–chuyển giao–phản biện đỏ; V2 có kiểm chứng có vòng lặp nhưng ít vai hơn và khác đường đi quyết định.

## 4. Kết quả đo thực nghiệm

### 4.1 Độ chính xác strict và các chỉ số phụ

Mỗi ô n = 20, **0 lỗi**, **0 abstention**, không thiếu dòng. Wilson được tính cho strict; các cột còn lại là số ca đúng / 20.

| Model | Hệ | Strict đúng | Wilson 95% strict | Top-1 thiết bị | Đúng category | Evidence-backed đúng |
|---|---|---:|---:|---:|---:|---:|
| Gemini 3.5 Flash-Lite | Single | 8/20 (40.0%) | 21.9–61.3% | 11 (55.0%) | 11 (55.0%) | 8 (40.0%) |
| Gemini 3.5 Flash-Lite | V2 | 7/20 (35.0%) | 18.1–56.7% | 9 (45.0%) | 11 (55.0%) | 7 (35.0%) |
| Gemini 3.5 Flash-Lite | V3 | 10/20 (50.0%) | 29.9–70.1% | 11 (55.0%) | 12 (60.0%) | 10 (50.0%) |
| Gemini 3.5 Flash-Lite | V4 | **12/20 (60.0%)** | 38.7–78.1% | **14 (70.0%)** | **15 (75.0%)** | **12 (60.0%)** |
| GPT-5.4 Nano | Single | 3/20 (15.0%) | 5.2–36.0% | 5 (25.0%) | 7 (35.0%) | 3 (15.0%) |
| GPT-5.4 Nano | V2 | 3/20 (15.0%) | 5.2–36.0% | 6 (30.0%) | 7 (35.0%) | 3 (15.0%) |
| GPT-5.4 Nano | V3 | 3/20 (15.0%) | 5.2–36.0% | 6 (30.0%) | 7 (35.0%) | 2 (10.0%) |
| GPT-5.4 Nano | V4 | **5/20 (25.0%)** | 11.2–46.9% | **7 (35.0%)** | **9 (45.0%)** | **5 (25.0%)** |

- V4 cao nhất ở **cả bốn chỉ số tại cả hai model**. Khoảng tin cậy Wilson của từng tỷ lệ cũng rất rộng và chồng lấn nhiều; đây là mô tả mẫu, không phải phân biệt ý nghĩa giữa các hệ.
- V3 Gemini giữ top-1 thiết bị bằng Single nhưng tăng strict nhờ category tốt hơn (12 so với 11) và các ca đúng cả hai. V3 Nano strict bằng Single nhưng **evidence-backed thấp hơn** (2 so với 3).
- `evidence_backed_correct` ở đây là điều kiện vận hành của evaluator: strict đúng **và** tên thiết bị ground truth xuất hiện trong trường `node` hoặc `src` của ít nhất một lời gọi công cụ. Nó **không phải** chuyên gia xác nhận chuỗi lập luận hay chất lượng bằng chứng. Chênh lệch duy nhất giữa strict và evidence-backed trong 160 dòng là **Nano V3, ca `BGP-08`**: chẩn đoán R4/BGP_Error đúng nhưng R4 không xuất hiện trực tiếp trong các đối số `node`/`src` được ghi, nên evidence-backed bị tính âm. Ngược lại, việc một thiết bị có trong đối số công cụ không bảo đảm agent đã diễn giải đúng cơ chế.

### 4.2 So sánh ghép cặp strict với Single — kiểm định chính

Chênh lệch = accuracy ứng viên − accuracy Single, đơn vị điểm phần trăm (pp). Bốn cột cuối là số cặp trong 20 ca: chỉ ứng viên đúng, chỉ Single đúng, cả hai cùng đúng, cả hai cùng sai.

| Model | Ứng viên | Δ strict | KTC Newcombe 95% Δ | p McNemar chính xác (thô) | Ứng viên đúng / Single sai | Single đúng / ứng viên sai | Cả hai đúng | Cả hai sai |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini | V2 | −5.0 pp | −32.2 đến +23.3 | 1.0000 | 1 | 2 | 6 | 11 |
| Gemini | V3 | +10.0 pp | −19.3 đến +37.0 | 0.6875 | 4 | 2 | 6 | 8 |
| Gemini | V4 | **+20.0 pp** | −10.2 đến +45.6 | 0.2891 | 6 | 2 | 6 | 6 |
| Nano | V2 | 0.0 pp | −23.2 đến +23.2 | 1.0000 | 3 | 3 | 0 | 14 |
| Nano | V3 | 0.0 pp | −23.2 đến +23.2 | 1.0000 | 2 | 2 | 1 | 15 |
| Nano | V4 | **+10.0 pp** | −15.2 đến +34.0 | 0.6875 | 4 | 2 | 1 | 13 |

**Cách đọc:** cả sáu KTC đều chứa 0; không p nào nhỏ hơn 0.05, thậm chí chưa hiệu chỉnh. V4 có hướng tốt nhất và là hệ duy nhất có điểm strict cao hơn Single ở cả hai model. V3 hòa ở Nano và tốt hơn về điểm ở Gemini. V2 kém hơn về điểm ở Gemini và hòa ở Nano. Không được suy ra “V4 thắng có ý nghĩa”, “V2/V3 tương đương Single”, hay “multi-agent nói chung thắng” từ bảng này. Với n = 20, một vài ca đổi trạng thái có thể đổi p và KTC đáng kể.

### 4.3 Chỉ số phụ và ca cụ thể đổi kết quả

Về hướng, các chỉ số phụ không mâu thuẫn với V4: so với Single, V4 tăng strict **+20 pp**, top-1 **+15 pp**, category **+20 pp**, evidence-backed **+20 pp** ở Gemini; ở Nano cả bốn chỉ số đều tăng **+10 pp**. Tuy nhiên tất cả kiểm định phụ vẫn không có ý nghĩa thống kê khi chưa hiệu chỉnh: Gemini V4 có p lần lượt 0.2891, 0.5078125, 0.2891, 0.2891; Nano V4 đều p = 0.6875. Với V3 Gemini, strict +10 pp, top-1 0 pp, category +5 pp, evidence-backed +10 pp. Với V2 Gemini, strict −5 pp, top-1 −10 pp, category 0 pp, evidence-backed −5 pp. Nano V2 thay đổi top-1 +5 pp nhưng strict/evidence-backed 0 pp; Nano V3 top-1 +5 pp, strict/category 0 pp, evidence-backed −5 pp. Toàn bộ 24 hàng ghép cặp (6 so sánh × 4 chỉ số) có thể đọc ở [paired_vs_single.csv](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1_analysis/paired_vs_single.csv>).

Các ca đổi kết quả strict so với Single giúp thấy lợi ích **không đồng đều và có đánh đổi**:

| Hệ | Ca ứng viên đúng nhưng Single sai (thắng mới) | Ca Single đúng nhưng ứng viên sai (mất) | Chênh strict ròng |
|---|---|---|---:|
| Gemini V2 | `IFACE-02` | `BGP-02`, `BGP-07` | −1 ca |
| Gemini V3 | `IFACE-02`, `IFACE-05`, `IFACE-06`, `IFACE-08` | `BGP-07`, `PHY-07` | +2 ca |
| Gemini V4 | `ACL-05`, `BGP-08`, `IFACE-05`, `IFACE-06`, `OSPF-04`, `PHY-08` | `BGP-07`, `PHY-07` | +4 ca |
| Nano V2 | `ACL-02`, `ACL-05`, `BGP-02` | `ACL-04`, `PHY-04`, `PHY-07` | 0 ca |
| Nano V3 | `ACL-02`, `BGP-08` | `ACL-04`, `PHY-07` | 0 ca |
| Nano V4 | `ACL-02`, `ACL-05`, `BGP-07`, `PHY-02` | `ACL-04`, `PHY-04` | +2 ca |

Đáng chú ý, V4 **không làm tốt hơn ở mọi gia đình lỗi**: ở Gemini V4 vẫn sai `BGP-07` và `PHY-07` dù Single đúng hai ca này; ở Nano V4 đổi được `ACL-02`, `ACL-05`, `BGP-07`, `PHY-02` sang đúng nhưng làm mất `ACL-04`, `PHY-04`. Nano V3 và V4 đều giữ `PHY-04` hoặc `PHY-07` đúng nhưng không thể đúng cả hai. Vì vậy cải thiện là trên tổng thể mẫu, không phải bao trùm từng loại sự cố.

### 4.4 Theo nhóm lỗi — chỉ mô tả vì mỗi ô nhóm chỉ có 4 ca

Các số dưới đây là số ca strict đúng trên 4 ca của nhóm, theo thứ tự Single / V2 / V3 / V4.

| Model | ACL | BGP | Interface/IP | OSPF | Physical |
|---|---|---|---|---:|---:|---:|
| Gemini | 3 / 3 / 3 / 4 | 3 / 1 / 2 / 3 | 0 / 1 / 4 / 2 | 0 / 0 / 0 / 1 | 2 / 2 / 1 / 2 |
| Nano | 1 / 2 / 1 / 2 | 0 / 1 / 1 / 1 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 2 / 0 / 1 / 2 |

- **Gemini:** V4 đúng 4/4 ACL, tăng Interface từ 0 lên 2/4, có 1 ca OSPF đúng (Single, V2, V3 đều 0/4), giữ 2/4 Physical và 3/4 BGP (nhưng đổi danh sách ca so với Single). V3 nổi bật ở Interface với 4/4 nhưng chỉ 2/4 BGP và 1/4 Physical. V2 giảm mạnh BGP còn 1/4.
- **Nano:** cả bốn hệ đều **0/4 strict ở Interface/IP và OSPF**; điểm đến từ ACL, BGP, Physical. V4 tăng ACL lên 2/4, có 1 BGP, 2 Physical nhưng không đóng được khoảng trống Interface/OSPF. V2 mất trắng Physical (0/4).
- n = 4 mỗi nhóm quá nhỏ để kiểm định hay xếp hạng nhóm; không nên chọn kiến trúc chỉ dựa vào một nhóm, đặc biệt tránh ngoại suy từ ACL 4/4 sang bài toán chưa thấy.

### 4.5 Chi phí, token, độ trễ và số lời gọi công cụ

Bảng dưới là trung bình mỗi lượt trong ô n = 20. Token là tổng prompt + completion do API báo; chi phí USD là metadata tính từ token và bảng giá cấu hình, **không phải hoá đơn thực**. Độ trễ là thời gian tường ghi trong dòng kết quả; số công cụ là tổng lượt gọi lab/discovery/verifier được ghi nhận.

| Model | Hệ | Token TB/lượt | Chi phí TB/lượt (USD) | Tổng chi phí ô (USD) | Độ trễ TB (giây) | Trung vị độ trễ (giây) | Công cụ TB/lượt |
|---|---|---:|---:|---:|---:|---:|---:|
| Gemini | Single | 62,261 | 0.019691 | 0.393826 | 31.25 | 33.662 | 9.90 |
| Gemini | V2 | 46,143 | 0.017051 | 0.341022 | 29.53 | 31.020 | 8.65 |
| Gemini | V3 | 48,878 | 0.018465 | 0.369304 | 22.88 | 24.121 | 12.00 |
| Gemini | V4 | 56,165 | 0.019964 | 0.399271 | 31.20 | 32.287 | 7.85 |
| Nano | Single | 30,337 | 0.006886 | 0.137729 | 33.32 | 31.883 | 11.90 |
| Nano | V2 | 82,128 | 0.020812 | 0.416239 | 42.59 | 40.923 | 10.25 |
| Nano | V3 | 42,097 | 0.011912 | 0.238230 | 25.00 | 26.476 | 12.00 |
| Nano | V4 | 49,174 | 0.012242 | 0.244838 | 38.53 | 39.666 | 11.70 |

Tổng chi phí ước tính của 160 dòng final là **2.540459 USD**. Phân tích hiệu quả so với Single cùng model:

- **V2:** ở Gemini giảm còn **0.741× token**, **0.866× chi phí**, **0.945× độ trễ**, **0.874× số công cụ**; nhưng strict −5 pp. Ở Nano token **2.707×**, chi phí **3.022×**, độ trễ **1.278×**, công cụ 0.861× mà strict không tăng. V2 có vẻ tiết kiệm cho Gemini nhưng trả giá accuracy; với Nano là đắt hơn ròng về mục tiêu strict.
- **V3:** ở Gemini còn **0.785× token**, **0.938× chi phí**, **0.732× độ trễ**, tức dùng ít token hơn ~21.5%, rẻ hơn ~6.2%, nhanh hơn ~26.8%, đổi lại 12.00 công cụ (1.212× Single) và strict +10 pp chưa có ý nghĩa thống kê. Ở Nano chi phí **1.730×**, token **1.388×** nhưng độ trễ chỉ **0.750×** và strict hòa; đây là đánh đổi tiền/độ trễ, không phải cải thiện accuracy. V3 tiêu đủ 12 lượt ở mọi ô, nên lợi thế tốc độ của Gemini đến từ thời gian gọi/đợi ngắn hơn, không phải ít tool hơn.
- **V4:** ở Gemini chi phí **1.014×**, token **0.902×**, độ trễ **0.999×**, công cụ **0.793×**; gần như cùng chi phí/thời gian với Single nhưng dùng ít công cụ hơn và cho điểm strict cao hơn +20 pp chưa chắc chắn. Ở Nano chi phí **1.778×**, token **1.621×**, độ trễ **1.156×**, công cụ 0.983×, đổi lấy +10 pp strict cũng chưa chắc chắn. Vì vậy V4 không phải lựa chọn tiết kiệm ở Nano; nếu ngân sách chặt, Single vẫn hấp dẫn về chi phí tuyệt đối.
- Không có kiến trúc nào Pareto-trội trên mọi trục. V3 Gemini là điểm cân bằng chi phí–độ trễ–accuracy đáng chú ý nhất; V4 là lựa chọn tối đa hoá accuracy quan sát được nếu chấp nhận chi phí Nano cao hơn; V2 chưa cho thấy lợi thế ròng trong final này.

## 5. Tín hiệu quá trình, trạng thái kiểm chứng và độ tin cậy nội bộ

Đây là các trường chẩn đoán vận hành, **không phải điểm đánh giá độc lập**. `hit_cutoff` nghĩa là hệ chạm trần ngân sách/vòng ở ít nhất một giai đoạn hoặc dùng hết trần công cụ; nó không đồng nghĩa lỗi hạ tầng hay chẩn đoán sai. Bảng ghi số ca theo trạng thái cuối, trong ngoặc là số ca strict đúng trong trạng thái đó.

| Model | Hệ | Trạng thái cuối (số ca; strict đúng trong ngoặc) | Terminal reason chính | `hit_cutoff` |
|---|---|---|---|---:|
| Gemini | Single | Không có trường phán quyết nhiều vòng (20) | Không có | 0/20 |
| Gemini | V2 | `APPROVED` 20 (7 đúng) | `approved` 20 | 14/20 |
| Gemini | V3 | `PANEL_ARBITRATED` 20 (10 đúng) | `judge_selected` 20 | 20/20 |
| Gemini | V4 | `UPHELD` 17 (10 đúng); `REVISED` 3 (2 đúng) | `red_team_upheld` 17; `red_team_revision` 3 | 18/20 |
| Nano | Single | Không có trường phán quyết nhiều vòng (20) | Không có | 15/20 |
| Nano | V2 | `REJECTED` 19 (3 đúng); `APPROVED` 1 (0 đúng) | `verifier_round_cap` 19; `approved` 1 | 20/20 |
| Nano | V3 | `PANEL_ARBITRATED` 20 (3 đúng) | `judge_selected` 20 | 20/20 |
| Nano | V4 | `REVISED` 11 (4 đúng); `INCONCLUSIVE_REVIEW_FALLBACK` 7 (0 đúng); `UPHELD` 2 (1 đúng) | `red_team_revision` 11; `red_team_inconclusive_fallback` 7; `red_team_upheld` 2 | 20/20 |

- **`APPROVED` không phải giấy chứng nhận đúng:** Gemini V2 được `APPROVED` cả 20 ca nhưng strict chỉ 7/20. Nano V2 có 19 ca `REJECTED` nhưng vẫn strict đúng 3 ca và 1 ca `APPROVED` lại sai. Đây là kết quả của quy trình nội bộ, không thay thế ground truth.
- **`REVISED` không đồng nghĩa sửa đúng:** V4 Gemini có 2/3 ca revised đúng strict, Nano có 4/11 ca revised đúng. Báo cáo không suy nhân quả rằng reviewer làm tăng hay giảm accuracy chỉ từ bảng trạng thái cuối; muốn khẳng định phải đối chiếu trực tiếp đề xuất trước review trên từng ca, ngoài phạm vi kết luận chính.
- **Fallback không phải lỗi dòng:** V4 không có `REVIEW_INVALID_FALLBACK` hay dòng lỗi ở final; Nano có 7 ca `INCONCLUSIVE_REVIEW_FALLBACK` nhưng vẫn có dự đoán hợp lệ và được chấm strict 0/7 đúng. Đây là cơ chế bảo toàn đề xuất khi reviewer không đủ bằng chứng thay thế, không phải abstention hay lỗi API.
- **Chạm ngân sách khá phổ biến:** V3 chạm trần 20/20 ở cả hai model vì luôn dùng đủ 12 lượt; V4 chạm 18/20 ở Gemini và 20/20 ở Nano dù vẫn có nhiều ca đúng. Vì vậy không diễn giải `hit_cutoff` là thất bại tuyệt đối; nó nói lên kiến trúc thường vận hành sát giới hạn công cụ.
- **Nhãn `failure_modes` là heuristic của evaluator, không phải nhân quả đã kiểm chứng:** evaluator chỉ gán nhãn trên ca strict sai, dựa trên lỗi parse, lặp lời gọi công cụ, `hit_cutoff`, số công cụ, token hoặc điểm yếu dạng hội đồng. Vì thế tên như `Infinite_Loop`, `Budget_Exhausted`, `Context_Bloat` có thể phản ánh quy tắc gán nhãn chứ chưa chứng minh agent lặp vô hạn hay ngữ cảnh phình thật. Báo cáo không dùng các nhãn này làm nguyên nhân hay để xếp hạng kiến trúc.

## 6. Vận hành, kiểm thử và tái lập

### 6.1 Dòng thời gian final và tính toàn vẹn dữ liệu

- Prereg khóa lúc **20:26:32.654790 +07:00**. Runner final khởi động lại lúc **22:10:23.8358 +07:00** và kết thúc ghi kết quả lúc khoảng **22:41:44 +07:00** (CSV được runner xuất; raw ghi xong ngay trước đó). Hai model, bốn hệ, 160 ô đều có mặt.
- Một nỗ lực chạy ban đầu gặp lỗi hạ tầng trước khi sinh dòng final và không được dùng làm dữ liệu. Subsequent run ghi được 98 dòng thì môi trường WSL/lab bị gián đoạn; các dòng này được giữ nguyên. Sau redeploy sạch, tiến trình resume chỉ ghi tiếp các ô còn thiếu theo đúng kế hoạch cố định, không chọn lại ca và không làm lại/thay thế các dòng đã có. Kết quả cuối đủ **160 dòng**, 160 khóa duy nhất, không trùng, không thiếu ô.
- Raw cuối có **0 dòng lỗi**, 0 abstention; tổng trường `infra_retries = 0` và `infra_timeouts = 0` trên mọi dòng. Các trường này đếm retry transport trong lúc suy luận của dòng đó; chúng không phủ định các lần gián đoạn cấp runner ở trên. Không có dòng nào bị loại, ghi đè hay thay bằng pilot/dev.
- Phân tích được xuất bằng analyzer gốc từ đúng raw cuối: 160 dòng, 160 khóa duy nhất, `duplicates = []`, `unknown_systems = []`, `source_sha256` của summary khớp SHA raw.
- Ảnh chụp quota proxy ngay sau khi final xong (22:41:51 +07:00) ghi mức dùng ngày **9.5907/10**, còn **0.4093**. Đây là quota ngày dùng chung qua proxy, không phải hoá đơn riêng của final và không thể quy toàn bộ cho thí nghiệm này; chi phí metadata riêng của 160 dòng final là 2.540459 USD. Các lần pilot/dev/smoke trước đó không được trộn vào phân tích final.

### 6.2 Kiểm thử đã chạy sau final

- `python -m pytest -q tests/test_multi_agent_panel_relay.py tests/test_multi_agent_v2.py tests/test_arch_compare_analysis.py`: **30 passed**, exit 0 (khoảng 4.4 giây).
- `python -m py_compile` cho các module multi-agent, evidence, tools, lab_exec, llm, evaluator và hai script chạy/phân tích: exit 0. `git diff --check`: exit 0, không lỗi whitespace.
- Đối chiếu SHA256 của toàn bộ 10 tệp mã bị khóa trong prereg: **tất cả khớp**. Ground truth SHA256 khớp prereg. Không sửa code, models, cases, protocol hay analyzer sau khi khóa.
- **Kiểm thử tích hợp lab:** `tests/test_project.py` có **11 test**, gồm parse JSON, trích tool call, luật evaluator, 40 ca không rò rỉ đáp án, phân tích, dump lab, topology và sức khỏe lab. Lần gọi đầu ngay sau final khi WSL không được giữ báo **10/11**, riêng `test_tools_and_lab_health` thất bại vì H1 ping/HTTP timeout và traceroute đi ra gateway ngoài thay vì tuyến lab 5 hop. Chẩn đoán cho thấy các container vừa restart, chỉ còn `eth0` quản trị, mất interface data-plane do WSL idle teardown khi tiến trình helper redeploy thoát. Gọi một redeploy đơn lẻ rồi thoát lại tái hiện lỗi tương tự. Khi chạy **redeploy sạch và toàn bộ test tích hợp trong cùng một tiến trình có giữ WSL keepalive** (cơ chế runner dùng), kết quả là **11/11 OK**, exit 0, khoảng 16 giây. Đây là điều kiện vận hành lab, không phải lỗi mã sản phẩm; không có thay đổi mã nào được thực hiện để che kết quả. Lưu ý tái lập: chạy test tích hợp cần giữ WSL sống trong suốt thời gian test.
- Các kiểm thử trên không ghi thêm dòng nào vào raw final và không tiêu thêm quota model của final. Raw/CSV/SHA cuối được đọc lại sau báo cáo để xác nhận không đổi.

### 6.3 Dấu vân tay dữ liệu và mã

| Tệp / đối tượng | Vai trò | SHA256 |
|---|---|---|
| [ground_truth_40.json](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/ground_truth_40.json>) | Ground truth 40 ca, không đổi | `3f63906adee167795b85eaf70a0956190bad3a56641a19fdceca8fa74437f3f8` |
| [final_preregistration_v1.json](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_preregistration_v1.json>) | Prereg, danh sách ca và hash mã/GT | `471fab7db96faad512c73b8699ec1619e79c976b05f196090fe2795a98538b28` |
| [final_holdout20_v1.jsonl](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1.jsonl>) | Raw 160 dòng, 160 khóa duy nhất, 4,461,506 byte | `dbe9fca1a279ea58bef10cfbc3deaa364a9b226d09fe31d1dc561aedbc55612d` |
| [final_holdout20_v1.csv](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1.csv>) | CSV runner tự xuất, 160 dòng dữ liệu + header 31 cột, 36,903 byte | `ad1f8abec7c373b23c1d1160f55836b301f9a382176c9989125661eae2ab3a01` |

Mã nguồn khóa (SHA256 khớp từng tệp với prereg):

| Tệp | SHA256 |
|---|---|
| [team_common.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/src/agents/team_common.py>) | `0cb0eb091626834c72c1a48fa8cdfe6a00e1a05ac9ec1fd7bacdc3d17d372b67` |
| [multi_agent_v2.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/src/agents/multi_agent_v2.py>) | `7824eaa88d379f46779bad7831ba1f7d07a911134736f0b05112f905e326b208` |
| [multi_agent_v3_panel.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/src/agents/multi_agent_v3_panel.py>) | `5d93637c11693559dfc53a2dbaf6c5912443dbf5a814de18a657f523915da38e` |
| [multi_agent_v4_relay.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/src/agents/multi_agent_v4_relay.py>) | `8ee90927a9cb34dfb8dae089e38d64dc9987b09632f2fec358455cc390fef4bf` |
| [tools.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/src/tools.py>) | `b9a1e7a78b20c9974f25860612da5796cdf5dc9c759bb42b4c0e315f418e0423` |
| [lab_exec.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/src/lab_exec.py>) | `1b35c6ceadaa714350d39614f3646e530cc1932ecabcbebd19e1fa9506ccef77` |
| [llm.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/src/llm.py>) | `80fda6a355ddebc83596f04350750f439a0b82360d666abb0c6fce66c2d2f8a4` |
| [evaluator.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/src/evaluator.py>) | `358a87ee785d372be1577fea7858abff447ce6679e6c71f2e6fabf9c2e22630d` |
| [run_benchmark.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/scripts/run_benchmark.py>) | `bcdc64d3adeb291fe8eb4d80688ac24c07ddb901f44d7be16a46b150109b3a75` |
| [analyze_arch_compare.py](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/scripts/analyze_arch_compare.py>) | `6eb757c9e43391e86154945cc74441b5e2d6de7244d1c412dc58e4596495afa2` |

Mã nguồn nằm trong working tree chưa commit mới; HEAD vẫn là `66587f69e475e756e0b8ace927bc15df5f177631` nhánh `main` (commit ghi nhận Azure N10 reverification). Các thay đổi và tệp mới của thí nghiệm chưa được commit trong phiên. Dấu vân tay trên là căn cứ phiên bản mã thực sự tạo ra kết quả, không phụ thuộc trạng thái Git.

### 6.4 Đường dẫn phân tích và tái lập

- Raw JSONL đầy đủ trường, tool trace, dialogue log và chi phí: [final_holdout20_v1.jsonl](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1.jsonl>).
- CSV phẳng 31 cột do runner xuất: [final_holdout20_v1.csv](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1.csv>).
- Prereg và lý do chọn ca: [final_preregistration_v1.json](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_preregistration_v1.json>).
- Tóm tắt máy đọc, gồm 160 dòng đã kiểm và matrix dự đoán: [summary.json](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1_analysis/summary.json>).
- Bảng đầy đủ theo model×hệ, paired và cây dự đoán: [per_model_system.csv](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1_analysis/per_model_system.csv>), [paired_vs_single.csv](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1_analysis/paired_vs_single.csv>), [predictions_matrix.csv](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1_analysis/predictions_matrix.csv>), [report_tables.md](<C:/Users/s3cr3t/baongdqu@gmail.com/( artificialintellience )/& & & project _ uit ai ứng dụng - đồ án cuối kỳ/results/arch_compare/final_holdout20_v1_analysis/report_tables.md>).
- Analyzer đã chạy với `python scripts/analyze_arch_compare.py results/arch_compare/final_holdout20_v1.jsonl --out-dir results/arch_compare/final_holdout20_v1_analysis --title 'So sánh Single-Agent và 3 kiến trúc multi-agent — final holdout20 (20 ca × 4 hệ × 2 model)'`, exit 0. Không sửa raw/CSV/phân tích đã xuất.
- Các tệp nhật ký stdout/stderr của final và các lần resume được giữ trong `results/arch_compare/`; dữ liệu khoa học để phân tích là raw JSONL và CSV, không phải log văn bản.

## 7. Hạn chế và phạm vi kết luận

1. **Mẫu nhỏ và là subset:** chỉ 20 ca, 4 ca/nhóm, n = 20 cặp/model/ứng viên. Không phải toàn bộ 40 ca; không có tập xác nhận ngoài. Khoảng tin cậy rất rộng nên cả tăng và giảm vài ca đều không phân biệt được với dao động mẫu.
2. **Một lần chạy mỗi ô:** dù temperature cấu hình 0.0, API nhà cung cấp vẫn có thể không tất định. Không có nhiều seed để tách phương sai model/API khỏi khác biệt kiến trúc; không có test thống kê đa cấp hay điều chỉnh nhiều so sánh.
3. **Hai model, một nhà cung cấp mỗi model, một lab mô phỏng:** kết quả không khái quát cho mọi LLM, nhà cung cấp, ngôn ngữ, mạng production hay sự cố ngoài 5 nhóm đã mô phỏng. Lab là Containerlab 10 router FRR + hai host, fault injection/revert; quy mô nhỏ hơn mạng thực.
4. **Điểm chính hẹp:** strict chỉ kiểm thiết bị + category; không chấm subcategory, explanation, evidence_commands hay recommended_fix. Vì vậy “đúng strict” không có nghĩa toàn bộ câu trả lời hay quy trình sửa lỗi đúng. `evidence_backed_correct` chỉ là điều kiện xuất hiện tên thiết bị trong đối số công cụ, không phải xác thực nhân quả.
5. **Chi phí và độ trễ mang tính quan sát:** USD là ước tính từ token × bảng giá cấu hình, không phải số tiền bị trừ thực tế; quota proxy ngày dùng chung, không phân bổ riêng. Độ trễ tường một lần chạy chịu ảnh hưởng hàng đợi API/mạng; chưa phải benchmark throughput ổn định. Trần 12 công cụ khác token thực, nhiều ô chạm trần.
6. **Nguy cơ overfit lựa chọn:** kiến trúc, prompt/rubric, rubric V4 và một số chi tiết vận hành được phát triển sau các pilot/smoke trên chính benchmark này. Final dùng ca chưa từng thấy nhưng không phải kiểm định mù hoàn toàn; kết quả nên xem là bằng chứng khám phá để chọn hướng, không phải xác nhận cuối cùng.
7. **Can thiệp hạ tầng:** các lần lỗi/gián đoạn WSL không tạo dòng giả; resume đủ 160 dòng. Việc kiểm thử tích hợp phụ thuộc WSL được giữ sống; điều kiện này đã được kiểm chứng bằng chạy lại có keepalive và không thay đổi mã hay dữ liệu.
8. **Không suy rộng thành “multi-agent luôn thắng”:** kết quả final có cả âm, hòa và dương theo điểm; thống kê chưa xác nhận khác biệt nào. V4 tốt nhất theo quan sát nhưng vẫn sai 8/20 ca Gemini và 15/20 ca Nano; đây là bài toán còn khó và baseline còn mạnh.

## 8. Kết luận và khuyến nghị

Ba kiến trúc đã được hiện thực, khóa mã, chạy đối chứng trên cùng 20 ca và báo cáo đầy đủ cả kết quả bất lợi:

- **V4 — Hierarchical Diagnostic Relay:** ứng viên tốt nhất cho mục tiêu tối đa hoá strict accuracy. Điểm quan sát **60.0% so với 40.0%** ở Gemini và **25.0% so với 15.0%** ở Nano; cả bốn chỉ số đều tăng theo hướng ở cả hai model. Tuy nhiên KTC chứa 0, p = 0.2891 và 0.6875 chưa hiệu chỉnh, nên **chưa thể tuyên bố thắng có ý nghĩa thống kê**. Chi phí gần bằng Single ở Gemini nhưng **1.778×** ở Nano; đây là lựa chọn accuracy-first, không phải tiết kiệm tuyệt đối.
- **V3 — Parallel Specialist Panel + Adjudicator:** lựa chọn nhẹ và nhanh hơn cho Gemini, điểm **50.0% so với 40.0%**, chi phí **0.938×**, độ trễ **0.732×** Single, nhưng ưu thế điểm chưa có ý nghĩa thống kê và luôn tiêu hết 12 công cụ. Ở Nano chỉ hòa strict 15.0% trong khi chi phí **1.730×** và evidence-backed thấp hơn, nên không có lợi thế accuracy–chi phí ròng ở Nano.
- **V2 — Planner/Investigator + Evidence Verifier:** chưa đạt kỳ vọng trên final holdout20. Gemini **35.0% so với 40.0%** tức giảm 5 pp, Nano hòa 15.0%; không có bằng chứng cải thiện, thậm chí tiết kiệm chi phí Gemini không bù được điểm giảm, còn Nano đắt hơn khoảng 3 lần mà strict không tăng.
- **Single-Agent:** vẫn là baseline cần tôn trọng. Nó rẻ nhất ở Nano và gần ngang chi phí V4 ở Gemini; bỏ Single mà không có kiểm định lớn hơn có thể trả thêm tiền/độ trễ mà không mua được accuracy chắc chắn.

**Bước tiếp theo nếu muốn biến tín hiệu thành kết luận chắc chắn:** mở rộng lên toàn bộ 40 ca và/hoặc lặp nhiều seed có prereg riêng, ưu tiên tái lập V4 so với Single và V3 so với Single; báo cáo đa so sánh hiệu chỉnh; đo thêm chi phí thực/độ ổn định; kiểm tra riêng các nhóm Interface/IP và OSPF nơi cả bốn hệ còn yếu. Không nên chọn V2 cho mục tiêu strict accuracy dựa trên bằng chứng hiện có, và không nên tuyên bố bất kỳ kiến trúc nào đã “thắng benchmark” theo nghĩa thống kê từ 20 ca này.
