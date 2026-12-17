# Benchmark Summary (NT539.R11 - D3)

| model_label           | system_label            |   n |   top1_device_pct |   root_cause_pct |   strict_joint_pct |   avg_tokens |   avg_latency_s |   avg_tools |
|:----------------------|:------------------------|----:|------------------:|-----------------:|-------------------:|-------------:|----------------:|------------:|
| GPT-OSS-120B          | Multi-Agent (LangGraph) |  40 |              70   |             70   |               57.5 |        66764 |          107.58 |       14.22 |
| GPT-OSS-120B          | One-Shot Dump           |  40 |              55   |             72.5 |               45   |         2820 |           19.63 |        0    |
| GPT-OSS-120B          | Single-Agent (ReAct)    |  40 |              72.5 |             70   |               62.5 |        19592 |           25.57 |        4.53 |
| Gemini-3.5-Flash-Lite | Multi-Agent (LangGraph) |  40 |              87.5 |             87.5 |               77.5 |        17806 |           35.39 |        8.15 |
| Gemini-3.5-Flash-Lite | One-Shot Dump           |  40 |              70   |             82.5 |               57.5 |         2152 |           16.91 |        0    |
| Gemini-3.5-Flash-Lite | Single-Agent (ReAct)    |  40 |              82.5 |             85   |               70   |        31003 |           34.19 |        7.28 |

