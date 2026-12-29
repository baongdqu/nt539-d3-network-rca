# BÁO CÁO GIẢI THÍCH CHI TIẾT DỰ ÁN (PROJECT EXPLANATION REPORT)
## NT539.R11 — Đề tài D3: Single-Agent vs Multi-Agent Network Root Cause Analysis (RCA)

---

## 1. TỔNG QUAN ĐỒ ÁN & BỐI CẢNH BÀI TOÁN

### 1.1. Thông tin Hành chính
* **Môn học:** NT539.R11 — AI ứng dụng trong Mạng và Truyền thông (Trường Đại học Công nghệ Thông tin - UIT, ĐHQG-HCM).
* **Đề tài D3:** Nghiên cứu, đánh giá so sánh kiến trúc **Single-Agent** và **Multi-Agent** trong tác vụ tự động chẩn đoán và định vị nguyên nhân gốc rễ sự cố mạng (**Network Root Cause Analysis - RCA**).
* **Nhóm thực hiện:** Nhóm 15 — Nguyễn Duy Quốc Bảo (MSSV: 23520119) & Huỳnh Vũ Khánh Hưng (MSSV: 24520592).
* **Môi trường hạ tầng:** WSL2 Ubuntu 24.04 LTS + Containerlab v0.83.0 + FRRouting 10.3.1 (6 Router, 2 Host).
* **Bộ dữ liệu thực nghiệm:** 240 bản ghi hợp lệ cuối cùng sạch (40 kịch bản sự cố × 3 kiến trúc × 2 mô hình LLM backbone; log thô `results/benchmark_runs.jsonl` có 242 lần chạy do 2 lần thu thập dump One-Shot bị timeout WSL được chạy lại thành công).

### 1.2. Động lực & Bài toán Khoa học
Trong vận hành mạng doanh nghiệp và trung tâm dữ liệu (NetOps/SRE), chỉ số **MTTR (Mean Time to Repair)** phụ thuộc tới 70–80% vào giai đoạn khoanh vùng và tìm nguyên nhân gốc rễ (RCA). Quy trình truyền thống yêu cầu kỹ sư phải chạy hàng chục lệnh CLI thủ công (như `ping`, `traceroute`, `show ip route`, `show running-config`, kiểm tra OSPF, BGP, ACL/iptables) trên nhiều router, đọc các file cấu hình và log thô cồng kềnh.

**Câu hỏi nghiên cứu cốt lõi (Research Question):**
> *Với cùng một mô hình nền tảng (LLM Backbone), cùng môi trường Lab ảo hóa và cùng bộ 7 công cụ CLI chỉ đọc với ngân sách công bằng (`MAX_TOOL_CALLS = 12`), kiến trúc **Multi-Agent phân vai chuyên biệt (Planner – Investigator – Verifier)** có thực sự vượt trội hơn **Single-Agent ReAct truyền thống** hay chỉ làm tăng chi phí giao tiếp và độ trễ?*

---

## 2. HẠ TẦNG MÃ NGUỒN & CẤU TRÚC DỰ ÁN

Toàn bộ mã nguồn dự án được tổ chức mô-đun hóa, tuân thủ nguyên tắc thiết kế phần mềm sạch và có khả năng tái tạo 100%:

```
project-root/
├── lab/                                # Hạ tầng Môi trường Lab Ảo hóa
│   ├── Dockerfile                      # Image nt539-frr:10.3.1 (FRRouting + iptables + tc netem)
│   ├── topology.clab.yml               # File định nghĩa Containerlab (6 Router R1-R6, 2 Host H1-H2)
│   └── configs/                        # Cấu hình FRR (OSPF Area 0, eBGP AS65001/65002) & Metadata
├── src/                                # Mã nguồn Tác tử & Logic Xử lý
│   ├── config.py                       # Cấu hình hệ thống, biến môi trường, pricing, trần tool
│   ├── lab_exec.py                     # Thực thi lệnh trên WSL2/Linux, health-check 5 chặng
│   ├── tools.py                        # 7 công cụ CLI chỉ đọc (tool_ping, tool_traceroute, v.v.)
│   ├── faults.py                       # 40 kịch bản gieo lỗi sạch không rò rỉ gợi ý (Hint-Leakage Free)
│   ├── schemas.py                      # Định nghĩa Data Schema (AgentRunResult, DiagnosisPrediction)
│   ├── llm.py                          # Kết nối LLM Proxy, parse JSON an toàn, xử lý Harmony tokens
│   ├── evaluator.py                    # Chấm điểm Top-1 Device, Root Cause, Strict Joint, Failure Modes
│   └── agents/                         # 3 Kiến trúc Tác tử Chẩn đoán
│       ├── oneshot.py                  # Architecture 1: One-Shot Full Dump (Baseline tĩnh)
│       ├── single_agent.py             # Architecture 2: Single-Agent ReAct Loop
│       └── multi_agent.py              # Architecture 3: Multi-Agent LangGraph System
├── scripts/                            # Scripts Vận hành & Phân tích Tự động
│   ├── verify_faults.py                # Kiểm thử tự động 40 ca gieo lỗi & revert sạch
│   ├── run_benchmark.py                # Thực thi Benchmark 240 lượt (xử lý cooldown 429 / resume)
│   ├── analyze_and_plot.py             # Thống kê, kiểm định McNemar, Verifier impact, sinh 5 biểu đồ
│   └── build_report.py                 # Render báo cáo REPORT_NT539_D3.html & SLIDES_NT539_D3.html
├── results/                            # Kết quả Thực nghiệm & Biểu đồ
│   ├── benchmark_runs.jsonl            # Log chi tiết 240 lượt thực nghiệm (có dialogue_log & tool_trace)
│   ├── benchmark_runs.csv              # Bảng dữ liệu phẳng phục vụ phân tích pandas
│   ├── summary_stats.json              # Thống kê tổng hợp các chỉ số chính
│   ├── mcnemar_stats.json              # Kết quả kiểm định cặp McNemar (Two-tailed Exact Binomial)
│   ├── verifier_impact.json            # Phân tích tác động thực tế của tác tử Verifier
│   └── charts/                         # 5 Biểu đồ chất lượng cao (PNG 240 DPI)
├── tests/                              # Bộ Test Tự động
│   └── test_project.py                 # 9 Test cases kiểm thử toàn bộ hệ thống (9/9 PASSED)
├── app.py                              # Giao diện Web Live Demo (Streamlit)
├── REPORT_NT539_D3.html                # Báo cáo kỹ thuật chi tiết (Print-ready A4)
├── SLIDES_NT539_D3.html                # Slide thuyết trình (13 trang)
├── README.md                           # Hướng dẫn nhanh cài đặt & chạy dự án
└── requirements.txt                    # Danh sách thư viện Python phụ thuộc
```

---

## 3. CHI TIẾT MÔI TRƯỜNG LAB & BỘ BENCHMARK 40 CA

### 3.1. Topology Mạng 6 Router 2 AS (Containerlab)
Môi trường Lab mô phỏng kết nối liên vùng giữa 2 Vùng Tự trị (Autonomous System):
* **AS 65001 (Site A):** Router LAN Gateway `R1`, Router biên `R2`, Router nội vùng `R3`. Chạy giao thức định tuyến OSPF Area 0 nội vùng. Kết nối với Host `H1` (`10.1.1.10/24`).
* **AS 65002 (Site B):** Router biên `R4`, Router nội vùng `R5`, Router LAN Gateway `R6`. Chạy giao thức định tuyến OSPF Area 0 nội vùng. Kết nối với Host `H2` (`10.2.2.20/24` - Nginx HTTP Server).
* **Phân tuyến eBGP liên vùng:**
  * **Primary Path (5 chặng):** `H1 (10.1.1.10) → R1 → R2 → R4 → R6 → H2 (10.2.2.20)` qua liên kết eBGP `R2-R4` (BGP Cost 10).
  * **Backup Path (6 chặng):** `H1 → R1 → R3 → R5 → R6 → H2` qua liên kết eBGP dự phòng `R3-R5` (BGP Cost 100).
* **Cơ chế chống trôi tuyến (Route-Feedback Free):** Cấu hình BGP chặn triệt để mutual redistribution feedback giữa OSPF và eBGP. Hàm `lab_health_check()` xác minh 3 điều kiện trước/sau mỗi ca: Ping thông, HTTP port 80 thông, và đúng `traceroute` 5 chặng qua đường Primary.

### 3.2. Danh mục 7 CLI Tools chỉ đọc (Read-only CLI Tools)
Agent không được cấp quyền ghi cấu hình mà chỉ được thực thi 7 công cụ kiểm tra thông tin:
1. `tool_ping(src, dst)`: Kiểm tra kết nối L3 & tỷ lệ mất gói (Packet Loss).
2. `tool_traceroute(src, dst)`: Xác định đường đi từng chặng (Hop-by-hop Path Tracing).
3. `tool_show_ip_route(node)`: Đọc bảng định tuyến L3 (OSPF, BGP, Connected).
4. `tool_show_ip_ospf_neighbor(node)`: Đọc trạng thái láng giềng OSPF (FULL / EXSTART / DOWN).
5. `tool_show_ip_bgp_summary(node)`: Đọc trạng thái phiên BGP Peering (Established / Active / Idle).
6. `tool_show_running_config(node, section)`: Đọc file cấu hình FRR hoặc bảng lọc gói `iptables`.
7. `tool_check_interface_status(node, iface)`: Đọc trạng thái IP, subnet mask, link state và quy tắc suy hao gói `tc netem`.

### 3.3. Bộ Benchmark 40 Kịch bản Sự cố Sạch (Clean Benchmark v3)
Bộ dữ liệu gồm 40 kịch bản sự cố được chia đều thành 5 nhóm nguyên nhân gốc rễ (8 ca/nhóm):
1. **`Physical_Link` (PHY-01..08):** Tắt cổng vật lý (`ip link set down`) hoặc gây suy hao gói 60–70% bằng `tc netem loss`.
2. **`OSPF_Error` (OSPF-01..08):** Thiếu câu lệnh `network`, cấm `passive-interface`, lệch MTU (kẹt `EXSTART`), sai Area ID, lệch Timer OSPF.
3. **`BGP_Error` (BGP-01..08):** Sai `remote-as`, BGP neighbor shutdown, chặn TCP port 179 bằng iptables, thiếu network advertisement, sai neighbor IP.
4. **`ACL_Error` (ACL-01..08):** Quy tắc `iptables FORWARD DROP` chặn ICMP/HTTP, bao gồm 2 ca **Rule Shadowing** (`ACL-03`, `ACL-04`).
5. **`Interface_IP_Error` (IFACE-01..08):** Cấu hình sai IP gateway, trùng IP (Duplicate IP), sai subnet mask (`/32`), FRR admin shutdown.

*Nguyên tắc Hint-Leakage Free:* Toàn bộ câu triệu chứng (`symptom`) chỉ mô tả góc nhìn end-user (ví dụ: *"Host H1 (10.1.1.10) cannot reach HTTP server H2 (10.2.2.20) on port 80"*), tuyệt đối không đề cập tên router lỗi hay tên giao thức.

---

## 4. THIẾT KẾ 3 KIẾN TRÚC AI AGENT SO SÁNH

### 4.1. Architecture 1: One-Shot Full Dump (Baseline Tĩnh)
* **Cơ chế:** Thu thập toàn bộ file cấu hình `running-config`, bảng định tuyến, trạng thái OSPF/BGP và interface của tất cả 6 router `R1–R6` dồn vào một Prompt tĩnh duy nhất (~38,000 ký tự, tương đương 15,700–18,200 tokens).
* **Đặc điểm:** Tác tử không gọi bất kỳ CLI tool nào, đưa ra chẩn đoán ngay trong 1 lượt gọi LLM đơn lẻ.

### 4.2. Architecture 2: Single-Agent ReAct Loop
* **Cơ chế:** Vận hành theo vòng lặp ReAct (Thought → Action → Observation).
* **Xử lý ngữ cảnh:** Toàn bộ kết quả lệnh CLI thô được cộng dồn trực tiếp vào mảng `messages` của cửa sổ ngữ cảnh.
* **Ngân sách:** Tối đa `MAX_TOOL_CALLS = 12`. Khi chạm trần, chuyển sang nút `force_final_node` sử dụng prompt đặc thù cấm gọi tool để ép ra kết luận JSON cuối cùng.

### 4.3. Architecture 3: Multi-Agent LangGraph System
Hệ thống được thiết kế dưới dạng Máy Trạng thái (State Machine) trên framework LangGraph gồm 3 tác tử phân vai chuyên biệt:

1. **Planner Node (Lead NetOps Architect):**
   * Phân tích triệu chứng ban đầu.
   * Thực thi chiến thuật khoanh vùng nhị phân (binary-search / path-isolation) dọc theo đường truyền mạng.
   * Giao nhiệm vụ điều tra cụ thể cho Investigator (`INVESTIGATE`) hoặc đưa ra kết luận chẩn đoán (`FINALIZE`).
2. **Investigator Node (CLI Execution Specialist):**
   * Thực thi các lệnh CLI do Planner yêu cầu (tối đa 3–4 tools/lượt).
   * **Cơ chế Nén Ngữ cảnh (Context Summarization):** Lọc và nén output CLI thô, chỉ trích xuất các sự thật kỹ thuật cốt lõi (key technical facts) loại bỏ nhiễu và ký tự thừa trước khi phản hồi về cho Planner.
3. **Verifier Node (Independent Auditor):**
   * Thẩm định độc lập bằng chứng CLI thu thập được đối chiếu với đề xuất chẩn đoán của Planner.
   * Trả về `APPROVED` nếu bằng chứng đủ sức thuyết phục, hoặc `REJECTED` kèm lý do kỹ thuật chi tiết bắt buộc Planner phải điều tra tiếp (tối đa 3 vòng Verifier).
   * Cơ chế ngắt khẩn cấp `FORCE_FINAL` được kích hoạt nếu hết trần 12 tool calls hoặc quá 5 lượt Planner.

---

## 5. KẾT QUẢ THỰC NGHIỆM & PHÂN TÍCH ĐỊNH LƯỢNG (240 LƯỢT)

### 5.1. Bảng Số liệu Hiệu năng Toàn cục (Overall Metrics)

| Model Backbone | Kiến trúc Agent | N | Top-1 Dev (%) | Root Cause (%) | Strict Joint (%) | Evidence-Backed (%) | Avg Tokens | Avg Cost ($) | Avg Latency (s) | Avg Tools |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Gemini-3.5-Flash-Lite` | **One-Shot Dump** | 40 | 67.5% | 72.5% | **60.0%** | 60.0% | 18,238 | $0.00590 | 1.42s | 0.00 |
| `Gemini-3.5-Flash-Lite` | Single-Agent (ReAct) | 40 | 57.5% | 42.5% | 35.0% | 35.0% | 58,202 | $0.01851 | 37.42s | 9.95 |
| `Gemini-3.5-Flash-Lite` | **Multi-Agent (LangGraph)** | 40 | 55.0% | 52.5% | **42.5%** | 42.5% | **22,985** | **$0.00988** | 36.12s | 10.32 |
| `GPT-5.4-Nano` | **One-Shot Dump** | 40 | 40.0% | 45.0% | **40.0%** | 40.0% | 15,725 | $0.00340 | 4.07s | 0.00 |
| `GPT-5.4-Nano` | Single-Agent (ReAct) | 40 | 37.5% | 25.0% | 17.5% | 17.5% | 23,998 | $0.00565 | 43.34s | 11.95 |
| `GPT-5.4-Nano` | Multi-Agent (LangGraph) | 40 | 22.5% | 45.0% | 10.0% | 10.0% | 23,724 | $0.00762 | 56.52s | 12.00 |

### 5.2. Kiểm định Thống kê Cặp McNemar (Paired McNemar Test)
Kiểm định hai phía binomial exact được thực hiện trên ma trận discordant pairs giữa Single-Agent và Multi-Agent:

| Model Backbone | Cả hai Đúng (a) | Multi Thắng (b) | Single Thắng (c) | Cả hai Sai (d) | McNemar p-value |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `GPT-5.4-Nano` | 1 | 3 | 6 | 30 | **0.5078** |
| `Gemini-3.5-Flash-Lite` | 7 | 10 | 7 | 16 | **0.6291** |

**Nhận xét khoa học:**
Với $p = 0.6291$ (Gemini) và $p = 0.5078$ (GPT-5.4-Nano) đều lớn hơn $0.05$, **sự chênh lệch về độ chính xác chẩn đoán giữa Single-Agent và Multi-Agent chưa đạt mức có ý nghĩa thống kê**.

### 5.3. Phân tích Chi tiết Tác động & Mức độ Kiểm chứng của Verifier (Verifier Impact)
Nhằm tránh ngụy biện thống kê, các lượt Multi-Agent được phân tách chính xác thành 3 trạng thái thực tế:

| Model Backbone | Trạng thái Verifier Thực tế | Số ca (N) | Strict Joint (%) | Avg Tokens | Avg Latency (s) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `GPT-5.4-Nano` | **Not Verified (vr=0)** | 37 | **8.1%** | 22,944 | 55.28s |
| `GPT-5.4-Nano` | Round 1 Approved (vr=1) | 3 | **33.3%** | 33,342 | 71.88s |
| `Gemini-3.5-Flash-Lite` | **Not Verified (vr=0)** | 19 | **15.8%** | 23,682 | 39.82s |
| `Gemini-3.5-Flash-Lite` | **Round 1 Approved (vr=1)** | 15 | **80.0%** | 18,650 | 25.24s |
| `Gemini-3.5-Flash-Lite` | Rejected & Retried (vr>=2) | 6 | **33.3%** | 31,616 | 51.62s |

*Lưu ý về Selection Bias:* Nhóm `Not Verified (vr=0)` (56/80 lượt, chiếm 70.0%) đại diện cho các ca Planner cạn ngân sách tool/lượt trước khi `FINALIZE`, phải ngắt sang `FORCE_FINAL` nên **chưa từng được Verifier thẩm định**. Việc nhóm `vr=1` trên Gemini đạt 80.0% mang bản chất *Selection Bias* (chỉ các ca rõ ràng/đơn giản mới kết luận sớm để đến được Verifier), không phải bằng chứng nhân quả trực tiếp rằng Verifier giúp tăng độ chính xác.

### 5.4. Đánh đổi Chi phí & Tài nguyên (Token & Cost Trade-off)
Thực nghiệm trên `Gemini-3.5-Flash-Lite` chứng minh ưu thế vượt trội của Multi-Agent về hiệu quả tài nguyên:
* **Tiết kiệm 60.5% Token:** Multi-Agent chỉ tốn trung bình **22,985 tokens/ca** so với **58,202 tokens/ca** của Single-Agent nhờ cơ chế nén ngữ cảnh của Investigator.
* **Tiết kiệm 46.6% Chi phí USD:** Chi phí mỗi ca giảm từ **$0.01851** (Single-Agent) xuống **$0.00988** (Multi-Agent).
* **Ưu thế của One-Shot trên Mạng nhỏ:** One-Shot Full Dump đạt 60.0% Strict Joint trên Gemini với thời gian thực thi cực nhanh (**1.42s**). Do toàn bộ dump cấu hình 6 router chỉ chiếm ~18k tokens (vừa vặn Context Window), One-Shot tỏ ra rất hiệu quả ở quy mô mạng nhỏ.

---

## 6. PHÂN TÍCH ĐỊNH TÍNH (CASE STUDIES THỰC TẾ)

### Case Study 1: PHY-01 (Gemini-3.5-Flash-Lite) — Lợi thế Nén Ngữ cảnh
* **Sự cố:** Đứt liên kết vật lý H1-R1 (`Physical_Link`).
* **Single-Agent:** `FAIL` — Tiêu tốn 66,324 tokens qua 11 lệnh CLI thô. Lượng log dồn ép quá lớn gây trôi ngữ cảnh (*Context Bloat*).
* **Multi-Agent:** `PASS` — Tiêu tốn 14,830 tokens (tiết kiệm **77.6%**). Investigator nén log CLI thành các tóm tắt kỹ thuật ngắn gọn, giúp Planner chẩn đoán chính xác R1 / Physical_Link tại Vòng 1 Verifier.

### Case Study 2: PHY-03 (Gemini-3.5-Flash-Lite) — Tác động Phản biện 3 Vòng của Verifier
* **Sự cố:** Suy hao gói 70% trên liên kết R2-R4 bằng `tc netem`.
* **Diễn biến:** Vòng 1 & 2 Planner kết luận vội vàng khi chưa đủ bằng chứng. **Verifier phát lệnh `REJECTED`** yêu cầu Investigator thu thập thêm thông số `tc qdisc` và `ip -s link`. Vòng 3 sau khi thu thập đủ bằng chứng suy hao, Verifier mới phê duyệt `APPROVED`.
* **Kết quả:** Multi-Agent đạt `PASS` tuyệt đối, tiêu thụ 38,118 tokens.

### Case Study 3: OSPF-01 (GPT-5.4-Nano) — Phân tích Dạng lỗi Chạm trần Ngân sách
* **Sự cố:** Lỗi thiếu câu lệnh `network` OSPF trên R1.
* **Diễn biến:** Mô hình cỡ nhỏ (Nano) gặp khó khăn trong việc tổng hợp danh sách cổng OSPF kề cận, lặp lại các lệnh CLI trùng lặp cho đến khi chạm trần `MAX_TOOL_CALLS = 12`. Hệ thống kích hoạt ngắt khẩn cấp `FORCE_FINAL` không qua Verifier (`vr=0`) &rarr; Kết quả `FAIL`.

---

## 7. HƯỚNG DẪN VẬN HÀNH & TÁI TẠO THỰC NGHIỆM

Hệ thống hỗ trợ tái tạo toàn bộ thực nghiệm thông qua các lệnh dòng lệnh đơn giản:

```bash
# 1. Triển khai Lab trên Containerlab (WSL2 Ubuntu)
cd lab
containerlab deploy -t topology.clab.yml --reconfigure

# 2. Chạy bộ Unittest kiểm thử tự động (9/9 Pass)
python -m unittest discover -s tests -v

# 3. Chạy lại Benchmark 240 lượt
python scripts/run_benchmark.py --out results/benchmark_runs.jsonl

# 4. Sinh Biểu đồ, Thống kê & Báo cáo HTML tự động
python scripts/analyze_and_plot.py results/benchmark_runs.jsonl
python scripts/build_report.py

# 5. Khởi chạy Giao diện Live Demo Streamlit Web UI
python -m streamlit run app.py
```

---

## 8. TÀI LIỆU THAM KHẢO (REFERENCES)

1. Y. Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models," *ICLR*, 2023.
2. LangChain & LangGraph Documentation, "Building Stateful Multi-Agent Applications," 2024. [Online]. Available: `https://langchain-ai.github.io/langgraph/`
3. S. Wu et al., "NetRCA: Autonomous Network Root Cause Analysis with LLM Multi-Agent Systems," *IEEE/ACM Transactions on Networking*, 2024.
4. Containerlab Documentation, "Container-based Networking Labs," 2024. [Online]. Available: `https://containerlab.dev/`
5. FRRouting Project, "FRR 10.3 Architecture and User Guide," 2024. [Online]. Available: `https://docs.frrouting.org/`
