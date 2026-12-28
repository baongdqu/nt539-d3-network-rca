# NT539.R11 — Đề tài D3: Single-Agent vs Multi-Agent Network Root Cause Analysis (RCA)

Đồ án cuối kỳ môn **NT539.R11 — AI ứng dụng trong Mạng & Truyền thông (UIT – ĐHQG-HCM)**, Nhóm 15.

## 🏁 Bản chính thức 28/12/2026 — full40 sáu kiến trúc + hoàn thiện proposal

**Bắt đầu từ đây khi đọc, nộp hoặc trình bày.** Bản chính thức đã mở rộng baseline ba kiến trúc ban đầu thành **sáu kiến trúc full40**, đồng thời bổ sung kiểm toán đầu ra và failure modes theo đề cương hai trang. Video demo vẫn chưa quay; kế hoạch riêng không được xem là video.

- 📕 **Báo cáo chính:** [REPORT_NT539_D3_2026_CANVA_FULL40_V2.pdf](deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40_V2.pdf) · [DOCX](deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40_V2.docx). Gồm báo cáo full40 mười trang giữ nguyên + bốn trang **Phụ lục A** đối chiếu proposal, hợp đồng đầu ra và tín hiệu thất bại. Bản gốc `...FULL40.pdf` vẫn giữ để truy vết.
- 📊 **Slide trình bày:** [SLIDES_NT539_D3_2026_13S_APPENDIX_A.pdf](deliverables/NT539_D3_2026/SLIDES_NT539_D3_2026_13S_APPENDIX_A.pdf) · [PPTX](deliverables/NT539_D3_2026/SLIDES_NT539_D3_2026_13S_APPENDIX_A.pptx). Giữ **13 trang chính** và thêm **hai slide backup A1/A2** về đầu ra/failure modes; các footer `xx / 13` của báo cáo chính không đổi.
- 🔒 **Kết quả khóa:** 6 hệ × 40 ca × 2 model = **480/480 ô**, 0 lỗi, 0 trùng, 0 abstention; raw `results/arch_compare/full40_six_systems_v1.jsonl` SHA-256 `88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8`. V4 Relay dẫn strict trong mẫu khám phá: Gemini 28/40 = 70,0%, Nano 14/40 = 35,0%; không so sánh nào trong 10 so sánh sống sót Holm/Bonferroni. Không nêu V4 vượt trội xác nhận hay nhân quả.
- 🔎 **Kiểm toán bổ sung:** [FAILURE_MODES_AND_OUTPUT_CONTRACT_AUDIT.md](results/arch_compare/FAILURE_MODES_AND_OUTPUT_CONTRACT_AUDIT.md) và JSON `results/arch_compare/proposal_completion_audit_v1.json`. Đầu ra hợp lệ cấu trúc **480/480**, nhưng `fault_subcategory` tự do chỉ khớp ground truth sau chuẩn hóa **39/480**; bốn trường giải thích/bằng chứng/khuyến nghị chưa được chấm ngữ nghĩa. Trong 300 ca sai: 46 One-Shot sai kiểu tĩnh, 220 chạm trần, 34 dừng sớm nhưng sai, 91 có gọi lặp y hệt, 48 chưa gọi đúng thiết bị GT, 36 được Verifier duyệt/giữ nhưng sai. Đây là proxy mô tả, không phải nhãn nhân quả.
- 🧪 **Mã kiểm toán:** `src/evaluator.py` bổ sung kiểm tra sáu trường, `subcategory_exact_correct` và `failure_signals` đa nhãn; raw cũ cùng `failure_modes` legacy không bị sửa. Script tái lập: `python -X utf8 scripts/audit_full40_proposal_outputs.py`; kiểm thử: `python -X utf8 -m unittest discover -s tests -p "test_proposal_completion.py" -v` (6 test).
- 🗂️ **Lịch sử được giữ nguyên:** các báo cáo/slide full40 bản 13 trang, baseline ba kiến trúc, N70/N150 và bản Canva gốc vẫn còn trong repo để truy vết. Các đoạn "bổ sung 2026-12-27", "chưa benchmark", "số liệu chính vẫn baseline 6 router" dưới đây mô tả trạng thái **trước đợt hoàn thiện 28/12**; không dùng chúng làm kết luận chính thức.

> 🗂️ **Lịch sử 2026-12-27 (trước đợt hoàn thiện 28/12):** báo cáo độ phủ đủ 480 ô (khám phá, khi đó chưa thay báo cáo cũ): [Báo cáo kiểm chứng sáu hệ × 40 ca × 2 model](results/arch_compare/REPORT_FULL40_SIX_SYSTEMS.md) trình bày **480/480 ô** gồm One-Shot, Single-Agent, Multi-Agent V1 legacy, V2, V3 Panel và V4 Relay. Raw mới đã khóa: `results/arch_compare/final_extension_remaining20_v1.jsonl` (160 dòng Single/V2–V4 trên 20 ca còn lại), `results/arch_compare/legacy_full40_v1.jsonl` (160 dòng One-Shot/V1 trên đủ 40 ca) và hợp nhất `results/arch_compare/full40_six_systems_v1.jsonl` (480 dòng duy nhất, 0 lỗi). **V4 strict cao nhất ở cả hai model (Gemini 28/40, Nano 14/40)**; đây là tín hiệu khám phá, cả 10 so sánh đều không đạt sau hiệu chỉnh đa kiểm định. Final20 cũ và mọi báo cáo/số liệu cũ vẫn giữ nguyên, không bị thay thế; mô tả/giới hạn nằm trong báo cáo mới và manifest `results/arch_compare/full40_six_systems_v1_manifest.json`.

> 🧭 **Bổ sung 2026-12-27 — báo cáo độ phủ đủ 480 ô (khám phá, không thay báo cáo cũ):** [Báo cáo kiểm chứng sáu hệ × 40 ca × 2 model](results/arch_compare/REPORT_FULL40_SIX_SYSTEMS.md) trình bày **480/480 ô** gồm One-Shot, Single-Agent, Multi-Agent V1 legacy, V2, V3 Panel và V4 Relay. Raw mới đã khóa: `results/arch_compare/final_extension_remaining20_v1.jsonl` (160 dòng Single/V2–V4 trên 20 ca còn lại), `results/arch_compare/legacy_full40_v1.jsonl` (160 dòng One-Shot/V1 trên đủ 40 ca) và hợp nhất `results/arch_compare/full40_six_systems_v1.jsonl` (480 dòng duy nhất, 0 lỗi). **V4 strict cao nhất ở cả hai model (Gemini 28/40, Nano 14/40)**; đây là tín hiệu khám phá, cả 10 so sánh đều không đạt sau hiệu chỉnh đa kiểm định. Final20 cũ và mọi báo cáo/số liệu cũ vẫn giữ nguyên, không bị thay thế; mô tả/giới hạn nằm trong báo cáo mới và manifest `results/arch_compare/full40_six_systems_v1_manifest.json`.

So sánh thực nghiệm 3 kiến trúc (**One-Shot Full Dump**, **Single-Agent ReAct**, **Multi-Agent LangGraph: Planner / Investigator / Verifier**) trên cùng một bộ sinh topology **Containerlab + FRRouting**, cùng **7 CLI tools chỉ đọc** và ngân sách tool công bằng (`MAX_TOOL_CALLS = 12`), trên **40 kịch bản gieo lỗi sạch có Ground Truth**.

> **Phạm vi các phiên bản lịch sử:** Lab mặc định hiện là **10 router (R1–R10, 2 host H1–H2)**; các biến thể **N70** và **N150** nằm trong `lab/scales/` để kiểm chứng khả năng nhân rộng. Trước đợt full40 sáu kiến trúc, số liệu khoa học chính là baseline 6 router trong `results/benchmark_runs.jsonl`; kết quả chính thức hiện nay là full40 N10 ở Mục 0. Không trộn baseline/pilot mở rộng vào ma trận full40.
>
> **Trạng thái lịch sử của baseline:** **Benchmark v3 – 240 bản ghi hợp lệ cuối cùng (40 ca × 3 kiến trúc × 2 model)**, 0 lỗi API. Tệp thô baseline có 242 dòng vì 2 lần timeout cũ ở dòng 193 và 196 đã được chạy lại và thay thế bằng dòng 241–242. Hai bản `archive_v1_leaky/` và `archive_v2_err/` chỉ để kiểm toán phương pháp luận.
>
> **Trạng thái mở rộng đầy đủ trên Azure (cập nhật 2026-12-26, giờ UTC):** **N70 đã chạy trọn 240/240 lượt có phản hồi**, lưu và kiểm tra toàn vẹn tại `results/benchmark_runs_n70.jsonl`, phân tích tại `results/n70_analysis/`. **N150 đã deploy 152 container và verify đủ 40/40 ca lỗi**; lượt chạy cuối đã sinh đủ **240 dòng thô duy nhất**, gồm **200 lượt có phản hồi và 40 lỗi API thật** — cả 40 lỗi đều là HTTP 400 `context_length_exceeded` của **GPT-5.4-Nano One-Shot** (đầu vào 292.133–294.275 token, vượt trần 272.000), không có lỗi 403 và không có lỗi ở năm ô còn lại. Đây **không phải ma trận cân bằng 240 câu trả lời**; độ chính xác của Nano One-Shot trên N150 là **N/A**, tuyệt đối không báo cáo là 0% năng lực. Raw/CSV/validation/phân tích cuối ở `results/`, dẫn xuất từ đúng một lượt chạy sạch; bằng chứng gián đoạn cũ 60 dòng vẫn được giữ riêng. Lab đã destroy còn 0 container, VM từng được xác nhận `deallocated`; chi tiết ở Mục 3.2. **Sau khi chốt báo cáo, ngày 26-12, theo yêu cầu và xác nhận của người dùng, toàn bộ resource group `nt539-rca-rg` đã được xóa** (`az group delete --yes` exit 0; `az group exists` trả về false); các tệp dữ liệu và báo cáo local không bị ảnh hưởng.
>
> **Verifier Impact (baseline):** `results/verifier_impact.json` tách `Not Verified (vr=0)` (chưa từng đến Verifier), `Round 1 Approved (vr=1)` và `Rejected & Retried (vr>=2)`. `vr=0` không được gộp vào nhóm được duyệt vòng 1; đây là thống kê mô tả có selection bias, không phải kết luận nhân quả.

> **Multi-Agent V2–V4 (thiết kế bổ sung; nay đã có kết quả full40 — xem Mục 0):** V2 đưa raw CLI vào Evidence Ledger bất biến, Planner mở được raw, Verifier bắt buộc với mọi candidate. V3 Panel chạy ba chuyên gia song song và Judge; V4 Relay nối Surveyor → Mechanism Analyst → Red-Team Reviewer. V1 và raw cũ được giữ nguyên. Các bảng trong Mục 3–4 dưới đây là **lịch sử V1/ba hệ**, không phải kết quả V2–V4; thiết kế V2 ở [docs/MULTI_AGENT_V2.md](docs/MULTI_AGENT_V2.md). Kết quả chính thức: V2 16/40 Gemini và 5/40 Nano; V3 24/40 và 7/40; V4 28/40 và 14/40. Mọi lệnh benchmark lại sẽ gọi LLM/lab thật và cần ngân sách riêng.

## 1. Mở rộng topology: N10 mặc định, N70 và N150

Bộ sinh `src/topology_gen.py` (CLI `scripts/build_scale_lab.py`) giữ nguyên lõi R1–R6, hai AS và đường đi chính/dự phòng. Các router bổ sung là router truy cập OSPF gắn vào R2/R3/R4/R5 theo từng site; site chỉ nối trong một AS nên không tạo đường vòng liên AS. Sinh ra đủ YAML Containerlab, cấu hình FRR (OSPF, eBGP chặn route feedback), Linux tc/iptables, metadata và danh sách lỗi.

| Quy mô | Router | Host | Container | Thư mục | Kết quả triển khai | Kết quả kiểm chứng 40 mẫu lỗi |
|---|---|---|---|---|---|---|
| Baseline + mặc định mới | R1–R10 | H1–H2 | 12 | `lab/` (mặc định), bản sao `lab/scales/n10` | Chạy được, dùng ~0,9 GB trong WSL | **40/40 PASS** (R1–R10; log `results/verify_faults_n10.log`) |
| Quy mô vừa | R1–R70 | H1–H2 | 72 | `lab/scales/n70` | Azure Standard_B4ms: deploy sạch đủ 72 container (~25 s; log `results/deploy_n70_cloud.log`) | **40/40 PASS trên cloud** (`results/verify_faults_n70_full_cloud.log`) |
| Quy mô lớn | R1–R150 | H1–H2 | 152 | `lab/scales/n150` | Azure Standard_B4ms: deploy sạch đủ 152 container (log `results/deploy_n150_cloud.log`) | **40/40 PASS trên cloud** (`results/verify_faults_n150_full_cloud.log`) |

- Mỗi ca tự gieo lỗi → xác nhận phá vỡ thật → revert → health-check lại. N10, N70 và N150 nay đều đã kiểm chứng **đủ 40/40** danh mục lỗi; đây là kiểm chứng hạ tầng/khả năng revert, không đồng nghĩa đã có đủ câu trả lời benchmark của cả ba quy mô. Cụ thể, N10 và N70 có đủ 240/240 lượt có phản hồi; N150 có đủ 240 dòng thô nhưng chỉ 200 lượt có phản hồi vì 40 lỗi API cấu hình đầu vào của Nano One-Shot.
- Ghi chú trung thực: các ca revert health-check chưa đạt đã được công cụ tự redeploy rồi kiểm tra lại và cuối cùng đều PASS. N10 có OSPF-05 (`results/verify_faults_n10.log`); N70 cũng tự phục hồi một lần health-check sau OSPF-05 trong lúc benchmark và tiếp tục đến hết. N150 có OSPF-05 tự redeploy trong verify (`results/verify_faults_n150_full_cloud.log`).
- Kết quả **pilot 5 ca đại diện chạy local trước đây** (30 lượt/quy mô) vẫn được giữ nguyên làm lịch sử tại Mục 3.3–3.4 và `results/verify_faults_n70.log`, `results/verify_faults_n150.log`; không trộn pilot với bộ đầy đủ.
- Các bộ sinh mở rộng không sửa cấu hình lab baseline 6 router trong lịch sử.

## 2. Tối ưu thu thập dump cho quy mô lớn

`src/agents/oneshot.py::_collect_full_dump()` trước đây gọi tuần tự nhiều lệnh `docker exec` cho từng router, vượt timeout ở N150. Bản mới:

- Mỗi router chỉ dùng **một** lệnh gom 8 khối: `[ip addr]`, `[ip link]`, `[tc]`, `[iptables]`, `[ospf neighbor]`, `[bgp summary]`, `[ip route]`, `[running-config]` (có `head`/timeout/stderr).
- Chạy tối đa **8 router song song** trong một script WSL, ghi tệp tạm theo thứ tự R1..RN rồi ghép; vẫn giữ đầu ra H1 probes `[ping]`, `[traceroute]`, `[http]`.
- `dump_timeout = max(180, 120 + 2 × số router)` (N10 180 s, N70 260 s, N150 420 s).

Đo thật trên N150: **31,98 s**, **794.276 ký tự**, 8 khối × 150 router, SHA-256 `f713ddc2282da2c000b2b1e3c2523ed78411b3d76a4edb0bb0dfd3d2c6f7fc1a`. Đây là dump một ca; nội dung thay đổi nhẹ theo lỗi đang gieo.

## 3. Kết quả benchmark đầy đủ trên cloud và pilot lịch sử (không trộn vào full40)

### 3.1 Benchmark đầy đủ N70 trên Azure — 240/240 lượt

Thiết kế: **40 ca × 2 model × 3 hệ = 240 lượt**, chạy ngày 2026-12-25 trên VM Azure Standard_B4ms (4 vCPU, 15 GiB RAM), lab Containerlab N70 + FRR 10.3.1, LLM gọi qua tunnel ngược đến proxy local đã được cấp quyền. Dữ liệu: `results/benchmark_runs_n70.jsonl` (1.544.461 byte, SHA-256 `519249899552ff286f55bfbf0a2746fbed67506918dd408858084f0c91e1f5d7`); CSV: `results/benchmark_runs_n70.csv`; log stdout: `results/benchmark_n70_cloud.log`; phân tích: `results/n70_analysis/`; biên bản kiểm tra: `results/n70_dataset_validation.txt`.

<!-- N70_FULL_RESULT_START -->
| Model | Hệ | n / trả lời / lỗi API | Top-1 Device | Root Cause | Strict Joint | Token TB | Chi phí TB | Độ trễ TB | Tool TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-5.4-Nano | One-Shot Dump | 40 / 40 / 0 | **40,0%** | **45,0%** | **32,5%** | 139.060 | $0,02808 | 5,33 s | 0,0 |
| GPT-5.4-Nano | Single-Agent | 40 / 40 / 0 | 27,5% | 35,0% | 10,0% | 27.380 | $0,00631 | 26,36 s | 12,0 |
| GPT-5.4-Nano | Multi-Agent | 40 / 40 / 0 | 30,0% | 40,0% | 20,0% | 29.958 | $0,00907 | 35,95 s | 12,0 |
| Gemini-3.5-Flash-Lite | One-Shot Dump | 40 / 40 / 0 | **62,5%** | **67,5%** | **57,5%** | 167.730 | $0,05075 | 3,02 s | 0,0 |
| Gemini-3.5-Flash-Lite | Single-Agent | 40 / 40 / 0 | 60,0% | 47,5% | 35,0% | 79.080 | $0,02474 | 24,89 s | 9,82 |
| Gemini-3.5-Flash-Lite | Multi-Agent | 40 / 40 / 0 | 60,0% | **67,5%** | 47,5% | 30.088 | $0,01200 | 22,05 s | 10,5 |

- **Toàn vẹn và vận hành:** đủ **240/240 khóa duy nhất**, mỗi ô đúng 40 lượt, mỗi category 48 lượt. Cả 240 lượt có `error` rỗng, 0 lỗi API, mọi prediction đều parse hợp lệ theo validator. Lượt chạy kết thúc tự nhiên, không ghép resume; log cloud giữ đầy đủ. Một lần health-check sau revert OSPF-05 chưa đạt đã được cơ chế tự redeploy phục hồi và runner tiếp tục đến hết. Tổng chi phí API ghi trong các bản ghi N70 khoảng **$5,2382**.
- **Kết quả chính:** trên 40 ca cố định, **One-Shot đạt Strict Joint cao nhất ở cả hai model**: Nano **32,5%** > Multi 20,0% > Single 10,0%; Gemini **57,5%** > Multi 47,5% > Single 35,0%. Top-1 cũng cao nhất ở One-Shot (Nano 40,0%; Gemini 62,5%). Đây là mô tả một lần chạy, không chứng minh nhân quả hay “One-Shot luôn thắng”.
- **Đánh đổi token–chi phí–độ trễ:** One-Shot Gemini tốn trung bình **167.730 token** và **$0,05075**/lượt, gấp **≈5,58× token** và **≈4,23× chi phí** của Multi Gemini (30.088 token; $0,01200), nhưng trung bình chỉ 3,02 s so với 22,05 s. One-Shot Nano tốn **139.060 token** và **$0,02808**, gấp **≈4,64× token** và **≈3,10× chi phí** Multi Nano (29.958; $0,00907), bù lại 5,33 s so với 35,95 s. Mỗi model có ô Single tiết kiệm token/chi phí hơn One-Shot nhưng strict thấp hơn. Độ trễ cloud gồm overhead tunnel ngược/mạng nên không so tuyệt đối với latency đo local.
- **Thống kê cặp Single–Multi (McNemar, strict, hai phía):** Nano cùng đúng 1, Multi thắng 7, Single thắng 3, cùng sai 29, **p = 0,3438**; Gemini cùng đúng 9, Multi thắng 10, Single thắng 5, cùng sai 16, **p = 0,3018**. Không đạt α = 0,05. One-Shot không thuộc kiểm định cặp này. Với N70 đủ 40 ca, cơ chế chung của McNemar đã xác nhận; không suy rộng sang N150 hay không gian lỗi khác.
- **Verifier chỉ mô tả, có selection bias:** ở nhánh Multi, Nano `vr=0` n=35 strict 11,4%, `vr=1` n=4 strict 75,0%, `vr>=2` n=1 strict 100%; Gemini `vr=0` n=17 strict 23,5%, `vr=1` n=19 strict 73,7%, `vr>=2` n=4 strict 25,0%. Không được diễn giải là Verifier làm tăng độ chính xác. Kết quả theo category và 5 biểu đồ nằm trong `results/n70_analysis/`.
- **Trạng thái thí nghiệm:** hoàn tất và kiểm tra toàn vẹn N70 đầy đủ; không có kết luận suy rộng cho N150 khi N150 chưa đủ dữ liệu.
<!-- N70_FULL_RESULT_END -->

### 3.2 Benchmark N150 trên Azure — 240 dòng thô, 200 lượt trả lời, 40 lỗi API đầu vào

Thiết kế mới, chạy sạch từ đầu ngày 2026-12-26 (UTC) trên Azure Standard_B4ms (4 vCPU, 15 GiB RAM), Containerlab N150 + FRR 10.3.1, gọi hai model qua tunnel ngược tới proxy local đã được cấp quyền: **40 ca × 2 model × 3 kiến trúc = 240 lượt**. Dữ liệu thô: `results/benchmark_runs_n150.jsonl` (**1.487.019 byte**, SHA-256 `6400ccdcc170a5438bbe2c782a5317bc35cdd30fe2b8751ab42905ecd81c8fb0`); CSV: `results/benchmark_runs_n150.csv` (52.330 byte, SHA-256 `eb6fb43258da9a15d035e3979026535847371e43f8fe117c8369293bc6ea7638`); log stdout: `results/benchmark_n150_cloud.log` (SHA-256 `9d1520d3294e3199307d515de650dd64bf88a18e78e572d9e2d9dd00989f62f2`); kiểm tra toàn vẹn: `results/n150_dataset_validation.txt`; phân tích tự động: `results/n150_analysis/`; tóm tắt phân biệt lỗi API: `results/n150_error_aware_summary.md`.

<!-- N150_FULL_RESULT_START -->
| Model | Hệ | n / trả lời / lỗi API | Top-1 Device | Root Cause | Strict Joint | Token TB | Chi phí TB | Độ trễ TB | Tool TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-5.4-Nano | One-Shot Dump | **40 / 0 / 40** | **N/A** | **N/A** | **N/A** | **N/A** (lỗi API, usage 0) | **N/A** | 2,61 s (chỉ báo lỗi) | **N/A** |
| GPT-5.4-Nano | Single-Agent | 40 / 40 / 0 | 35,0% | 25,0% | 15,0% | 28.859 | $0,00661 | 29,25 s | 11,95 |
| GPT-5.4-Nano | Multi-Agent | 40 / 40 / 0 | 30,0% | 42,5% | 12,5% | 32.422 | $0,00943 | 37,67 s | 12,00 |
| Gemini-3.5-Flash-Lite | One-Shot Dump | 40 / 40 / 0 | 55,0% | 62,5% | **47,5%** | 357.913 | $0,10782 | 4,38 s | 0,00 |
| Gemini-3.5-Flash-Lite | Single-Agent | 40 / 40 / 0 | 47,5% | 50,0% | 37,5% | 86.596 | $0,02702 | 26,22 s | 10,12 |
| Gemini-3.5-Flash-Lite | Multi-Agent | 40 / 40 / 0 | **62,5%** | **62,5%** | 35,0% | 32.143 | $0,01269 | 22,09 s | 10,80 |
<!-- N150_FULL_RESULT_END -->

- **Toàn vẹn dữ liệu:** `validate_full_dataset.py` kết luận `INTEGRITY_OK True` trên đúng tệp raw nêu trên: **240 dòng, 240 khóa duy nhất, 40 ca, mỗi ô n=40, mỗi category 48 lượt**. Có **200 lượt trả lời và 40 bản ghi lỗi API**; trong 200 lượt trả lời, 0 prediction không hợp lệ, 0 sai lệch token/chi phí/điểm với metadata đã chấm. Runner hoàn tất tự nhiên; không resume, không trộn raw gián đoạn cũ. N150 cũng đã deploy sạch **152 container**, health-check đạt và verify lỗi thật **40/40 PASS** (`results/verify_faults_n150_full_cloud.log`, SHA-256 `d5a378c866140f54edeeabd65d129e529d70d02ebeffd510665b66a8afa66719`); đây là bằng chứng hạ tầng, không phải accuracy RCA.
- **Phân loại 40 lỗi, không biến lỗi thành “đoán sai”:** cả 40/40 đều thuộc **GPT-5.4-Nano · One-Shot**, trường `error` bắt đầu bằng `Error code: 400` với `context_length_exceeded`. Đầu vào thực tế **292.133–294.275 token**, vượt giới hạn cấu hình **272.000 token** của model; không có prediction, usage báo 0, chi phí 0. Đây là **không tương thích đầu vào/giới hạn context của một ô thí nghiệm**, không phải đo độ chính xác 0%, không phải lỗi collector/chấm điểm. Latency 2,61 s của ô này là thời gian các yêu cầu bị từ chối, không so như tốc độ trả lời. Năm ô còn lại có **0 lỗi API**; toàn bộ 240 dòng có **0 lỗi HTTP 403**.
- **Cách đọc bảng:** các ô có đủ 40 câu trả lời được chấm theo đúng giao thức Top-1 Device / Root Cause / Strict Joint; Nano One-Shot ghi **N/A**, không ghi 0%. Bộ phân tích tự động vẫn giữ đủ 240 dòng và theo quy ước chung ghi nhận lượt lỗi như lượt không đạt (`strict_joint_pct = 0.0` trong bảng all-attempt), nhưng đó là **tỷ lệ hoàn tất/qua chấm theo quy ước vận hành**, không phải năng lực đo được. `strict_joint_answered_pct` là N/A cho ô không có câu trả lời. Vì vậy N150 **không cho phép xếp hạng đủ ba kiến trúc cho GPT-5.4-Nano**, và không cho phép so N70 như “suy giảm độ chính xác” của Nano One-Shot: ở N70 cùng ô này trả lời đủ 40/40, còn ở N150 đầu vào vượt trần nên API từ chối toàn bộ. Với Gemini đủ ba kiến trúc, Strict Joint: **One-Shot 47,5% > Single 37,5% > Multi 35,0%**; Top-1 cao nhất thuộc Multi (62,5%), Root Cause One-Shot và Multi đồng hạng 62,5%. Với Nano chỉ có hai kiến trúc đo được: Single 15,0% > Multi 12,5%.
- **Token, chi phí, độ trễ:** Gemini One-Shot dùng trung bình **357.913 token** và **$0,10782/lượt**, gấp **≈11,14× token** và **≈8,50× chi phí** của Multi Gemini (32.143 token; $0,01269), đổi lại 4,38 s so với 22,09 s. Nano Single dùng 28.859 token / $0,00661 / 29,25 s; Multi dùng 32.422 token / $0,00943 / 37,67 s. Không có số token hay chi phí trả lời thành công cho Nano One-Shot N150; không nội suy từ N70. Tổng chi phí ghi trong raw của 200 lượt trả lời là **$6,543384**. Đây là tổng trường chi phí ước tính theo từng lượt; không đồng nhất với số dư thực tế mà proxy báo ở `/quota.json` lúc `2026-12-26T06:19:47.909167Z`: daily đã dùng **$5,8656 / $10** (còn $4,1344), monthly đã dùng **$66,5565 / $100** (còn $33,4435). Hai nguồn có cách hạch toán khác nhau; không suy đổi hay ép chúng bằng nhau, chỉ báo cáo riêng.
- **McNemar cặp Single–Multi (strict, hai phía, chỉ hai ô đều trả lời đủ 40):** Nano cùng đúng 1, Multi thắng 4, Single thắng 5, cùng sai 30, **p = 1,0**; Gemini cùng đúng 8, Multi thắng 6, Single thắng 7, cùng sai 19, **p = 1,0**. Không có bằng chứng khác biệt; đây là một lần chạy trên 40 ca cố định, không hiệu chỉnh đa so sánh và không kiểm định One-Shot. Không tuyên bố kiến trúc nào vượt trội.
- **Verifier chỉ mô tả (nhánh Multi):** Nano `vr=0` n=37 strict 13,5% (TB 32.229 token, 37,39 s), `vr=1` n=3 strict 0,0% (34.797 token, 41,22 s). Gemini `vr=0` n=22 strict 9,1% (32.534 token, 26,17 s), `vr=1` n=16 strict 62,5% (30.470 token, 16,28 s), `vr>=2` n=2 strict 100% (41.218 token, 23,71 s). `vr=0` nghĩa Planner hết ngân sách trước khi tới Verifier và đi thẳng `FORCE_FINAL`, không phải “đã được duyệt”. Các nhóm có selection bias, không suy ra nhân quả.
- **Dạng lỗi của các ca đã trả lời:** Nano Multi 8 `Infinite_Loop`, 27 `Budget_Exhausted`; Nano Single 10 `Context_Bloat`, 11 `Infinite_Loop`, 13 `Budget_Exhausted`. Gemini One-Shot 21 `Context_Bloat`; Gemini Single 25 `Context_Bloat`; Gemini Multi 1 `Context_Bloat`, 20 `Budget_Exhausted`, 5 `Infinite_Loop`. Nhãn tự động `Tool_Or_Parse_Error:40` của Nano One-Shot chỉ là quy ước analyzer cho dòng có lỗi, **không phải chẩn đoán công cụ/parse**; bản chất là 40 HTTP 400 đã nêu. Strict theo category và 5 biểu đồ nằm trong `results/n150_analysis/`; cột 0% của Nano One-Shot trong biểu đồ tự động phải đọc theo cùng cảnh báo all-attempt, không phải độ chính xác.
- **Hạch toán và dọn dẹp:** lượt tải raw/CSV/log/destroy khớp SHA-256 với bản trên VM; `destroy` ghi `DESTROY_EXIT=0`, SSH exit 0, còn **0 container** (`results/destroy_n150_cloud.log`, 9.321 byte, SHA-256 `c0ba896cee0857baacced874da5ae3bdd7b689230ccb94e5352658dc5a18e4ef`). Lệnh `az vm deallocate` kết thúc exit 0; kiểm tra sau đó báo `powerState: "VM deallocated"`. Tại thời điểm dọn cuối, VM, resource group, ổ đĩa, mã và bằng chứng được giữ lại. Sau đó, ngày 26-12, theo yêu cầu và xác nhận của người dùng, toàn bộ resource group `nt539-rca-rg` đã bị xóa (`az group delete --yes` exit 0; `az group exists` trả về false); dữ liệu raw/CSV/log/báo cáo local được giữ nguyên. Tunnel tạm đã đóng; không còn tiến trình benchmark. Không commit/push.
- **Bằng chứng lịch sử được bảo toàn, không trộn:** lượt gián đoạn 2026-12-25 vẫn ở `results/benchmark_runs_n150_interrupted_quota.jsonl` (**60 dòng**, 22 trả lời / 38 lỗi API: 3 lỗi 400 + 35 lỗi 403; 202.886 byte, SHA-256 `46c8171276ceaa01ba7bf89a86fb493204c42bd2ee02c14069da024171bda954`) và `results/benchmark_n150_cloud_interrupted_quota.log` (SHA-256 `39b69c2d2ea0925d50e867168cf2a1f5ab5895690468ff8f5d38fa9cacf7ab86`). Bản này chỉ là nhật ký sự cố quota, không dùng cho accuracy hay kiểm định.

### 3.3 Pilot N150 — 30 lượt thực (lịch sử local, n=5)

Thiết kế: 5 ca đại diện × 2 model × 3 hệ = 30 lượt; mỗi lượt chạy thật trên lab 150 router. Dữ liệu: `results/benchmark_runs_n150_pilot.jsonl`; phân tích: `results/n150_pilot_analysis/`.

| Model | Hệ | Có phản hồi / lỗi | Top-1 Device | Root Cause | Strict Joint (tính cả lỗi = thất bại) | Token TB | Độ trễ TB |
|---|---|---:|---:|---:|---:|---:|---:|
| GPT-5.4-Nano | One-Shot Dump | **0 / 5 lỗi** | — | — | — (0/5 có phản hồi) | 0 ghi nhận | 2,67 s |
| GPT-5.4-Nano | Single-Agent | 5 / 0 | 0,0% | 20,0% | 0,0% | 29.328 | 35,74 s |
| GPT-5.4-Nano | Multi-Agent | 5 / 0 | 20,0% | 40,0% | 0,0% | 27.835 | 58,08 s |
| Gemini-3.5-Flash-Lite | One-Shot Dump | 5 / 0 | 40,0% | 40,0% | 20,0% | 358.249 | 3,86 s |
| Gemini-3.5-Flash-Lite | Single-Agent | 5 / 0 | 80,0% | 40,0% | 40,0% | 95.126 | 33,89 s |
| Gemini-3.5-Flash-Lite | Multi-Agent | 5 / 0 | 40,0% | 40,0% | 40,0% | 36.630 | 24,78 s |

**Phát hiện bắt buộc phải báo cáo, không được giấu hoặc diễn giải sai:**

- **Cả 5/5 lượt One-Shot của GPT-5.4-Nano bị API từ chối**, `Error code: 400`, `context_length_exceeded`: input **293.590–294.001 token** vượt trần **272.000 token** của model. Không có prediction, `usage=0`, latency ~1,5–7,2 s. Đây là **không trả lời được do giới hạn context**, không phải lỗi collector, không phải bug chấm điểm và **không được đọc là “độ chính xác 0%”**. Toàn bộ 30 bản ghi được giữ nguyên (không xóa); bộ phân tích tách `n_answered=0`, `n_errors=5` cho nhóm này, còn khi tính accuracy chính thì lỗi vẫn bị tính là lượt thất bại theo nguyên tắc chung.
- **One-Shot Gemini vẫn trả lời được nhưng rất đắt:** trung bình ~358k token/lượt, gấp ~9,8 lần Multi-Agent Gemini (~36,6k) và gấp ~3,8 lần Single-Agent (~95,1k). Chỉ 1/5 strict joint đúng.
- Các hệ còn lại không có lỗi API trong pilot. Single-Agent và Multi-Agent không gửi toàn bộ dump nên vẫn chạy được trong ngân sách context.
- Với n=5 ca/nhóm, **không kiểm định ý nghĩa thống kê** và **không suy rộng** thành kết luận toàn bộ 40 ca hay toàn bộ không gian lỗi. Ghi nhận xu hướng: ở N150, One-Shot lao động trực tiếp với dump toàn mạng ngày càng đắt/không khả thi; Single/Multi chỉ đọc cục bộ theo tool. Pilot N150 không thay thế benchmark baseline 6 router.

### 3.4 Pilot N70 — 30 lượt thực (lịch sử local, n=5)

Thiết kế và 5 ca đại diện giống N150. Dữ liệu: `results/benchmark_runs_n70_pilot.jsonl`; phân tích: `results/n70_pilot_analysis/`.

<!-- N70_RESULT_START -->
| Model | Hệ | Có phản hồi / lỗi API | Top-1 Device | Root Cause | Strict Joint | Token TB | Độ trễ TB | Tool TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-5.4-Nano | One-Shot Dump | 5 / 0 | 0,0% | 0,0% | 0,0% | 140.150 | 5,38 s | 0,0 |
| GPT-5.4-Nano | Single-Agent | 5 / 0 | 40,0% | 0,0% | 0,0% | 26.683 | 28,90 s | 11,2 |
| GPT-5.4-Nano | Multi-Agent | 5 / 0 | **80,0%** | **60,0%** | **60,0%** | 31.195 | 46,28 s | 12,0 |
| Gemini-3.5-Flash-Lite | One-Shot Dump | 5 / 0 | 40,0% | 40,0% | 20,0% | 169.078 | 3,25 s | 0,0 |
| Gemini-3.5-Flash-Lite | Single-Agent | 5 / 0 | 40,0% | **40,0%** | **40,0%** | 91.970 | 38,84 s | 10,6 |
| Gemini-3.5-Flash-Lite | Multi-Agent | 5 / 0 | 40,0% | 20,0% | 20,0% | 25.728 | 29,42 s | 8,8 |

- **Đủ 30/30 bản ghi, cả 30 lượt không có `error` API.** Tuy nhiên One-Shot Gemini ở ca `IFACE-01` trả về `(?,?)` (`Tool_Or_Parse_Error`, 170.723 token): API có phản hồi nhưng không phân tích được thành thiết bị/nguyên nhân; lượt này bị chấm strict = sai, không bị xóa. Vì vậy “5 / 0” là số phản hồi API / lỗi API, không đồng nghĩa 5 chẩn đoán parse hợp lệ.
- Ở pilot N70, **Multi-Agent Nano đạt strict 3/5 (60%)**, Single và One-Shot Nano đều 0/5; so sánh cặp McNemar Multi vs Single: Multi thắng 3, Single thắng 0, cùng sai 2, p = 0,25 (không có ý nghĩa thống kê với n=5). Với Gemini, Single dẫn strict 2/5 (40%), Multi và One-Shot đều 1/5 (20%).
- Không có lỗi context như N150 ở nhóm Nano One-Shot, nhưng One-Shot vẫn tốn token nhất trong mỗi model: Nano trung bình 140.150 token/lượt (≈4,5× Multi Nano), Gemini 169.078 (≈6,6× Multi Gemini), trong khi chỉ đúng strict 0/5 và 1/5.
- Kết quả pilot **thay đổi theo quy mô**: Multi Nano strict 60% ở N70 nhưng 0% ở N150; ở N150 Gemini Single đạt strict 40% (đồng hạng với Multi) và Top-1 80% cao nhất, còn ở N70 Single có strict 40% (nhỉnh hơn Multi 20%) nhưng Top-1 chỉ 40%. Đây là cảnh báo chống suy rộng, không phải bằng chứng xếp hạng kiến trúc; chỉ mô tả 5 ca/nhóm, không kiểm định ý nghĩa thống kê và không thay baseline.
<!-- N70_RESULT_END -->

## 4. Benchmark N10 lịch sử trước full40 (không phải bảng kết quả chính thức)

<!-- N10_RESULT_START -->
Thiết kế: lab mặc định **10 router R1–R10 + H1/H2**, 40 kịch bản lỗi × 2 model × 3 hệ = **240 lượt**. Dữ liệu: `results/benchmark_runs_n10.jsonl` (CSV: `results/benchmark_runs_n10.csv`); phân tích: `results/n10_analysis/`; biên bản kiểm tra: `results/n10_dataset_validation.txt`. Số liệu baseline 6 router ở trên được giữ nguyên tuyệt đối.

| Model | Hệ | n / trả lời / lỗi API | Top-1 Device | Root Cause | Strict Joint | Token TB | Chi phí TB | Độ trễ TB | Tool TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-5.4-Nano | One-Shot Dump | 40 / 40 / 0 | 47,5% | **42,5%** | **37,5%** | 23.322 | **$0,00493** | 3,40 s | 0,0 |
| GPT-5.4-Nano | Single-Agent | 40 / 40 / 0 | 25,0% | 25,0% | 7,5% | 25.284 | $0,00595 | 39,37 s | 11,9 |
| GPT-5.4-Nano | Multi-Agent | 40 / 40 / 0 | **47,5%** | 37,5% | 22,5% | 23.939 | $0,00778 | 51,81 s | 12,0 |
| Gemini-3.5-Flash-Lite | One-Shot Dump | 40 / 40 / 0 | 62,5% | 62,5% | **55,0%** | 27.241 | $0,00863 | 1,71 s | 0,0 |
| Gemini-3.5-Flash-Lite | Single-Agent | 40 / 40 / 0 | 57,5% | **67,5%** | 47,5% | 58.087 | $0,01844 | 36,95 s | 9,88 |
| Gemini-3.5-Flash-Lite | Multi-Agent | 40 / 40 / 0 | **75,0%** | 55,0% | 47,5% | 24.238 | $0,01014 | 26,34 s | 9,88 |

- **Tính toàn vẹn:** đủ **240/240 khóa duy nhất**; 40 ca, mỗi category 48 lượt, mỗi cặp model × hệ đủ 40. Cả 240 lượt có `error` rỗng và cả 240 prediction đều parse được thành thiết bị + nhóm nguyên nhân. Không xóa, không gộp, không thay baseline. Một lần chạy bị gián đoạn tại 216/240 do phiên điều khiển bị ngắt; bản gốm được giữ tại `results/benchmark_runs_n10_interrupted_216.jsonl`, sau đó redeploy sạch và resume chỉ append 24 khóa còn thiếu. File cuối có SHA-256 `9a7d81f59c1bf76a9384c34638b475dff55ec0181cd4fee5fff9310fffa415b2`.
- **Kết quả chính trung thực:** trên N10, **One-Shot có Strict Joint cao nhất ở cả hai model**, không phải Multi-Agent: Nano One-Shot 37,5% > Multi 22,5% > Single 7,5%; Gemini One-Shot 55,0% > Multi = Single 47,5%. Tuy nhiên One-Shot không dẫn mọi chỉ số: Top-1 Gemini của Multi là 75,0% (One-Shot 62,5%), Root Cause Gemini của Single là 67,5% (One-Shot 62,5%). One-Shot nhận bản dump toàn mạng dựng sẵn, không thực hiện tool call; đây là khác biệt thiết kế khi so sánh, không phải nguyên nhân nhân quả được chứng minh.
- **Chi phí và độ trễ:** Gemini Single tốn trung bình 58.087 token/lượt và $0,01844/lượt — cao nhất, khoảng 2,13× token của One-Shot Gemini (27.241) và 2,4× Multi Gemini (24.238). Nano One-Shot có chi phí thấp nhất ($0,00493) và thời gian trung bình thấp nhất (3,40 s); Gemini One-Shot trung bình 1,71 s. Các hệ One-Shot không gọi tool nên latency 1,71–3,40 s thấp hơn nhiều so với Multi 26,34–51,81 s và Single 36,95–39,37 s; không được đồng nhất latency này với tổng chi phí thu thập dump.
- **Kiểm định cặp Single so với Multi (McNemar, strict):** Nano cùng đúng 1, Multi thắng 8, Single thắng 2, cùng sai 29, p = 0,1094; Gemini cùng đúng 13, Multi thắng 6, Single thắng 6, cùng sai 15, p = 1,0. Cả hai **chưa đạt ý nghĩa thống kê ở α = 0,05**; One-Shot không thuộc kiểm định cặp này. Kết quả chỉ mô tả một lần chạy trên 40 ca cố định của N10, không chứng minh nhân quả và không cho phép tuyên bố “One-Shot luôn thắng” hay suy rộng sang quy mô khác — thứ hạng biến động ở các pilot n=5, còn N70 đầy đủ là một lần chạy riêng (Mục 3.1).
- **Verifier chỉ là thống kê mô tả:** ở Multi-Agent Gemini, nhóm đến Verifier vòng 1 (vr=1, n=15) strict 86,7% so với chưa qua Verifier (vr=0, n=19) 21,1%; Nano vr=1 chỉ n=3 (33,3%) so với vr=0 n=37 (21,6%). Có selection bias: các ca dễ hoặc kết luận sớm mới đến được Verifier; không được khẳng định Verifier làm tăng độ chính xác.
- **Độ trả lời không đồng nghĩa chẩn đoán đúng:** dù 240/240 có output parse hợp lệ, `failure_modes` vẫn ghi nhận nhiều lượt hết ngân sách hoặc lặp vô ích (ví dụ Nano Single: 22 `Budget_Exhausted`, 10 `Infinite_Loop`, 4 `Context_Bloat`, 1 `Misdiagnosis_Reasoning`; Gemini Single: 19 `Context_Bloat`, 2 `Budget_Exhausted`). Vì vậy phải báo cáo strict thấp hơn tỷ lệ trả lời.
- **Phần mềm:** sau khi redeploy sạch lab N10, bộ test đạt **Ran 11 tests in 13.863s — OK**; log sạch tại `results/tests_final.log`. Phân tích N10 chạy exit 0, log `results/n10_analysis_run.log`. Ảnh/DOM kiểm tra runtime Streamlit: `results/streamlit_n10_runtime.png`, `results/streamlit_runtime_dom.txt`.
<!-- N10_RESULT_END -->

## 5. Cấu trúc thư mục chính

- `lab/topology.clab.yml`, `lab/Dockerfile` và `lab/configs/`: lab mặc định 10 router R1–R10 + H1/H2.
- `lab/scales/n70/`, `lab/scales/n150/`: topology và cấu hình đã sinh cho 70 và 150 router.
- `src/topology_gen.py`, `scripts/build_scale_lab.py`: sinh topology mở rộng; metadata ghi số router, dải R, danh sách router hợp lệ.
- `src/config.py`: cấu hình qua biến môi trường (`OPENAI_BASE_URL`, `OPENAI_API_KEY`, `NT539_WSL_DISTRO`, `NT539_LAB_DIR`); mặc định đọc `lab/` (N10) và suy ra phạm vi router từ metadata.
- `src/lab_exec.py`: WSL2 hoặc Linux native, health-check `ping`, HTTP:80, traceroute 5 chặng; deploy/health timeout theo số router.
- `src/faults.py`, `src/evaluator.py`, `src/agents/`: 40 kịch bản sạch, chấm điểm, One-Shot, Single-Agent, V1 legacy, V2 Evidence (`evidence.py` + `multi_agent_v2.py`), V3 Panel và V4 Relay; prompt/tool dùng R1–RN. Evaluator mới bổ sung `prediction_contract_valid`, `subcategory_exact_correct`, `failure_signals` additive, không đổi công thức strict hay nhãn legacy.
- `src/tools.py`: 7 CLI tools chỉ đọc, phạm vi router từ metadata.
- `scripts/verify_faults.py`, `scripts/run_benchmark.py`, `scripts/analyze_and_plot.py`: kiểm chứng, chạy benchmark, phân tích lịch sử; `scripts/audit_full40_proposal_outputs.py` kiểm toán offline đầu ra/failure modes; `scripts/build_proposal_completion_addendum_2026.py` và `scripts/append_proposal_completion_slides_2026.py` dựng phụ lục từ raw khóa, không sửa raw.
- `app.py`: Streamlit demo; tab đầu đọc **full40 sáu kiến trúc** từ artifact khóa, có bảng strict/tài nguyên, kiểm toán đầu ra và failure signals; tab Benchmark v3 cũ được giữ và ghi rõ là lịch sử. Tab live giữ 4 runner sẵn có (One-Shot, Single, V1, V2); V3/V4 hiện xem kết quả offline, không chạy live trong UI để tránh phát sinh chi phí ngoài ý muốn.
- `deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40_V2.pdf` và `SLIDES_NT539_D3_2026_13S_APPENDIX_A.pdf`: bộ chính thức 28/12 (báo cáo lõi 10 trang + phụ lục A; 13 slide chính + phụ lục A1/A2). Các tệp `REPORT_NT539_D3.*`, `SLIDES_NT539_D3.*`, báo cáo/slide full40 bản trước là tài liệu lịch sử để truy vết.
- `PROGRESS_SLIDES_NT539_D3.html/.pdf`: bộ slide báo cáo tiến độ riêng (15 trang, 1920×1080), không thay thế slide bảo vệ.

## 6. Cài đặt và chạy lại

Yêu cầu: Windows + WSL2 Ubuntu có Docker/Containerlab, hoặc Linux native có Docker/Containerlab; Python 3.12 với các gói trong `requirements.txt`. Trên Windows, mọi lệnh `docker`/`containerlab` dưới đây chạy trong WSL tại thư mục lab.

```bash
# 1) Sinh/kiểm tra topology mở rộng (đã có sẵn trong repo)
python scripts/build_scale_lab.py --routers 10 70 150 --summary
```

```bash
# 2) Deploy lab mặc định N10 (mẫu cho một cửa sổ WSL)
cd lab
containerlab deploy -t topology.clab.yml --reconfigure
cd ..
python -c "from src.lab_exec import lab_health_check; print(lab_health_check(wait_sec=180, check_primary_path=True))"
```

```text
# 3) Kiểm chứng
python scripts/verify_faults.py --cases PHY-01,OSPF-01,BGP-01,ACL-01,IFACE-01 --lab-dir lab/scales/n70
python scripts/run_benchmark.py --lab-dir lab/scales/n70 --cases PHY-01,OSPF-01,BGP-01,ACL-01,IFACE-01 --out benchmark_runs_n70_pilot.jsonl
python scripts/analyze_and_plot.py results/benchmark_runs_n70_pilot.jsonl --out-dir results/n70_pilot_analysis --label "Pilot N70 (n=30)"
```

- `PYTHONUNBUFFERED=1` khi chạy nền để thấy tiến độ; benchmark luôn ghi `results/<tên>.jsonl` và `.csv` dù truyền tên tương đối.
- `NT539_LAB_DIR=lab/scales/n70` (hoặc `n150`) để app/tool dùng lab khác; `--lab-dir` tương đương cho verify/benchmark. Mặc định là `lab/` (10 router).
- Chạy lại sau khi bị gián đoạn: benchmark coi dòng có `error` khác rỗng là **chưa hoàn tất**, nên nếu resume trực tiếp trên file có lỗi thì runner sẽ thử lại và append, khiến file có thể vượt 240 dòng. Bài học từ N150: **không resume trực tiếp raw gián đoạn**; giữ riêng và chạy lại sạch vào đường dẫn mới khi hạ tầng/quota cho phép. Lượt N150 cuối đã hoàn tất theo cách đó; 40 lỗi 400 context của Nano One-Shot được giữ nguyên làm bằng chứng, không xóa, không đổi tham số giữa chừng và không diễn giải thành accuracy 0%.
- Phân tích baseline chỉ đọc, không ghi đè; để phân tích mới hãy luôn đặt `--out-dir` riêng. Không có bước build báo cáo tự động bắt buộc; báo cáo HTML/PDF là tài liệu tĩnh đã hoàn thiện.
- LLM mặc định trong mã dùng proxy local `127.0.0.1:8789/v1` (có thể đổi bằng `OPENAI_BASE_URL`, `OPENAI_API_KEY`). Các kết quả đầy đủ N70, N150 và pilot phụ thuộc model/proxy tại thời điểm đo (N70: 2026-12-25; N150: 2026-12-26 UTC); trên cloud, runner gọi proxy qua tunnel ngược SSH và không lưu khóa trong repo/log.

```bash
# 4) Mở demo
streamlit run app.py
```

Đã kiểm tra runtime giao diện ngày 2026-12-25 bằng Streamlit headless trên cổng nội bộ 8765 và Chrome/Playwright: HTTP 200, tiêu đề “NT539.R11 · D3 — Network RCA Research Console”, pill “Topology đang chọn: 10 router (R1-R10) · lab”, sơ đồ lõi R1–R6 kèm ghi chú phần mở rộng, không có `stException`. Bằng chứng: `results/streamlit_n10_runtime.png` và `results/streamlit_runtime_dom.txt`. Tiến trình kiểm tra đã được dừng sau khi chụp.

## 7. Kiểm thử

```bash
python -m unittest discover -s tests -p "test_project.py" -v
```

Một số test đọc kết quả baseline và phân tích (McNemar/Verifier Impact) mà không sửa chúng; test collector/tool cần lab tương ứng đang deployed. Test `test_analyzer_separates_unanswered_api_errors` xác nhận bộ phân tích tách số lượt lỗi API khỏi mẫu có phản hồi.

Kết quả đo cuối ngày 2026-12-25 trên lab N10 vừa redeploy sạch: **Ran 11 tests in 13.863s — OK**, log tại `results/tests_final.log`; biên bản redeploy `results/redeploy_n10_final_clean.log` ghi `redeploy_ok True` lúc 21:30:22 sau khi WSL được giữ hoạt động. Test `test_oneshot_collect_full_dump` đã kiểm tra dump N10 có đủ 8 khối cho mỗi router; `test_topology_generator_scales` kiểm tra cấu trúc dict thực tế của bộ sinh (config/router), số link lõi + link phụ và số router của N6/N10/N70/N150.

**Xác minh lại trên Azure ngày 2026-12-26 (UTC):** sau khi tái tạo hạ tầng tạm từ đầu theo đúng commit `5cad957`, triển khai sạch N10 (12 container), đường đi chính H1 → H2 đạt và health-check trả về `True`. Chạy riêng hai kiểm thử tích hợp trực tiếp cho kết quả **Ran 2 tests in 2.941s — OK**; sau đó chạy lại toàn bộ bộ kiểm thử cho kết quả **Ran 11 tests in 3.864s — OK**. Đây là kết quả trên lab Azure đang hoạt động; máy local không có lab thì hai kiểm thử phụ thuộc lab vẫn sẽ báo lỗi môi trường. Ngay sau khi đối chiếu SHA-256 log local–remote, toàn bộ `nt539-rca-rg` đã được xóa và `az group exists --name nt539-rca-rg` trả về `false`. Biên bản và hash bằng chứng: `results/n10_azure_reverification.md`; log triển khai, kiểm thử riêng và toàn bộ bộ kiểm thử được lưu tương ứng tại `results/deploy_n10_azure_reverify.log`, `results/targeted_integration_n10_azure_reverify.log`, `results/unittest_full_n10_azure_reverify.log`.

**Đợt hoàn thiện proposal ngày 2026-12-28 — kiểm thử offline, không gọi API/lab:** chạy lại độc lập năm bộ với Python hệ thống:

```bash
python -X utf8 -m unittest discover -s tests -p "test_full40_artifacts.py" -q
python -X utf8 -m unittest discover -s tests -p "test_arch_compare_analysis.py" -q
python -X utf8 -m unittest discover -s tests -p "test_multi_agent_v2.py" -q
python -X utf8 -m unittest discover -s tests -p "test_multi_agent_panel_relay.py" -q
python -X utf8 -m unittest discover -s tests -p "test_proposal_completion.py" -q
```

Kết quả: **6 + 5 + 13 + 12 + 6 = 42 test pass**, không có failure/error. Sáu test mới bao phủ: đủ/thiếu/rỗng sáu trường, chuẩn hóa subcategory, tín hiệu đa nhãn không đổi `failure_modes` legacy, các con số audit tái lập được và raw hash bất biến. Hai test phụ thuộc lab trong `test_project.py` không chạy trong đợt offline này; biên bản 45 test offline trước đó vẫn giữ tại `results/arch_compare/full40_final_verification_v1.json`. `app.py` được kiểm tra bằng `streamlit.testing.v1.AppTest`: **0 exception**, 6 tab, 8 dataframe, các metric full40 hiển thị đúng; đây là kiểm tra runtime bằng AppTest, không phải ảnh chụp video.
