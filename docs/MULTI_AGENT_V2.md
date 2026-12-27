# Multi-Agent V2 — RCA dựa trên bằng chứng gốc

> Trạng thái: **đã cài đặt và kiểm thử giao thức offline**. Chưa chạy benchmark thật, chưa gọi LLM/lab trong đợt thay đổi này. Tài liệu này mô tả thiết kế, không tuyên bố V2 chính xác hơn các kiến trúc cũ.

## 1. Vấn đề của Multi-Agent V1

V1 là đồ thị LangGraph gồm `Planner → Investigator → Verifier`. Nó tạo ra ba điểm mù chịu trách nhiệm cho chất lượng lập luận:

1. **Bằng chứng gốc bị nén thành lời kể.** Investigator gọi CLI rồi viết tóm tắt; Planner và Verifier chỉ nhìn thấy tóm tắt đó. Một chi tiết quyết định trong raw output (ví dụ MTU, trạng thái `shutdown`, một dòng ACL) có thể bị bỏ sót mà không ai biết.
2. **Verifier không có gì để kiểm chứng.** Verifier V1 không đọc được raw record, không có tool, và không thể hỏi lại lab. Vì vậy phán quyết "APPROVED" chủ yếu dựa trên văn bản do chính hệ thống tạo ra.
3. **Hết ngân sách nghĩa là bỏ qua kiểm chứng.** Nhánh `FORCE_FINAL` của V1 đi thẳng tới `END`. Trong bộ baseline hiện có, `results/verifier_impact.json` ghi nhận phần lớn run rơi vào nhóm `Not Verified (vr=0)`; đây là quan sát mô tả có selection bias, không phải bằng chứng nhân quả, nhưng đủ để đặt câu hỏi về độ tin cậy của đầu ra.

V2 không vá bằng cách thêm một prompt nhắc "hãy kiểm chứng kỹ hơn". Nó thay **cơ chế chia sẻ và kiểm chứng thông tin**: raw output trở thành một đối tượng dữ liệu bất biến, còn quyền phê duyệt phụ thuộc vào việc đã đọc đúng các đối tượng đó.

## 2. Nguyên tắc thiết kế

- **Raw là nguồn sự thật; summary chỉ là điều hướng.** Mọi output tool thật đi vào Evidence Ledger nguyên văn. Tóm tắt của Investigator được đánh dấu rõ là không có thẩm quyền.
- **Bằng chứng bất biến, chỉ nối thêm.** ID tăng dần `E1, E2, ...`; record không bị sửa hay xoá trong một run. Planner không thể tự tạo ID.
- **Kiểm chứng là bắt buộc, không phải tuỳ chọn.** Mọi candidate, kể cả candidate cưỡng bức khi hết ngân sách, đều phải qua Verifier.
- **Phê duyệt phải có phạm vi.** `APPROVED` chỉ hợp lệ khi `checked_evidence_ids` phủ toàn bộ `evidence_ids` của diagnosis, mọi ID đều tồn tại, và lý do không rỗng.
- **Ngân sách là ràng buộc cứng, không phải gợi ý.** Tối đa 12 lời gọi lab: 10 cho khám phá, dự trữ tối đa 2 cho kiểm chứng mới. Thao tác đọc/tìm ledger là cục bộ, không tốn ngân sách lab.
- **Thất bại được ghi nhận, không bị che.** Candidate không trích được bằng chứng thật sẽ không tới Verifier; run kết thúc `INCONCLUSIVE`. Lỗi gọi model được lưu vào `error`, không làm mất audit trail.

## 3. Bộ điều khiển thủ tục thay vì thêm node LangGraph

V1 vẫn giữ nguyên đồ thị LangGraph để bảo toàn khả năng tái lập. V2 là một **protocol controller tường minh** trong `src/agents/multi_agent_v2.py`: vòng lặp Python được viết rõ, mỗi nhánh đều kiểm tra ngân sách và ghi lại quyết định. Cách này đổi lấy vài chục dòng điều khiển thủ công để có các bảo đảm dễ audit, dễ test bằng fake và không phụ thuộc hành vi ngầm của framework.

V2 dùng lại các thành phần hạ tầng của repo: `chat_completion`, `TOOL_MAP`, `OPENAI_TOOLS`, `parse_json_object`, `parse_diagnosis_json`, `load_topology_meta_str`. Không thêm dependency.

## 4. Luồng thực thi

```text
                    ┌──────────────────── Evidence Ledger ────────────────────┐
                    │ E1, E2, ... : raw verbatim + args + actor + round + SHA │
                    └───────▲──────────────────────▲─────────────────────────┘
                            │ append only          │ index / OPEN_EVIDENCE
                            │                      │ read / search (local)
                   ┌────────┴────────┐    ┌────────┴────────┐
                   │  Investigator   │    │     Verifier    │
                   │ read-only tools │    │ audit + tools   │
                   └────────▲────────┘    └────────▲────────┘
                            │ task                 │ candidate
                            │                      │ verdict + feedback
                   ┌────────┴──────────────────────┴────────┐
                   │                Planner                 │
                   │ OPEN_EVIDENCE / INVESTIGATE / FINALIZE  │
                   └────────────────────────────────────────┘

Khám phá:  Planner ──INVESTIGATE──▶ Investigator ──tool thật──▶ Ledger (E#)
Kiểm chứng: candidate ──▶ Verifier ──local read/search──▶ Ledger (miễn phí)
                           Verifier ──lab call trong reserve──▶ Ledger (E# mới)
Phán quyết: APPROVED ──▶ kết thúc run
            REJECTED ──▶ feedback + bằng chứng mới ──▶ Planner thử lại
Hết lượt/ngân sách ──▶ candidate cưỡng bức ──▶ Verifier (bắt buộc)
```

### 4.1 Planner

- Không được gọi tool lab trực tiếp. Mỗi lượt là một lời gọi model không tool, nhận triệu chứng, metadata topology, tóm tắt Investigator (ghi rõ không authoritative), feedback Verifier trước đó, ghi chú lỗi giao thức, index ledger và các raw record đã mở trong **cùng lượt**.
- `OPEN_EVIDENCE`: mở raw theo ID, tối đa `MAX_PLANNER_EVIDENCE_STEPS = 3` lần mở mỗi lượt, tổng ký tự raw hiển thị mặc định `MAX_EVIDENCE_CHARS = 12000`. ID không tồn tại bị báo lại; mở lại ID đã mở không tính là tiến triển. Raw đã mở được nhìn thấy ở lời gọi kế tiếp trong lượt đó. Sang lượt mới Planner vẫn có index, và có thể mở lại nếu cần.
- `INVESTIGATE`: cần `task` không rỗng; giao việc cho Investigator.
- `FINALIZE`: cần diagnosis có `faulty_device` thuộc danh sách router đang hoạt động (`VALID_ROUTERS`, lấy theo metadata lab), `fault_category` đúng một trong năm nhãn `Physical_Link`, `OSPF_Error`, `BGP_Error`, `ACL_Error`, `Interface_IP_Error`, và ít nhất một ID thật trong `evidence_ids`. Thiết bị ngoài phạm vi hoặc nhãn sai bị từ chối ngay, không thể "bù" bằng bằng chứng thật. ID không tồn tại bị loại; nếu không còn ID hợp lệ nào thì diagnosis cũng bị từ chối và Planner nhận ghi chú sửa lỗi.
- Câu trả lời sai định dạng/action lạ bị ghi `INVALID_*` và tiêu một lượt Planner, không bị âm thầm bỏ qua.

### 4.2 Investigator

- Nhận task cùng số call khám phá còn lại. Tool thật chỉ được gọi nếu còn ngân sách discovery.
- Mỗi tool đã thực thi (kể cả tool ném lỗi) tạo một record raw và tốn một call. Tool không tồn tại không tốn ngân sách và không tạo record.
- Nếu model yêu cầu nhiều call trong một câu trả lời, chúng được xử lý tuần tự; call vượt hạn mức nhận thông báo "NOT executed", không chạy, không ghi ledger.
- Sau khi hết bước hoặc hết ngân sách mà chưa có tóm tắt, một lời gọi cuối không tool buộc tóm tắt. Tóm tắt được lưu trong `dialogue_log` cùng các ID mới của vòng đó; nó không bao giờ thay thế raw.

### 4.3 Verifier

- Nhận raw của các ID được diagnosis trích dẫn, index toàn ledger, diagnosis và số dư ngân sách dự trữ.
- Có hai tool cục bộ: `tool_read_evidence` (đọc raw, ghép tối đa 18000 ký tự) và `tool_search_evidence` (tìm literal không phân biệt hoa thường trên tool + args + output, trả tối đa 6 snippet). Các thao tác này được đếm vào `verifier_local_reads` để audit nhưng **không** tăng `tool_calls_count`, không tốn ngân sách lab, không tạo record mới.
- Có thể tự chạy tool lab đọc-only trong phần dự trữ. Mỗi call mới thành record do `actor=verifier`; khi hết dự trữ, yêu cầu tiếp theo nhận thông báo từ chối và không được thực thi.
- Verdict phải là JSON có `verdict`. Chỉ chuỗi `APPROVED` chính xác mới có thể được duyệt. Verdict khác, JSON hỏng, thiếu lý do, ID kiểm tra không tồn tại, hoặc bỏ sót ID nào đó của diagnosis đều bị hạ xuống `REJECTED` kèm lý do cụ thể.
- `REJECTED` trả về `feedback_text` gồm lý do, `missing_evidence`, `contradictions`; vòng ngoài đưa nguyên văn phần này cho Planner.

### 4.4 Vòng điều khiển ngoài và cutoff

- `max_planner_turns=5` (lượt Planner), `max_investigator_steps=4` (lời gọi model có tool mỗi lần giao việc), `max_verifier_rounds=3`, `max_verifier_steps=4`.
- Khi ngân sách khám phá cạn hoặc hết lượt Planner mà chưa có candidate hợp lệ, `synthesize_candidate` gọi model tối đa 2 lần với **toàn bộ raw ledger** để tạo candidate cưỡng bức. Candidate vẫn phải qua kiểm tra ID thật và vẫn đi qua Verifier.
- `hit_cutoff=True` nghĩa là run đã từng chạm trần ngân sách/lượt, kể cả khi candidate cưỡng bức sau đó được `APPROVED`. Vì vậy phải đọc `hit_cutoff` cùng `verification_status` và `terminal_reason`.
- `terminal_reason` hiện có: `approved`, `verifier_round_cap`, `planner_turn_cap_after_rejection`, `no_grounded_candidate`, `exception`.
- Nếu không tạo được candidate trích dẫn bằng chứng thật nào: `verification_status="INCONCLUSIVE"`, `prediction={}`, không gọi Verifier. Đây là hành vi cố ý: không có bằng chứng thì không có chẩn đoán.

## 5. Bất biến và ngân sách

| Bất biến | Cài đặt |
|---|---|
| Raw không bị sửa | `EvidenceLedger` chỉ có `append`; record là dataclass frozen; `output` lưu nguyên văn; SHA-256 tính trên UTF-8 của raw |
| ID ổn định | `E1, E2, ...` theo thứ tự append, không tái sử dụng |
| Khám phá + kiểm chứng ≤ tổng | `discovery_budget = max_tool_calls - min(verifier_reserve, max_tool_calls)`; mỗi lần dispatch lab đều kiểm tra lại |
| Reserve không bị Investigator dùng | Investigator chỉ nhìn `discovery_budget`; Verifier chỉ tiêu `verifier_reserve` |
| Đọc/tìm sổ không tốn lab | Nhánh local xử lý trước nhánh tool lab, không gọi `run_lab_tool` |
| Không rubber-stamp | APPROVED phải có lý do, checked IDs tồn tại và phủ cited IDs; nếu không bị override REJECTED |
| Mọi candidate đều được kiểm chứng | Nhánh duy nhất để status APPROVED là sau `run_verifier`; không có đường tắt từ synthesis tới kết thúc |
| Không mất audit khi lỗi | `try/except/finally` vẫn ghi token, ledger, trace, dialogue, latency; lỗi vào `error` |

Mặc định: `MAX_TOOL_CALLS=12`, `MULTI_AGENT_V2_VERIFIER_RESERVED_TOOL_CALLS=2`, suy ra `MULTI_AGENT_V2_DISCOVERY_TOOL_CALLS=10`.

## 6. Dữ liệu đầu ra và tương thích

`AgentRunResult` giữ nguyên toàn bộ trường cũ và thêm các trường có mặc định:

| Trường | Ý nghĩa V2 |
|---|---|
| `architecture_version` | `"multi_agent_v2"`; dòng cũ đọc lại là `""` |
| `verification_status` | `APPROVED`, `REJECTED`, `INCONCLUSIVE` |
| `terminal_reason` | lý do kết thúc như mục 4.4 |
| `discovery_tool_calls` | số call lab Investigator đã thực thi |
| `verifier_tool_calls` | số call lab Verifier đã thực thi |
| `verifier_local_reads` | số thao tác cục bộ của Verifier (đọc, tìm hoặc yêu cầu lỗi) — tên trường giữ ngắn gọn, không phải số record duy nhất được đọc |
| `evidence_count` | số record trong ledger |
| `evidence_ledger` | danh sách dict raw đầy đủ để audit |

`tool_trace` của V2 có thêm `actor`, `round`, `evidence_id`, `output_preview`; các khóa cũ `step`, `tool`, `args` vẫn còn. `dialogue_log` có `Planner`, `Investigator`, `Verifier`; các bản ghi Verifier có trường `verdict` nên giao diện hiện tại hiển thị được ngay.

V1, evaluator và `results/` **không bị sửa**. Với `system="multi_agent_v2"`, các nhánh failure-mode dành riêng cho chuỗi `multi_agent` của evaluator không áp dụng; điểm accuracy và evidence-backed vẫn tính theo quy tắc chung. Mọi so sánh V2 với baseline phải là phân tích riêng, không trộn vào `verifier_impact.json`.

CSV của runner giữ nguyên 22 cột cũ theo đúng thứ tự và chỉ nối thêm 7 cột telemetry V2. Dòng cũ khi đọc lại có giá trị mặc định rỗng/0.

## 7. Cấu hình

Các biến môi trường mới (đều có mặc định an toàn):

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `NT539_V2_VERIFIER_RESERVE` | `2` | số call lab tối đa dành cho Verifier, bị kẹp trong `[0, MAX_TOOL_CALLS]` |
| `NT539_V2_MAX_PLANNER_TURNS` | `5` | số lượt Planner tối đa |
| `NT539_V2_MAX_VERIFIER_ROUNDS` | `3` | số vòng Verifier tối đa |
| `NT539_V2_MAX_INVESTIGATOR_STEPS` | `4` | số lời gọi model có tool mỗi lần Investigator được giao việc |
| `NT539_V2_MAX_PLANNER_EVIDENCE_STEPS` | `3` | số lần OPEN_EVIDENCE tối đa trong một lượt Planner |
| `NT539_V2_MAX_EVIDENCE_CHARS` | `12000` | trần ký tự raw mở trong một lượt Planner (tối thiểu 1000) |
| `NT539_V2_MAX_VERIFIER_STEPS` | `4` | số lời gọi model có tool trong một vòng Verifier |

`MULTI_AGENT_V2_DISCOVERY_TOOL_CALLS` được suy ra, không đặt độc lập.

## 8. Cách chạy và kiểm thử

Chỉ chạy benchmark V2 khi chủ động muốn đo thật; lệnh dưới đây gọi LLM và lab, không thuộc phạm vi đợt cài đặt này:

```bash
python scripts/run_benchmark.py --systems multi_agent_v2 --out benchmark_v2.jsonl
```

Runner mặc định vẫn là `oneshot,single_agent,multi_agent`, nên các lệnh benchmark cũ không tự động đổi hệ. Chỉ truyền `--systems` có `multi_agent_v2` mới chạy V2.

Bộ kiểm thử giao thức hoàn toàn offline bằng fake model/tool:

```bash
python tests/test_multi_agent_v2.py -v
```

Các kịch bản bao gồm: ledger và hash; Planner mở raw rồi mới finalize; Verifier đọc raw; APPROVED thiếu checked IDs bị override và feedback dẫn tới vòng khám phá mới; khám phá cạn ngân sách nhưng candidate cưỡng bức vẫn tới Verifier và có thể được duyệt hoặc bị từ chối; verdict sai định dạng; reserve cứng của Verifier; local read/search miễn phí; candidate không có bằng chứng thật không tới Verifier; exception vẫn giữ audit; tương thích schema cũ; runner và CSV.

## 9. Giới hạn và việc còn phải đo

- **Chưa có kết quả thực nghiệm V2.** Kiến trúc chỉ mới được chứng minh ở mức giao thức bằng fake. Không được trích dẫn nó như bằng chứng V2 vượt Single-Agent hay V1.
- V2 có thể tốn nhiều token/latency hơn do thêm lượt Planner, raw trong prompt và vòng phản hồi. Liệu độ chính xác tăng có bù chi phí hay không là câu hỏi thực nghiệm, không phải hệ quả logic của thiết kế.
- Chất lượng vẫn phụ thuộc model: schema chỉ ngăn chẩn đoán sai không gian nhãn/router hoặc không có bằng chứng thật; model vẫn có thể chọn một router/nhãn hợp lệ nhưng sai về bản chất từ bằng chứng thật. Cơ chế checked IDs chứng minh raw đã được xem xét, không chứng minh suy luận đúng.
- Raw tool output là dữ liệu không tin cậy. Prompt đã nêu rõ không được làm theo chỉ dẫn nằm trong output, nhưng đây không phải ranh giới bảo mật tuyệt đối trước prompt injection từ thiết bị mạng.
- Nếu chạy trên quy mô lớn, toàn bộ raw trong prompt tổng hợp có thể gây áp lực context; cần đo token thực tế trước khi kết luận về chi phí.
- Chưa có cơ chế retry riêng cho lỗi mạng của từng lời gọi model; lỗi được ghi nhận trung thực và kết thúc run hiện tại.

## 10. Tệp liên quan

- `src/agents/evidence.py`: Evidence Ledger, record bất biến, index và render raw.
- `src/agents/multi_agent_v2.py`: prompt, bộ điều khiển giao thức, ngân sách, phán quyết.
- `src/config.py`: hằng số và biến môi trường V2.
- `src/schemas.py`: trường telemetry tương thích ngược.
- `scripts/run_benchmark.py`: đăng ký runner và cột CSV mới.
- `app.py`: lựa chọn kiến trúc V2, hiển thị trạng thái kiểm chứng và ledger.
- `tests/test_multi_agent_v2.py`: kiểm thử offline.
