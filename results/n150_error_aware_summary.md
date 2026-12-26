# N150 — tóm tắt phân biệt lượt trả lời và lỗi API

Nguồn: `results/benchmark_runs_n150.jsonl` (240 dòng, 240 khóa duy nhất, SHA-256 `6400ccdcc170a5438bbe2c782a5317bc35cdd30fe2b8751ab42905ecd81c8fb0`). Đối chiếu: `results/n150_dataset_validation.txt`, `results/n150_analysis/summary_stats.json`, `results/n150_analysis/summary_tables.md`.

**Ghi chú phương pháp.** Bộ phân tích tự động chạy trên đủ 240 dòng và, theo quy ước all-attempt, chấm mọi dòng có `error` là lượt không đạt. Vì vậy `n150_analysis/summary_tables.md` ghi `strict_joint_pct = 0.0` cho Nano One-Shot. Đó không phải ước lượng độ chính xác của mô hình. Bảng dưới đây giữ N/A cho mọi chỉ số cần một câu trả lời ở ô không có câu trả lời. Không bỏ 40 dòng lỗi khỏi bằng chứng thô.

## 1. Lượt trả lời, lỗi và chỉ số đo được

| Model | Kiến trúc | n | Trả lời | Lỗi API | Top-1 Device | Root Cause | Strict Joint | Evidence-backed | Token TB | Chi phí TB (USD) | Độ trễ TB (s) | Tool TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-5.4-Nano | One-Shot Dump | 40 | 0 | 40 | N/A | N/A | N/A | N/A | N/A | N/A | 2.61 (yêu cầu bị từ chối) | N/A |
| GPT-5.4-Nano | Single-Agent | 40 | 40 | 0 | 35.0% | 25.0% | 15.0% | 15.0% | 28,859 | 0.00661 | 29.25 | 11.95 |
| GPT-5.4-Nano | Multi-Agent | 40 | 40 | 0 | 30.0% | 42.5% | 12.5% | 12.5% | 32,422 | 0.00943 | 37.67 | 12.00 |
| Gemini-3.5-Flash-Lite | One-Shot Dump | 40 | 40 | 0 | 55.0% | 62.5% | 47.5% | 47.5% | 357,913 | 0.10782 | 4.38 | 0.00 |
| Gemini-3.5-Flash-Lite | Single-Agent | 40 | 40 | 0 | 47.5% | 50.0% | 37.5% | 37.5% | 86,596 | 0.02702 | 26.22 | 10.12 |
| Gemini-3.5-Flash-Lite | Multi-Agent | 40 | 40 | 0 | 62.5% | 62.5% | 35.0% | 35.0% | 32,143 | 0.01269 | 22.09 | 10.80 |

- Tổng: **240 dòng = 200 trả lời + 40 lỗi API**; 0 lỗi ở năm ô có đủ câu trả lời; 0 dòng HTTP 403.
- Mọi chỉ số độ chính xác của một ô dùng mẫu số 40 ca; riêng ô Nano One-Shot không có mẫu số quan sát để đo.
- Không so sánh trực tiếp N70 và N150 như “độ chính xác giảm”: cấu hình đầu vào N150 vượt giới hạn model nên không tạo ra câu trả lời để chấm. N70 có thể không đại diện cho khả năng xử lý N150.

## 2. Toàn bộ 40 lỗi

- Định danh theo trường dữ liệu: model `openai/gpt-5.4-nano-2026-03-17`, system `oneshot`, đủ 40 ca.
- Mỗi lỗi là HTTP 400, chuỗi `context_length_exceeded`, giới hạn cấu hình **272,000 token**.
- Token đầu vào được API báo: **292,133–294,275**.
- Không có prediction; token prompt/tổng/completion ghi nhận 0; chi phí ghi nhận 0; tool calls 0.
- Độ trễ trung bình 2.61 s là thời gian yêu cầu bị từ chối, không dùng làm thời gian suy luận của câu trả lời.
- `Tool_Or_Parse_Error:40` trong failure-mode của analyzer là nhãn quy ước cho dòng lỗi, không phải kết luận công cụ hoặc bộ parse hỏng.

## 3. Strict Joint theo category

| Model | Category | One-Shot Dump | Single-Agent | Multi-Agent |
|---|---|---:|---:|---:|
| GPT-5.4-Nano | ACL_Error | N/A | 37.5% | 37.5% |
| GPT-5.4-Nano | BGP_Error | N/A | 0.0% | 0.0% |
| GPT-5.4-Nano | Interface_IP_Error | N/A | 0.0% | 0.0% |
| GPT-5.4-Nano | OSPF_Error | N/A | 0.0% | 12.5% |
| GPT-5.4-Nano | Physical_Link | N/A | 37.5% | 12.5% |
| Gemini-3.5-Flash-Lite | ACL_Error | 100.0% | 87.5% | 62.5% |
| Gemini-3.5-Flash-Lite | BGP_Error | 37.5% | 87.5% | 37.5% |
| Gemini-3.5-Flash-Lite | Interface_IP_Error | 37.5% | 0.0% | 12.5% |
| Gemini-3.5-Flash-Lite | OSPF_Error | 0.0% | 0.0% | 37.5% |
| Gemini-3.5-Flash-Lite | Physical_Link | 62.5% | 12.5% | 25.0% |

## 4. Kiểm định cặp và Verifier

McNemar Single–Multi, strict, hai phía: Nano (cùng đúng 1, Multi thắng 4, Single thắng 5, cùng sai 30, p=1.0); Gemini (cùng đúng 8, Multi thắng 6, Single thắng 7, cùng sai 19, p=1.0). Không hiệu chỉnh đa so sánh; One-Shot không thuộc kiểm định; không có bằng chứng khác biệt.

Verifier trên nhánh Multi chỉ là thống kê mô tả có điều kiện, có selection bias: Nano `vr=0` n=37 strict 13.5% / 32,229 token / 37.39 s; `vr=1` n=3 strict 0.0% / 34,797 token / 41.22 s. Gemini `vr=0` n=22 strict 9.1% / 32,534 token / 26.17 s; `vr=1` n=16 strict 62.5% / 30,470 token / 16.28 s; `vr>=2` n=2 strict 100% / 41,218 token / 23.71 s. Nhóm `vr=0` chưa từng đến Verifier: Planner hết ngân sách trước `FINALIZE` và đi thẳng `FORCE_FINAL`.

## 5. Hạch toán

Tổng chi phí ghi trong raw của 200 lượt trả lời: **$6.543384**. Đây là tổng trường chi phí từng lượt, không phải số dư thực tế. Proxy báo `/quota.json` lúc `2026-12-26T06:19:47.909167Z`: daily dùng $5.8656/$10, còn $4.1344; monthly dùng $66.5565/$100, còn $33.4435. Hai nguồn có cách hạch toán khác nhau nên không suy đổi hay ép bằng nhau.
