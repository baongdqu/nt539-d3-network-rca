# Benchmark N10 mặc định – 40 ca, 2 model × 3 hệ (n=240)

Tổng hợp từ 240 bản ghi mới nhất theo khóa (case_id, system, model); 0 bản ghi có trường `error` khác rỗng. Các ca có lỗi API/khung thời gian vẫn được giữ lại và tính là thất bại, không bị loại khỏi mẫu.

## 1. Overall Metrics

| model_label           | system_label            |   n |   n_answered |   n_errors |   top1_device_pct |   root_cause_pct |   strict_joint_pct |   strict_joint_answered_pct |   evidence_backed_pct |   avg_tokens |   avg_cost_usd |   avg_latency_s |   avg_tools |
|:----------------------|:------------------------|----:|-------------:|-----------:|------------------:|-----------------:|-------------------:|----------------------------:|----------------------:|-------------:|---------------:|----------------:|------------:|
| GPT-5.4-Nano          | Multi-Agent (LangGraph) |  40 |           40 |          0 |              47.5 |             37.5 |               22.5 |                        22.5 |                  17.5 |        23939 |        0.00778 |           51.81 |       12    |
| GPT-5.4-Nano          | One-Shot Dump           |  40 |           40 |          0 |              47.5 |             42.5 |               37.5 |                        37.5 |                  37.5 |        23322 |        0.00493 |            3.4  |        0    |
| GPT-5.4-Nano          | Single-Agent (ReAct)    |  40 |           40 |          0 |              25   |             25   |                7.5 |                         7.5 |                   7.5 |        25284 |        0.00595 |           39.37 |       11.9  |
| Gemini-3.5-Flash-Lite | Multi-Agent (LangGraph) |  40 |           40 |          0 |              75   |             55   |               47.5 |                        47.5 |                  47.5 |        24238 |        0.01014 |           26.34 |        9.88 |
| Gemini-3.5-Flash-Lite | One-Shot Dump           |  40 |           40 |          0 |              62.5 |             62.5 |               55   |                        55   |                  55   |        27241 |        0.00863 |            1.71 |        0    |
| Gemini-3.5-Flash-Lite | Single-Agent (ReAct)    |  40 |           40 |          0 |              57.5 |             67.5 |               47.5 |                        47.5 |                  47.5 |        58087 |        0.01844 |           36.95 |        9.88 |

## 2. Strict Joint Accuracy (%) by Category

| model_label           | category           |   Multi-Agent (LangGraph) |   One-Shot Dump |   Single-Agent (ReAct) |
|:----------------------|:-------------------|--------------------------:|----------------:|-----------------------:|
| GPT-5.4-Nano          | ACL_Error          |                      37.5 |            62.5 |                   25   |
| GPT-5.4-Nano          | BGP_Error          |                      12.5 |             0   |                    0   |
| GPT-5.4-Nano          | Interface_IP_Error |                      12.5 |            50   |                    0   |
| GPT-5.4-Nano          | OSPF_Error         |                      25   |            12.5 |                    0   |
| GPT-5.4-Nano          | Physical_Link      |                      25   |            62.5 |                   12.5 |
| Gemini-3.5-Flash-Lite | ACL_Error          |                      75   |           100   |                   75   |
| Gemini-3.5-Flash-Lite | BGP_Error          |                      50   |            50   |                   75   |
| Gemini-3.5-Flash-Lite | Interface_IP_Error |                      12.5 |            37.5 |                   25   |
| Gemini-3.5-Flash-Lite | OSPF_Error         |                      50   |            25   |                   25   |
| Gemini-3.5-Flash-Lite | Physical_Link      |                      50   |            62.5 |                   37.5 |

## 3. Paired McNemar Comparison (Single-Agent vs Multi-Agent)

| model                 |   both_pass |   multi_wins |   single_wins |   both_fail |   mcnemar_p |
|:----------------------|------------:|-------------:|--------------:|------------:|------------:|
| GPT-5.4-Nano          |           1 |            8 |             2 |          29 |      0.1094 |
| Gemini-3.5-Flash-Lite |          13 |            6 |             6 |          15 |      1      |

## 4. Verifier Impact Analysis (Multi-Agent)

Chỉ số dưới đây chỉ có ý nghĩa với các lượt **thực sự đến Verifier**. `Not Verified (vr=0)` là các lượt Planner hết ngân sách tool/lượt trước khi `FINALIZE`, phải đi thẳng nhánh `FORCE_FINAL` và kết thúc nên **chưa từng được Verifier kiểm chứng**; không được gộp các lượt này vào nhóm `Round 1 Approved (vr=1)`.

| model_label           | vr_bucket                  |   n |   strict_joint_pct |   avg_tokens |   avg_latency_s |
|:----------------------|:---------------------------|----:|-------------------:|-------------:|----------------:|
| GPT-5.4-Nano          | Not Verified (vr=0)        |  37 |               21.6 |        23475 |           52.26 |
| GPT-5.4-Nano          | Round 1 Approved (vr=1)    |   3 |               33.3 |        29662 |           46.34 |
| Gemini-3.5-Flash-Lite | Not Verified (vr=0)        |  19 |               21.1 |        27237 |           31.25 |
| Gemini-3.5-Flash-Lite | Round 1 Approved (vr=1)    |  15 |               86.7 |        18474 |           18.48 |
| Gemini-3.5-Flash-Lite | Rejected & Retried (vr>=2) |   6 |               33.3 |        29154 |           30.42 |

Lưu ý: đây là thống kê mô tả có điều kiện trên các lượt đến được Verifier. Việc chỉ các ca dễ/kết luận sớm mới đến được Verifier tạo ra selection bias, nên không thể diễn giải là bằng chứng nhân quả rằng Verifier làm tăng độ chính xác.
