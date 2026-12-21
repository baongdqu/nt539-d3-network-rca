# NT539.R11 — Đề tài D3: Single-Agent vs Multi-Agent Network Root Cause Analysis (RCA)

Đồ án cuối kỳ môn **NT539.R11 — AI ứng dụng trong Mạng & Truyền thông (UIT – ĐHQG-HCM)**.
So sánh thực nghiệm 3 kiến trúc (**One-Shot Full Dump**, **Single-Agent ReAct**, **Multi-Agent LangGraph: Planner / Investigator / Verifier**) trên cùng môi trường Lab **Containerlab + FRRouting (6 router R1–R6, 2 host H1–H2)**, cùng **7 CLI tools chỉ đọc** và ngân sách tool công bằng (`MAX_TOOL_CALLS = 12`), trên bộ **40 kịch bản gieo lỗi sạch có Ground Truth**.

> **Trạng thái kết quả:** Bộ số liệu chính thức là **Benchmark v3 – 240 bản ghi hợp lệ cuối cùng sạch, 0 lỗi API** (40 ca × 3 kiến trúc × 2 model `Gemini-3.5-Flash-Lite` và `GPT-5.4-Nano`; tệp thô `results/benchmark_runs.jsonl` có 242 lần chạy gồm 2 lần thu thập dump One-Shot bị timeout WSL ở dòng 193 và 196 đã được chạy lại sạch ở dòng 241 và 242). Hai bản `results/archive_v1_leaky/` và `results/archive_v2_api_err/` chỉ được giữ lại làm hồ sơ kiểm toán phương pháp luận, không dùng để kết luận.
>
> **Verifier Impact:** `results/verifier_impact.json` tách đúng 3 trạng thái: `Not Verified (vr=0)` (hết ngân sách trước khi `FINALIZE`, **chưa từng đến Verifier**), `Round 1 Approved (vr=1)` và `Rejected & Retried (vr>=2)`. `vr=0` không được gộp vào nhóm được duyệt vòng 1; bảng này là thống kê mô tả có selection bias, không phải kết luận nhân quả.

## 1. Cấu trúc thư mục
- `lab/topology.clab.yml`, `lab/Dockerfile`: Topology Containerlab (`nt539-frr:10.3.1` cho R1–R6, Alpine H1, Nginx H2).
- `lab/configs/`: Cấu hình OSPF, eBGP (đã chặn route feedback), và `topology_metadata.json`.
- `src/config.py`: Cấu hình qua biến môi trường (`OPENAI_BASE_URL`, `OPENAI_API_KEY`, `NT539_WSL_DISTRO`).
- `src/lab_exec.py`: Hỗ trợ cả **Windows WSL2** lẫn **Linux native**, health-check kiểm tra cả `ping`, `HTTP:80` và `traceroute` 5 chặng.
- `src/tools.py`: 7 công cụ CLI chỉ đọc.
- `src/faults.py`: Bộ 40 kịch bản sự cố sạch (không rò rỉ đáp án trong `symptom`).
- `src/agents/`: `oneshot.py`, `single_agent.py`, `multi_agent.py`.
- `src/evaluator.py`: Chấm điểm `Top-1 Device`, `Root Cause`, `Strict Joint`, `Evidence-Backed Strict`, `Cost ($)` và Failure Modes (chỉ trên ca thất bại).
- `scripts/verify_faults.py`: Kiểm chứng tự động 40 ca gieo lỗi và revert sạch.
- `scripts/run_benchmark.py`: Chạy benchmark 240 lượt (hỗ trợ resume).
- `scripts/analyze_and_plot.py`: Tổng hợp số liệu, kiểm định McNemar và sinh 5 biểu đồ.
- `app.py`: Giao diện Streamlit demo trực tiếp (hiển thị cả `dialogue_log` của Planner/Investigator/Verifier).
- `REPORT_NT539_D3.html` & `SLIDES_NT539_D3.html`: Báo cáo kỹ thuật & Slide thuyết trình bảo vệ cuối kỳ (13 slide).
- `PROGRESS_SLIDES_NT539_D3.html` & `PROGRESS_SLIDES_NT539_D3.pdf`: Bộ **11 slide Báo cáo tiến độ NT539.R11 D3 – Nhóm 15** (1920 × 1080), dựng lại ngoại tuyến từ [Canva – Báo cáo tiến độ NT539.R11 D3](https://canva.link/sx7la4nsh01al5t) (không phải bản xuất native từ Canva), đã hiệu đính: đánh số trang liên tục `01`–`11`, bổ sung ghi chú tỷ lệ đến Verifier ở trang 8 và ghi chú One-Shot/McNemar/log thô 242 lần chạy ở trang 10. HTML tự chứa với font Montserrat và Arimo nhúng sẵn, PDF 11 trang để in/thuyết trình. Đây là báo cáo tiến độ bổ sung, **không thay thế** bộ slide bảo vệ cuối kỳ trong `SLIDES_NT539_D3.html`.

## 2. Hướng dẫn cài đặt & chạy lại
1. **Cấu hình LLM Proxy / API (tùy chọn, mặc định dùng local proxy `127.0.0.1:8789/v1`):**
   ```bash
   export OPENAI_BASE_URL="https://api.openai.com/v1"   # hoặc proxy của bạn
   export OPENAI_API_KEY="sk-..."
   ```
2. **Dựng Lab Containerlab:**
   ```bash
   cd lab
   docker build -t nt539-frr:10.3.1 .
   containerlab deploy -t topology.clab.yml --reconfigure
   ```
3. **Kiểm chứng 40 kịch bản gieo lỗi:**
   ```bash
   python scripts/verify_faults.py --start 1 --end 40
   ```
4. **Chạy Benchmark (240 lượt):**
   ```bash
   python scripts/run_benchmark.py --out benchmark_runs.jsonl
   ```
5. **Phân tích số liệu, kiểm định McNemar & vẽ biểu đồ:**
   ```bash
   python scripts/analyze_and_plot.py results/benchmark_runs.jsonl
   python scripts/build_report.py
   ```
6. **Mở giao diện Demo Live:**
   ```bash
   streamlit run app.py
   ```
