# Full N150, 40 cases x 2 models x 3 systems

Tổng hợp từ 240 bản ghi mới nhất theo khóa (case_id, system, model); 40 bản ghi có trường `error` khác rỗng. Các ca có lỗi API/khung thời gian vẫn được giữ lại và tính là thất bại, không bị loại khỏi mẫu.

## 1. Overall Metrics

| model_label           | system_label            |   n |   n_answered |   n_errors |   top1_device_pct |   root_cause_pct |   strict_joint_pct |   strict_joint_answered_pct |   evidence_backed_pct |   avg_tokens |   avg_cost_usd |   avg_latency_s |   avg_tools |
|:----------------------|:------------------------|----:|-------------:|-----------:|------------------:|-----------------:|-------------------:|----------------------------:|----------------------:|-------------:|---------------:|----------------:|------------:|
| GPT-5.4-Nano          | Multi-Agent (LangGraph) |  40 |           40 |          0 |              30   |             42.5 |               12.5 |                        12.5 |                  12.5 |        32422 |        0.00943 |           37.67 |       12    |
| GPT-5.4-Nano          | One-Shot Dump           |  40 |            0 |         40 |               0   |              0   |                0   |                       nan   |                   0   |            0 |        0       |            2.61 |        0    |
| GPT-5.4-Nano          | Single-Agent (ReAct)    |  40 |           40 |          0 |              35   |             25   |               15   |                        15   |                  15   |        28859 |        0.00661 |           29.25 |       11.95 |
| Gemini-3.5-Flash-Lite | Multi-Agent (LangGraph) |  40 |           40 |          0 |              62.5 |             40   |               35   |                        35   |                  35   |        32143 |        0.01269 |           22.09 |       10.8  |
| Gemini-3.5-Flash-Lite | One-Shot Dump           |  40 |           40 |          0 |              55   |             62.5 |               47.5 |                        47.5 |                  47.5 |       357913 |        0.10782 |            4.38 |        0    |
| Gemini-3.5-Flash-Lite | Single-Agent (ReAct)    |  40 |           40 |          0 |              47.5 |             50   |               37.5 |                        37.5 |                  37.5 |        86596 |        0.02702 |           26.22 |       10.12 |

## 2. Strict Joint Accuracy (%) by Category

| model_label           | category           |   Multi-Agent (LangGraph) |   One-Shot Dump |   Single-Agent (ReAct) |
|:----------------------|:-------------------|--------------------------:|----------------:|-----------------------:|
| GPT-5.4-Nano          | ACL_Error          |                      37.5 |             0   |                   37.5 |
| GPT-5.4-Nano          | BGP_Error          |                       0   |             0   |                    0   |
| GPT-5.4-Nano          | Interface_IP_Error |                       0   |             0   |                    0   |
| GPT-5.4-Nano          | OSPF_Error         |                      12.5 |             0   |                    0   |
| GPT-5.4-Nano          | Physical_Link      |                      12.5 |             0   |                   37.5 |
| Gemini-3.5-Flash-Lite | ACL_Error          |                      62.5 |           100   |                   87.5 |
| Gemini-3.5-Flash-Lite | BGP_Error          |                      37.5 |            37.5 |                   87.5 |
| Gemini-3.5-Flash-Lite | Interface_IP_Error |                      12.5 |            37.5 |                    0   |
| Gemini-3.5-Flash-Lite | OSPF_Error         |                      37.5 |             0   |                    0   |
| Gemini-3.5-Flash-Lite | Physical_Link      |                      25   |            62.5 |                   12.5 |

## 3. Paired McNemar Comparison (Single-Agent vs Multi-Agent)

| model                 |   both_pass |   multi_wins |   single_wins |   both_fail |   mcnemar_p |
|:----------------------|------------:|-------------:|--------------:|------------:|------------:|
| GPT-5.4-Nano          |           1 |            4 |             5 |          30 |           1 |
| Gemini-3.5-Flash-Lite |           8 |            6 |             7 |          19 |           1 |

## 4. Verifier Impact Analysis (Multi-Agent)

Chỉ số dưới đây chỉ có ý nghĩa với các lượt **thực sự đến Verifier**. `Not Verified (vr=0)` là các lượt Planner hết ngân sách tool/lượt trước khi `FINALIZE`, phải đi thẳng nhánh `FORCE_FINAL` và kết thúc nên **chưa từng được Verifier kiểm chứng**; không được gộp các lượt này vào nhóm `Round 1 Approved (vr=1)`.

| model_label           | vr_bucket                  |   n |   strict_joint_pct |   avg_tokens |   avg_latency_s |
|:----------------------|:---------------------------|----:|-------------------:|-------------:|----------------:|
| GPT-5.4-Nano          | Not Verified (vr=0)        |  37 |               13.5 |        32229 |           37.39 |
| GPT-5.4-Nano          | Round 1 Approved (vr=1)    |   3 |                0   |        34797 |           41.22 |
| Gemini-3.5-Flash-Lite | Not Verified (vr=0)        |  22 |                9.1 |        32534 |           26.17 |
| Gemini-3.5-Flash-Lite | Round 1 Approved (vr=1)    |  16 |               62.5 |        30470 |           16.28 |
| Gemini-3.5-Flash-Lite | Rejected & Retried (vr>=2) |   2 |              100   |        41218 |           23.71 |

Lưu ý: đây là thống kê mô tả có điều kiện trên các lượt đến được Verifier. Việc chỉ các ca dễ/kết luận sớm mới đến được Verifier tạo ra selection bias, nên không thể diễn giải là bằng chứng nhân quả rằng Verifier làm tăng độ chính xác.
