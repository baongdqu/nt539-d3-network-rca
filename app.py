import base64
import html
import json
import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.agents.multi_agent import run_multi_agent
from src.agents.multi_agent_v2 import run_multi_agent_v2
from src.agents.multi_agent_v3_panel import run_multi_agent_panel
from src.agents.multi_agent_v4_relay import run_multi_agent_relay
from src.agents.oneshot import run_oneshot
from src.agents.single_agent import run_single_agent
from src.config import CHARTS_DIR, LAB_DIR, MAX_TOOL_CALLS, MODELS, RESULTS_DIR, ROUTER_COUNT, ROUTER_RANGE
from src.evaluator import evaluate_run
from src.faults import get_all_fault_cases
from src.lab_exec import lab_health_check, lab_redeploy

st.set_page_config(
    page_title="NT539.R11 · D3 — Network RCA Research Console",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Academic Research Console Styling ────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Source+Serif+4:wght@600;700&display=swap');

:root {
    --bg-page: #f8fafc;
    --bg-card: #ffffff;
    --border-subtle: #e2e8f0;
    --border-strong: #cbd5e1;
    --text-primary: #0f172a;
    --text-secondary: #475569;
    --text-muted: #64748b;
    --accent-navy: #1e3a5f;
    --accent-teal: #0f766e;
    --pass-bg: #ecfdf5;
    --pass-fg: #065f46;
    --pass-bd: #a7f3d0;
    --fail-bg: #fef2f2;
    --fail-fg: #991b1b;
    --fail-bd: #fecaca;
}

.stApp {
    background-color: var(--bg-page);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--text-primary);
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1380px;
}

.acad-header {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 60%, #134e4a 100%);
    color: #f8fafc;
    padding: 1.5rem 1.85rem;
    border-radius: 12px;
    border: 1px solid #1e293b;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.08);
    margin-bottom: 1rem;
}

.acad-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #5eead4;
    margin-bottom: 0.4rem;
}

.acad-title {
    font-family: 'Source Serif 4', Georgia, serif;
    font-size: 1.75rem;
    font-weight: 700;
    line-height: 1.25;
    margin: 0 0 0.45rem 0;
    color: #ffffff;
}

.acad-subtitle {
    font-size: 0.92rem;
    color: #cbd5e1;
    line-height: 1.5;
    margin: 0;
}

.acad-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 0.9rem;
}

.acad-pill {
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #e2e8f0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
}

.topo-bar {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.75rem 1.1rem;
    margin-bottom: 1rem;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
}

.topo-flow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    color: var(--accent-navy);
}

.symptom-box {
    background: #f0f9ff;
    border: 1px solid #bae6fd;
    border-left: 4px solid #0284c7;
    border-radius: 8px;
    padding: 0.85rem 1.05rem;
    margin: 0.6rem 0 0.9rem 0;
}

.symptom-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #0369a1;
    margin-bottom: 0.25rem;
}

.symptom-text {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.86rem;
    color: #0c4a6e;
}

.gt-box {
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-left: 4px solid #059669;
    border-radius: 8px;
    padding: 0.85rem 1.05rem;
    margin: 0.8rem 0 1.1rem 0;
}

.result-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 1.05rem 1.15rem;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
    margin-bottom: 0.75rem;
}

.result-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: 0.65rem;
    margin-bottom: 0.75rem;
}

.arch-name {
    font-family: 'Source Serif 4', Georgia, serif;
    font-size: 1.18rem;
    font-weight: 700;
    color: var(--text-primary);
}

.badge-pass {
    background: var(--pass-bg);
    color: var(--pass-fg);
    border: 1px solid var(--pass-bd);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
}

.badge-fail {
    background: var(--fail-bg);
    color: var(--fail-fg);
    border: 1px solid var(--fail-bd);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
}

.eval-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.45rem;
    margin-bottom: 0.75rem;
}

.eval-chip {
    font-size: 0.78rem;
    padding: 0.32rem 0.55rem;
    border-radius: 6px;
    font-weight: 500;
    border: 1px solid var(--border-subtle);
    background: #f8fafc;
}

.eval-ok {
    background: #f0fdf4;
    border-color: #bbf7d0;
    color: #166534;
}

.eval-bad {
    background: #fef2f2;
    border-color: #fecaca;
    color: #991b1b;
}

.section-sub {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-muted);
    margin: 0.7rem 0 0.25rem 0;
}

.prose-box {
    background: #f8fafc;
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 0.65rem 0.85rem;
    font-size: 0.86rem;
    line-height: 1.5;
    color: var(--text-primary);
}

.turn-card {
    background: #ffffff;
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 0.65rem 0.85rem;
    margin-bottom: 0.55rem;
    font-size: 0.84rem;
    line-height: 1.48;
}

.turn-planner { border-left: 4px solid #2563eb; }
.turn-investigator { border-left: 4px solid #0d9488; }
.turn-verifier-ok { border-left: 4px solid #16a34a; }
.turn-verifier-rej { border-left: 4px solid #d97706; }

.turn-head {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 600;
    margin-bottom: 0.3rem;
    color: var(--accent-navy);
}

.stat-banner {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.85rem 1.05rem;
    margin-bottom: 1rem;
}
</style>
""",
    unsafe_allow_html=True,
)

ARCH_LABELS = {
    "oneshot": "One-Shot Full Dump",
    "single_agent": "Single-Agent ReAct",
    "multi_agent": "Multi-Agent V1 (LangGraph)",
    "multi_agent_v2": "Multi-Agent V2 (Evidence-Grounded)",
    "multi_agent_v3_panel": "Multi-Agent V3 (Parallel Panel)",
    "multi_agent_v4_relay": "Multi-Agent V4 (Hierarchical Relay)",
}

# Official 2026-12-28 deliverable: locked full40 six-system matrix (offline only).
FULL40_DIR = RESULTS_DIR / "arch_compare"
FULL40_RAW = FULL40_DIR / "full40_six_systems_v1.jsonl"
FULL40_EXTRA = FULL40_DIR / "full40_extra_stats.json"
FULL40_AUDIT = FULL40_DIR / "proposal_completion_audit_v1.json"
FULL40_LABELS = {
    "oneshot": "One-Shot Dump",
    "single_agent": "Single-Agent ReAct",
    "multi_agent": "V1 legacy",
    "multi_agent_v2": "V2 Evidence",
    "multi_agent_v3_panel": "V3 Panel",
    "multi_agent_v4_relay": "V4 Relay",
}


def _esc(val: object) -> str:
    return html.escape(str(val or ""))


# ── Header ───────────────────────────────────────────────────────────────────
st.markdown(
    f"""
<div class="acad-header">
  <div class="acad-kicker">UIT – ĐHQG-HCM · NT539.R11 (AI Ứng Dụng Trong Mạng &amp; Truyền Thông) · Đề Tài D3 · Nhóm 15</div>
  <h1 class="acad-title">Single-Agent vs Multi-Agent Network Root Cause Analysis (RCA)</h1>
  <p class="acad-subtitle">
    Nền tảng thực nghiệm so sánh công bằng các kiến trúc chẩn đoán sự cố mạng tự động trên môi trường
    Containerlab + FRRouting 10.3.1 (mặc định 10 router R1–R10, 2 host H1–H2, 2 AS chạy OSPF + eBGP;
    bộ sinh topology hỗ trợ thêm quy mô 70 và 150 router).
  </p>
  <div class="acad-pills">
    <span class="acad-pill">Topology đang chọn: {ROUTER_COUNT} router ({ROUTER_RANGE}) · {html.escape(LAB_DIR.name)}</span>
    <span class="acad-pill">Core R1–R6: AS65001 ↔ AS65002 · mở rộng OSPF gắn vào anchor site</span>
    <span class="acad-pill">40 Clean Fault Cases (5 Categories)</span>
    <span class="acad-pill">7 Read-Only CLI Tools</span>
    <span class="acad-pill">Fair Budget: MAX_TOOL_CALLS = {MAX_TOOL_CALLS} · V2 tách 10 khám phá + 2 kiểm chứng</span>
    <span class="acad-pill">Bản chính thức 28/12: Full40 · 6 kiến trúc · 480 ô khóa · khám phá, không nhân quả</span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# ── Lab Topology & Quick Recovery Bar ────────────────────────────────────────
bar_col1, bar_col2, bar_col3 = st.columns([3.4, 0.8, 0.8])
with bar_col1:
    st.markdown(
        """
<div class="topo-bar">
  <div class="topo-flow">
    <strong>Primary Path:</strong> H1 (10.1.1.10) → R1 → R2 ═[eBGP]═ R4 → R6 → H2 (10.2.2.20)
    &nbsp;|&nbsp; <strong>Backup:</strong> R1 → R3 —[eBGP]— R5 → R6
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
with bar_col2:
    if st.button("Kiểm tra Lab", use_container_width=True, help="Kiểm tra nhanh ping, HTTP:80 và traceroute 5 chặng"):
        with st.spinner("Đang kiểm tra sức khỏe Lab..."):
            ok = lab_health_check(wait_sec=8)
        if ok:
            st.toast("Lab khỏe mạnh & thông suốt 5 chặng!", icon="✅")
        else:
            st.toast("Lab chưa thông suốt — hãy bấm Dựng lại Lab.", icon="⚠️")
with bar_col3:
    if st.button("Dựng lại Lab", use_container_width=True, help="Redeploy Containerlab sạch sẽ nếu bị kẹt lỗi"):
        with st.spinner("Đang redeploy Containerlab (~35s)..."):
            ok = lab_redeploy()
        if ok:
            st.toast("Đã dựng lại Lab sạch sẽ!", icon="✅")
        else:
            st.toast("Redeploy thất bại — kiểm tra WSL/Docker.", icon="❌")

with st.expander("Sơ đồ Topology Mạng Lab (Containerlab · FRRouting 10.3.1 · Core R1–R6)", expanded=True):
    _topo_svg = """<svg viewBox="0 0 1160 285" width="1160" height="285" xmlns="http://www.w3.org/2000/svg"
       style="font-family:'Segoe UI',Arial,sans-serif;display:block;background:#ffffff;">
    <defs>
      <filter id="nodeShadow" x="-10%" y="-10%" width="120%" height="125%">
        <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#0f172a" flood-opacity="0.08"/>
      </filter>
    </defs>

    <!-- AS 65001 Region -->
    <rect x="195" y="18" width="340" height="225" rx="14" fill="#f0f9ff" stroke="#7dd3fc" stroke-width="1.5" stroke-dasharray="6 4"/>
    <text x="212" y="39" font-size="12" font-weight="700" fill="#0369a1">AS 65001 · Site A (OSPF Area 0)</text>

    <!-- AS 65002 Region -->
    <rect x="625" y="18" width="340" height="225" rx="14" fill="#f0fdf4" stroke="#86efac" stroke-width="1.5" stroke-dasharray="6 4"/>
    <text x="642" y="39" font-size="12" font-weight="700" fill="#15803d">AS 65002 · Site B (OSPF Area 0)</text>

    <!-- Links: Host <-> Edge -->
    <line x1="125" y1="142" x2="225" y2="142" stroke="#334155" stroke-width="2.5"/>
    <rect x="140" y="122" width="72" height="16" rx="4" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.8"/>
    <text x="176" y="133" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#334155">10.1.1.0/24</text>

    <line x1="935" y1="142" x2="1035" y2="142" stroke="#334155" stroke-width="2.5"/>
    <rect x="949" y="122" width="72" height="16" rx="4" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.8"/>
    <text x="985" y="133" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#334155">10.2.2.0/24</text>

    <!-- Links: AS 65001 OSPF -->
    <line x1="275" y1="130" x2="430" y2="78" stroke="#0f766e" stroke-width="2.6"/>
    <rect x="307" y="83" width="94" height="16" rx="4" fill="#ffffff" stroke="#99f6e4" stroke-width="0.9"/>
    <text x="354" y="94" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#0f766e">10.12.0.0/30 (c10)</text>

    <line x1="275" y1="154" x2="430" y2="206" stroke="#64748b" stroke-width="1.8" stroke-dasharray="5 4"/>
    <rect x="304" y="182" width="100" height="16" rx="4" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.8"/>
    <text x="354" y="193" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#475569">10.13.0.0/30 (c100)</text>

    <line x1="465" y1="98" x2="465" y2="186" stroke="#64748b" stroke-width="1.8"/>
    <rect x="417" y="134" width="96" height="16" rx="4" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.8"/>
    <text x="465" y="145" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#475569">10.23.0.0/30 (c20)</text>

    <!-- Links: Inter-AS eBGP -->
    <line x1="505" y1="78" x2="655" y2="78" stroke="#0f766e" stroke-width="3.2"/>
    <rect x="525" y="54" width="110" height="19" rx="9" fill="#ccfbf1" stroke="#0f766e" stroke-width="1"/>
    <text x="580" y="67" text-anchor="middle" font-size="10" font-weight="700" fill="#0f766e">eBGP Primary</text>
    <text x="580" y="92" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#0f766e">10.24.0.0/30</text>

    <line x1="505" y1="206" x2="655" y2="206" stroke="#d97706" stroke-width="2.2" stroke-dasharray="6 4"/>
    <rect x="525" y="182" width="110" height="19" rx="9" fill="#fef3c7" stroke="#d97706" stroke-width="1"/>
    <text x="580" y="195" text-anchor="middle" font-size="10" font-weight="700" fill="#b45309">eBGP Backup</text>
    <text x="580" y="220" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#b45309">10.35.0.0/30</text>

    <!-- Links: AS 65002 OSPF -->
    <line x1="695" y1="98" x2="695" y2="186" stroke="#64748b" stroke-width="1.8"/>
    <rect x="647" y="134" width="96" height="16" rx="4" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.8"/>
    <text x="695" y="145" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#475569">10.45.0.0/30 (c20)</text>

    <line x1="730" y1="78" x2="885" y2="130" stroke="#0f766e" stroke-width="2.6"/>
    <rect x="759" y="83" width="94" height="16" rx="4" fill="#ffffff" stroke="#99f6e4" stroke-width="0.9"/>
    <text x="806" y="94" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#0f766e">10.46.0.0/30 (c10)</text>

    <line x1="730" y1="206" x2="885" y2="154" stroke="#64748b" stroke-width="1.8" stroke-dasharray="5 4"/>
    <rect x="756" y="182" width="100" height="16" rx="4" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.8"/>
    <text x="806" y="193" text-anchor="middle" font-size="9.5" font-family="Consolas,monospace" fill="#475569">10.56.0.0/30 (c100)</text>

    <!-- Node: H1 -->
    <g filter="url(#nodeShadow)">
      <rect x="20" y="114" width="105" height="56" rx="10" fill="#1e293b"/>
      <text x="72" y="137" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff">H1 (Client)</text>
      <text x="72" y="155" text-anchor="middle" font-size="10.5" font-family="Consolas,monospace" fill="#94a3b8">10.1.1.10/24</text>
    </g>

    <!-- Node: R1 -->
    <g filter="url(#nodeShadow)">
      <rect x="220" y="114" width="84" height="56" rx="10" fill="#ffffff" stroke="#0284c7" stroke-width="2"/>
      <text x="262" y="137" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">R1</text>
      <text x="262" y="155" text-anchor="middle" font-size="10" font-family="Consolas,monospace" fill="#475569">lo 1.1.1.1</text>
    </g>

    <!-- Node: R2 -->
    <g filter="url(#nodeShadow)">
      <rect x="423" y="50" width="84" height="56" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="2"/>
      <text x="465" y="73" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">R2</text>
      <text x="465" y="91" text-anchor="middle" font-size="10" font-family="Consolas,monospace" fill="#475569">lo 2.2.2.2</text>
    </g>

    <!-- Node: R3 -->
    <g filter="url(#nodeShadow)">
      <rect x="423" y="178" width="84" height="56" rx="10" fill="#ffffff" stroke="#64748b" stroke-width="1.8"/>
      <text x="465" y="201" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">R3</text>
      <text x="465" y="219" text-anchor="middle" font-size="10" font-family="Consolas,monospace" fill="#475569">lo 3.3.3.3</text>
    </g>

    <!-- Node: R4 -->
    <g filter="url(#nodeShadow)">
      <rect x="653" y="50" width="84" height="56" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="2"/>
      <text x="695" y="73" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">R4</text>
      <text x="695" y="91" text-anchor="middle" font-size="10" font-family="Consolas,monospace" fill="#475569">lo 4.4.4.4</text>
    </g>

    <!-- Node: R5 -->
    <g filter="url(#nodeShadow)">
      <rect x="653" y="178" width="84" height="56" rx="10" fill="#ffffff" stroke="#64748b" stroke-width="1.8"/>
      <text x="695" y="201" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">R5</text>
      <text x="695" y="219" text-anchor="middle" font-size="10" font-family="Consolas,monospace" fill="#475569">lo 5.5.5.5</text>
    </g>

    <!-- Node: R6 -->
    <g filter="url(#nodeShadow)">
      <rect x="856" y="114" width="84" height="56" rx="10" fill="#ffffff" stroke="#16a34a" stroke-width="2"/>
      <text x="898" y="137" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">R6</text>
      <text x="898" y="155" text-anchor="middle" font-size="10" font-family="Consolas,monospace" fill="#475569">lo 6.6.6.6</text>
    </g>

    <!-- Node: H2 -->
    <g filter="url(#nodeShadow)">
      <rect x="1035" y="114" width="105" height="56" rx="10" fill="#1e293b"/>
      <text x="1087" y="137" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff">H2 (HTTP:80)</text>
      <text x="1087" y="155" text-anchor="middle" font-size="10.5" font-family="Consolas,monospace" fill="#94a3b8">10.2.2.20/24</text>
    </g>

    <!-- Legend -->
    <line x1="205" y1="266" x2="235" y2="266" stroke="#0f766e" stroke-width="3"/>
    <text x="242" y="270" font-size="11" fill="#334155">Đường chính (Primary Path: H1 → R1 → R2 → R4 → R6 → H2)</text>
    <line x1="620" y1="266" x2="650" y2="266" stroke="#d97706" stroke-width="2.2" stroke-dasharray="6 4"/>
    <text x="657" y="270" font-size="11" fill="#334155">Đường dự phòng (Backup Path: R1 → R3 → R5 → R6)</text>
  </svg>"""
    _topo_b64 = base64.b64encode(_topo_svg.encode("utf-8")).decode("ascii")
    st.markdown(
        f'<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:10px;padding:10px 14px;">'
        f'<img src="data:image/svg+xml;base64,{_topo_b64}" alt="Network Topology Diagram" '
        f'style="width:100%;height:auto;display:block;" /></div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Sơ đồ trên vẽ lõi R1–R6 dùng chung cho cả ba quy mô. Ở N=10 (mặc định), R7–R8 gắn OSPF vào site A "
        "(anchor R2) và R9–R10 vào site B (anchor R4); N=70 và N=150 thêm các site truy cập 7–8 router mỗi site. "
        "40 kịch bản lỗi vẫn nhắm vào các thiết bị lõi R1–R6 để giữ ground truth nhất quán giữa các quy mô."
    )

# ── Main Tabs ────────────────────────────────────────────────────────────────
tab_full40, tab_live, tab_bench = st.tabs([
    "🏁 Full40 · Sáu kiến trúc (chính thức)",
    "🔬 Live Lab Experiment",
    "🗂️ Benchmark v3 · Lịch sử",
])

with tab_full40:
    st.markdown(
        """
<div class="stat-banner">
  <strong>Bản chính thức 28/12/2026 — full40 sáu kiến trúc, đọc offline từ artifact khóa.</strong>
  Ma trận <code>6 hệ × 40 ca × 2 model = 480 ô</code>: One-Shot, Single-Agent, V1 legacy, V2 Evidence, V3 Panel, V4 Relay;
  cùng 7 tool và trần 12 tool. Đây là <strong>tín hiệu khám phá</strong>, không phải xác nhận nhân quả.
  Tab này không gọi API/model/lab và không sửa raw.
</div>
""",
        unsafe_allow_html=True,
    )
    try:
        full40_audit = json.loads(FULL40_AUDIT.read_text(encoding="utf-8"))
        full40_extra = json.loads(FULL40_EXTRA.read_text(encoding="utf-8"))
        oc = full40_audit["output_contract"]
        fs = full40_audit["failure_signals"]
        strict_rows = []
        for cell in oc["by_cell"]:
            strict_rows.append({
                "Model": cell["model"],
                "Kiến trúc": cell["label"],
                "Strict đúng": f"{cell['strict_correct']}/{cell['n']}",
                "Strict %": round(100 * cell["strict_correct"] / cell["n"], 1),
                "Hợp đồng cấu trúc đúng": f"{cell['contract_valid']}/{cell['n']}",
                "Subcategory khớp chuẩn hóa": f"{cell['subcategory_exact_normalized']}/{cell['n']}",
            })
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Ô đã khóa", f"{oc['rows_total']}/480", "0 lỗi · 0 trùng · 0 abstention")
        c2.metric("Hợp lệ cấu trúc JSON", f"{oc['rows_valid']}/480", f"{oc['valid_rate_pct']:.1f}%")
        c3.metric("V4 Relay · strict", "70,0% / 35,0%", "Gemini / Nano · dẫn mẫu khám phá")
        c4.metric("Subcategory khớp chuẩn hóa", f"{oc['subcategory_exact_normalized']}/480", "nhãn con tự do — chưa phải metric chính")

        res_tab, fail_tab, contract_tab = st.tabs([
            "📈 Kết quả & tài nguyên khóa",
            "🚦 Failure signals kiểm toán",
            "📋 Hợp đồng đầu ra & giới hạn",
        ])
        with res_tab:
            st.subheader("1. Strict joint trên 480 dòng đã khóa")
            st.dataframe(pd.DataFrame(strict_rows), width="stretch", hide_index=True)
            st.warning(
                "V4 Relay dẫn điểm ở cả hai model: Gemini 28/40 = 70,0%; Nano 14/40 = 35,0%. "
                "So với Single-Agent là +22,5 và +20,0 điểm %; chỉ Gemini có p thô 0,03516 < 0,05, "
                "nhưng sau Holm/Bonferroni không so sánh nào trong 10 so sánh đạt 0,05. "
                "Không kết luận V4 vượt trội xác nhận, không suy luận nhân quả."
            )
            st.subheader("2. Tài nguyên mô tả — trung bình mỗi lượt")
            resource_rows = []
            for r in full40_extra.get("resources_and_status", []):
                resource_rows.append({
                    "Model": "Gemini" if "gemini" in r["model"].lower() else "Nano",
                    "Kiến trúc": FULL40_LABELS.get(r["system"], r["system"]),
                    "Strict đúng": r["strict_joint_correct"],
                    "Token TB": round(r["total_tokens_avg"], 1),
                    "Chi phí USD TB (ước tính metadata)": round(r["cost_usd_avg"], 6),
                    "Độ trễ TB (s)": round(r["latency_s_avg"], 2),
                    "Tool call TB": round(r["tool_calls_count_avg"], 2),
                    "Chạm trần (hit_cutoff)": r["hit_cutoff_count"],
                })
            st.dataframe(pd.DataFrame(resource_rows), width="stretch", hide_index=True)
            st.caption(
                "Raw: results/arch_compare/full40_six_systems_v1.jsonl · SHA-256 88a978b7…811f8. "
                "Chi phí là ước tính từ usage metadata, không phải hóa đơn; chưa gồm công sức tạo dump One-Shot."
            )
        with fail_tab:
            st.subheader(f"1. Tín hiệu đa nhãn trên {fs['failed_rows']} ca strict sai")
            st.caption("Mỗi ca có thể mang nhiều tín hiệu; các số không cộng thành tổng ca sai. Đây là proxy quan sát được, không phải chẩn đoán nhân quả hay hallucination do người chấm.")
            signal_vn = {
                "API_OR_PARSE_ERROR": "Lỗi API hoặc không có prediction",
                "STATIC_DIAGNOSIS_MISMATCH": "One-Shot sai kiểu tĩnh; không có tool trace tương tác",
                "BUDGET_EXHAUSTED": "Ca tương tác sai và chạm trần ngân sách",
                "EARLY_STOP_MISDIAGNOSIS": "Ca tương tác sai nhưng tự dừng trước trần",
                "REPEATED_IDENTICAL_TOOL_CALL": "Gọi lặp y hệt cùng tool + cùng đối số",
                "GROUND_TRUTH_DEVICE_NOT_PROBED": "Thiết bị ground truth chưa từng xuất hiện trong node/src",
                "VERIFIER_ACCEPTED_WRONG_DIAGNOSIS": "V2 APPROVED hoặc V4 UPHELD nhưng strict sai",
            }
            summary_signals = pd.DataFrame([
                {"Mã tín hiệu": k, "Ý nghĩa quan sát được": signal_vn.get(k, ""), "Số ca sai": v}
                for k, v in fs["signal_totals_on_failed_rows"].items()
            ])
            st.dataframe(summary_signals, width="stretch", hide_index=True)
            st.subheader("2. Theo hệ và model — chỉ trên các ca sai")
            by_cell_rows = []
            for c in fs["by_cell"]:
                s = c["signals"]
                by_cell_rows.append({
                    "Model": c["model"], "Hệ": c["label"], "Ca sai": c["failed"],
                    "Chạm trần": s.get("BUDGET_EXHAUSTED", 0),
                    "Dừng sớm": s.get("EARLY_STOP_MISDIAGNOSIS", 0),
                    "Gọi lặp y hệt": s.get("REPEATED_IDENTICAL_TOOL_CALL", 0),
                    "GT chưa gọi": s.get("GROUND_TRUTH_DEVICE_NOT_PROBED", 0),
                    "Verifier duyệt/giữ sai": s.get("VERIFIER_ACCEPTED_WRONG_DIAGNOSIS", 0),
                })
            st.dataframe(pd.DataFrame(by_cell_rows), width="stretch", hide_index=True)
            st.info(
                "Nhãn cũ trong raw vẫn giữ nguyên: Budget_Exhausted 133 · Infinite_Loop 87 · "
                "Context_Bloat 53 · Misdiagnosis_Reasoning 27. Audit mới không xóa nhãn cũ. "
                "Context_Bloat cũ dựa trên tổng prompt_tokens tích lũy >25k, không chứng minh một cửa sổ ngữ cảnh bị tràn. "
                "V2 có 25 ca được APPROVED nhưng sai; V4 có 11 ca UPHELD nhưng sai."
            )
        with contract_tab:
            st.subheader("1. Đủ sáu trường — nhưng chỉ hai trường lõi được chấm strict")
            field_rows = []
            for name, info in oc["fields"].items():
                row = {"Trường bắt buộc": name, "Có mặt": info["present"], "Không rỗng": info["nonempty"], "Đúng kiểu": info["type_valid"]}
                if "chars_median" in info:
                    row["Ký tự min / trung vị / max"] = f"{info['chars_min']} / {info['chars_median']} / {info['chars_max']}"
                if "count_min" in info:
                    row["Số mục evidence min / trung vị / max"] = f"{info['count_min']} / {info['count_median']} / {info['count_max']}"
                field_rows.append(row)
            st.dataframe(pd.DataFrame(field_rows), width="stretch", hide_index=True)
            st.error(
                f"Không đồng nhất 'hợp lệ cấu trúc' với 'đúng nội dung'. Chỉ faulty_device + fault_category tạo metric strict. "
                f"fault_subcategory tự do chỉ khớp ground truth sau chuẩn hóa {oc['subcategory_exact_normalized']}/{oc['rows_total']} "
                f"({oc['subcategory_exact_pct']:.2f}%); trong {oc['strict_correct_total']} ca strict đúng chỉ "
                f"{oc['strict_and_subcategory_exact']} ca khớp nhãn con. Explanation, evidence_commands và recommended_fix chưa được chấm ngữ nghĩa."
            )
            st.caption(
                "V2–V4 có thêm evidence_ids ở 240 dòng. Evaluator mới gắn cờ prediction_contract_valid, "
                "subcategory_exact_correct, failure_signals cho các lượt chạy tương lai; raw cũ không bị hậu xử lý. "
                "Biên bản đầy đủ: results/arch_compare/FAILURE_MODES_AND_OUTPUT_CONTRACT_AUDIT.md"
            )
    except (FileNotFoundError, KeyError, ValueError, json.JSONDecodeError) as exc:
        st.warning(f"Chưa đọc được artifact kiểm toán full40 ({type(exc).__name__}: {exc}). Hãy chạy scripts/audit_full40_proposal_outputs.py rồi tải lại trang.")

with tab_live:
    cases = get_all_fault_cases()
    show_gt_before = st.checkbox("Hiện đáp án Ground Truth trong danh sách chọn", value=False)
    case_map = {
        (
            f"{c.case_id} | {c.category} ({c.subcategory}) [GT: {c.faulty_device}]"
            if show_gt_before
            else f"{c.case_id} | {c.category}"
        ): c
        for c in cases
    }

    col1, col2, col3 = st.columns([2.1, 1.1, 1.2])
    with col1:
        selected_label = st.selectbox("Kịch bản sự cố (40 Benchmark Cases):", list(case_map.keys()))
    with col2:
        selected_model = st.selectbox("LLM Backbone:", MODELS)
    with col3:
        selected_systems = st.multiselect(
            "Kiến trúc so sánh:",
            ["oneshot", "single_agent", "multi_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"],
            default=["single_agent", "multi_agent_v4_relay"],
            format_func=lambda x: ARCH_LABELS.get(x, x),
            help="Hỗ trợ đầy đủ cả 6 kiến trúc (One-Shot, Single-Agent, V1, V2, V3 Panel, V4 Relay). Chạy live sẽ gọi API thật.",
        )

    case = case_map[selected_label]
    st.markdown(
        f"""
<div class="symptom-box">
  <div class="symptom-label">Observed Incident Symptom · Case {_esc(case.case_id)} ({_esc(case.category)})</div>
  <div class="symptom-text">{_esc(case.symptom)}</div>
</div>
""",
        unsafe_allow_html=True,
    )

    if st.button("Inject Fault & Run Live Diagnosis", type="primary"):
        if not selected_systems:
            st.warning("Vui lòng chọn ít nhất một kiến trúc để chạy thực nghiệm.")
            st.stop()

        with st.status("Đang kiểm tra Lab & Gieo lỗi thật vào Containerlab...", expanded=True) as status:
            if not lab_health_check(wait_sec=8):
                st.error(
                    "Lab chưa sẵn sàng (có thể còn kẹt lỗi từ lượt trước). "
                    "Hãy bấm nút **Dựng lại Lab** ở góc trên bên phải rồi chạy lại."
                )
                st.stop()

            case.inject_fn()
            time.sleep(2.5 if case.category in ("OSPF_Error", "BGP_Error") else 1.0)
            st.write(f"Đã gieo lỗi `{case.case_id}` (`{case.category}`) lên Containerlab.")

            results = {}
            try:
                runners = {
                    "oneshot": run_oneshot,
                    "single_agent": run_single_agent,
                    "multi_agent": run_multi_agent,
                    "multi_agent_v2": run_multi_agent_v2,
                    "multi_agent_v3_panel": run_multi_agent_panel,
                    "multi_agent_v4_relay": run_multi_agent_relay,
                }
                for sys_name in selected_systems:
                    st.write(f"Đang chạy `{ARCH_LABELS.get(sys_name, sys_name)}` với `{selected_model}`...")
                    res = evaluate_run(runners[sys_name](case, selected_model))
                    results[sys_name] = res
            finally:
                st.write("Đang revert cấu hình Lab về trạng thái sạch...")
                case.revert_fn()
                lab_health_check(wait_sec=25)
            status.update(label="Hoàn tất thực nghiệm & revert Lab sạch sẽ!", state="complete")

        st.markdown(
            f"""
<div class="gt-box">
  <strong>Ground Truth Reference:</strong>
  <code>{_esc(case.faulty_device)}</code> · <code>{_esc(case.category)} / {_esc(case.subcategory)}</code><br/>
  <span style="font-size:0.88rem;color:#065f46;">{_esc(case.ground_truth_explanation)}</span>
</div>
""",
            unsafe_allow_html=True,
        )

        if len(results) > 1:
            summary_rows = []
            for sys_name, res in results.items():
                pred = res.prediction or {}
                summary_rows.append(
                    {
                        "Kiến trúc": ARCH_LABELS.get(sys_name, sys_name),
                        "Top-1 Device": "✅" if res.top1_device_correct else "❌",
                        "Root Cause": "✅" if res.root_cause_correct else "❌",
                        "Strict Joint": "PASS" if res.strict_joint_correct else "FAIL",
                        "Predicted": f"{pred.get('faulty_device', '—')} · {pred.get('fault_category', '—')}",
                        "Tools": f"{res.tool_calls_count}/{MAX_TOOL_CALLS}" if sys_name != "oneshot" else "0",
                        "Tokens": f"{res.total_tokens:,}",
                        "Latency": f"{res.latency_s:.2f}s",
                        "Cost": f"${res.cost_usd:.5f}",
                    }
                )
            st.markdown("#### Bảng tổng hợp kết quả live")
            st.dataframe(pd.DataFrame(summary_rows), width="stretch", hide_index=True)

        res_items = list(results.items())
        cols_per_row = 1 if len(res_items) == 1 else 2
        for row_start in range(0, len(res_items), cols_per_row):
            row_items = res_items[row_start : row_start + cols_per_row]
            cols = st.columns(len(row_items))
            for col, (sys_name, res) in zip(cols, row_items):
                with col:
                    badge_html = (
                        '<span class="badge-pass">STRICT JOINT: PASS</span>'
                        if res.strict_joint_correct
                        else '<span class="badge-fail">STRICT JOINT: FAIL</span>'
                    )
                    arch_title = ARCH_LABELS.get(sys_name, sys_name)

                    top1_cls = "eval-ok" if res.top1_device_correct else "eval-bad"
                    rc_cls = "eval-ok" if res.root_cause_correct else "eval-bad"
                    sj_cls = "eval-ok" if res.strict_joint_correct else "eval-bad"
                    eb_cls = "eval-ok" if res.evidence_backed_correct else "eval-bad"

                    st.markdown(
                        f"""
<div class="result-card">
  <div class="result-card-header">
    <span class="arch-name">{_esc(arch_title)}</span>
    {badge_html}
  </div>
  <div class="eval-grid">
    <div class="eval-chip {top1_cls}">{"✓" if res.top1_device_correct else "✗"} Top-1 Device</div>
    <div class="eval-chip {rc_cls}">{"✓" if res.root_cause_correct else "✗"} Root Cause</div>
    <div class="eval-chip {sj_cls}">{"✓" if res.strict_joint_correct else "✗"} Strict Joint</div>
    <div class="eval-chip {eb_cls}">{"✓" if res.evidence_backed_correct else "✗"} Evidence-Backed</div>
  </div>
</div>
""",
                        unsafe_allow_html=True,
                    )

                    if res.error:
                        st.error(f"Lỗi thực thi: {res.error}")

                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Tokens", f"{res.total_tokens:,}")
                    m2.metric("Latency", f"{res.latency_s:.2f}s")
                    m3.metric(
                        "Tools (D+V)" if sys_name == "multi_agent_v2" else "Tools",
                        f"{res.tool_calls_count}/{MAX_TOOL_CALLS}",
                    )
                    m4.metric("Cost", f"${res.cost_usd:.4f}")

                    if res.architecture_version in ("multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"):
                        st.caption(
                            f"🔎 {res.architecture_version} · Trạng thái: **{res.verification_status or '—'}** "
                            f"· Kết thúc: `{res.terminal_reason or '—'}` "
                            f"· Bằng chứng gốc: {res.evidence_count}"
                        )

                    if res.failure_modes:
                        st.warning(f"Failure Mode(s): `{', '.join(res.failure_modes)}`")

                    pred = res.prediction or {}
                    pred_dev = pred.get("faulty_device", "—")
                    pred_cat = pred.get("fault_category", "—")
                    pred_sub = pred.get("fault_subcategory", "—")
                    pred_exp = pred.get("root_cause_explanation", "—")
                    pred_fix = pred.get("recommended_fix", "—")
                    pred_ev = pred.get("evidence_commands") or []

                    st.markdown(
                        f"""
<div class="section-sub">Predicted Diagnosis</div>
<div class="prose-box">
  <strong>Device:</strong> <code>{_esc(pred_dev)}</code> &nbsp;·&nbsp;
  <strong>Category:</strong> <code>{_esc(pred_cat)}</code> &nbsp;·&nbsp;
  <strong>Subcategory:</strong> <code>{_esc(pred_sub)}</code>
</div>
<div class="section-sub">Root Cause Explanation</div>
<div class="prose-box">{_esc(pred_exp)}</div>
<div class="section-sub">Recommended Fix</div>
<div class="prose-box">{_esc(pred_fix)}</div>
""",
                        unsafe_allow_html=True,
                    )

                    if pred_ev:
                        with st.expander("Cited Evidence Commands", expanded=False):
                            for cmd in pred_ev:
                                st.code(str(cmd), language="text")

                    if res.dialogue_log:
                        with st.expander("Multi-Agent Coordination Trace (Planner ↔ Investigator ↔ Verifier)", expanded=True):
                            for entry in res.dialogue_log:
                                role = entry.get("role", "")
                                if role == "Planner":
                                    st.markdown(
                                        f"""
<div class="turn-card turn-planner">
  <div class="turn-head">PLANNER · Turn {_esc(entry.get('turn'))} · Action: {_esc(entry.get('action'))}</div>
  <div>{_esc(entry.get('content'))}</div>
</div>
""",
                                        unsafe_allow_html=True,
                                    )
                                elif role == "Investigator":
                                    st.markdown(
                                        f"""
<div class="turn-card turn-investigator">
  <div class="turn-head">INVESTIGATOR · Round {_esc(entry.get('round'))}</div>
  <div style="white-space:pre-wrap;">{_esc(entry.get('content'))}</div>
</div>
""",
                                        unsafe_allow_html=True,
                                    )
                                elif role == "Verifier":
                                    verdict = str(entry.get("verdict", ""))
                                    v_cls = "turn-verifier-ok" if "APPROV" in verdict.upper() else "turn-verifier-rej"
                                    st.markdown(
                                        f"""
<div class="turn-card {v_cls}">
  <div class="turn-head">VERIFIER · Round {_esc(entry.get('round'))} · Verdict: {_esc(verdict)}</div>
  <div>{_esc(entry.get('reason'))}</div>
</div>
""",
                                        unsafe_allow_html=True,
                                    )
                                else:
                                    header_parts = [p for p in (role or "AGENT", entry.get("stage"), entry.get("verdict"), entry.get("action")) if p]
                                    body = entry.get("content") or entry.get("summary") or entry.get("reason") or json.dumps(entry, ensure_ascii=False)
                                    st.markdown(
                                        f"""
<div class="turn-card turn-investigator">
  <div class="turn-head">{_esc(" · ".join(str(p) for p in header_parts))}</div>
  <div style="white-space:pre-wrap;">{_esc(body)}</div>
</div>
""",
                                        unsafe_allow_html=True,
                                    )

                    with st.expander("Raw Prediction JSON", expanded=False):
                        st.json(pred)

                    with st.expander(f"CLI Tool Execution Trace ({len(res.tool_trace)} calls)", expanded=False):
                        st.json(res.tool_trace)

                    if res.architecture_version in ("multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay") and res.evidence_ledger:
                        with st.expander(f"Evidence Ledger — raw, append-only ({res.evidence_count} records)", expanded=False):
                            st.json(res.evidence_ledger)

with tab_bench:
    st.markdown(
        """
<div class="stat-banner">
  <strong>🗂️ LỊCH SỬ — Benchmark v3 (lab 6 router gốc), không phải bảng kết quả chính thức full40:</strong> <code>240</code> bản ghi hợp lệ cuối cùng sạch, <code>0</code> lỗi API
  (<code>40</code> kịch bản × <code>3</code> kiến trúc × <code>2</code> LLM backbones: <code>GPT-5.4-Nano</code> &amp; <code>Gemini-3.5-Flash-Lite</code>).
  Tệp thô <code>results/benchmark_runs.jsonl</code> có 242 dòng gồm 2 lần thu thập One-Shot bị timeout WSL ở dòng 193 &amp; 196 đã được chạy lại sạch ở dòng 241 &amp; 242.
  Các quy mô mở rộng N10/N70/N150 dùng tệp riêng (<code>benchmark_runs_n10*.jsonl</code>, <code>benchmark_runs_n70_pilot.jsonl</code>,
  <code>benchmark_runs_n150_pilot.jsonl</code>) và thư mục phân tích riêng, không ghi đè bộ mốc này.
</div>
""",
        unsafe_allow_html=True,
    )

    summary_file = RESULTS_DIR / "summary_stats.json"
    if summary_file.exists():
        st.subheader("1. Bảng tổng hợp hiệu năng & độ chính xác (Summary Statistics)")
        df_sum = pd.read_json(summary_file)
        st.dataframe(df_sum, width="stretch")
    else:
        st.warning("Chưa có `results/summary_stats.json`. Hãy chạy `py -3 scripts/analyze_and_plot.py`.")

    col_stat1, col_stat2 = st.columns(2)
    with col_stat1:
        mcn_file = RESULTS_DIR / "mcnemar_stats.json"
        if mcn_file.exists():
            st.subheader("2. Kiểm định cặp McNemar (Single-Agent vs Multi-Agent)")
            st.dataframe(pd.read_json(mcn_file), width="stretch")
            st.caption(
                "Kiểm định McNemar chính xác (two-sided exact binomial test) trên cùng 40 kịch bản ghép cặp. "
                "Giá trị p > 0.05 ở cả hai model cho thấy chưa có khác biệt có ý nghĩa thống kê giữa Single-Agent và Multi-Agent."
            )

    with col_stat2:
        ver_file = RESULTS_DIR / "verifier_impact.json"
        if ver_file.exists():
            st.subheader("3. Phân tích Verifier (Multi-Agent) theo số vòng kiểm chứng")
            st.dataframe(pd.read_json(ver_file), width="stretch")
            st.caption(
                "Not Verified (vr=0): Planner hết ngân sách trước khi FINALIZE nên đi thẳng FORCE_FINAL, "
                "chưa từng đến Verifier — không phải được duyệt vòng 1. Đây là thống kê mô tả có selection bias, "
                "không phải bằng chứng nhân quả."
            )

    if CHARTS_DIR.exists():
        st.subheader("4. Biểu đồ phân tích thực nghiệm (Benchmark v3)")
        imgs = sorted(CHARTS_DIR.glob("*.png"))
        for i in range(0, len(imgs), 2):
            c_left, c_right = st.columns(2)
            with c_left:
                st.image(str(imgs[i]), caption=imgs[i].name, width="stretch")
            if i + 1 < len(imgs):
                with c_right:
                    st.image(str(imgs[i + 1]), caption=imgs[i + 1].name, width="stretch")
