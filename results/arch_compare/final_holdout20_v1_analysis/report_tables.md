# So sánh Single-Agent và 3 kiến trúc multi-agent — final holdout20 (20 ca × 4 hệ × 2 model)

## Bảng 1 — Độ chính xác và chi phí theo model × kiến trúc

| Model | Kiến trúc | n | Đúng thiết bị | Đúng nhóm nguyên nhân | Strict | Bằng chứng gắn thiết bị | Lỗi ghi nhận | Abstention | Token TB | Chi phí TB (USD) | Độ trễ TB (s) | Tool TB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemini-3.5-Flash-Lite | Single-Agent ReAct | 20 | 55.0% | 55.0% | 40.0% | 40.0% | 0 | 0 | 62261 | 0.01969 | 31.2 | 9.9 |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | 20 | 45.0% | 55.0% | 35.0% | 35.0% | 0 | 0 | 46143 | 0.01705 | 29.5 | 8.7 |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | 20 | 55.0% | 60.0% | 50.0% | 50.0% | 0 | 0 | 48878 | 0.01847 | 22.9 | 12.0 |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | 20 | 70.0% | 75.0% | 60.0% | 60.0% | 0 | 0 | 56165 | 0.01996 | 31.2 | 7.8 |
| GPT-5.4-Nano | Single-Agent ReAct | 20 | 25.0% | 35.0% | 15.0% | 15.0% | 0 | 0 | 30337 | 0.00689 | 33.3 | 11.9 |
| GPT-5.4-Nano | Multi-Agent V2 | 20 | 30.0% | 35.0% | 15.0% | 15.0% | 0 | 0 | 82128 | 0.02081 | 42.6 | 10.2 |
| GPT-5.4-Nano | Multi-Agent V3 Panel | 20 | 30.0% | 35.0% | 15.0% | 10.0% | 0 | 0 | 42097 | 0.01191 | 25.0 | 12.0 |
| GPT-5.4-Nano | Multi-Agent V4 Relay | 20 | 35.0% | 45.0% | 25.0% | 25.0% | 0 | 0 | 49174 | 0.01224 | 38.5 | 11.7 |

## Bảng 2 — So sánh cặp cùng ca × cùng model với Single-Agent

| Model | Ứng viên | Chỉ số | n cặp | Ứng viên | Single | Chênh (điểm %) | Ứng viên thắng / Single thắng / cùng đúng / cùng sai | McNemar chính xác hai phía p | KTC Newcombe 95% cho chênh lệch (điểm %) |
|---|---|---|---:|---:|---:|---:|---|---:|---|
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Strict Joint | 20 | 35.0% | 40.0% | -5.0 | 1 / 2 / 6 / 11 | 1.0000 | [-32.2; 23.3] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Thiết bị (Top-1) | 20 | 45.0% | 55.0% | -10.0 | 1 / 3 / 8 / 8 | 0.6250 | [-37.1; 19.4] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Nhóm nguyên nhân | 20 | 55.0% | 55.0% | +0.0 | 1 / 1 / 10 / 8 | 1.0000 | [-28.3; 28.3] |
| Gemini-3.5-Flash-Lite | Multi-Agent V2 | Bằng chứng gắn thiết bị | 20 | 35.0% | 40.0% | -5.0 | 1 / 2 / 6 / 11 | 1.0000 | [-32.2; 23.3] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Strict Joint | 20 | 50.0% | 40.0% | +10.0 | 4 / 2 / 6 / 8 | 0.6875 | [-19.3; 37.0] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Thiết bị (Top-1) | 20 | 55.0% | 55.0% | +0.0 | 3 / 3 / 8 / 6 | 1.0000 | [-28.3; 28.3] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Nhóm nguyên nhân | 20 | 60.0% | 55.0% | +5.0 | 4 / 3 / 8 / 5 | 1.0000 | [-23.7; 32.6] |
| Gemini-3.5-Flash-Lite | Multi-Agent V3 Panel | Bằng chứng gắn thiết bị | 20 | 50.0% | 40.0% | +10.0 | 4 / 2 / 6 / 8 | 0.6875 | [-19.3; 37.0] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Strict Joint | 20 | 60.0% | 40.0% | +20.0 | 6 / 2 / 6 / 6 | 0.2891 | [-10.2; 45.6] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Thiết bị (Top-1) | 20 | 70.0% | 55.0% | +15.0 | 6 / 3 / 8 / 3 | 0.5078 | [-14.1; 40.9] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Nhóm nguyên nhân | 20 | 75.0% | 55.0% | +20.0 | 6 / 2 / 9 / 3 | 0.2891 | [-9.1; 45.0] |
| Gemini-3.5-Flash-Lite | Multi-Agent V4 Relay | Bằng chứng gắn thiết bị | 20 | 60.0% | 40.0% | +20.0 | 6 / 2 / 6 / 6 | 0.2891 | [-10.2; 45.6] |
| GPT-5.4-Nano | Multi-Agent V2 | Strict Joint | 20 | 15.0% | 15.0% | +0.0 | 3 / 3 / 0 / 14 | 1.0000 | [-23.2; 23.2] |
| GPT-5.4-Nano | Multi-Agent V2 | Thiết bị (Top-1) | 20 | 30.0% | 25.0% | +5.0 | 3 / 2 / 3 / 12 | 1.0000 | [-21.8; 30.9] |
| GPT-5.4-Nano | Multi-Agent V2 | Nhóm nguyên nhân | 20 | 35.0% | 35.0% | +0.0 | 3 / 3 / 4 / 10 | 1.0000 | [-27.5; 27.5] |
| GPT-5.4-Nano | Multi-Agent V2 | Bằng chứng gắn thiết bị | 20 | 15.0% | 15.0% | +0.0 | 3 / 3 / 0 / 14 | 1.0000 | [-23.2; 23.2] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Strict Joint | 20 | 15.0% | 15.0% | +0.0 | 2 / 2 / 1 / 15 | 1.0000 | [-23.2; 23.2] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Thiết bị (Top-1) | 20 | 30.0% | 25.0% | +5.0 | 4 / 3 / 2 / 11 | 1.0000 | [-21.8; 30.9] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Nhóm nguyên nhân | 20 | 35.0% | 35.0% | +0.0 | 1 / 1 / 6 / 12 | 1.0000 | [-27.5; 27.5] |
| GPT-5.4-Nano | Multi-Agent V3 Panel | Bằng chứng gắn thiết bị | 20 | 10.0% | 15.0% | -5.0 | 1 / 2 / 1 / 16 | 1.0000 | [-27.2; 17.3] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Strict Joint | 20 | 25.0% | 15.0% | +10.0 | 4 / 2 / 1 / 13 | 0.6875 | [-15.2; 34.0] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Thiết bị (Top-1) | 20 | 35.0% | 25.0% | +10.0 | 4 / 2 / 3 / 11 | 0.6875 | [-17.6; 35.7] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Nhóm nguyên nhân | 20 | 45.0% | 35.0% | +10.0 | 4 / 2 / 5 / 9 | 0.6875 | [-19.0; 36.8] |
| GPT-5.4-Nano | Multi-Agent V4 Relay | Bằng chứng gắn thiết bị | 20 | 25.0% | 15.0% | +10.0 | 4 / 2 / 1 / 13 | 0.6875 | [-15.2; 34.0] |

Chênh lệch dương nghĩa là ứng viên cao hơn Single-Agent. McNemar chỉ dùng các cặp bất đồng; với n nhỏ, p > 0,05 không chứng minh hai kiến trúc tương đương. Các so sánh chưa hiệu chỉnh đa kiểm định.

## Bảng 3 — Strict Joint theo nhóm lỗi × model × kiến trúc

| Nhóm lỗi | Model | Single-Agent ReAct | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---:|---:|---:|---:|
| ACL_Error | Gemini-3.5-Flash-Lite | 3/4 (75.0%) | 3/4 (75.0%) | 3/4 (75.0%) | 4/4 (100.0%) |
| ACL_Error | GPT-5.4-Nano | 1/4 (25.0%) | 2/4 (50.0%) | 1/4 (25.0%) | 2/4 (50.0%) |
| BGP_Error | Gemini-3.5-Flash-Lite | 3/4 (75.0%) | 1/4 (25.0%) | 2/4 (50.0%) | 3/4 (75.0%) |
| BGP_Error | GPT-5.4-Nano | 0/4 (0.0%) | 1/4 (25.0%) | 1/4 (25.0%) | 1/4 (25.0%) |
| Interface_IP_Error | Gemini-3.5-Flash-Lite | 0/4 (0.0%) | 1/4 (25.0%) | 4/4 (100.0%) | 2/4 (50.0%) |
| Interface_IP_Error | GPT-5.4-Nano | 0/4 (0.0%) | 0/4 (0.0%) | 0/4 (0.0%) | 0/4 (0.0%) |
| OSPF_Error | Gemini-3.5-Flash-Lite | 0/4 (0.0%) | 0/4 (0.0%) | 0/4 (0.0%) | 1/4 (25.0%) |
| OSPF_Error | GPT-5.4-Nano | 0/4 (0.0%) | 0/4 (0.0%) | 0/4 (0.0%) | 0/4 (0.0%) |
| Physical_Link | Gemini-3.5-Flash-Lite | 2/4 (50.0%) | 2/4 (50.0%) | 1/4 (25.0%) | 2/4 (50.0%) |
| Physical_Link | GPT-5.4-Nano | 2/4 (50.0%) | 0/4 (0.0%) | 1/4 (25.0%) | 2/4 (50.0%) |

## Bảng 4 — Trạng thái kiểm chứng / lý do kết thúc

- **Gemini-3.5-Flash-Lite · Single-Agent ReAct**: trạng thái {"(không có)": 20}; kết thúc {"(không có)": 20}; failure_modes {"Context_Bloat": 12}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V2**: trạng thái {"APPROVED": 20}; kết thúc {"approved": 20}; failure_modes {"Infinite_Loop": 6, "Budget_Exhausted": 5, "Context_Bloat": 2}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V3 Panel**: trạng thái {"PANEL_ARBITRATED": 20}; kết thúc {"judge_selected": 20}; failure_modes {"Infinite_Loop": 10}.
- **Gemini-3.5-Flash-Lite · Multi-Agent V4 Relay**: trạng thái {"REVISED": 3, "UPHELD": 17}; kết thúc {"red_team_revision": 3, "red_team_upheld": 17}; failure_modes {"Budget_Exhausted": 8}.
- **GPT-5.4-Nano · Single-Agent ReAct**: trạng thái {"(không có)": 20}; kết thúc {"(không có)": 20}; failure_modes {"Infinite_Loop": 1, "Context_Bloat": 2, "Budget_Exhausted": 14}.
- **GPT-5.4-Nano · Multi-Agent V2**: trạng thái {"REJECTED": 19, "APPROVED": 1}; kết thúc {"verifier_round_cap": 19, "approved": 1}; failure_modes {"Budget_Exhausted": 16, "Infinite_Loop": 1}.
- **GPT-5.4-Nano · Multi-Agent V3 Panel**: trạng thái {"PANEL_ARBITRATED": 20}; kết thúc {"judge_selected": 20}; failure_modes {"Infinite_Loop": 17}.
- **GPT-5.4-Nano · Multi-Agent V4 Relay**: trạng thái {"REVISED": 11, "INCONCLUSIVE_REVIEW_FALLBACK": 7, "UPHELD": 2}; kết thúc {"red_team_revision": 11, "red_team_inconclusive_fallback": 7, "red_team_upheld": 2}; failure_modes {"Infinite_Loop": 8, "Budget_Exhausted": 7}.

## Ma trận strict chi tiết

### Gemini-3.5-Flash-Lite

| Ca | Nhóm lỗi | GT | Single-Agent ReAct | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---|---|---|---|---|
| ACL-02 | ACL_Error | R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error |
| ACL-04 | ACL_Error | R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error | ✓ R4/ACL_Error |
| ACL-05 | ACL_Error | R1/ACL_Error | ✗ R2/OSPF_Error | ✗ R2/BGP_Error | ✗ R2/OSPF_Error | ✓ R1/ACL_Error |
| ACL-07 | ACL_Error | R3/ACL_Error | ✓ R3/ACL_Error | ✓ R3/ACL_Error | ✓ R3/ACL_Error | ✓ R3/ACL_Error |
| BGP-02 | BGP_Error | R4/BGP_Error | ✓ R4/BGP_Error | ✗ R2/BGP_Error | ✓ R4/BGP_Error | ✓ R4/BGP_Error |
| BGP-03 | BGP_Error | R3/BGP_Error | ✓ R3/BGP_Error | ✓ R3/BGP_Error | ✓ R3/BGP_Error | ✓ R3/BGP_Error |
| BGP-07 | BGP_Error | R2/BGP_Error | ✓ R2/BGP_Error | ✗ R4/BGP_Error | ✗ R4/OSPF_Error | ✗ R4/OSPF_Error |
| BGP-08 | BGP_Error | R4/BGP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R4/BGP_Error |
| IFACE-02 | Interface_IP_Error | R6/Interface_IP_Error | ✗ R4/OSPF_Error | ✓ R6/Interface_IP_Error | ✓ R6/Interface_IP_Error | ✗ R6/OSPF_Error |
| IFACE-05 | Interface_IP_Error | R2/Interface_IP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R2/Interface_IP_Error | ✓ R2/Interface_IP_Error |
| IFACE-06 | Interface_IP_Error | R4/Interface_IP_Error | ✗ R2/Interface_IP_Error | ✗ R2/BGP_Error | ✓ R4/Interface_IP_Error | ✓ R4/Interface_IP_Error |
| IFACE-08 | Interface_IP_Error | R5/Interface_IP_Error | ✗ R3/BGP_Error | ✗ R3/BGP_Error | ✓ R5/Interface_IP_Error | ✗ R3/OSPF_Error |
| OSPF-01 | OSPF_Error | R1/OSPF_Error | ✗ R4/Interface_IP_Error | ✗ R4/BGP_Error | ✗ R2/OSPF_Error | ✗ R2/OSPF_Error |
| OSPF-02 | OSPF_Error | R6/OSPF_Error | ✗ R6/BGP_Error | ✗ R6/BGP_Error | ✗ R4/BGP_Error | ✗ R2/OSPF_Error |
| OSPF-04 | OSPF_Error | R6/OSPF_Error | ✗ R4/Interface_IP_Error | ✗ R2/BGP_Error | ✗ R2/BGP_Error | ✓ R6/OSPF_Error |
| OSPF-07 | OSPF_Error | R3/OSPF_Error | ✗ R1/OSPF_Error | ✗ R1/OSPF_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error |
| PHY-02 | Physical_Link | R6/Physical_Link | ✗ R2/Interface_IP_Error | ✗ R2/BGP_Error | ✗ R4/BGP_Error | ✗ R6/OSPF_Error |
| PHY-04 | Physical_Link | R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link | ✓ R4/Physical_Link |
| PHY-07 | Physical_Link | R6/Physical_Link | ✓ R6/Physical_Link | ✓ R6/Physical_Link | ✗ R4/OSPF_Error | ✗ R5/OSPF_Error |
| PHY-08 | Physical_Link | R3/Physical_Link | ✗ R3/BGP_Error | ✗ R5/BGP_Error | ✗ R3/BGP_Error | ✓ R3/Physical_Link |

### GPT-5.4-Nano

| Ca | Nhóm lỗi | GT | Single-Agent ReAct | Multi-Agent V2 | Multi-Agent V3 Panel | Multi-Agent V4 Relay |
|---|---|---|---|---|---|---|
| ACL-02 | ACL_Error | R6/ACL_Error | ✗ R1/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error | ✓ R6/ACL_Error |
| ACL-04 | ACL_Error | R4/ACL_Error | ✓ R4/ACL_Error | ✗ R6/ACL_Error | ✗ R6/ACL_Error | ✗ R6/ACL_Error |
| ACL-05 | ACL_Error | R1/ACL_Error | ✗ R1/Physical_Link | ✓ R1/ACL_Error | ✗ R2/OSPF_Error | ✓ R1/ACL_Error |
| ACL-07 | ACL_Error | R3/ACL_Error | ✗ R4/Physical_Link | ✗ R6/ACL_Error | ✗ R2/Physical_Link | ✗ R2/Physical_Link |
| BGP-02 | BGP_Error | R4/BGP_Error | ✗ R1/Physical_Link | ✓ R4/BGP_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error |
| BGP-03 | BGP_Error | R3/BGP_Error | ✗ R2/Physical_Link | ✗ R4/Physical_Link | ✗ R4/Physical_Link | ✗ R4/Physical_Link |
| BGP-07 | BGP_Error | R2/BGP_Error | ✗ R1/Interface_IP_Error | ✗ R4/OSPF_Error | ✗ R2/OSPF_Error | ✓ R2/BGP_Error |
| BGP-08 | BGP_Error | R4/BGP_Error | ✗ R1/Interface_IP_Error | ✗ R6/Interface_IP_Error | ✓ R4/BGP_Error | ✗ R1/OSPF_Error |
| IFACE-02 | Interface_IP_Error | R6/Interface_IP_Error | ✗ R6/OSPF_Error | ✗ R6/ACL_Error | ✗ R6/Physical_Link | ✗ R6/ACL_Error |
| IFACE-05 | Interface_IP_Error | R2/Interface_IP_Error | ✗ R1/OSPF_Error | ✗ R4/BGP_Error | ✗ R5/Physical_Link | ✗ R1/OSPF_Error |
| IFACE-06 | Interface_IP_Error | R4/Interface_IP_Error | ✗ R1/OSPF_Error | ✗ R4/BGP_Error | ✗ R2/OSPF_Error | ✗ R2/BGP_Error |
| IFACE-08 | Interface_IP_Error | R5/Interface_IP_Error | ✗ R1/Physical_Link | ✗ R3/OSPF_Error | ✗ R4/Physical_Link | ✗ R2/Physical_Link |
| OSPF-01 | OSPF_Error | R1/OSPF_Error | ✗ R6/OSPF_Error | ✗ R2/BGP_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link |
| OSPF-02 | OSPF_Error | R6/OSPF_Error | ✗ R1/Physical_Link | ✗ R4/BGP_Error | ✗ R4/BGP_Error | ✗ R1/OSPF_Error |
| OSPF-04 | OSPF_Error | R6/OSPF_Error | ✗ R2/Interface_IP_Error | ✗ R4/BGP_Error | ✗ R1/Physical_Link | ✗ R1/OSPF_Error |
| OSPF-07 | OSPF_Error | R3/OSPF_Error | ✗ R1/Physical_Link | ✗ R6/ACL_Error | ✗ R1/Physical_Link | ✗ R1/Physical_Link |
| PHY-02 | Physical_Link | R6/Physical_Link | ✗ R1/Physical_Link | ✗ R2/OSPF_Error | ✗ R2/Physical_Link | ✓ R6/Physical_Link |
| PHY-04 | Physical_Link | R4/Physical_Link | ✓ R4/Physical_Link | ✗ R4/Interface_IP_Error | ✓ R4/Physical_Link | ✗ R6/ACL_Error |
| PHY-07 | Physical_Link | R6/Physical_Link | ✓ R6/Physical_Link | ✗ R4/Physical_Link | ✗ R4/Physical_Link | ✓ R6/Physical_Link |
| PHY-08 | Physical_Link | R3/Physical_Link | ✗ R4/Physical_Link | ✗ R2/Physical_Link | ✗ R4/Physical_Link | ✗ R4/Physical_Link |

## Lỗi ghi nhận (model/parse/infra) và các dòng bị loại khỏi phân tích

Không có bản ghi nào có trường `error` khác rỗng trong phạm vi tệp này.

Bằng chứng nguồn: `results\arch_compare\final_holdout20_v1.jsonl` · SHA-256 `dbe9fca1a279ea58bef10cfbc3deaa364a9b226d09fe31d1dc561aedbc55612d` · 160 bản ghi, 160 khóa duy nhất.
