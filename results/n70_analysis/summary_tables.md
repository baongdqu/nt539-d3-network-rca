# Full N70, 40 cases x 2 models x 3 systems

Tổng hợp từ 240 bản ghi mới nhất theo khóa (case_id, system, model); 0 bản ghi có trường `error` khác rỗng. Các ca có lỗi API/khung thời gian vẫn được giữ lại và tính là thất bại, không bị loại khỏi mẫu.

## 1. Overall Metrics

| model_label           | system_label            |   n |   n_answered |   n_errors |   top1_device_pct |   root_cause_pct |   strict_joint_pct |   strict_joint_answered_pct |   evidence_backed_pct |   avg_tokens |   avg_cost_usd |   avg_latency_s |   avg_tools |
|:----------------------|:------------------------|----:|-------------:|-----------:|------------------:|-----------------:|-------------------:|----------------------------:|----------------------:|-------------:|---------------:|----------------:|------------:|
| GPT-5.4-Nano          | Multi-Agent (LangGraph) |  40 |           40 |          0 |              30   |             40   |               20   |                        20   |                  20   |        29958 |        0.00907 |           35.95 |       12    |
| GPT-5.4-Nano          | One-Shot Dump           |  40 |           40 |          0 |              40   |             45   |               32.5 |                        32.5 |                  32.5 |       139060 |        0.02808 |            5.33 |        0    |
| GPT-5.4-Nano          | Single-Agent (ReAct)    |  40 |           40 |          0 |              27.5 |             35   |               10   |                        10   |                  10   |        27380 |        0.00631 |           26.36 |       12    |
| Gemini-3.5-Flash-Lite | Multi-Agent (LangGraph) |  40 |           40 |          0 |              60   |             67.5 |               47.5 |                        47.5 |                  47.5 |        30088 |        0.012   |           22.05 |       10.5  |
| Gemini-3.5-Flash-Lite | One-Shot Dump           |  40 |           40 |          0 |              62.5 |             67.5 |               57.5 |                        57.5 |                  57.5 |       167730 |        0.05075 |            3.02 |        0    |
| Gemini-3.5-Flash-Lite | Single-Agent (ReAct)    |  40 |           40 |          0 |              60   |             47.5 |               35   |                        35   |                  35   |        79080 |        0.02474 |           24.89 |        9.82 |

## 2. Strict Joint Accuracy (%) by Category

| model_label           | category           |   Multi-Agent (LangGraph) |   One-Shot Dump |   Single-Agent (ReAct) |
|:----------------------|:-------------------|--------------------------:|----------------:|-----------------------:|
| GPT-5.4-Nano          | ACL_Error          |                      37.5 |            50   |                   12.5 |
| GPT-5.4-Nano          | BGP_Error          |                       0   |             0   |                    0   |
| GPT-5.4-Nano          | Interface_IP_Error |                      25   |            50   |                   12.5 |
| GPT-5.4-Nano          | OSPF_Error         |                      12.5 |             0   |                    0   |
| GPT-5.4-Nano          | Physical_Link      |                      25   |            62.5 |                   25   |
| Gemini-3.5-Flash-Lite | ACL_Error          |                      75   |           100   |                   87.5 |
| Gemini-3.5-Flash-Lite | BGP_Error          |                      37.5 |            50   |                   50   |
| Gemini-3.5-Flash-Lite | Interface_IP_Error |                      37.5 |            37.5 |                   12.5 |
| Gemini-3.5-Flash-Lite | OSPF_Error         |                      25   |            12.5 |                   12.5 |
| Gemini-3.5-Flash-Lite | Physical_Link      |                      62.5 |            87.5 |                   12.5 |

## 3. Paired McNemar Comparison (Single-Agent vs Multi-Agent)

| model                 |   both_pass |   multi_wins |   single_wins |   both_fail |   mcnemar_p |
|:----------------------|------------:|-------------:|--------------:|------------:|------------:|
| GPT-5.4-Nano          |           1 |            7 |             3 |          29 |      0.3438 |
| Gemini-3.5-Flash-Lite |           9 |           10 |             5 |          16 |      0.3018 |

## 4. Verifier Impact Analysis (Multi-Agent)

Chỉ số dưới đây chỉ có ý nghĩa với các lượt **thực sự đến Verifier**. `Not Verified (vr=0)` là các lượt Planner hết ngân sách tool/lượt trước khi `FINALIZE`, phải đi thẳng nhánh `FORCE_FINAL` và kết thúc nên **chưa từng được Verifier kiểm chứng**; không được gộp các lượt này vào nhóm `Round 1 Approved (vr=1)`.

| model_label           | vr_bucket                  |   n |   strict_joint_pct |   avg_tokens |   avg_latency_s |
|:----------------------|:---------------------------|----:|-------------------:|-------------:|----------------:|
| GPT-5.4-Nano          | Not Verified (vr=0)        |  35 |               11.4 |        29970 |           36.63 |
| GPT-5.4-Nano          | Round 1 Approved (vr=1)    |   4 |               75   |        27840 |           30.03 |
| GPT-5.4-Nano          | Rejected & Retried (vr>=2) |   1 |              100   |        38031 |           35.84 |
| Gemini-3.5-Flash-Lite | Not Verified (vr=0)        |  17 |               23.5 |        32483 |           28.88 |
| Gemini-3.5-Flash-Lite | Round 1 Approved (vr=1)    |  19 |               73.7 |        25104 |           14.75 |
| Gemini-3.5-Flash-Lite | Rejected & Retried (vr>=2) |   4 |               25   |        43588 |           27.67 |

Lưu ý: đây là thống kê mô tả có điều kiện trên các lượt đến được Verifier. Việc chỉ các ca dễ/kết luận sớm mới đến được Verifier tạo ra selection bias, nên không thể diễn giải là bằng chứng nhân quả rằng Verifier làm tăng độ chính xác.
