# Phân tích sáu hệ RCA trên đủ 40 ca × 2 model

## Bảng 1 — Độ chính xác và chi phí theo model × kiến trúc

| Model | Kiến trúc | n | Đúng thiết bị | Đúng nhóm nguyên nhân | Strict | Bằng chứng gắn thiết bị | Lỗi ghi nhận | Abstention | Token TB | Chi phí TB (USD) | Độ trễ TB (s) | Tool TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemini-3.5-Flash-Lite | One-Shot Dump | 40 | 62.5% | 57.5% | 52.5% | 52.5% | 0 | 0 | 27145 | 0.00860 | 1.5 | 0.0 |
| Gemini-3.5-Flash-Lite | Single-Agent ReAct | 40 | 57.5% | 62.5% | 47.5% | 47.5% | 0 | 0 | 58283 | 0.01848 | 30.1 | 9.4 |
| Gemini-3.5-Flash-Lite | Multi-Agent V1 | 40 | 57.5% | 55.0% | 42.5% | 42.5% | 0 | 0 | 24341 | 0.01033 | 24.9 | 10.1 |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | 40 | 62.5% | 55.0% | 40.0% | 40.0% | 0 | 0 | 45893 | 0.01693 | 28.5 | 8.8 |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | 40 | 67.5% | 70.0% | 60.0% | 60.0% | 0 | 0 | 49542 | 0.01861 | 21.3 | 12.0 |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | 40 | 77.5% | 80.0% | 70.0% | 70.0% | 0 | 0 | 57558 | 0.02032 | 29.7 | 7.9 |
| GPT-5.4-Nano | One-Shot Dump | 40 | 45.0% | 47.5% | 32.5% | 32.5% | 0 | 0 | 23234 | 0.00492 | 3.3 | 0.0 |
| GPT-5.4-Nano | Single-Agent ReAct | 40 | 27.5% | 32.5% | 15.0% | 15.0% | 0 | 0 | 28542 | 0.00654 | 32.5 | 11.8 |
| GPT-5.4-Nano | Multi-Agent V1 | 40 | 42.5% | 37.5% | 25.0% | 25.0% | 0 | 0 | 27472 | 0.00866 | 48.4 | 12.0 |
| GPT-5.4-Nano | Multi-Agent V2 | 40 | 32.5% | 27.5% | 12.5% | 12.5% | 0 | 0 | 83645 | 0.02132 | 42.6 | 10.7 |
| GPT-5.4-Nano | Multi-Agent V3 Panel | 40 | 42.5% | 30.0% | 17.5% | 15.0% | 0 | 0 | 42055 | 0.01191 | 24.6 | 12.0 |
| GPT-5.4-Nano | Multi-Agent V4 Relay | 40 | 47.5% | 50.0% | 35.0% | 35.0% | 0 | 0 | 48286 | 0.01202 | 36.8 | 11.3 |

## Bảng 2 — So sánh cặp cùng ca × cùng model với Single-Agent

| Model | Ứng viên | Chỉ số | n cặp | Ứng viên | Single | Chênh (điểm %) | Ứng viên thắng / Single thắng / cùng đúng / cùng sai | McNemar chính xác hai phía p | KTC Newcombe 95% cho chênh lệch (điểm %) |
|---|---|---|---:|---:|---:|---:|---|---:|---|
| Gemini-3.5-Flash-Lite | One-Shot Dump | Strict Joint | 40 | 52.5% | 47.5% | +5.0 | 7 / 5 / 14 / 14 | 0.7744 | [-16.2; 25.6] |
| Gemini-3.5-Flash-Lite | One-Shot Dump | Thiết bị (Top-1) | 40 | 62.5% | 57.5% | +5.0 | 11 / 9 / 14 / 6 | 0.8238 | [-15.9; 25.3] |
| Gemini-3.5-Flash-Lite | One-Shot Dump | Nhóm nguyên nhân | 40 | 57.5% | 62.5% | -5.0 | 7 / 9 / 16 / 8 | 0.8036 | [-25.3; 15.9] |
| Gemini-3.5-Flash-Lite | One-Shot Dump | Bằng chứng gắn thiết bị | 40 | 52.5% | 47.5% | +5.0 | 7 / 5 / 14 / 14 | 0.7744 | [-16.2; 25.6] |
| Gemini-3.5-Flash-Lite | Multi-Agent V1 | Strict Joint | 40 | 42.5% | 47.5% | -5.0 | 4 / 6 / 13 / 17 | 0.7539 | [-25.5; 16.1] |
| Gemini-3.5-Flash-Lite | Multi-Agent V1 | Thiết bị (Top-1) | 40 | 57.5% | 57.5% | +0.0 | 6 / 6 / 17 / 11 | 1.0000 | [-20.7; 20.7] |
| Gemini-3.5-Flash-Lite | Multi-Agent V1 | Nhóm nguyên nhân | 40 | 55.0% | 62.5% | -7.5 | 4 / 7 / 18 / 11 | 0.5488 | [-27.7; 13.6] |
| Gemini-3.5-Flash-Lite | Multi-Agent V1 | Bằng chứng gắn thiết bị | 40 | 42.5% | 47.5% | -5.0 | 4 / 6 / 13 / 17 | 0.7539 | [-25.5; 16.1] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Strict Joint | 40 | 40.0% | 47.5% | -7.5 | 3 / 6 / 13 / 18 | 0.5078 | [-27.8; 13.7] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Thiết bị (Top-1) | 40 | 62.5% | 57.5% | +5.0 | 7 / 5 / 18 / 10 | 0.7744 | [-15.9; 25.3] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Nhóm nguyên nhân | 40 | 55.0% | 62.5% | -7.5 | 3 / 6 / 19 / 12 | 0.5078 | [-27.7; 13.6] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Bằng chứng gắn thiết bị | 40 | 40.0% | 47.5% | -7.5 | 3 / 6 / 13 / 18 | 0.5078 | [-27.8; 13.7] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Strict Joint | 40 | 60.0% | 47.5% | +12.5 | 11 / 6 / 13 / 10 | 0.3323 | [-9.0; 32.5] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Thiết bị (Top-1) | 40 | 67.5% | 57.5% | +10.0 | 10 / 6 / 17 / 7 | 0.4545 | [-10.9; 29.7] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Nhóm nguyên nhân | 40 | 70.0% | 62.5% | +7.5 | 9 / 6 / 19 / 6 | 0.6072 | [-12.9; 27.0] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Bằng chứng gắn thiết bị | 40 | 60.0% | 47.5% | +12.5 | 11 / 6 / 13 / 10 | 0.3323 | [-9.0; 32.5] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Strict Joint | 40 | 70.0% | 47.5% | +22.5 | 12 / 3 / 16 / 9 | 0.0352 | [1.0; 41.3] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Thiết bị (Top-1) | 40 | 77.5% | 57.5% | +20.0 | 12 / 4 / 19 / 5 | 0.0768 | [-0.5; 38.4] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Nhóm nguyên nhân | 40 | 80.0% | 62.5% | +17.5 | 9 / 2 / 23 / 6 | 0.0654 | [-2.4; 35.7] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Bằng chứng gắn thiết bị | 40 | 70.0% | 47.5% | +22.5 | 12 / 3 / 16 / 9 | 0.0352 | [1.0; 41.3] |
| GPT-5.4-Nano | One-Shot Dump | Strict Joint | 40 | 32.5% | 15.0% | +17.5 | 8 / 1 / 5 / 26 | 0.0391 | [-1.3; 34.9] |
| GPT-5.4-Nano | One-Shot Dump | Thiết bị (Top-1) | 40 | 45.0% | 27.5% | +17.5 | 10 / 3 / 8 / 19 | 0.0923 | [-3.5; 36.5] |
| GPT-5.4-Nano | One-Shot Dump | Nhóm nguyên nhân | 40 | 47.5% | 32.5% | +15.0 | 10 / 4 / 9 / 17 | 0.1796 | [-6.3; 34.5] |
| GPT-5.4-Nano | One-Shot Dump | Bằng chứng gắn thiết bị | 40 | 32.5% | 15.0% | +17.5 | 8 / 1 / 5 / 26 | 0.0391 | [-1.3; 34.9] |
| GPT-5.4-Nano | Multi-Agent V1 | Strict Joint | 40 | 25.0% | 15.0% | +10.0 | 6 / 2 / 4 / 28 | 0.2891 | [-7.7; 27.1] |
| GPT-5.4-Nano | Multi-Agent V1 | Thiết bị (Top-1) | 40 | 42.5% | 27.5% | +15.0 | 8 / 2 / 9 / 21 | 0.1094 | [-5.8; 34.1] |
| GPT-5.4-Nano | Multi-Agent V1 | Nhóm nguyên nhân | 40 | 37.5% | 32.5% | +5.0 | 7 / 5 / 8 / 20 | 0.7744 | [-15.4; 24.8] |
| GPT-5.4-Nano | Multi-Agent V1 | Bằng chứng gắn thiết bị | 40 | 25.0% | 15.0% | +10.0 | 6 / 2 / 4 / 28 | 0.2891 | [-7.7; 27.1] |
| GPT-5.4-Nano | Multi-Agent V2 | Strict Joint | 40 | 12.5% | 15.0% | -2.5 | 5 / 6 / 0 / 29 | 1.0000 | [-18.2; 13.3] |
| GPT-5.4-Nano | Multi-Agent V2 | Thiết bị (Top-1) | 40 | 32.5% | 27.5% | +5.0 | 7 / 5 / 6 / 22 | 0.7744 | [-14.7; 24.2] |
| GPT-5.4-Nano | Multi-Agent V2 | Nhóm nguyên nhân | 40 | 27.5% | 32.5% | -5.0 | 6 / 8 / 5 / 21 | 0.7905 | [-24.2; 14.7] |
| GPT-5.4-Nano | Multi-Agent V2 | Bằng chứng gắn thiết bị | 40 | 12.5% | 15.0% | -2.5 | 5 / 6 / 0 / 29 | 1.0000 | [-18.2; 13.3] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Strict Joint | 40 | 17.5% | 15.0% | +2.5 | 3 / 2 / 4 / 31 | 1.0000 | [-14.1; 19.0] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Thiết bị (Top-1) | 40 | 42.5% | 27.5% | +15.0 | 9 / 3 / 8 / 20 | 0.1460 | [-5.8; 34.1] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Nhóm nguyên nhân | 40 | 30.0% | 32.5% | -2.5 | 2 / 3 / 10 / 25 | 1.0000 | [-22.0; 17.3] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Bằng chứng gắn thiết bị | 40 | 15.0% | 15.0% | +0.0 | 2 / 2 / 4 / 32 | 1.0000 | [-16.2; 16.2] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Strict Joint | 40 | 35.0% | 15.0% | +20.0 | 11 / 3 / 3 / 23 | 0.0574 | [0.9; 37.4] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Thiết bị (Top-1) | 40 | 47.5% | 27.5% | +20.0 | 10 / 2 / 9 / 19 | 0.0386 | [-1.1; 38.8] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Nhóm nguyên nhân | 40 | 50.0% | 32.5% | +17.5 | 10 / 3 / 10 / 17 | 0.0923 | [-3.9; 36.8] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Bằng chứng gắn thiết bị | 40 | 35.0% | 15.0% | +20.0 | 11 / 3 / 3 / 23 | 0.0574 | [0.9; 37.4] |

Chênh lệch dương nghĩa là ứng viên cao hơn Single-Agent. McNemar chỉ dùng các cặp bất đồng; với n nhỏ, p > 0,05 không chứng minh hai kiến trúc tương đương. Các so sánh chưa hiệu chỉnh đa kiểm định.

## Bảng 3 — Strict Joint theo nhóm lỗi × model × kiến trúc

| Nhóm lỗi | Model | One-Shot Dump | Single-Agent ReAct | Multi-Agent V1 | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---:|---:|---:|---:|---:|---:|
| ACL_Error | Gemini-3.5-Flash-Lite | 8/8 (100.0%) | 7/8 (87.5%) | 5/8 (62.5%) | 5/8 (62.5%) | 5/8 (62.5%) | 8/8 (100.0%) |
| ACL_Error | GPT-5.4-Nano | 4/8 (50.0%) | 1/8 (12.5%) | 3/8 (37.5%) | 2/8 (25.0%) | 1/8 (12.5%) | 4/8 (50.0%) |
| BGP_Error | Gemini-3.5-Flash-Lite | 3/8 (37.5%) | 5/8 (62.5%) | 5/8 (62.5%) | 4/8 (50.0%) | 6/8 (75.0%) | 7/8 (87.5%) |
| BGP_Error | GPT-5.4-Nano | 0/8 (0.0%) | 0/8 (0.0%) | 1/8 (12.5%) | 2/8 (25.0%) | 1/8 (12.5%) | 1/8 (12.5%) |
| Interface_IP_Error | Gemini-3.5-Flash-Lite | 3/8 (37.5%) | 1/8 (12.5%) | 2/8 (25.0%) | 2/8 (25.0%) | 7/8 (87.5%) | 4/8 (50.0%) |
| Interface_IP_Error | GPT-5.4-Nano | 4/8 (50.0%) | 0/8 (0.0%) | 0/8 (0.0%) | 1/8 (12.5%) | 0/8 (0.0%) | 2/8 (25.0%) |
| OSPF_Error | Gemini-3.5-Flash-Lite | 2/8 (25.0%) | 1/8 (12.5%) | 1/8 (12.5%) | 1/8 (12.5%) | 2/8 (25.0%) | 5/8 (62.5%) |
| OSPF_Error | GPT-5.4-Nano | 0/8 (0.0%) | 0/8 (0.0%) | 1/8 (12.5%) | 0/8 (0.0%) | 0/8 (0.0%) | 2/8 (25.0%) |
| Physical_Link | Gemini-3.5-Flash-Lite | 5/8 (62.5%) | 5/8 (62.5%) | 4/8 (50.0%) | 4/8 (50.0%) | 4/8 (50.0%) | 4/8 (50.0%) |
| Physical_Link | GPT-5.4-Nano | 5/8 (62.5%) | 5/8 (62.5%) | 5/8 (62.5%) | 0/8 (0.0%) | 5/8 (62.5%) | 5/8 (62.5%) |

## Bảng 4 — Trạng thái kiểm chứng / lý do kết thúc

- **Gemini-3.5-Flash-Lite · One-Shot Dump**: trạng thái {"(không có)": 40}; kết thúc {"(không có)": 40}; failure_modes {"Context_Bloat": 19}.
- **Gemini-3.5-Flash-Lite · Single-Agent ReAct**: trạng thái {"(không có)": 40}; kết thúc {"(không có)": 40}; failure_modes {"Context_Bloat": 21}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V1**: trạng thái {"(không có)": 40}; kết thúc {"(không có)": 40}; failure_modes {"Context_Bloat": 8, "Budget_Exhausted": 10, "Infinite_Loop": 5}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V2**: trạng thái {"APPROVED": 40}; kết thúc {"approved": 40}; failure_modes {"Infinite_Loop": 10, "Budget_Exhausted": 11, "Context_Bloat": 3}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V3 Panel**: trạng thái {"PANEL_ARBITRATED": 40}; kết thúc {"judge_selected": 40}; failure_modes {"Infinite_Loop": 16}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V4 Relay**: trạng thái {"REVISED": 5, "UPHELD": 35}; kết thúc {"red_team_revision": 5, "red_team_upheld": 35}; failure_modes {"Budget_Exhausted": 11, "Infinite_Loop": 1}.
- **GPT-5.4-Nano · One-Shot Dump**: trạng thái {"(không có)": 40}; kết thúc {"(không có)": 40}; failure_modes {"Misdiagnosis_Reasoning": 27}.
- **GPT-5.4-Nano · Single-Agent ReAct**: trạng thái {"(không có)": 40}; kết thúc {"(không có)": 40}; failure_modes {"Infinite_Loop": 3, "Context_Bloat": 2, "Budget_Exhausted": 29}.
- **GPT-5.4-Nano · Multi-Agent V1**: trạng thái {"(không có)": 40}; kết thúc {"(không có)": 40}; failure_modes {"Budget_Exhausted": 26, "Infinite_Loop": 4}.
- **GPT-5.4-Nano · Multi-Agent V2**: trạng thái {"REJECTED": 39, "APPROVED": 1}; kết thúc {"verifier_round_cap": 39, "approved": 1}; failure_modes {"Budget_Exhausted": 33, "Infinite_Loop": 2}.
- **GPT-5.4-Nano · Multi-Agent V3 Panel**: trạng thái {"PANEL_ARBITRATED": 40}; kết thúc {"judge_selected": 40}; failure_modes {"Infinite_Loop": 33}.
- **GPT-5.4-Nano · Multi-Agent V4 Relay**: trạng thái {"REVISED": 19, "INCONCLUSIVE_REVIEW_FALLBACK": 15, "UPHELD": 6}; kết thúc {"red_team_revision": 19, "red_team_inconclusive_fallback": 15, "red_team_upheld": 6}; failure_modes {"Infinite_Loop": 13, "Budget_Exhausted": 13}.

## Ma trận strict chi tiết

### Gemini-3.5-Flash-Lite

| Ca | Nhóm lỗi | GT | One-Shot Dump | Single-Agent ReAct | Multi-Agent V1 | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---|---|---|---|---|---|---|
| ACL-01 | ACL_Error | R1/ACL_Error | ✓ R1/ACL_Error | ✓ R1/ACL_Error | ✓ R1/ACL_Error | ✓ R1/ACL_Error | ✓ R1/ACL_Error | ✓ R1/ACL_Error |
| ACL-02 | ACL_Error | R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error |
| ACL-03 | ACL_Error | R2/ACL_Error | ✓ R2/ACL_Error | ✓ R2/ACL_Error | ✗ R6/Interface_IP_Error | ✗ R4/BGP_Error | ✗ R2/OSPF_Error | ✓ R2/ACL_Error |
| ACL-04 | ACL_Error | R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error |
| ACL-05 | ACL_Error | R1/ACL_Error | ✓ R1/ACL_Error | ✗ R2/OSPF_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✗ R2/OSPF_Error | ✓ R1/ACL_Error |
| ACL-06 | ACL_Error | R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✗ R2/BGP_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error |
| ACL-07 | ACL_Error | R3/ACL_Error | ✓ R3/ACL_Error | ✓ R3/ACL_Error | ✓ R3/ACL_Error | ✓ R3/ACL_Error | ✓ R3/ACL_Error | ✓ R3/ACL_Error |
| ACL-08 | ACL_Error | R5/ACL_Error | ✓ R5/ACL_Error | ✓ R5/ACL_Error | ✓ R5/ACL_Error | ✗ R6/BGP_Error | ✗ R3/BGP_Error | ✓ R5/ACL_Error |
| BGP-01 | BGP_Error | R2/BGP_Error | ✗ R5/Physical_Link | ✓ R2/BGP_Error | ✓ R2/BGP_Error | ✓ R2/BGP_Error | ✓ R2/BGP_Error | ✓ R2/BGP_Error |
| BGP-02 | BGP_Error | R4/BGP_Error | ✓ R4/BGP_Error | ✓ R4/BGP_Error | ✓ R4/BGP_Error | ✗ R2/BGP_Error | ✓ R4/BGP_Error | ✓ R4/BGP_Error |
| BGP-03 | BGP_Error | R3/BGP_Error | ✗ R2/Interface_IP_Error | ✓ R3/BGP_Error | ✗ R3/OSPF_Error | ✓ R3/BGP_Error | ✓ R3/BGP_Error | ✓ R3/BGP_Error |
| BGP-04 | BGP_Error | R5/BGP_Error | ✓ R5/BGP_Error | ✗ R3/BGP_Error | ✓ R5/BGP_Error | ✓ R5/BGP_Error | ✓ R5/BGP_Error | ✓ R5/BGP_Error |
| BGP-05 | BGP_Error | R2/BGP_Error | ✗ R5/Physical_Link | ✓ R2/BGP_Error | ✓ R2/BGP_Error | ✓ R2/BGP_Error | ✓ R2/BGP_Error | ✓ R2/BGP_Error |
| BGP-06 | BGP_Error | R4/BGP_Error | ✗ R4/ACL_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R4/BGP_Error | ✓ R4/BGP_Error |
| BGP-07 | BGP_Error | R2/BGP_Error | ✗ R5/Physical_Link | ✓ R2/BGP_Error | ✓ R2/BGP_Error | ✗ R4/BGP_Error | ✗ R4/OSPF_Error | ✗ R4/OSPF_Error |
| BGP-08 | BGP_Error | R4/BGP_Error | ✓ R4/BGP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R4/BGP_Error |
| IFACE-01 | Interface_IP_Error | R1/Interface_IP_Error | ✗ R1/OSPF_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R1/Interface_IP_Error | ✓ R1/Interface_IP_Error | ✗ R5/OSPF_Error |
| IFACE-02 | Interface_IP_Error | R6/Interface_IP_Error | ✗ R2/OSPF_Error | ✗ R4/OSPF_Error | ✗ R6/OSPF_Error | ✓ R6/Interface_IP_Error | ✓ R6/Interface_IP_Error | ✗ R6/OSPF_Error |
| IFACE-03 | Interface_IP_Error | R1/Interface_IP_Error | ✓ R1/Interface_IP_Error | ✗ R2/BGP_Error | ✓ R1/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link | ✗ R1/Physical_Link |
| IFACE-04 | Interface_IP_Error | R6/Interface_IP_Error | ✓ R6/Interface_IP_Error | ✗ R4/BGP_Error | ✗ R4/OSPF_Error | ✗ R6/BGP_Error | ✓ R6/Interface_IP_Error | ✓ R6/Interface_IP_Error |
| IFACE-05 | Interface_IP_Error | R2/Interface_IP_Error | ✗ R5/Physical_Link | ✗ R2/BGP_Error | ✓ R2/Interface_IP_Error | ✗ R2/BGP_Error | ✓ R2/Interface_IP_Error | ✓ R2/Interface_IP_Error |
| IFACE-06 | Interface_IP_Error | R4/Interface_IP_Error | ✗ R3/Physical_Link | ✗ R2/Interface_IP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R4/Interface_IP_Error | ✓ R4/Interface_IP_Error |
| IFACE-07 | Interface_IP_Error | R3/Interface_IP_Error | ✗ R2/BGP_Error | ✓ R3/Interface_IP_Error | ✗ R2/OSPF_Error | ✗ R3/BGP_Error | ✓ R3/Interface_IP_Error | ✓ R3/Interface_IP_Error |
| IFACE-08 | Interface_IP_Error | R5/Interface_IP_Error | ✓ R5/Interface_IP_Error | ✗ R3/BGP_Error | ✗ R3/Physical_Link | ✗ R3/BGP_Error | ✓ R5/Interface_IP_Error | ✗ R3/OSPF_Error |
| OSPF-01 | OSPF_Error | R1/OSPF_Error | ✓ R1/OSPF_Error | ✗ R4/Interface_IP_Error | ✗ R6/Interface_IP_Error | ✗ R4/BGP_Error | ✗ R2/OSPF_Error | ✗ R2/OSPF_Error |
| OSPF-02 | OSPF_Error | R6/OSPF_Error | ✗ R4/ACL_Error | ✗ R6/BGP_Error | ✗ R2/BGP_Error | ✗ R6/BGP_Error | ✗ R4/BGP_Error | ✗ R2/OSPF_Error |
| OSPF-03 | OSPF_Error | R1/OSPF_Error | ✓ R1/OSPF_Error | ✓ R1/OSPF_Error | ✗ R3/OSPF_Error | ✓ R1/OSPF_Error | ✗ R2/OSPF_Error | ✓ R1/OSPF_Error |
| OSPF-04 | OSPF_Error | R6/OSPF_Error | ✗ R4/OSPF_Error | ✗ R4/Interface_IP_Error | ✗ R1/OSPF_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R6/OSPF_Error |
| OSPF-05 | OSPF_Error | R2/OSPF_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✗ R2/Interface_IP_Error | ✗ R2/BGP_Error | ✗ R1/OSPF_Error | ✓ R2/OSPF_Error |
| OSPF-06 | OSPF_Error | R4/OSPF_Error | ✗ R5/Physical_Link | ✗ R6/Interface_IP_Error | ✓ R4/OSPF_Error | ✗ R6/OSPF_Error | ✓ R4/OSPF_Error | ✓ R4/OSPF_Error |
| OSPF-07 | OSPF_Error | R3/OSPF_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✗ R1/OSPF_Error | ✗ R1/OSPF_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error |
| OSPF-08 | OSPF_Error | R2/OSPF_Error | ✗ R3/BGP_Error | ✗ R2/Physical_Link | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R2/OSPF_Error | ✓ R2/OSPF_Error |
| PHY-01 | Physical_Link | R1/Physical_Link | ✗ R1/Interface_IP_Error | ✗ R4/Interface_IP_Error | ✗ R1/Interface_IP_Error | ✗ R1/Interface_IP_Error | ✓ R1/Physical_Link | ✗ R6/OSPF_Error |
| PHY-02 | Physical_Link | R6/Physical_Link | ✗ R6/Interface_IP_Error | ✗ R2/Interface_IP_Error | ✗ R4/Interface_IP_Error | ✗ R2/BGP_Error | ✗ R4/BGP_Error | ✗ R6/OSPF_Error |
| PHY-03 | Physical_Link | R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✗ R2/OSPF_Error | ✓ R2/Physical_Link | ✓ R2/Physical_Link |
| PHY-04 | Physical_Link | R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link |
| PHY-05 | Physical_Link | R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✗ R6/Physical_Link |
| PHY-06 | Physical_Link | R1/Physical_Link | ✓ R1/Physical_Link | ✓ R1/Physical_Link | ✓ R1/Physical_Link | ✓ R1/Physical_Link | ✗ R2/OSPF_Error | ✓ R1/Physical_Link |
| PHY-07 | Physical_Link | R6/Physical_Link | ✓ R6/Physical_Link | ✓ R6/Physical_Link | ✗ R2/ACL_Error | ✓ R6/Physical_Link | ✗ R4/OSPF_Error | ✗ R5/OSPF_Error |
| PHY-08 | Physical_Link | R3/Physical_Link | ✗ R5/Physical_Link | ✗ R3/BGP_Error | ✗ R3/OSPF_Error | ✗ R5/BGP_Error | ✗ R3/BGP_Error | ✓ R3/Physical_Link |

### GPT-5.4-Nano

| Ca | Nhóm lỗi | GT | One-Shot Dump | Single-Agent ReAct | Multi-Agent V1 | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---|---|---|---|---|---|---|
| ACL-01 | ACL_Error | R1/ACL_Error | ✗ R6/ACL_Error | ✗ R1/Physical_Link | ✓ R1/ACL_Error | ✗ R6/Interface_IP_Error | ✗ R1/OSPF_Error | ✓ R1/ACL_Error |
| ACL-02 | ACL_Error | R6/ACL_Error | ✓ R6/ACL_Error | ✗ R1/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error |
| ACL-03 | ACL_Error | R2/ACL_Error | ✗ R6/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R4/Physical_Link | ✗ R6/Interface_IP_Error | ✗ R2/Physical_Link | ✗ R2/BGP_Error |
| ACL-04 | ACL_Error | R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error | ✗ R6/ACL_Error | ✗ R6/ACL_Error | ✗ R6/ACL_Error | ✗ R6/ACL_Error |
| ACL-05 | ACL_Error | R1/ACL_Error | ✗ R6/Interface_IP_Error | ✗ R1/Physical_Link | ✓ R1/ACL_Error | ✓ R1/ACL_Error | ✗ R2/OSPF_Error | ✓ R1/ACL_Error |
| ACL-06 | ACL_Error | R6/ACL_Error | ✓ R6/ACL_Error | ✗ R1/Physical_Link | ✗ R6/Physical_Link | ✗ R2/OSPF_Error | ✗ R6/Physical_Link | ✓ R6/ACL_Error |
| ACL-07 | ACL_Error | R3/ACL_Error | ✗ R4/Physical_Link | ✗ R4/Physical_Link | ✗ R1/OSPF_Error | ✗ R6/ACL_Error | ✗ R2/Physical_Link | ✗ R2/Physical_Link |
| ACL-08 | ACL_Error | R5/ACL_Error | ✓ R5/ACL_Error | ✗ R6/ACL_Error | ✗ R1/ACL_Error | ✗ R6/ACL_Error | ✗ R6/ACL_Error | ✗ R6/ACL_Error |
| BGP-01 | BGP_Error | R2/BGP_Error | ✗ R5/Physical_Link | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✗ R2/OSPF_Error | ✗ R3/Physical_Link | ✗ R1/OSPF_Error |
| BGP-02 | BGP_Error | R4/BGP_Error | ✗ R3/Physical_Link | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✓ R4/BGP_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error |
| BGP-03 | BGP_Error | R3/BGP_Error | ✗ R4/Interface_IP_Error | ✗ R2/Physical_Link | ✗ R1/ACL_Error | ✗ R4/Physical_Link | ✗ R4/Physical_Link | ✗ R4/Physical_Link |
| BGP-04 | BGP_Error | R5/BGP_Error | ✗ R4/Interface_IP_Error | ✗ R1/OSPF_Error | ✗ R1/OSPF_Error | ✗ R1/OSPF_Error | ✗ R2/Physical_Link | ✗ R2/Physical_Link |
| BGP-05 | BGP_Error | R2/BGP_Error | ✗ R3/Physical_Link | ✗ R1/OSPF_Error | ✗ R4/Physical_Link | ✓ R2/BGP_Error | ✗ R1/ACL_Error | ✗ R1/OSPF_Error |
| BGP-06 | BGP_Error | R4/BGP_Error | ✗ R4/ACL_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✗ R2/BGP_Error | ✗ R5/Physical_Link | ✗ R1/OSPF_Error |
| BGP-07 | BGP_Error | R2/BGP_Error | ✗ R5/Physical_Link | ✗ R1/Interface_IP_Error | ✓ R2/BGP_Error | ✗ R4/OSPF_Error | ✗ R2/OSPF_Error | ✓ R2/BGP_Error |
| BGP-08 | BGP_Error | R4/BGP_Error | ✗ R5/Physical_Link | ✗ R1/Interface_IP_Error | ✗ R1/OSPF_Error | ✗ R6/Interface_IP_Error | ✓ R4/BGP_Error | ✗ R1/OSPF_Error |
| IFACE-01 | Interface_IP_Error | R1/Interface_IP_Error | ✗ R6/Interface_IP_Error | ✗ R6/OSPF_Error | ✗ R1/Physical_Link | ✗ R4/OSPF_Error | ✗ R1/ACL_Error | ✗ R1/Physical_Link |
| IFACE-02 | Interface_IP_Error | R6/Interface_IP_Error | ✓ R6/Interface_IP_Error | ✗ R6/OSPF_Error | ✗ R4/ACL_Error | ✗ R6/ACL_Error | ✗ R6/Physical_Link | ✗ R6/ACL_Error |
| IFACE-03 | Interface_IP_Error | R1/Interface_IP_Error | ✓ R1/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link | ✓ R1/Interface_IP_Error | ✗ R1/Physical_Link | ✓ R1/Interface_IP_Error |
| IFACE-04 | Interface_IP_Error | R6/Interface_IP_Error | ✓ R6/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R4/Physical_Link | ✗ R6/Physical_Link | ✗ R4/Physical_Link | ✓ R6/Interface_IP_Error |
| IFACE-05 | Interface_IP_Error | R2/Interface_IP_Error | ✗ R5/Physical_Link | ✗ R1/OSPF_Error | ✗ R1/ACL_Error | ✗ R4/BGP_Error | ✗ R5/Physical_Link | ✗ R1/OSPF_Error |
| IFACE-06 | Interface_IP_Error | R4/Interface_IP_Error | ✗ R3/Physical_Link | ✗ R1/OSPF_Error | ✗ R2/Physical_Link | ✗ R4/BGP_Error | ✗ R2/OSPF_Error | ✗ R2/BGP_Error |
| IFACE-07 | Interface_IP_Error | R3/Interface_IP_Error | ✗ R4/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✗ R2/Physical_Link | ✗ R2/Physical_Link | ✗ R2/Physical_Link |
| IFACE-08 | Interface_IP_Error | R5/Interface_IP_Error | ✓ R5/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✗ R3/OSPF_Error | ✗ R4/Physical_Link | ✗ R2/Physical_Link |
| OSPF-01 | OSPF_Error | R1/OSPF_Error | ✗ R6/OSPF_Error | ✗ R6/OSPF_Error | ✗ R1/ACL_Error | ✗ R2/BGP_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link |
| OSPF-02 | OSPF_Error | R6/OSPF_Error | ✗ R6/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R4/Physical_Link | ✗ R4/BGP_Error | ✗ R4/BGP_Error | ✗ R1/OSPF_Error |
| OSPF-03 | OSPF_Error | R1/OSPF_Error | ✗ R6/OSPF_Error | ✗ R1/Physical_Link | ✓ R1/OSPF_Error | ✗ R4/BGP_Error | ✗ R1/ACL_Error | ✓ R1/OSPF_Error |
| OSPF-04 | OSPF_Error | R6/OSPF_Error | ✗ R6/Interface_IP_Error | ✗ R2/Interface_IP_Error | ✗ R4/Physical_Link | ✗ R4/BGP_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error |
| OSPF-05 | OSPF_Error | R2/OSPF_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✗ R4/BGP_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link |
| OSPF-06 | OSPF_Error | R4/OSPF_Error | ✗ R5/Physical_Link | ✗ R6/OSPF_Error | ✗ R4/Physical_Link | ✗ R6/Physical_Link | ✗ R4/Physical_Link | ✓ R4/OSPF_Error |
| OSPF-07 | OSPF_Error | R3/OSPF_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link | ✗ R1/OSPF_Error | ✗ R6/ACL_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link |
| OSPF-08 | OSPF_Error | R2/OSPF_Error | ✗ R5/Physical_Link | ✗ R1/OSPF_Error | ✗ R2/ACL_Error | ✗ R4/BGP_Error | ✗ R3/Physical_Link | ✗ R1/OSPF_Error |
| PHY-01 | Physical_Link | R1/Physical_Link | ✗ R1/Interface_IP_Error | ✓ R1/Physical_Link | ✗ R1/ACL_Error | ✗ R4/OSPF_Error | ✓ R1/Physical_Link | ✗ R1/OSPF_Error |
| PHY-02 | Physical_Link | R6/Physical_Link | ✗ R6/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R4/Physical_Link | ✗ R2/OSPF_Error | ✗ R2/Physical_Link | ✓ R6/Physical_Link |
| PHY-03 | Physical_Link | R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✗ R2/OSPF_Error | ✓ R2/Physical_Link | ✓ R2/Physical_Link |
| PHY-04 | Physical_Link | R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link | ✗ R4/Interface_IP_Error | ✓ R4/Physical_Link | ✗ R6/ACL_Error |
| PHY-05 | Physical_Link | R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✓ R2/Physical_Link | ✗ R2/BGP_Error | ✓ R2/Physical_Link | ✓ R2/Physical_Link |
| PHY-06 | Physical_Link | R1/Physical_Link | ✓ R1/Physical_Link | ✗ R2/Interface_IP_Error | ✓ R1/Physical_Link | ✗ R1/OSPF_Error | ✓ R1/Physical_Link | ✓ R1/Physical_Link |
| PHY-07 | Physical_Link | R6/Physical_Link | ✓ R6/Physical_Link | ✓ R6/Physical_Link | ✓ R6/Physical_Link | ✗ R4/Physical_Link | ✗ R4/Physical_Link | ✓ R6/Physical_Link |
| PHY-08 | Physical_Link | R3/Physical_Link | ✗ R4/Physical_Link | ✗ R4/Physical_Link | ✗ R1/OSPF_Error | ✗ R2/Physical_Link | ✗ R4/Physical_Link | ✗ R4/Physical_Link |

## Lỗi ghi nhận (model/parse/infra) và các dòng bị loại khỏi phân tích

Không có bản ghi nào có trường `error` khác rỗng trong phạm vi tệp này.

Bằng chứng nguồn: `results\arch_compare\full40_six_systems_v1.jsonl` · SHA-256 `88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8` · 480 bản ghi, 480 khóa duy nhất.
