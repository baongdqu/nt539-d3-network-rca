# Benchmark Summary (NT539.R11 - D3 Final v3)

Kết quả chính thức: 240 bản ghi hợp lệ cuối cùng sạch, 0 lỗi API (40 ca × 3 kiến trúc × 2 model; log thô `results/benchmark_runs.jsonl` có 242 lần chạy do 2 lần thu thập dump One-Shot bị timeout WSL ở dòng 193 và 196 đã được chạy lại sạch ở dòng 241 và 242).

## 1. Overall Metrics

| model_label           | system_label            |   n |   top1_device_pct |   root_cause_pct |   strict_joint_pct |   evidence_backed_pct |   avg_tokens |   avg_cost_usd |   avg_latency_s |   avg_tools |
|:----------------------|:------------------------|----:|------------------:|-----------------:|-------------------:|----------------------:|-------------:|---------------:|----------------:|------------:|
| GPT-5.4-Nano          | Multi-Agent (LangGraph) |  40 |              22.5 |             45   |               10   |                  10   |        23724 |        0.00762 |           56.52 |       12    |
| GPT-5.4-Nano          | One-Shot Dump           |  40 |              40   |             45   |               40   |                  40   |        15725 |        0.0034  |            4.07 |        0    |
| GPT-5.4-Nano          | Single-Agent (ReAct)    |  40 |              37.5 |             25   |               17.5 |                  17.5 |        23998 |        0.00565 |           43.34 |       11.95 |
| Gemini-3.5-Flash-Lite | Multi-Agent (LangGraph) |  40 |              55   |             52.5 |               42.5 |                  42.5 |        22985 |        0.00988 |           36.12 |       10.32 |
| Gemini-3.5-Flash-Lite | One-Shot Dump           |  40 |              67.5 |             72.5 |               60   |                  60   |        18238 |        0.0059  |            1.42 |        0    |
| Gemini-3.5-Flash-Lite | Single-Agent (ReAct)    |  40 |              57.5 |             42.5 |               35   |                  35   |        58202 |        0.01851 |           37.42 |        9.95 |

## 2. Strict Joint Accuracy (%) by Category

| model_label           | category           |   Multi-Agent (LangGraph) |   One-Shot Dump |   Single-Agent (ReAct) |
|:----------------------|:-------------------|--------------------------:|----------------:|-----------------------:|
| GPT-5.4-Nano          | ACL_Error          |                      25   |            62.5 |                   25   |
| GPT-5.4-Nano          | BGP_Error          |                       0   |             0   |                    0   |
| GPT-5.4-Nano          | Interface_IP_Error |                      12.5 |            37.5 |                    0   |
| GPT-5.4-Nano          | OSPF_Error         |                       0   |            12.5 |                    0   |
| GPT-5.4-Nano          | Physical_Link      |                      12.5 |            87.5 |                   62.5 |
| Gemini-3.5-Flash-Lite | ACL_Error          |                      75   |           100   |                   75   |
| Gemini-3.5-Flash-Lite | BGP_Error          |                      12.5 |            62.5 |                   62.5 |
| Gemini-3.5-Flash-Lite | Interface_IP_Error |                      62.5 |            37.5 |                   12.5 |
| Gemini-3.5-Flash-Lite | OSPF_Error         |                      12.5 |            37.5 |                   12.5 |
| Gemini-3.5-Flash-Lite | Physical_Link      |                      50   |            62.5 |                   12.5 |

## 3. Paired McNemar Comparison (Single-Agent vs Multi-Agent)

| model                 |   both_pass |   multi_wins |   single_wins |   both_fail |   mcnemar_p |
|:----------------------|------------:|-------------:|--------------:|------------:|------------:|
| GPT-5.4-Nano          |           1 |            3 |             6 |          30 |      0.5078 |
| Gemini-3.5-Flash-Lite |           7 |           10 |             7 |          16 |      0.6291 |

## 4. Verifier Impact Analysis (Multi-Agent)

Chỉ số dưới đây chỉ có ý nghĩa với các lượt **thực sự đến Verifier**. `Not Verified (vr=0)` là các lượt Planner hết ngân sách tool/lượt trước khi `FINALIZE`, phải đi thẳng nhánh `FORCE_FINAL` và kết thúc nên **chưa từng được Verifier kiểm chứng**; không được gộp các lượt này vào nhóm `Round 1 Approved (vr=1)`.

| model_label           | vr_bucket                  |   n |   strict_joint_pct |   avg_tokens |   avg_latency_s |
|:----------------------|:---------------------------|----:|-------------------:|-------------:|----------------:|
| GPT-5.4-Nano          | Not Verified (vr=0)        |  37 |                8.1 |        22944 |           55.28 |
| GPT-5.4-Nano          | Round 1 Approved (vr=1)    |   3 |               33.3 |        33342 |           71.88 |
| Gemini-3.5-Flash-Lite | Not Verified (vr=0)        |  19 |               15.8 |        23682 |           39.82 |
| Gemini-3.5-Flash-Lite | Round 1 Approved (vr=1)    |  15 |               80   |        18650 |           25.24 |
| Gemini-3.5-Flash-Lite | Rejected & Retried (vr>=2) |   6 |               33.3 |        31616 |           51.62 |

Lưu ý: đây là thống kê mô tả có điều kiện trên các lượt đến được Verifier. Việc chỉ các ca dễ/kết luận sớm mới đến được Verifier tạo ra selection bias, nên không thể diễn giải là bằng chứng nhân quả rằng Verifier làm tăng độ chính xác.
