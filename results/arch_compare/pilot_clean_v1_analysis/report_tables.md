# Pilot sạch V1 (phân tích lại theo đúng ngữ nghĩa evaluator)

## Bảng 1 — Độ chính xác và chi phí theo model × kiến trúc

| Model | Kiến trúc | n | Đúng thiết bị | Đúng nhóm nguyên nhân | Strict | Bằng chứng gắn thiết bị | Lỗi ghi nhận | Abstention | Token TB | Chi phí TB (USD) | Độ trễ TB (s) | Tool TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemini-3.5-Flash-Lite | Single-Agent ReAct | 9 | 55.6% | 66.7% | 33.3% | 33.3% | 0 | 0 | 67687 | 0.02135 | 42.4 | 10.3 |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | 9 | 77.8% | 88.9% | 66.7% | 66.7% | 0 | 0 | 37909 | 0.01405 | 36.7 | 8.4 |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | 9 | 77.8% | 66.7% | 55.6% | 55.6% | 0 | 0 | 41535 | 0.01609 | 19.9 | 12.0 |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | 9 | 88.9% | 100.0% | 88.9% | 88.9% | 0 | 0 | 41120 | 0.01515 | 26.9 | 6.9 |
| GPT-5.4-Nano | Single-Agent ReAct | 9 | 44.4% | 22.2% | 11.1% | 11.1% | 0 | 0 | 29246 | 0.00671 | 38.7 | 11.9 |
| GPT-5.4-Nano | Multi-Agent V2 | 9 | 33.3% | 44.4% | 22.2% | 22.2% | 0 | 0 | 80713 | 0.02082 | 44.7 | 11.0 |
| GPT-5.4-Nano | Multi-Agent V3 Panel | 9 | 55.6% | 44.4% | 44.4% | 44.4% | 0 | 0 | 37574 | 0.01094 | 25.2 | 12.0 |
| GPT-5.4-Nano | Multi-Agent V4 Relay | 9 | 66.7% | 33.3% | 33.3% | 33.3% | 1 | 0 | 47156 | 0.01192 | 42.7 | 11.3 |

## Bảng 2 — So sánh cặp cùng ca × cùng model với Single-Agent

| Model | Ứng viên | Chỉ số | n cặp | Ứng viên | Single | Chênh (điểm %) | Ứng viên thắng / Single thắng / cùng đúng / cùng sai | McNemar chính xác hai phía p | KTC Newcombe 95% cho chênh lệch (điểm %) |
|---|---|---|---:|---:|---:|---:|---|---:|---|
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Strict Joint | 9 | 66.7% | 33.3% | +33.3 | 4 / 1 / 2 / 2 | 0.3750 | [-10.9; 63.4] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Thiết bị (Top-1) | 9 | 77.8% | 55.6% | +22.2 | 3 / 1 / 4 / 1 | 0.6250 | [-19.1; 55.2] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Nhóm nguyên nhân | 9 | 88.9% | 66.7% | +22.2 | 3 / 1 / 5 / 0 | 0.6250 | [-16.5; 54.8] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Bằng chứng gắn thiết bị | 9 | 66.7% | 33.3% | +33.3 | 4 / 1 / 2 / 2 | 0.3750 | [-10.9; 63.4] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Strict Joint | 9 | 55.6% | 33.3% | +22.2 | 3 / 1 / 2 / 3 | 0.6250 | [-20.3; 55.5] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Thiết bị (Top-1) | 9 | 77.8% | 55.6% | +22.2 | 3 / 1 / 4 / 1 | 0.6250 | [-19.1; 55.2] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Nhóm nguyên nhân | 9 | 66.7% | 66.7% | +0.0 | 2 / 2 / 4 / 1 | 1.0000 | [-37.8; 37.8] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Bằng chứng gắn thiết bị | 9 | 55.6% | 33.3% | +22.2 | 3 / 1 / 2 / 3 | 0.6250 | [-20.3; 55.5] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Strict Joint | 9 | 88.9% | 33.3% | +55.6 | 5 / 0 / 3 / 1 | 0.0625 | [10.6; 78.7] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Thiết bị (Top-1) | 9 | 88.9% | 55.6% | +33.3 | 3 / 0 / 5 / 1 | 0.2500 | [-7.9; 63.6] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Nhóm nguyên nhân | 9 | 100.0% | 66.7% | +33.3 | 3 / 0 / 6 / 0 | 0.2500 | [-3.4; 64.6] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Bằng chứng gắn thiết bị | 9 | 88.9% | 33.3% | +55.6 | 5 / 0 / 3 / 1 | 0.0625 | [10.6; 78.7] |
| GPT-5.4-Nano | Multi-Agent V2 | Strict Joint | 9 | 22.2% | 11.1% | +11.1 | 2 / 1 / 0 / 6 | 1.0000 | [-25.0; 44.9] |
| GPT-5.4-Nano | Multi-Agent V2 | Thiết bị (Top-1) | 9 | 33.3% | 44.4% | -11.1 | 3 / 4 / 0 / 2 | 1.0000 | [-47.0; 29.3] |
| GPT-5.4-Nano | Multi-Agent V2 | Nhóm nguyên nhân | 9 | 44.4% | 22.2% | +22.2 | 3 / 1 / 1 / 4 | 0.6250 | [-19.1; 55.2] |
| GPT-5.4-Nano | Multi-Agent V2 | Bằng chứng gắn thiết bị | 9 | 22.2% | 11.1% | +11.1 | 2 / 1 / 0 / 6 | 1.0000 | [-25.0; 44.9] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Strict Joint | 9 | 44.4% | 11.1% | +33.3 | 3 / 0 / 1 / 5 | 0.2500 | [-7.9; 63.6] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Thiết bị (Top-1) | 9 | 55.6% | 44.4% | +11.1 | 2 / 1 / 3 / 3 | 1.0000 | [-29.7; 47.3] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Nhóm nguyên nhân | 9 | 44.4% | 22.2% | +22.2 | 3 / 1 / 1 / 4 | 0.6250 | [-19.1; 55.2] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Bằng chứng gắn thiết bị | 9 | 44.4% | 11.1% | +33.3 | 3 / 0 / 1 / 5 | 0.2500 | [-7.9; 63.6] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Strict Joint | 9 | 33.3% | 11.1% | +22.2 | 2 / 0 / 1 / 6 | 0.5000 | [-16.5; 54.8] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Thiết bị (Top-1) | 9 | 66.7% | 44.4% | +22.2 | 2 / 0 / 4 / 3 | 0.5000 | [-20.3; 55.5] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Nhóm nguyên nhân | 9 | 33.3% | 22.2% | +11.1 | 2 / 1 / 1 / 5 | 1.0000 | [-27.7; 46.2] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Bằng chứng gắn thiết bị | 9 | 33.3% | 11.1% | +22.2 | 2 / 0 / 1 / 6 | 0.5000 | [-16.5; 54.8] |

Chênh lệch dương nghĩa là ứng viên cao hơn Single-Agent. McNemar chỉ dùng các cặp bất đồng; với n nhỏ, p > 0,05 không chứng minh hai kiến trúc tương đương. Các so sánh chưa hiệu chỉnh đa kiểm định.

## Bảng 3 — Strict Joint theo nhóm lỗi × model × kiến trúc

| Nhóm lỗi | Model | Single-Agent ReAct | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---:|---:|---:|---:|
| ACL_Error | Gemini-3.5-Flash-Lite | 0/1 (0.0%) | 1/1 (100.0%) | 0/1 (0.0%) | 1/1 (100.0%) |
| ACL_Error | GPT-5.4-Nano | 0/1 (0.0%) | 0/1 (0.0%) | 1/1 (100.0%) | 1/1 (100.0%) |
| BGP_Error | Gemini-3.5-Flash-Lite | 0/2 (0.0%) | 1/2 (50.0%) | 1/2 (50.0%) | 1/2 (50.0%) |
| BGP_Error | GPT-5.4-Nano | 0/2 (0.0%) | 2/2 (100.0%) | 0/2 (0.0%) | 0/2 (0.0%) |
| Interface_IP_Error | Gemini-3.5-Flash-Lite | 0/2 (0.0%) | 1/2 (50.0%) | 1/2 (50.0%) | 2/2 (100.0%) |
| Interface_IP_Error | GPT-5.4-Nano | 0/2 (0.0%) | 0/2 (0.0%) | 0/2 (0.0%) | 0/2 (0.0%) |
| OSPF_Error | Gemini-3.5-Flash-Lite | 2/2 (100.0%) | 1/2 (50.0%) | 1/2 (50.0%) | 2/2 (100.0%) |
| OSPF_Error | GPT-5.4-Nano | 0/2 (0.0%) | 0/2 (0.0%) | 1/2 (50.0%) | 1/2 (50.0%) |
| Physical_Link | Gemini-3.5-Flash-Lite | 1/2 (50.0%) | 2/2 (100.0%) | 2/2 (100.0%) | 2/2 (100.0%) |
| Physical_Link | GPT-5.4-Nano | 1/2 (50.0%) | 0/2 (0.0%) | 2/2 (100.0%) | 1/2 (50.0%) |

## Bảng 4 — Trạng thái kiểm chứng / lý do kết thúc

- **Gemini-3.5-Flash-Lite · Single-Agent ReAct**: trạng thái {"(không có)": 9}; kết thúc {"(không có)": 9}; failure_modes {"Context_Bloat": 6}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V2**: trạng thái {"APPROVED": 9}; kết thúc {"approved": 9}; failure_modes {"Budget_Exhausted": 1, "Infinite_Loop": 2}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V3 Panel**: trạng thái {"PANEL_ARBITRATED": 9}; kết thúc {"judge_selected": 9}; failure_modes {"Infinite_Loop": 4}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V4 Relay**: trạng thái {"UPHELD": 9}; kết thúc {"red_team_upheld": 9}; failure_modes {"Budget_Exhausted": 1}.
- **GPT-5.4-Nano · Single-Agent ReAct**: trạng thái {"(không có)": 9}; kết thúc {"(không có)": 9}; failure_modes {"Budget_Exhausted": 7, "Infinite_Loop": 1}.
- **GPT-5.4-Nano · Multi-Agent V2**: trạng thái {"REJECTED": 9}; kết thúc {"verifier_round_cap": 9}; failure_modes {"Budget_Exhausted": 6, "Infinite_Loop": 1}.
- **GPT-5.4-Nano · Multi-Agent V3 Panel**: trạng thái {"PANEL_ARBITRATED": 9}; kết thúc {"judge_selected": 9}; failure_modes {"Infinite_Loop": 5}.
- **GPT-5.4-Nano · Multi-Agent V4 Relay**: trạng thái {"REVISED": 8, "REVIEW_INVALID_FALLBACK": 1}; kết thúc {"red_team_revision": 8, "red_team_revision_invalid_fallback": 1}; failure_modes {"Budget_Exhausted": 5, "Tool_Or_Parse_Error": 1}.

## Ma trận strict chi tiết

### Gemini-3.5-Flash-Lite

| Ca | Nhóm lỗi | GT | Single-Agent ReAct | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---|---|---|---|---|
| ACL-03 | ACL_Error | R2/ACL_Error | ✗ R2/BGP_Error | ✓ R2/ACL_Error | ✗ R2/BGP_Error | ✓ R2/ACL_Error |
| BGP-01 | BGP_Error | R2/BGP_Error | ✗ R2/Interface_IP_Error | ✓ R2/BGP_Error | ✓ R2/BGP_Error | ✓ R2/BGP_Error |
| BGP-06 | BGP_Error | R4/BGP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✗ R2/OSPF_Error | ✗ R2/BGP_Error |
| IFACE-01 | Interface_IP_Error | R1/Interface_IP_Error | ✗ R6/Interface_IP_Error | ✓ R1/Interface_IP_Error | ✓ R1/Interface_IP_Error | ✓ R1/Interface_IP_Error |
| IFACE-03 | Interface_IP_Error | R1/Interface_IP_Error | ✗ R2/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link | ✓ R1/Interface_IP_Error |
| OSPF-03 | OSPF_Error | R1/OSPF_Error | ✓ R1/OSPF_Error | ✓ R1/OSPF_Error | ✗ R2/OSPF_Error | ✓ R1/OSPF_Error |
| OSPF-06 | OSPF_Error | R4/OSPF_Error | ✓ R4/OSPF_Error | ✗ R6/OSPF_Error | ✓ R4/OSPF_Error | ✓ R4/OSPF_Error |
| PHY-01 | Physical_Link | R1/Physical_Link | ✗ R2/BGP_Error | ✓ R1/Physical_Link | ✓ R1/Physical_Link | ✓ R1/Physical_Link |
| PHY-03 | Physical_Link | R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link |

### GPT-5.4-Nano

| Ca | Nhóm lỗi | GT | Single-Agent ReAct | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---|---|---|---|---|
| ACL-03 | ACL_Error | R2/ACL_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✓ R2/ACL_Error | ✓ R2/ACL_Error |
| BGP-01 | BGP_Error | R2/BGP_Error | ✗ R1/Physical_Link | ✓ R2/BGP_Error | ✗ R3/Physical_Link | ✗ R1/OSPF_Error |
| BGP-06 | BGP_Error | R4/BGP_Error | ✗ R1/OSPF_Error | ✓ R4/BGP_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link |
| IFACE-01 | Interface_IP_Error | R1/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R6/Interface_IP_Error | ✗ R6/ACL_Error | ✗ R1/OSPF_Error |
| IFACE-03 | Interface_IP_Error | R1/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R6/ACL_Error | ✗ R1/OSPF_Error | ✗ R1/Physical_Link |
| OSPF-03 | OSPF_Error | R1/OSPF_Error | ✗ R1/Physical_Link | ✗ R6/ACL_Error | ✓ R1/OSPF_Error | ✓ R1/OSPF_Error |
| OSPF-06 | OSPF_Error | R4/OSPF_Error | ✗ R1/OSPF_Error | ✗ R4/BGP_Error | ✗ R6/Physical_Link | ✗ R6/Physical_Link |
| PHY-01 | Physical_Link | R1/Physical_Link | ✗ R6/OSPF_Error | ✗ R6/Interface_IP_Error | ✓ R1/Physical_Link | ✗ R1/OSPF_Error |
| PHY-03 | Physical_Link | R2/Physical_Link | ✓ R2/Physical_Link | ✗ R1/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link |

## Lỗi ghi nhận (model/parse/infra) và các dòng bị loại khỏi phân tích

- `IFACE-01` · `GPT-5.4-Nano` · `Multi-Agent V4 Relay` — Red-team reviewer issue: fault_category must be exactly one of Physical_Link, OSPF_Error, BGP_Error, ACL_Error, Interface_IP_Error; got 'INCONCLUSIVE'.

Bằng chứng nguồn: `results\arch_compare\pilot_clean_v1.jsonl` · SHA-256 `c50f525391d6895c91cc754b32b03d9e443313b6e568bad1827ce19f3c3f2323` · 72 bản ghi, 72 khóa duy nhất.
