# Benchmark Summary (NT539.R11 - D3 Clean v2)

## 1. Overall Metrics

| model_label           | system_label            |   n |   top1_device_pct |   root_cause_pct |   strict_joint_pct |   evidence_backed_pct |   avg_tokens |   avg_cost_usd |   avg_latency_s |   avg_tools |
|:----------------------|:------------------------|----:|------------------:|-----------------:|-------------------:|----------------------:|-------------:|---------------:|----------------:|------------:|
| GPT-OSS-120B          | Multi-Agent (LangGraph) |  40 |              30   |              7.5 |                5   |                   5   |        38744 |        0.00561 |           60.23 |        7.42 |
| GPT-OSS-120B          | One-Shot Dump           |  40 |              77.5 |             75   |               65   |                  65   |        15173 |        0.00173 |           37.73 |        0    |
| GPT-OSS-120B          | Single-Agent (ReAct)    |  40 |              25   |             17.5 |               15   |                  15   |        21061 |        0.00224 |           24.43 |        5.38 |
| Gemini-3.5-Flash-Lite | Multi-Agent (LangGraph) |  40 |              60   |             50   |               42.5 |                  42.5 |        18566 |        0.00811 |           28.59 |        8.82 |
| Gemini-3.5-Flash-Lite | One-Shot Dump           |  40 |              62.5 |             62.5 |               52.5 |                  52.5 |        15824 |        0.0052  |           33.6  |        0    |
| Gemini-3.5-Flash-Lite | Single-Agent (ReAct)    |  40 |              55   |             62.5 |               47.5 |                  47.5 |        44318 |        0.01425 |           26.78 |        8.48 |

## 2. Strict Joint Accuracy (%) by Category

| model_label           | category           |   Multi-Agent (LangGraph) |   One-Shot Dump |   Single-Agent (ReAct) |
|:----------------------|:-------------------|--------------------------:|----------------:|-----------------------:|
| GPT-OSS-120B          | ACL_Error          |                      12.5 |           100   |                   25   |
| GPT-OSS-120B          | BGP_Error          |                      12.5 |            62.5 |                   25   |
| GPT-OSS-120B          | Interface_IP_Error |                       0   |            25   |                   12.5 |
| GPT-OSS-120B          | OSPF_Error         |                       0   |            75   |                    0   |
| GPT-OSS-120B          | Physical_Link      |                       0   |            62.5 |                   12.5 |
| Gemini-3.5-Flash-Lite | ACL_Error          |                      50   |            87.5 |                   75   |
| Gemini-3.5-Flash-Lite | BGP_Error          |                      87.5 |            62.5 |                   87.5 |
| Gemini-3.5-Flash-Lite | Interface_IP_Error |                      12.5 |            12.5 |                    0   |
| Gemini-3.5-Flash-Lite | OSPF_Error         |                      12.5 |            37.5 |                   37.5 |
| Gemini-3.5-Flash-Lite | Physical_Link      |                      50   |            62.5 |                   37.5 |

## 3. Paired McNemar Comparison (Single-Agent vs Multi-Agent)

| model                 |   both_pass |   multi_wins |   single_wins |   both_fail |   mcnemar_p |
|:----------------------|------------:|-------------:|--------------:|------------:|------------:|
| GPT-OSS-120B          |           0 |            2 |             6 |          32 |      0.2891 |
| Gemini-3.5-Flash-Lite |          13 |            4 |             6 |          17 |      0.7539 |

## 4. Verifier Impact Analysis (Multi-Agent)

| model_label           | vr_bucket                  |   n |   strict_joint_pct |   avg_tokens |   avg_latency_s |
|:----------------------|:---------------------------|----:|-------------------:|-------------:|----------------:|
| GPT-OSS-120B          | Rejected & Retried (vr>=2) |   2 |                0   |        35740 |           53.76 |
| GPT-OSS-120B          | Round 1 Approved (vr=1)    |  38 |                5.3 |        38902 |           60.57 |
| Gemini-3.5-Flash-Lite | Rejected & Retried (vr>=2) |   7 |               14.3 |        31263 |           38.28 |
| Gemini-3.5-Flash-Lite | Round 1 Approved (vr=1)    |  33 |               48.5 |        15873 |           26.53 |

