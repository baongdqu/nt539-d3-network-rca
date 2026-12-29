# -*- coding: utf-8 -*-
"""Dựng bộ slide 1920x1080 cho video demo live NT539 D3 (không thuyết minh)."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

WORK = Path(__file__).resolve().parent
OUT = WORK / "slides"
OUT.mkdir(parents=True, exist_ok=True)
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1920px; height: 1080px; overflow: hidden; }
body {
  font-family: 'Segoe UI', 'Arial', sans-serif;
  background: radial-gradient(1200px 800px at 85% -10%, #14365c 0%, transparent 60%),
              radial-gradient(900px 700px at -5% 110%, #0d2e3a 0%, transparent 55%),
              linear-gradient(135deg, #07101e 0%, #0b1729 55%, #081421 100%);
  color: #e8eef7;
}
.slide { position: relative; width: 1920px; height: 1080px; padding: 58px 74px 86px; display: flex; flex-direction: column; }
.kicker { font-size: 22px; font-weight: 700; letter-spacing: 2.2px; color: #5eead4; text-transform: uppercase; margin-bottom: 10px; }
.title { font-size: 50px; font-weight: 800; line-height: 1.16; color: #f8fafc; margin-bottom: 8px; }
.subtitle { font-size: 23px; color: #9db2cc; line-height: 1.35; margin-bottom: 22px; }
.footer { position: absolute; left: 74px; right: 74px; bottom: 26px; display: flex; justify-content: space-between; align-items: center;
          font-size: 19px; color: #6f88a5; border-top: 1px solid rgba(94,234,212,.16); padding-top: 12px; }
.footer b { color: #8fb3d9; font-weight: 600; }
.card { background: rgba(15,30,52,.86); border: 1px solid rgba(125,211,252,.18); border-radius: 20px; padding: 24px 30px; box-shadow: 0 20px 50px rgba(0,0,0,.28); }
.card.green { border-color: rgba(52,211,153,.45); background: rgba(8,38,34,.72); }
.card.red { border-color: rgba(248,113,113,.42); background: rgba(45,15,22,.72); }
.card.amber { border-color: rgba(251,191,36,.4); background: rgba(42,32,8,.62); }
.card h3 { font-size: 24px; font-weight: 800; color: #7dd3fc; letter-spacing: .4px; margin-bottom: 14px; display: flex; align-items: center; gap: 10px; }
.card h3 .badge { font-size: 15px; font-weight: 700; padding: 4px 10px; border-radius: 999px; background: rgba(125,211,252,.16); color: #a5e3ff; letter-spacing: 0; }
.card.green h3 { color: #6ee7b7; }
.card.red h3 { color: #fca5a5; }
.card.amber h3 { color: #fde68a; }
.bullets { list-style: none; }
.bullets li { position: relative; padding-left: 26px; font-size: 23px; line-height: 1.42; color: #d7e3f4; margin-bottom: 11px; }
.bullets li::before { content: ""; position: absolute; left: 4px; top: 12px; width: 9px; height: 9px; border-radius: 50%; background: #5eead4; box-shadow: 0 0 10px rgba(94,234,212,.7); }
.bullets li b { color: #ffffff; font-weight: 700; }
code, .mono { font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace; }
.inline-code { font-family: 'Cascadia Code', 'Consolas', monospace; font-size: 21px; background: rgba(2,12,24,.85); border: 1px solid rgba(125,211,252,.18); border-radius: 8px; padding: 2px 8px; color: #bae6fd; }
.codebox { font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace; font-size: 20px; line-height: 1.42; color: #d2e6ff;
           background: #06101d; border: 1px solid rgba(125,211,252,.2); border-radius: 14px; padding: 18px 22px; white-space: pre-wrap; }
.callout { background: linear-gradient(90deg, rgba(14,116,144,.32), rgba(15,23,42,.1)); border-left: 5px solid #2dd4bf; border-radius: 10px; padding: 14px 22px; font-size: 21.5px; line-height: 1.38; color: #d9f6ff; }
.pill-ok { display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 18px; font-weight: 800; background: rgba(16,185,129,.2); color: #6ee7b7; border: 1px solid rgba(52,211,153,.5); }
.pill-bad { display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 18px; font-weight: 800; background: rgba(239,68,68,.18); color: #fca5a5; border: 1px solid rgba(248,113,113,.5); }
table { width: 100%; border-collapse: collapse; }
th { text-align: left; font-size: 20px; font-weight: 700; color: #93c5fd; padding: 12px 12px; border-bottom: 2px solid rgba(125,211,252,.28); white-space: nowrap; }
td { font-size: 22px; padding: 11px 12px; border-bottom: 1px solid rgba(125,211,252,.1); color: #dbe7f6; vertical-align: middle; }
tr.highlight td { background: rgba(45,212,191,.1); }
td.ok { color: #6ee7b7; font-weight: 700; }
td.bad { color: #fca5a5; font-weight: 700; }
td.num { font-variant-numeric: tabular-nums; white-space: nowrap; }
td.strong { font-weight: 700; color: #ffffff; }
.arch { font-weight: 700; color: #ffffff; font-size: 22px; }
"""

def footer(page_no: int, total: int = 11) -> str:
    return (f'<div class="footer"><span><b>NT539.R11 · AI ứng dụng trong Mạng &amp; Truyền thông · Đề tài D3 · Nhóm 15</b> — '
            f'Minh chứng hoạt động thực tế · 28/12/2026 · <b>Không thuyết minh</b></span>'
            f'<span>{page_no:02d} / {total:02d}</span></div>')

def slide(kicker: str, title: str, subtitle: str, body: str, page_no: int) -> str:
    sub = f'<div class="subtitle">{subtitle}</div>' if subtitle else ''
    return f'<div class="slide"><div class="kicker">{kicker}</div><div class="title">{title}</div>{sub}{body}{footer(page_no)}</div>'

# ---------------------------------------------------------------- S0 cover
S0 = """
<div class="slide" style="padding: 62px 80px 80px;">
  <div style="display:flex; justify-content:space-between; align-items:center;">
    <div style="font-size:21px; font-weight:700; letter-spacing:2.4px; color:#5eead4;">NT539.R11 · AI ỨNG DỤNG TRONG MẠNG &amp; TRUYỀN THÔNG · ĐỀ TÀI D3 · NHÓM 15</div>
    <div style="font-size:20px; color:#8fb3d9;">UIT – ĐHQG-HCM · 28/12/2026</div>
  </div>
  <div style="margin-top:112px;">
    <div style="display:inline-block; font-size:22px; font-weight:800; letter-spacing:2px; color:#fde68a; background:rgba(251,191,36,.12); border:1px solid rgba(251,191,36,.4); padding:8px 18px; border-radius:999px; margin-bottom:26px;">MINH CHỨNG HOẠT ĐỘNG THỰC TẾ · VIDEO KHÔNG THUYẾT MINH</div>
    <h1 style="font-size:92px; font-weight:900; line-height:1.08; color:#f8fafc; letter-spacing:-1.5px;">6 kiến trúc AI Agent<br><span style="background:linear-gradient(90deg,#5eead4,#60a5fa); -webkit-background-clip:text; -webkit-text-fill-color:transparent;">chẩn đoán gốc lỗi mạng thật</span></h1>
    <p style="font-size:33px; color:#b9cbe0; margin-top:26px; line-height:1.35;">Chạy live trên <b style="color:#fff">12 container Containerlab</b> · 1 ca lỗi <b style="color:#fff">OSPF-06</b> thật · model <b style="color:#fff">Gemini 3.5 Flash-Lite</b></p>
  </div>
  <div style="margin-top:46px; display:flex; gap:16px; flex-wrap:wrap;">
    <div style="font-size:23px; padding:11px 20px; border-radius:14px; background:rgba(15,30,52,.9); border:1px solid rgba(125,211,252,.25);">12 container thật (FRRouting 10.3.1)</div>
    <div style="font-size:23px; padding:11px 20px; border-radius:14px; background:rgba(15,30,52,.9); border:1px solid rgba(125,211,252,.25);">Ca OSPF-06 · Wrong_Area · GT = R4</div>
    <div style="font-size:23px; padding:11px 20px; border-radius:14px; background:rgba(15,30,52,.9); border:1px solid rgba(125,211,252,.25);">6 kiến trúc · 480 ô benchmark full40</div>
  </div>
  <div style="margin-top:56px; display:flex; align-items:center; gap:14px; font-size:22px; font-weight:700; letter-spacing:1.2px; color:#7dd3fc;">
    <span>KỊCH BẢN &amp; LỖI</span><span style="color:#fde68a">→</span><span>INPUT CHO AI</span><span style="color:#fde68a">→</span><span>LUỒNG CHẠY</span><span style="color:#fde68a">→</span><span>OUTPUT</span><span style="color:#fde68a">→</span><span>BENCHMARK FULL40</span>
  </div>
  <div class="footer"><span><b>Dữ liệu chạy live:</b> run_live_6arch.py trên Containerlab thật · <b>Dữ liệu benchmark:</b> full40_six_systems_v1.jsonl (480 dòng, SHA-256 88a978b7…ba0811f8)</span><span>01 / 11</span></div>
</div>
"""

# ---------------------------------------------------------------- S1 scenario
S1_BODY = """
<div style="display:grid; grid-template-columns:1fr 1fr; gap:26px; flex:1; min-height:0;">
  <div class="card">
    <h3>Mạng nền — 12 container thật <span class="badge">Containerlab · WSL Ubuntu-24.04</span></h3>
    <ul class="bullets">
      <li><b>10 router R1–R10 + 2 host H1, H2</b> (FRRouting): H1 <span class="inline-code">10.1.1.10</span> → H2 <span class="inline-code">10.2.2.20</span>.</li>
      <li>Đường chính <b>H1–R1–R2–R4–R6–H2</b>; đường dự phòng đi qua <b>R5–R6</b>.</li>
      <li>Trước khi tiêm lỗi: <span class="inline-code">H1 ping 10.2.2.20</span> → 2/2 gói, <b>0% packet loss, rc=0</b>.</li>
      <li>Alert triệu chứng đưa vào hệ thống:<br><span style="color:#fde68a; font-style:italic;">“Incident Alert: H1 (10.1.1.10) cannot reach H2 (10.2.2.20). Note: Backup link R5-R6 is in scheduled maintenance (down).”</span></li>
    </ul>
  </div>
  <div class="card amber">
    <h3>Lỗi tiêm thật — OSPF-06 <span class="badge">OSPF_Error / Wrong_Area / GT = R4</span></h3>
    <ul class="bullets">
      <li>Trên <b>R4</b>: <span class="inline-code">network 10.46.0.0/30 area 0</span> → <span class="inline-code">area 1</span>, trong khi <b>R6</b> vẫn <span class="inline-code">area 0</span>.</li>
      <li>Hệ quả: <b>R4 ↔ R6 không dựng được OSPF adjacency</b> trên đường chính; link dự phòng <b>R5–R6</b> đang bảo trì (down).</li>
      <li>Sau tiêm: <span class="inline-code">H1 ping 10.2.2.20</span> → 2 gói gửi, 0 nhận, <b>100% packet loss, rc=1</b>.</li>
      <li><span class="inline-code">R4 show ip ospf neighbor</span> chỉ còn <b>R5</b> (Full) và <b>R9</b> (Full) — <b>không có R6 (6.6.6.6)</b>.</li>
    </ul>
  </div>
</div>
<div class="callout" style="margin-top:20px;"><b>Ground truth (dùng để chấm, không đưa vào input):</b> faulty_device = <b>R4</b> · fault_category = <b>OSPF_Error</b> · fault_subcategory = <b>Wrong_Area</b> — Khắc phục: đưa <span class="inline-code">10.46.0.0/30</span> trên R4 về <span class="inline-code">area 0</span>. Sau khi chạy xong, lab được revert và kiểm tra <b>healthy = true</b>.</div>
"""
S1 = slide("01 · KỊCH BẢN THÍ NGHIỆM &amp; LỖI THẬT", "Ca lỗi OSPF-06: R4 cấu hình sai area OSPF", "1 trong 40 ca benchmark — tiêm trực tiếp bằng vtysh lên router R4 thật trong Containerlab", S1_BODY, 2)

# ---------------------------------------------------------------- S2 input
S2_BODY = """
<div class="card" style="padding:20px 28px; margin-bottom:18px;">
  <h3 style="margin-bottom:12px;">Đầu vào chung của cả 6 kiến trúc</h3>
  <div style="display:grid; grid-template-columns:1.15fr 1fr; gap:22px;">
    <div>
      <div style="font-size:19px; color:#93c5fd; font-weight:700; margin-bottom:6px;">1) Alert triệu chứng (nguyên văn)</div>
      <div class="codebox" style="font-size:19.5px;">Incident Alert: H1 (10.1.1.10) cannot reach H2
(10.2.2.20). Note: Backup link R5-R6 is in
scheduled maintenance (down).</div>
    </div>
    <div>
      <div style="font-size:19px; color:#93c5fd; font-weight:700; margin-bottom:6px;">2) Hợp đồng đầu ra: JSON 6 trường bắt buộc</div>
      <div class="codebox" style="font-size:18px; line-height:1.34;">{
  "faulty_device": "&lt;R1..R10&gt;",
  "fault_category": "&lt;5 nhóm lỗi&gt;",
  "fault_subcategory": "&lt;nhãn con&gt;",
  "root_cause_explanation": "&lt;giải thích&gt;",
  "evidence_commands": ["&lt;lệnh đã dùng&gt;"],
  "recommended_fix": "&lt;cách khắc phục&gt;"
}</div>
    </div>
  </div>
</div>
<div style="display:grid; grid-template-columns:1fr 1fr; gap:24px; flex:1; min-height:0;">
  <div class="card green">
    <h3>One-Shot Dump — input tĩnh <span class="badge">0 tool</span></h3>
    <ul class="bullets" style="font-size:22px;">
      <li>Nhận <b>toàn bộ dump 12 node</b> thu sẵn: <b>57.820 ký tự</b> (~<b>26.603 prompt tokens</b>).</li>
      <li><b>1 lần gọi LLM duy nhất</b>, không được gọi tool, phải trả JSON ngay lập tức.</li>
      <li>Tương đương “đọc hết báo cáo” — nhưng không tự điều tra thêm được.</li>
    </ul>
  </div>
  <div class="card">
    <h3>5 kiến trúc Agentic — input động <span class="badge">7 tool đọc, trần 12 tool call</span></h3>
    <div style="font-size:21px; line-height:1.5; color:#d7e3f4;">Nhận <b>alert + 7 tool</b> gọi thật vào Containerlab qua <span class="inline-code">docker exec</span>:</div>
    <div class="codebox" style="font-size:19px; line-height:1.5; margin-top:8px;">tool_ping · tool_traceroute · tool_show_ip_route
tool_show_ip_ospf_neighbor · tool_show_ip_bgp_summary
tool_show_running_config · tool_check_interface_status</div>
  </div>
</div>
<div class="callout" style="margin-top:18px;"><b>Không có ground truth hay đáp án nào được đưa vào input.</b> Mỗi kiến trúc tự quyết định gọi tool nào, bao nhiêu lần, rồi tự tổng hợp JSON 6 trường.</div>
"""
S2 = slide("02 · INPUT CHO AI", "AI nhận gì để chẩn đoán?", "Cùng 1 alert, cùng 7 read-only tool, cùng 1 output contract — khác nhau ở cách tổ chức suy luận", S2_BODY, 3)

# ---------------------------------------------------------------- S3 architectures
def arch_card(num, name, flow, desc, color="#7dd3fc"):
    return f'''<div class="card" style="padding:22px 24px;">
      <div style="display:flex; align-items:center; gap:12px; margin-bottom:10px;">
        <span style="width:38px; height:38px; border-radius:10px; background:rgba(94,234,212,.14); color:{color}; font-weight:800; font-size:20px; display:flex; align-items:center; justify-content:center;">{num}</span>
        <span style="font-size:27px; font-weight:800; color:#f8fafc;">{name}</span>
      </div>
      <div style="font-family:'Cascadia Code','Consolas',monospace; font-size:18.5px; line-height:1.5; color:#7dd3fc; margin-bottom:10px;">{flow}</div>
      <div style="font-size:20.5px; line-height:1.42; color:#cbd9ea;">{desc}</div>
    </div>'''

S3_BODY = f'''
<div style="display:grid; grid-template-columns:repeat(3, 1fr); grid-template-rows:1fr 1fr; gap:20px; flex:1; min-height:0;">
{arch_card("1", "One-Shot Dump", "Full dump 12 node (57.820 ký tự)<br>→ 1 lần gọi LLM → JSON", "Không tool, không vòng lặp. Nếu alert gây nhiễu hoặc dump quá dài, mô hình dễ bám vào chi tiết phụ.")}
{arch_card("2", "Single-Agent ReAct", "Think → Tool → Observe<br>→ … (≤ 12 tool) → JSON", "Một agent duy nhất tự quyết định bước điều tra kế tiếp dựa trên kết quả tool vừa nhận.")}
{arch_card("3", "Multi-Agent V1 (legacy)", "Planner → Investigator (tool)<br>→ Verifier → Planner …", "Nhiều vai trò luân phiên: Planner đặt câu hỏi điều tra, Investigator gọi tool, Verifier phản biện trước khi chốt.")}
{arch_card("4", "Multi-Agent V2 — Evidence Ledger + Verifier", "Planner + Investigator → Sổ bằng chứng E1..En<br>→ Verifier kiểm chứng → APPROVED / sửa", "Mọi quan sát được gắn ID bằng chứng; Verifier đối chiếu sổ bằng chứng với chẩn đoán, có vòng lặp sửa.")}
{arch_card("5", "Multi-Agent V3 — Panel + Judge", "3 chuyên gia song song (mỗi người 4 tool)<br>→ Judge đọc E1..E12 + 3 chẩn đoán → chốt", "Data-plane &amp; Interface · Routing Control-Plane · Policy/ACL. Các chuyên gia không thấy bằng chứng của nhau.")}
{arch_card("6", "Multi-Agent V4 — Relay", "Surveyor (E1–E5) → Mechanism Analyst (E6–E10)<br>→ Red-Team Reviewer → UPHELD / REVISED", "Chuyển giao phân tầng: khảo sát → phân tích cơ chế → phản biện độc lập; không có vòng lặp quay lại Surveyor.")}
</div>
<div class="callout" style="margin-top:16px;"><b>Cùng điều kiện so sánh:</b> 1 ca OSPF-06 · model <span class="inline-code">google/gemini-3.5-flash-lite</span> · cùng 7 tool read-only · trần <b>12 tool call</b> · strict = đúng đồng thời <b>faulty_device</b> và <b>fault_category</b>.</div>
'''
S3 = slide("03 · SÁU KIẾN TRÚC &amp; LUỒNG CHẠY", "Cùng 1 ca lỗi — 6 cách tổ chức suy luận", "Mỗi kiến trúc là một chiến lược điều tra khác nhau trên cùng 12 container thật", S3_BODY, 4)

# ---------------------------------------------------------------- S4 tool trace
def trace_row(label, n, seq, verdict, ok):
    v = f'<span class="pill-ok">✓ {verdict}</span>' if ok else f'<span class="pill-bad">✗ {verdict}</span>'
    return f'<tr><td class="strong" style="font-size:21px;">{label}</td><td class="num" style="text-align:center; font-weight:800; font-size:23px;">{n}</td><td style="font-size:18.5px; line-height:1.42; color:#cbd9ea;">{seq}</td><td>{v}</td></tr>'

S4_BODY = f'''
<table style="margin-top:-6px;">
  <thead><tr><th style="width:250px;">Kiến trúc</th><th style="width:86px; text-align:center;">Tool</th><th>Trình tự tool thực tế đã gọi vào Containerlab (rút gọn)</th><th style="width:245px;">Kết quả strict</th></tr></thead>
  <tbody>
  {trace_row("One-Shot Dump", "0", "Không gọi tool — chỉ đọc dump tĩnh 57.820 ký tự trong 1 prompt duy nhất.", "R5 / Physical_Link", False)}
  {trace_row("Single-Agent", "11", "ping H1→10.2.2.20 · traceroute H1→10.2.2.20 · route R4 · route R6 · config R4 (ospf) · config R4 (all) · config R6 (all) · ospf-nbr R4 · ospf-nbr R6 · config R4 (ospf) · config R6 (ospf)", "R4 / OSPF_Error", True)}
  {trace_row("Multi-Agent V1", "12", "route R1 · R2 · R4 · R6 → iface R6 · H2 → config R6 (all) · R4 (all) → ospf-nbr R4 · R6 → config R4 (ospf) · R6 (ospf). Planner/Investigator trao đổi 8 lượt.", "R4 / OSPF_Error", True)}
  {trace_row("Multi-Agent V2", "8", "traceroute → ospf-nbr R1 · R2 · R4 → ospf-nbr R4 (lặp lại) → ospf-nbr R6 → bgp R4 · R6. Không gọi show_running_config.", "R6 / OSPF_Error", False)}
  {trace_row("Multi-Agent V3 (Panel)", "12", "Song song — path_specialist: ping · traceroute · iface R4 | protocol_specialist: ping · traceroute · bgp R2 · R4 · route R4 | policy_specialist: ping · traceroute · config R6 · R4 → Judge đọc 12 bằng chứng.", "R4 / OSPF_Error", True)}
  {trace_row("Multi-Agent V4 (Relay)", "10", "Surveyor: ping · traceroute · route R4 · config R6 · route R6 → Mechanism Analyst: ospf-nbr R4 · bgp R4 · config R4 (ospf) · ospf-nbr R6 · config R6 (ospf) → Red-Team Reviewer → UPHELD.", "R4 / OSPF_Error", True)}
  </tbody>
</table>
<div style="margin-top:16px; display:grid; grid-template-columns:1.25fr 1fr; gap:18px;">
  <div class="card green" style="padding:16px 22px;">
    <div style="font-size:21px; line-height:1.4; color:#d7e3f4;"><b style="color:#6ee7b7;">Chuỗi bằng chứng thắng của V4 Relay (E1–E10):</b> E2 traceroute tắc tại R4 → E3 route R4 thiếu 10.2.2.0/24 → E8 <span class="inline-code" style="font-size:18px;">R4: network 10.46.0.0/30 area 1</span> đối chiếu E10 <span class="inline-code" style="font-size:18px;">R6: … area 0</span> ⇒ kết luận <b>R4 / OSPF_Error</b>.</div>
  </div>
  <div class="card red" style="padding:16px 22px;">
    <div style="font-size:20.5px; line-height:1.4; color:#d7e3f4;"><b style="color:#fca5a5;">Vì sao V2 sai:</b> chỉ thấy R6 mất OSPF neighbor (E6) rồi kết luận lỗi tại R6, nhưng không hề đọc cấu hình R4 để thấy area bị lệch.</div>
  </div>
</div>
'''
S4 = slide("04 · LUỒNG CHẠY THỰC TẾ — TOOL TRACE", "Các tool đã gọi thật vào Containerlab trên ca OSPF-06", "Trích từ live_6arch_results.json — mỗi dòng là các tool call thật của kiến trúc đó", S4_BODY, 5)

# ---------------------------------------------------------------- S5 pre-clip
S5_BODY = """
<div style="display:grid; grid-template-columns:1.05fr 1fr; gap:28px; flex:1; min-height:0;">
  <div class="card">
    <h3>Trong đoạn demo giao diện thật (app.py đang chạy)</h3>
    <ul class="bullets" style="font-size:24px; line-height:1.5;">
      <li>Mở <b>tab Full40</b>: ma trận 6 hệ × 40 ca × 2 model đã khóa (480 ô).</li>
      <li>Chuyển sang <b>Live Lab Experiment</b>, chọn ca <b>OSPF-06</b>, model <b>Gemini 3.5 Flash-Lite</b>.</li>
      <li>Bấm <b>Inject Fault &amp; Run Live Diagnosis</b>: app tự tiêm lỗi thật vào Containerlab, chạy đủ <b>6 kiến trúc</b> (One-Shot, Single-Agent, V1, V2, V3 Panel, V4 Relay), chấm điểm rồi <b>tự động revert lab</b>.</li>
      <li>Quan sát: trạng thái chạy → Ground Truth → <b>STRICT JOINT PASS/FAIL</b>, Tool calls, Tokens, Latency, Cost, JSON chẩn đoán.</li>
    </ul>
  </div>
  <div class="card green">
    <h3>Vì sao đoạn demo này quan trọng?</h3>
    <ul class="bullets" style="font-size:24px; line-height:1.5;">
      <li>Cho thấy <b>giao diện vận hành thật</b>, không chỉ số liệu trong file.</li>
      <li>Agent gọi tool vào router thật rồi <b>quay lại giao diện</b> kết quả chẩn đoán.</li>
      <li>Đoạn demo là <b>ảnh chụp màn hình thật</b> từ một phiên chạy live: thao tác được dựng lại theo thứ tự, phần chờ ~443 giây hiển thị dưới dạng <b>timelapse có chú thích rõ</b>. Không dựng lại giao diện, không sửa kết quả.</li>
    </ul>
  </div>
</div>
<div class="callout" style="margin-top:20px;"><b>Phạm vi đối chiếu:</b> giao diện app.py chạy live đủ cả <b>6 kiến trúc</b> trên cùng ca OSPF-06; kết quả web được đối chiếu thêm với lượt CLI 6 kiến trúc (slide 07) và benchmark 480 ô (slide 08–09).</div>
"""
S5 = slide("05 · DEMO GIAO DIỆN WEB APP.PY CHẠY LIVE", "Ghi màn hình thật: tiêm lỗi &amp; chẩn đoán trên web", "Tiếp theo là ảnh chụp màn hình thật + timelapse từ app.py đang chạy trên http://localhost:8501", S5_BODY, 6)

# ---------------------------------------------------------------- S6 output
V4_JSON = """{
  "faulty_device": "R4",
  "fault_category": "OSPF_Error",
  "fault_subcategory": "wrong_area",
  "root_cause_explanation": "R4 is configured with link
  10.46.0.0/30 in OSPF area 1, whereas R6 has the same link
  in OSPF area 0 [E4, E8]. This OSPF area mismatch between
  R4 and R6 prevents OSPF adjacency from forming on eth3
  (R4) / eth1 (R6), isolating R6 from the OSPF area 0 core
  [E9]. Consequently, R4 does not receive OSPF routing
  updates from R6 for H2 (10.2.2.0/24).",
  "evidence_commands": [
    "show ip ospf neighbor",
    "show running-config router ospf"
  ],
  "recommended_fix": "Change network 10.46.0.0/30 under router
  ospf on R4 to area 0 to match R6."
}"""

S6_BODY = f'''
<div style="display:grid; grid-template-columns:1.22fr 1fr; gap:24px; flex:1; min-height:0;">
  <div class="card green" style="padding:20px 24px;">
    <h3 style="margin-bottom:8px;">✓ V4 Relay trả về gì — STRICT JOINT: PASS <span class="badge">R4 / OSPF_Error</span></h3>
    <div class="codebox" style="font-size:18px; line-height:1.4; padding:14px 18px; background:rgba(3,14,14,.72);">{V4_JSON.replace("&", "&amp;").replace("<", "&lt;")}</div>
  </div>
  <div style="display:flex; flex-direction:column; gap:16px;">
    <div class="card red" style="padding:16px 22px;">
      <h3 style="margin-bottom:6px;">✗ One-Shot Dump → R5 / Physical_Link</h3>
      <div style="font-size:20.5px; line-height:1.4; color:#d7e3f4;">Trả JSON <b>sai 2 trường lõi</b>: chọn thiết bị R5 và nhóm Physical_Link (bám vào link bảo trì), dù phần giải thích có nhắc tới R4 area 1. <span class="pill-bad">STRICT JOINT: FAIL</span></div>
    </div>
    <div class="card red" style="padding:16px 22px;">
      <h3 style="margin-bottom:6px;">✗ Multi-Agent V2 → R6 / OSPF_Error</h3>
      <div style="font-size:20.5px; line-height:1.4; color:#d7e3f4;">Đúng nhóm OSPF_Error nhưng <b>sai thiết bị</b>: chọn R6 (nơi mất OSPF neighbor) thay vì R4 (nơi cấu hình sai area). <span class="pill-bad">STRICT JOINT: FAIL</span></div>
    </div>
    <div class="card" style="padding:16px 22px;">
      <h3 style="margin-bottom:6px;">✓ 4 / 6 kiến trúc đúng strict</h3>
      <div style="font-size:21px; line-height:1.45; color:#d7e3f4;"><b>Single-Agent</b>, <b>Multi-Agent V1</b>, <b>V3 Panel</b>, <b>V4 Relay</b> đều trả <span class="inline-code" style="font-size:19px;">R4 / OSPF_Error</span>.</div>
    </div>
  </div>
</div>
<div class="callout" style="margin-top:16px;"><b>Output 6 trường giúp chấm tách bạch:</b> đúng thiết bị (Top-1 Device) · đúng nhóm nguyên nhân (Root Cause) · strict = đúng cả hai. <b>Evidence-backed</b> đòi hỏi bằng chứng gắn với thiết bị được chẩn đoán.</div>
'''
S6 = slide("06 · OUTPUT AI TRẢ VỀ", "Kết quả chẩn đoán thực tế trên ca OSPF-06", "JSON do mô hình sinh ra trong lượt chạy live — đối chiếu với ground truth R4 / OSPF_Error / Wrong_Area", S6_BODY, 7)

# ---------------------------------------------------------------- S7 live 6-arch table
def live_row(name, pred, strict, tools, tok, cost, lat, ok):
    s = '<span class="pill-ok">PASS</span>' if ok else '<span class="pill-bad">FAIL</span>'
    return (f'<tr class="{"highlight" if ok and name.startswith("Multi-Agent V4") else ""}">'
            f'<td class="arch" style="font-size:22px;">{name}</td><td style="font-size:21px;">{pred}</td><td>{s}</td>'
            f'<td class="num" style="text-align:center;">{tools}</td><td class="num">{tok}</td><td class="num">{cost}</td><td class="num">{lat}</td></tr>')

S7_BODY = f'''
<table style="margin-top:-4px;">
  <thead><tr><th style="width:310px;">Kiến trúc</th><th style="width:270px;">Dự đoán (thiết bị / nhóm lỗi)</th><th style="width:110px;">Strict</th><th style="width:120px; text-align:center;">Tool calls</th><th style="width:150px;">Total tokens</th><th style="width:170px;">Chi phí (USD)</th><th style="width:150px;">Latency</th></tr></thead>
  <tbody>
    {live_row("One-Shot Dump", "R5 / Physical_Link", "FAIL", "0", "26.981", "$0.00893", "5.51 s", False)}
    {live_row("Single-Agent ReAct", "R4 / OSPF_Error", "PASS", "11", "60.788", "$0.01943", "29.41 s", True)}
    {live_row("Multi-Agent V1", "R4 / OSPF_Error", "PASS", "12", "26.064", "$0.01194", "21.40 s", True)}
    {live_row("Multi-Agent V2", "R6 / OSPF_Error", "FAIL", "8", "32.333", "$0.01252", "24.64 s", False)}
    {live_row("Multi-Agent V3 Panel", "R4 / OSPF_Error", "PASS", "12", "65.450", "$0.02345", "21.46 s", True)}
    {live_row("Multi-Agent V4 Relay", "R4 / OSPF_Error", "PASS", "10", "73.541", "$0.02535", "32.29 s", True)}
  </tbody>
</table>
<div style="display:grid; grid-template-columns:1.35fr 1fr; gap:18px; margin-top:20px;">
  <div class="card green" style="padding:16px 22px;">
    <div style="font-size:21.5px; line-height:1.42; color:#d7e3f4;"><b style="color:#6ee7b7;">Đọc bảng:</b> 4/6 kiến trúc đúng strict. One-Shot rẻ và nhanh nhất (0 tool, 5,51 s, $0,00893) nhưng <b>sai</b>. V4 Relay đúng nhưng tốn 10 tool, 32,29 s và $0,02535. V1 là hệ agentic rẻ nhất trong nhóm đúng ($0,01194).</div>
  </div>
  <div class="card amber" style="padding:16px 22px;">
    <div style="font-size:21px; line-height:1.42; color:#fef3c7;"><b>Đây chỉ là 1 ca (n = 1).</b> Không dùng bảng này để kết luận kiến trúc nào tốt hơn — kết luận thống kê nằm ở benchmark 40 ca.</div>
  </div>
</div>
'''
S7 = slide("07 · TỔNG HỢP CHẠY LIVE — 6 KIẾN TRÚC", "Cùng ca OSPF-06, model Gemini 3.5 Flash-Lite", "Đo thực tế trong run_live_6arch.py — thứ tự chạy: One-Shot → Single → V1 → V2 → V3 → V4", S7_BODY, 8)

# ---------------------------------------------------------------- S8 full40 strict
def b_row(name, g, gp, n, np_, hl=False):
    cls = ' class="highlight"' if hl else ''
    return f'<tr{cls}><td class="arch" style="font-size:22px;">{name}</td><td class="num" style="font-weight:700;">{g}</td><td class="num">{gp}</td><td class="num" style="font-weight:700;">{n}</td><td class="num">{np_}</td></tr>'

S8_BODY = f'''
<div style="display:grid; grid-template-columns:1.12fr 1fr; gap:24px; flex:1; min-height:0;">
  <div class="card" style="padding:20px 24px;">
    <h3>Strict Joint / 40 ca — đủ 480 ô</h3>
    <table>
      <thead><tr><th style="width:290px;">Kiến trúc</th><th>Gemini 3.5 Flash-Lite</th><th>%</th><th>GPT-5.4 Nano</th><th>%</th></tr></thead>
      <tbody>
        {b_row("One-Shot Dump", "21 / 40", "52,5%", "13 / 40", "32,5%")}
        {b_row("Single-Agent ReAct", "19 / 40", "47,5%", "6 / 40", "15,0%")}
        {b_row("Multi-Agent V1", "17 / 40", "42,5%", "10 / 40", "25,0%")}
        {b_row("Multi-Agent V2", "16 / 40", "40,0%", "5 / 40", "12,5%")}
        {b_row("Multi-Agent V3 Panel", "24 / 40", "60,0%", "7 / 40", "17,5%")}
        {b_row("Multi-Agent V4 Relay", "28 / 40", "70,0%", "14 / 40", "35,0%", True)}
      </tbody>
    </table>
    <div style="font-size:19.5px; color:#9db2cc; margin-top:12px; line-height:1.4;">40 ca × 2 model × 6 hệ = 480 dòng đã khóa · 0 lỗi ghi nhận · 0 abstention · 0 trùng lặp. Strict = đúng đồng thời thiết bị và nhóm nguyên nhân.</div>
  </div>
  <div style="display:flex; flex-direction:column; gap:14px;">
    <div class="card green" style="padding:16px 22px;">
      <h3 style="margin-bottom:8px;">V4 so với Single-Agent (ghép cặp cùng ca)</h3>
      <div style="font-size:21.5px; line-height:1.46; color:#d7e3f4;">
        Gemini: <b>+22,5 điểm %</b> (KTC Newcombe 95%: +1,0 → +41,3) · McNemar chính xác hai phía <b>p thô = 0,0352</b>.<br>
        Nano: <b>+20,0 điểm %</b> (KTC 95%: +0,9 → +37,4) · <b>p thô = 0,0574</b>.
      </div>
    </div>
    <div class="card red" style="padding:16px 22px;">
      <h3 style="margin-bottom:8px;">Sau hiệu chỉnh đa kiểm định: 0 / 10 so sánh sống sót</h3>
      <div style="font-size:21px; line-height:1.46; color:#d7e3f4;">p Holm = <b>0,3516</b> (Gemini) và <b>0,4590</b> (Nano). Vì vậy đây là <b>tín hiệu khám phá</b>, không phải bằng chứng xác nhận và không suy luận nhân quả.</div>
    </div>
    <div class="card amber" style="padding:14px 22px;">
      <div style="font-size:19.5px; line-height:1.42; color:#fef3c7;">Phạm vi dữ liệu: chỉ 11/20 ca extension chưa từng xuất hiện ở final20 ⇒ <b>không phải holdout mù</b>. Đây là bức tranh độ phủ 40 ca, một lượt chạy ghi nhận mỗi ô.</div>
    </div>
  </div>
</div>
'''
S8 = slide("08 · BENCHMARK FULL40 · 480 Ô ĐÃ KHÓA", "Strict Joint: 40 ca × 2 model × 6 kiến trúc", "Nguồn: full40_six_systems_v1.jsonl (SHA-256 88a978b7…ba0811f8) — đọc tĩnh từ artifact, không chạy lại model trong video", S8_BODY, 9)

# ---------------------------------------------------------------- S9 resources + audit
def r_row(name, tok, cost, lat, tool):
    return f'<tr><td class="arch" style="font-size:21px;">{name}</td><td class="num">{tok}</td><td class="num">{cost}</td><td class="num">{lat}</td><td class="num" style="text-align:center;">{tool}</td></tr>'

S9_BODY = f'''
<div style="display:grid; grid-template-columns:1fr 1fr; gap:24px;">
  <div class="card" style="padding:18px 22px;">
    <h3 style="margin-bottom:6px;">Gemini 3.5 Flash-Lite — trung bình mỗi lượt</h3>
    <table>
      <thead><tr><th style="width:240px;">Kiến trúc</th><th>Token</th><th>Chi phí</th><th>Latency</th><th style="text-align:center;">Tool</th></tr></thead>
      <tbody>
        {r_row("One-Shot Dump", "27.145", "$0.00860", "1,5 s", "0,0")}
        {r_row("Single-Agent", "58.283", "$0.01848", "30,1 s", "9,4")}
        {r_row("Multi-Agent V1", "24.341", "$0.01033", "24,9 s", "10,1")}
        {r_row("Multi-Agent V2", "45.893", "$0.01693", "28,5 s", "8,8")}
        {r_row("Multi-Agent V3", "49.542", "$0.01861", "21,3 s", "12,0")}
        {r_row("Multi-Agent V4", "57.558", "$0.02032", "29,7 s", "7,9")}
      </tbody>
    </table>
  </div>
  <div class="card" style="padding:18px 22px;">
    <h3 style="margin-bottom:6px;">GPT-5.4 Nano — trung bình mỗi lượt</h3>
    <table>
      <thead><tr><th style="width:240px;">Kiến trúc</th><th>Token</th><th>Chi phí</th><th>Latency</th><th style="text-align:center;">Tool</th></tr></thead>
      <tbody>
        {r_row("One-Shot Dump", "23.234", "$0.00492", "3,3 s", "0,0")}
        {r_row("Single-Agent", "28.542", "$0.00654", "32,5 s", "11,8")}
        {r_row("Multi-Agent V1", "27.472", "$0.00866", "48,4 s", "12,0")}
        {r_row("Multi-Agent V2", "83.645", "$0.02132", "42,6 s", "10,7")}
        {r_row("Multi-Agent V3", "42.055", "$0.01191", "24,6 s", "12,0")}
        {r_row("Multi-Agent V4", "48.286", "$0.01202", "36,8 s", "11,3")}
      </tbody>
    </table>
  </div>
</div>
<div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; margin-top:16px;">
  <div class="card green" style="padding:13px 20px;"><div style="font-size:19.5px; line-height:1.4; color:#d7e3f4;"><b style="color:#6ee7b7;">Chi phí V4 so Single:</b> Gemini ×1,10 chi phí, ×0,99 token, ×0,99 latency; Nano ×1,84 chi phí, ×1,69 token, ×1,13 latency.</div></div>
  <div class="card amber" style="padding:13px 20px;"><div style="font-size:19.5px; line-height:1.4; color:#fef3c7;"><b>V2 trên Nano:</b> ×2,93 token và ×3,26 chi phí so Single, nhưng strict chỉ 5/40 so với 6/40 của Single.</div></div>
  <div class="card red" style="padding:13px 20px;"><div style="font-size:19px; line-height:1.38; color:#fee2e2;"><b>Kiểm toán 480 ca sai (300):</b> budget exhausted 220 · repeated call 91 · GT device chưa gọi 48 · static mismatch 46 · verifier chấp nhận sai 36 · early stop 34 · API/parse 0. 4 trường ngữ nghĩa chưa chấm.</div></div>
</div>
'''
S9 = slide("09 · TÀI NGUYÊN &amp; KIỂM TOÁN ĐẦU RA", "Token, chi phí, độ trễ — và những tín hiệu thất bại", "Chi phí là ước tính từ usage metadata, không phải hóa đơn; chưa gồm công sức tạo dump One-Shot", S9_BODY, 10)

# ---------------------------------------------------------------- S10 closing
S10_BODY = """
<div style="display:grid; grid-template-columns:1fr 1fr; gap:24px; flex:1; min-height:0;">
  <div class="card green">
    <h3>Đã minh chứng bằng chạy live thật</h3>
    <ul class="bullets" style="font-size:23px; line-height:1.46;">
      <li>12 container Containerlab thật; baseline ping thông trước khi tiêm.</li>
      <li>Tiêm lỗi OSPF-06 thật (R4 area 1 thay vì area 0); ping rớt 100%.</li>
      <li>6 kiến trúc gọi tool thật vào router và trả JSON; đạt 4/6 strict (CLI) và 3/6 strict (lượt web live) với R4 / OSPF_Error.</li>
      <li>Giao diện app.py chạy live, chấm điểm và tự revert lab về trạng thái khỏe mạnh (healthy = true).</li>
    </ul>
  </div>
  <div class="card red">
    <h3>Điều không được suy rộng (trung thực khoa học)</h3>
    <ul class="bullets" style="font-size:23px; line-height:1.46;">
      <li>Một ca OSPF-06 chỉ để minh họa — không đủ kết luận thống kê.</li>
      <li>Benchmark full40 là 480 ô đã khóa trước đó, video chỉ đọc lại để đối chiếu.</li>
      <li>0/10 so sánh sống sót sau hiệu chỉnh Holm/Bonferroni ⇒ tín hiệu khám phá, không nhân quả.</li>
      <li>Chỉ 2 trường lõi được chấm strict; 4 trường ngữ nghĩa (giải thích, evidence, fix) chưa chấm nội dung.</li>
    </ul>
  </div>
</div>
<div class="card" style="margin-top:18px; padding:16px 24px;">
  <div style="font-size:20px; line-height:1.45; color:#cbd9ea;"><b style="color:#7dd3fc;">Nguồn dữ liệu:</b> <span class="inline-code" style="font-size:18px;">live_demo_v2/work/live_6arch_results.json</span> · <span class="inline-code" style="font-size:18px;">live_6arch_terminal.log</span> · <span class="inline-code" style="font-size:18px;">work/shots/*.png + work/frames/*.jpg</span> (ảnh chụp màn hình thật từ app.py) · <span class="inline-code" style="font-size:18px;">results/arch_compare/full40_six_systems_v1.jsonl</span> (480 dòng, SHA-256 88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8). Raw canonical không bị sửa.</div>
</div>
"""
S10 = slide("KẾT LUẬN &amp; PHẠM VI", "Điều minh chứng được — và điều không", "", S10_BODY, 11)

SLIDES = [
    ("S0", S0, 8.0),
    ("S1", S1, 22.0),
    ("S2", S2, 20.0),
    ("S3", S3, 20.0),
    ("S4", S4, 22.0),
    ("S5", S5, 12.0),
    ("S6", S6, 18.0),
    ("S7", S7, 20.0),
    ("S8", S8, 22.0),
    ("S9", S9, 22.0),
    ("S10", S10, 14.0),
]

def main():
    meta = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=EDGE)
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        for sid, html, dur in SLIDES:
            page.set_content(f"<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><style>{BASE_CSS}</style></head><body>{html}</body></html>", wait_until="load")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(350)
            overflow = page.evaluate("""() => { const s=document.querySelector('.slide'); const f=s.querySelector('.footer'); const r=document.querySelectorAll('.slide > *'); let maxB=0; r.forEach(e=>{ if(e.classList.contains('footer')) return; const b=e.getBoundingClientRect().bottom; if(b>maxB) maxB=b; }); const fb=f.getBoundingClientRect().top; return {maxBottom: Math.round(maxB), footerTop: Math.round(fb), scrollH: document.body.scrollHeight}; }""")
            print(sid, "overflow-check:", overflow, flush=True)
            out = OUT / f"{sid}.png"
            page.screenshot(path=str(out), full_page=False)
            meta.append({"id": sid, "file": str(out), "duration_s": dur})
        browser.close()
    (OUT / "slides_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE", len(meta), "slides ->", OUT)

if __name__ == "__main__":
    main()
