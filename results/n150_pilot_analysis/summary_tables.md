# Pilot N150 – 5 ca đại diện, 2 model × 3 hệ (n=30)

Tổng hợp từ 30 bản ghi mới nhất theo khóa (case_id, system, model); 5 bản ghi có trường `error` khác rỗng. Các ca có lỗi API/khung thời gian vẫn được giữ lại và tính là thất bại, không bị loại khỏi mẫu.

## 1. Overall Metrics

| model_label           | system_label            |   n |   n_answered |   n_errors |   top1_device_pct |   root_cause_pct |   strict_joint_pct |   strict_joint_answered_pct |   evidence_backed_pct |   avg_tokens |   avg_cost_usd |   avg_latency_s |   avg_tools |
|:----------------------|:------------------------|----:|-------------:|-----------:|------------------:|-----------------:|-------------------:|----------------------------:|----------------------:|-------------:|---------------:|----------------:|------------:|
| GPT-5.4-Nano          | Multi-Agent (LangGraph) |   5 |            5 |          0 |                20 |               40 |                  0 |                           0 |                     0 |        27835 |        0.0086  |           58.08 |        12   |
| GPT-5.4-Nano          | One-Shot Dump           |   5 |            0 |          5 |                 0 |                0 |                  0 |                         nan |                     0 |            0 |        0       |            2.67 |         0   |
| GPT-5.4-Nano          | Single-Agent (ReAct)    |   5 |            5 |          0 |                 0 |               20 |                  0 |                           0 |                     0 |        29328 |        0.00669 |           35.74 |        12   |
| Gemini-3.5-Flash-Lite | Multi-Agent (LangGraph) |   5 |            5 |          0 |                40 |               40 |                 40 |                          40 |                    40 |        36630 |        0.01362 |           24.78 |        10.2 |
| Gemini-3.5-Flash-Lite | One-Shot Dump           |   5 |            5 |          0 |                40 |               40 |                 20 |                          20 |                    20 |       358249 |        0.1079  |            3.86 |         0   |
| Gemini-3.5-Flash-Lite | Single-Agent (ReAct)    |   5 |            5 |          0 |                80 |               40 |                 40 |                          40 |                    40 |        95126 |        0.02959 |           33.89 |        10.2 |

## 2. Strict Joint Accuracy (%) by Category

| model_label           | category           |   Multi-Agent (LangGraph) |   One-Shot Dump |   Single-Agent (ReAct) |
|:----------------------|:-------------------|--------------------------:|----------------:|-----------------------:|
| GPT-5.4-Nano          | ACL_Error          |                         0 |               0 |                      0 |
| GPT-5.4-Nano          | BGP_Error          |                         0 |               0 |                      0 |
| GPT-5.4-Nano          | Interface_IP_Error |                         0 |               0 |                      0 |
| GPT-5.4-Nano          | OSPF_Error         |                         0 |               0 |                      0 |
| GPT-5.4-Nano          | Physical_Link      |                         0 |               0 |                      0 |
| Gemini-3.5-Flash-Lite | ACL_Error          |                       100 |             100 |                    100 |
| Gemini-3.5-Flash-Lite | BGP_Error          |                         0 |               0 |                    100 |
| Gemini-3.5-Flash-Lite | Interface_IP_Error |                         0 |               0 |                      0 |
| Gemini-3.5-Flash-Lite | OSPF_Error         |                         0 |               0 |                      0 |
| Gemini-3.5-Flash-Lite | Physical_Link      |                       100 |               0 |                      0 |

## 3. Paired McNemar Comparison (Single-Agent vs Multi-Agent)

| model                 |   both_pass |   multi_wins |   single_wins |   both_fail |   mcnemar_p |
|:----------------------|------------:|-------------:|--------------:|------------:|------------:|
| GPT-5.4-Nano          |           0 |            0 |             0 |           5 |           1 |
| Gemini-3.5-Flash-Lite |           1 |            1 |             1 |           2 |           1 |

## 4. Verifier Impact Analysis (Multi-Agent)

Chỉ số dưới đây chỉ có ý nghĩa với các lượt **thực sự đến Verifier**. `Not Verified (vr=0)` là các lượt Planner hết ngân sách tool/lượt trước khi `FINALIZE`, phải đi thẳng nhánh `FORCE_FINAL` và kết thúc nên **chưa từng được Verifier kiểm chứng**; không được gộp các lượt này vào nhóm `Round 1 Approved (vr=1)`.

| model_label           | vr_bucket               |   n |   strict_joint_pct |   avg_tokens |   avg_latency_s |
|:----------------------|:------------------------|----:|-------------------:|-------------:|----------------:|
| GPT-5.4-Nano          | Not Verified (vr=0)     |   5 |                  0 |        27835 |           58.08 |
| Gemini-3.5-Flash-Lite | Not Verified (vr=0)     |   3 |                  0 |        39446 |           30.93 |
| Gemini-3.5-Flash-Lite | Round 1 Approved (vr=1) |   2 |                100 |        32407 |           15.55 |

Lưu ý: đây là thống kê mô tả có điều kiện trên các lượt đến được Verifier. Việc chỉ các ca dễ/kết luận sớm mới đến được Verifier tạo ra selection bias, nên không thể diễn giải là bằng chứng nhân quả rằng Verifier làm tăng độ chính xác.
