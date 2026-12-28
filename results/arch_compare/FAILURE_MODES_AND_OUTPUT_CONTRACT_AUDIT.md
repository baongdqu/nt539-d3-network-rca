# Kiểm toán đầu ra và failure modes — full40 khóa

- Nguồn: `results/arch_compare/full40_six_systems_v1.jsonl`
- SHA-256: `88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8`
- Chế độ: offline, chỉ đọc; không gọi API/model/lab, không sửa raw.
- Đây là kiểm toán mô tả bổ sung; không thay thế strict joint hoặc phân tích chính.

## 1. Hợp đồng đầu ra JSON

- Hợp lệ cấu trúc: **480/480 (100.0%)**.
- `fault_subcategory` khớp ground truth sau chuẩn hóa hoa/thường: **39/480 (8.12%)**.
- Trong số ca strict đúng: **34/180** có subcategory tự do khớp nguyên văn sau chuẩn hóa.
- Cả 480 dòng có đủ 6 trường, đúng kiểu và không rỗng. V2–V4 có thêm `evidence_ids`.
- Kết luận đúng phạm vi: đủ cấu trúc, **không** phải đã chứng minh đúng ngữ nghĩa lời giải thích/lệnh bằng chứng/khuyến nghị sửa.

| Model | Hệ | Hợp lệ | Subcategory khớp chuẩn hóa | Strict đúng |
|---|---|---:|---:|---:|
| Gemini | One-Shot Dump | 40/40 | 12/40 | 21/40 |
| Gemini | Single-Agent | 40/40 | 3/40 | 19/40 |
| Gemini | V1 legacy | 40/40 | 3/40 | 17/40 |
| Gemini | V2 Evidence | 40/40 | 1/40 | 16/40 |
| Gemini | V3 Panel | 40/40 | 6/40 | 24/40 |
| Gemini | V4 Relay | 40/40 | 10/40 | 28/40 |
| Nano | One-Shot Dump | 40/40 | 4/40 | 13/40 |
| Nano | Single-Agent | 40/40 | 0/40 | 6/40 |
| Nano | V1 legacy | 40/40 | 0/40 | 10/40 |
| Nano | V2 Evidence | 40/40 | 0/40 | 5/40 |
| Nano | V3 Panel | 40/40 | 0/40 | 7/40 |
| Nano | V4 Relay | 40/40 | 0/40 | 14/40 |

## 2. Failure modes — tín hiệu đa nhãn trên ca sai

Tổng ca sai: **300**; ca strict đúng không bị gán failure mode.

| Tín hiệu | Số ca sai |
|---|---:|
| `API_OR_PARSE_ERROR` | 0 |
| `STATIC_DIAGNOSIS_MISMATCH` | 46 |
| `BUDGET_EXHAUSTED` | 220 |
| `EARLY_STOP_MISDIAGNOSIS` | 34 |
| `REPEATED_IDENTICAL_TOOL_CALL` | 91 |
| `GROUND_TRUTH_DEVICE_NOT_PROBED` | 48 |
| `VERIFIER_ACCEPTED_WRONG_DIAGNOSIS` | 36 |

Nhãn cũ (một nhãn/ca, giữ nguyên trong raw): `Infinite_Loop`=87, `Budget_Exhausted`=133, `Context_Bloat`=53, `Misdiagnosis_Reasoning`=27.

| Model | Hệ | Sai | Chạm trần | Lặp y hệt | GT chưa được gọi | Verifier duyệt sai |
|---|---|---:|---:|---:|---:|---:|
| Gemini | One-Shot Dump | 19 | 0 | 0 | 0 | 0 |
| Gemini | Single-Agent | 21 | 0 | 0 | 0 | 0 |
| Gemini | V1 legacy | 23 | 15 | 7 | 0 | 0 |
| Gemini | V2 Evidence | 24 | 21 | 11 | 3 | 24 |
| Gemini | V3 Panel | 16 | 16 | 16 | 4 | 0 |
| Gemini | V4 Relay | 12 | 12 | 1 | 3 | 9 |
| Nano | One-Shot Dump | 27 | 0 | 0 | 0 | 0 |
| Nano | Single-Agent | 34 | 32 | 4 | 1 | 0 |
| Nano | V1 legacy | 30 | 30 | 4 | 11 | 0 |
| Nano | V2 Evidence | 35 | 35 | 2 | 6 | 1 |
| Nano | V3 Panel | 33 | 33 | 33 | 11 | 0 |
| Nano | V4 Relay | 26 | 26 | 13 | 9 | 2 |

## 3. Giới hạn diễn giải

- Tín hiệu là proxy quan sát được, không phải nguyên nhân nhân quả hay nhãn hallucination do người chấm.
- Một ca sai có thể đồng thời chạm trần, lặp lệnh và chưa gọi đúng thiết bị; các tín hiệu không cộng thành tổng số ca.
- `prompt_tokens` tích lũy qua các lượt không chứng minh một lần tràn cửa sổ ngữ cảnh; audit không dùng nó làm tín hiệu nhân quả.
- Không có ca API/parse error trong raw khóa; One-Shot sai được tách riêng là `STATIC_DIAGNOSIS_MISMATCH`.
