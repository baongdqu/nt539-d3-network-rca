import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.analyze_and_plot import (
    MODEL_LABELS,
    VERIFIER_APPROVED_FIRST,
    VERIFIER_NOT_VERIFIED,
    VERIFIER_RETRIED,
)
from src.config import PROJECT_ROOT, RESULTS_DIR


def _esc(val) -> str:
    return html.escape(str(val))


def _load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _render_table(headers: list[str], rows: list[list[str]]) -> str:
    ths = "".join(f"<th>{_esc(h)}</th>" for h in headers)
    trs = []
    for row in rows:
        tds = "".join(f"<td>{cell}</td>" for cell in row)
        trs.append(f"<tr>{tds}</tr>")
    return f"<table><tr>{ths}</tr>{''.join(trs)}</table>"


def _extract_case_studies(jsonl_path: Path) -> tuple[str, str]:
    if not jsonl_path.exists():
        return "<p>Chưa có dữ liệu log.</p>", "<p>Chưa có dữ liệu log.</p>"
    rows = [json.loads(l) for l in jsonl_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    latest = {(r["case_id"], r["system"], r["model"]): r for r in rows}

    # Find Case Study A: multi_agent passed with fewer tokens than single_agent (or passed cleanly with dialogue_log)
    case_a_html = ""
    for (cid, sys_name, mod), r in latest.items():
        if sys_name == "multi_agent" and r.get("strict_joint_correct") and r.get("dialogue_log"):
            sa = latest.get((cid, "single_agent", mod))
            if sa and (not sa.get("strict_joint_correct") or r["total_tokens"] < sa["total_tokens"]):
                d_lines = []
                for entry in r["dialogue_log"][:6]:
                    role = entry.get("role", "")
                    txt = entry.get("content") or entry.get("reason") or ""
                    if isinstance(txt, dict):
                        txt = f"{txt.get('faulty_device', '?')} / {txt.get('fault_category', '?')} — {txt.get('root_cause_explanation', '')}"
                    d_lines.append(f"<li><strong>{_esc(role)}:</strong> {_esc(str(txt)[:240])}</li>")
                sa_info = f"Single-Agent: {'PASS' if sa['strict_joint_correct'] else 'FAIL'} ({sa['total_tokens']:,} tokens, {sa['tool_calls_count']} tools)"
                case_a_html = (
                    f"<div class='callout'><strong>Case Study A — {_esc(cid)} ({_esc(mod)}): Multi-Agent thành công nhờ nén ngữ cảnh</strong><br>"
                    f"<ul><li><strong>So sánh:</strong> Multi-Agent PASS ({r['total_tokens']:,} tokens, {r['tool_calls_count']} tools) vs {sa_info}.</li>"
                    f"{''.join(d_lines)}</ul></div>"
                )
                break

    # Find Case Study B: multi_agent or single_agent failure (Coordination_Failure / Infinite_Loop / Context_Bloat)
    case_b_html = ""
    for (cid, sys_name, mod), r in latest.items():
        if sys_name == "multi_agent" and not r.get("strict_joint_correct") and r.get("failure_modes"):
            pred = r.get("prediction") or {}
            fm = ", ".join(r.get("failure_modes") or [])
            d_lines = []
            for entry in (r.get("dialogue_log") or [])[:5]:
                role = entry.get("role", "")
                txt = entry.get("content") or entry.get("reason") or ""
                if isinstance(txt, dict):
                    txt = f"{txt.get('faulty_device', '?')} / {txt.get('fault_category', '?')} — {txt.get('root_cause_explanation', '')}"
                d_lines.append(f"<li><strong>{_esc(role)}:</strong> {_esc(str(txt)[:220])}</li>")
            case_b_html = (
                f"<div class='callout-warn'><strong>Case Study B — {_esc(cid)} ({_esc(mod)}): Phân tích lỗi ({_esc(fm)})</strong><br>"
                f"<ul><li><strong>Ground Truth:</strong> <code>{_esc(r['gt_device'])}</code> / <code>{_esc(r['category'])}</code> &rarr; "
                f"<strong>Dự đoán:</strong> <code>{_esc(pred.get('faulty_device', '?'))}</code> / <code>{_esc(pred.get('fault_category', '?'))}</code> "
                f"({r['total_tokens']:,} tokens, {r['tool_calls_count']} tools, {r['verifier_rounds']} vòng Verifier).</li>"
                f"{''.join(d_lines)}</ul></div>"
            )
            break

    return case_a_html or "<p>Chưa có ca minh họa A.</p>", case_b_html or "<p>Chưa có ca minh họa B.</p>"


def build_report() -> None:
    summary = _load_json(RESULTS_DIR / "summary_stats.json", [])
    mcnemar = _load_json(RESULTS_DIR / "mcnemar_stats.json", [])
    ver_imp = _load_json(RESULTS_DIR / "verifier_impact.json", [])
    jsonl_path = RESULTS_DIR / "benchmark_runs.jsonl"

    overall_rows = [
        [
            f"<code>{_esc(r['model_label'])}</code>",
            _esc(r["system_label"]),
            str(r["n"]),
            f"{r['top1_device_pct']}%",
            f"{r['root_cause_pct']}%",
            f"<strong>{r['strict_joint_pct']}%</strong>",
            f"{r.get('evidence_backed_pct', r['strict_joint_pct'])}%",
            f"{int(r['avg_tokens']):,}",
            f"${r.get('avg_cost_usd', 0):.5f}",
            f"{r['avg_latency_s']}s",
            f"{r['avg_tools']}",
        ]
        for r in summary
    ]
    overall_table = _render_table(
        ["Model", "Kiến trúc", "N", "Top-1 Dev", "Root Cause", "Strict Joint", "Evidence-Backed", "Avg Tokens", "Avg Cost", "Latency", "Tools"],
        overall_rows,
    ) if overall_rows else "<p>Chưa có dữ liệu.</p>"

    mcn_rows = [
        [f"<code>{_esc(r['model'])}</code>", str(r["both_pass"]), str(r["multi_wins"]), str(r["single_wins"]), str(r["both_fail"]), str(r["mcnemar_p"])]
        for r in mcnemar
    ]
    mcn_table = _render_table(
        ["Model", "Cả hai Đúng", "Multi Thắng", "Single Thắng", "Cả hai Sai", "McNemar p-value"],
        mcn_rows,
    ) if mcn_rows else "<p>Chưa có dữ liệu McNemar.</p>"

    ver_rows = [
        [f"<code>{_esc(r['model_label'])}</code>", _esc(r["vr_bucket"]), str(r["n"]), f"{r['strict_joint_pct']}%", f"{int(r['avg_tokens']):,}", f"{r['avg_latency_s']}s"]
        for r in ver_imp
    ]
    ver_table = _render_table(
        ["Model", "Trạng thái Verifier thực tế", "Số ca", "Strict Joint (%)", "Avg Tokens", "Avg Latency"],
        ver_rows,
    ) if ver_rows else "<p>Chưa có dữ liệu Verifier Impact.</p>"

    total_multi = sum(int(r["n"]) for r in ver_imp)
    not_verified = sum(int(r["n"]) for r in ver_imp if r["vr_bucket"] == VERIFIER_NOT_VERIFIED)
    approved_first = sum(int(r["n"]) for r in ver_imp if r["vr_bucket"] == VERIFIER_APPROVED_FIRST)
    retried = sum(int(r["n"]) for r in ver_imp if r["vr_bucket"] == VERIFIER_RETRIED)
    verified = total_multi - not_verified
    coverage_pct = round(100.0 * verified / total_multi, 1) if total_multi else 0.0
    if ver_imp:
        ver_note = (
            '<div class="callout"><strong>Cách đọc bảng Verifier:</strong> '
            '<code>Not Verified (vr=0)</code> là các lượt Planner chưa kịp <code>FINALIZE</code> '
            'trước khi hết ngân sách tool/lượt, phải đi thẳng <code>FORCE_FINAL</code> rồi kết thúc; '
            '<strong>không được xem là đã được Verifier duyệt</strong>. '
            f'Trong {total_multi} lượt Multi-Agent, chỉ <strong>{verified}/{total_multi} ({coverage_pct}%)</strong> '
            f'thực sự đến Verifier: {approved_first} lượt được duyệt ngay vòng 1, '
            f'{retried} lượt bị bác bỏ/lặp lại, và {not_verified} lượt không có Verifier. '
            'Các ca đến được Verifier có độ chính xác cao hơn, nhưng đây là thống kê mô tả kèm '
            '<em>selection bias</em> (ca dễ hoặc Planner kết luận sớm mới kịp đến Verifier), '
            'không phải bằng chứng nhân quả rằng Verifier làm tăng độ chính xác.'
            '</div>'
        )
    else:
        ver_note = ""

    # Per-category breakdown directly from jsonl
    cat_table = "<p>Chưa có dữ liệu theo nhóm lỗi.</p>"
    if jsonl_path.exists():
        import pandas as pd
        rows = [json.loads(l) for l in jsonl_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        latest = list({(r["case_id"], r["system"], r["model"]): r for r in rows}.values())
        df = pd.DataFrame(latest)
        if not df.empty:
            piv = df.groupby(["model", "category", "system"])["strict_joint_correct"].mean().mul(100).round(1).unstack(fill_value=0).reset_index()
            c_rows = []
            for _, row in piv.iterrows():
                c_rows.append([
                    f"<code>{_esc(MODEL_LABELS.get(row['model'], row['model']))}</code>",
                    f"<code>{_esc(row['category'])}</code>",
                    f"{row.get('oneshot', 0.0):.1f}%",
                    f"{row.get('single_agent', 0.0):.1f}%",
                    f"{row.get('multi_agent', 0.0):.1f}%",
                ])
            cat_table = _render_table(["Model", "Nhóm sự cố", "One-Shot (%)", "Single-Agent (%)", "Multi-Agent (%)"], c_rows)

    case_a_html, case_b_html = _extract_case_studies(jsonl_path)

    report_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>BÁO CÁO ĐỒ ÁN CUỐI KỲ NT539.R11 - ĐỀ TÀI D3</title>
<style>
  @page {{ size: A4 portrait; margin: 15mm 14mm 15mm 14mm; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; font-size: 10.2pt; line-height: 1.54; color: #1e293b; max-width: 820px; margin: 0 auto; padding: 24px; background: #fff; }}
  h1, h2, h3 {{ color: #1e3a8a; }}
  h1 {{ font-size: 15.5pt; text-align: center; border-bottom: 2.5px solid #1e3a8a; padding-bottom: 10px; }}
  h2 {{ font-size: 12pt; border-bottom: 1.2px solid #cbd5e1; padding-bottom: 4px; margin-top: 22px; page-break-after: avoid; }}
  h3 {{ font-size: 10.6pt; margin-top: 14px; page-break-after: avoid; }}
  p {{ text-align: justify; margin: 6px 0; }}
  .meta {{ background: #f1f5f9; border-left: 4px solid #2563eb; padding: 10px 14px; margin-bottom: 16px; font-size: 9.5pt; }}
  table {{ width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 8.8pt; page-break-inside: avoid; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 5px 7px; text-align: left; vertical-align: top; }}
  th {{ background: #f8fafc; font-weight: 700; color: #0f172a; }}
  .figure {{ text-align: center; margin: 14px 0; page-break-inside: avoid; }}
  .figure img {{ max-width: 96%; border: 1px solid #e2e8f0; border-radius: 4px; }}
  .caption {{ font-size: 8.7pt; color: #475569; margin-top: 4px; font-style: italic; }}
  code {{ background: #f1f5f9; padding: 1px 4px; border-radius: 3px; font-family: Consolas, monospace; font-size: 8.6pt; }}
  .callout {{ background: #f0fdf4; border-left: 4px solid #16a34a; padding: 9px 12px; margin: 10px 0; font-size: 9.3pt; page-break-inside: avoid; }}
  .callout-warn {{ background: #fffbeb; border-left: 4px solid #d97706; padding: 9px 12px; margin: 10px 0; font-size: 9.3pt; page-break-inside: avoid; }}
</style>
</head>
<body>

<div style="text-align:center; font-weight:700; color:#1e3a8a; font-size:9.8pt; text-transform:uppercase;">
  Trường Đại học Công nghệ Thông tin (UIT) – ĐHQG-HCM · Khoa Mạng máy tính & Truyền thông
</div>
<h1>BÁO CÁO ĐỒ ÁN CUỐI KỲ MÔN NT539.R11<br>AI ỨNG DỤNG TRONG MẠNG VÀ TRUYỀN THÔNG</h1>

<div class="meta">
  <strong>Đề tài D3:</strong> Nghiên cứu, đánh giá so sánh kiến trúc Single-Agent và Multi-Agent trong tác vụ tự động chẩn đoán và định vị sự cố mạng (Network Root Cause Analysis - RCA)<br>
  <strong>Nhóm thực hiện:</strong> Nhóm 15 — Nguyễn Duy Quốc Bảo (23520119) & Huỳnh Vũ Khánh Hưng (24520592)<br>
  <strong>Môi trường thực nghiệm:</strong> WSL2 Ubuntu 24.04 + Containerlab v0.83.0 + FRRouting 10.3.1 (6 Router, 2 Host)<br>
  <strong>Cấu hình thực nghiệm:</strong> Ngân sách công bằng <code>MAX_TOOL_CALLS = 12</code>, bộ 40 kịch bản sạch không rò rỉ đáp án
</div>

<h2>Tóm tắt (Abstract)</h2>
<p>
  Đồ án thực hiện đánh giá đối chứng công bằng giữa ba kiến trúc suy luận dựa trên Mô hình Ngôn ngữ Lớn (LLM) cho bài toán định vị nguyên nhân gốc rễ sự cố mạng (Network RCA): <strong>(1) One-Shot Full Dump</strong> (baseline tĩnh không dùng tool), <strong>(2) Single-Agent ReAct</strong>, và <strong>(3) Multi-Agent LangGraph</strong> phân vai (Planner – Investigator – Verifier). Toàn bộ thực nghiệm được vận hành trên môi trường lab ảo hóa Containerlab gồm 6 router FRRouting chạy OSPF nội vùng, eBGP liên vùng và bộ lọc gói iptables, với bộ 40 kịch bản gieo lỗi có kiểm soát thuộc 5 nhóm sự cố kinh điển. Nghiên cứu đo lường đồng thời độ chính xác định vị, chi phí token/USD, độ trễ, kiểm định cặp McNemar, mức độ thực sự được kiểm chứng bởi Verifier và các dạng lỗi đặc trưng.
</p>

<h2>1. Định nghĩa bài toán và Động lực thực hiện</h2>
<p>
  Trong vận hành mạng doanh nghiệp và trung tâm dữ liệu (NetOps), thời gian trung bình xử lý sự cố (MTTR) phụ thuộc lớn vào kỹ năng của kỹ sư trực khi phải thực thi tuần tự nhiều lệnh CLI (<code>ping</code>, <code>traceroute</code>, <code>show ip route</code>, <code>show ip ospf neighbor</code>, <code>show ip bgp summary</code>, kiểm tra ACL/interface) trên nhiều thiết bị. Câu hỏi khoa học cốt lõi của đề tài <strong>D3</strong> là: <em>Với cùng một mô hình nền tảng, cùng môi trường lab và cùng bộ công cụ CLI, kiến trúc Multi-Agent phân vai có thực sự vượt trội hơn Single-Agent ReAct hay chỉ làm tăng chi phí giao tiếp và độ trễ?</em>
</p>
<ul>
  <li><strong>Giả thuyết 1 (Context Compression):</strong> Single-Agent cộng dồn toàn bộ output CLI thô vào một cửa sổ ngữ cảnh duy nhất, dễ gặp <em>Context Bloat</em>. Multi-Agent tách riêng <em>Investigator</em> để lọc và nén dữ liệu trước khi gửi về <em>Planner</em>.</li>
  <li><strong>Giả thuyết 2 (Verification Trade-off):</strong> Cơ chế kiểm tra chéo của <em>Verifier</em> giúp hạn chế kết luận vội, nhưng có thể tạo <em>Coordination Failure</em> và chi phí lặp vòng nếu phối hợp giữa các vai không ăn khớp.</li>
</ul>

<h2>2. Thiết kế Môi trường Lab và Bộ Benchmark 40 Kịch bản</h2>
<h3>2.1. Topology mạng 6 Router 2 AS (Containerlab + FRRouting)</h3>
<p>
  Môi trường lab <code>nt539-d3-lab</code> triển khai trên Containerlab với image tùy biến <code>nt539-frr:10.3.1</code> (FRRouting 10.3.1 tích hợp <code>iptables</code> và <code>tc netem</code>) cho 6 router <code>R1–R6</code>, kết nối 2 host thực <code>H1</code> (<code>10.1.1.10/24</code>, Alpine) và <code>H2</code> (<code>10.2.2.20/24</code>, Nginx HTTP Server cổng 80). Cấu hình eBGP quảng bá prefix biên sạch, tránh mutual redistribution feedback để đường đi chính luôn ổn định 5 chặng (<code>H1 → R1 → R2 → R4 → R6 → H2</code>).
</p>
<div class="figure">
  <svg width="680" height="205" viewBox="0 0 680 205" xmlns="http://www.w3.org/2000/svg" style="border:1px solid #e2e8f0; border-radius:6px; background:#f8fafc;">
    <rect x="14" y="18" width="295" height="168" rx="8" fill="#eff6ff" stroke="#93c5fd" stroke-dasharray="4"/>
    <text x="26" y="36" font-size="11" font-weight="bold" fill="#1e40af">AS 65001 (Site A · OSPF Area 0)</text>
    <rect x="370" y="18" width="295" height="168" rx="8" fill="#f0fdf4" stroke="#86efac" stroke-dasharray="4"/>
    <text x="382" y="36" font-size="11" font-weight="bold" fill="#166534">AS 65002 (Site B · OSPF Area 0)</text>
    <line x1="65" y1="102" x2="115" y2="102" stroke="#475569" stroke-width="2"/>
    <line x1="155" y1="102" x2="225" y2="66" stroke="#2563eb" stroke-width="2.5"/>
    <line x1="155" y1="102" x2="225" y2="142" stroke="#94a3b8" stroke-width="2" stroke-dasharray="3"/>
    <line x1="250" y1="82" x2="250" y2="125" stroke="#64748b" stroke-width="1.5"/>
    <line x1="275" y1="66" x2="405" y2="66" stroke="#dc2626" stroke-width="2.5"/>
    <line x1="275" y1="142" x2="405" y2="142" stroke="#f97316" stroke-width="2" stroke-dasharray="4"/>
    <line x1="430" y1="82" x2="430" y2="125" stroke="#64748b" stroke-width="1.5"/>
    <line x1="455" y1="66" x2="525" y2="102" stroke="#16a34a" stroke-width="2.5"/>
    <line x1="455" y1="142" x2="525" y2="102" stroke="#94a3b8" stroke-width="2" stroke-dasharray="3"/>
    <line x1="565" y1="102" x2="615" y2="102" stroke="#475569" stroke-width="2"/>
    <text x="315" y="58" font-size="10" fill="#dc2626" font-weight="bold">eBGP Primary</text>
    <text x="315" y="159" font-size="10" fill="#c2410c">eBGP Backup</text>
    <circle cx="45" cy="102" r="18" fill="#334155"/><text x="35" y="106" fill="#fff" font-size="11" font-weight="bold">H1</text>
    <circle cx="135" cy="102" r="20" fill="#1d4ed8"/><text x="125" y="106" fill="#fff" font-size="11" font-weight="bold">R1</text>
    <circle cx="250" cy="66" r="20" fill="#1d4ed8"/><text x="240" y="70" fill="#fff" font-size="11" font-weight="bold">R2</text>
    <circle cx="250" cy="142" r="20" fill="#64748b"/><text x="240" y="146" fill="#fff" font-size="11" font-weight="bold">R3</text>
    <circle cx="430" cy="66" r="20" fill="#15803d"/><text x="420" y="70" fill="#fff" font-size="11" font-weight="bold">R4</text>
    <circle cx="430" cy="142" r="20" fill="#64748b"/><text x="420" y="146" fill="#fff" font-size="11" font-weight="bold">R5</text>
    <circle cx="545" cy="102" r="20" fill="#15803d"/><text x="535" y="106" fill="#fff" font-size="11" font-weight="bold">R6</text>
    <circle cx="635" cy="102" r="18" fill="#334155"/><text x="625" y="106" fill="#fff" font-size="11" font-weight="bold">H2</text>
  </svg>
  <div class="caption">Hình 1: Sơ đồ Topology 6 Router (R1–R6) và 2 Host (H1, H2) trên Containerlab.</div>
</div>

<h3>2.2. Bộ 7 công cụ CLI chỉ đọc & 40 kịch bản gieo lỗi sạch</h3>
<p>
  Cả hai kiến trúc Agent dùng chung 7 hàm Python wrapper thực thi <code>docker exec</code>/<code>vtysh</code>: <code>tool_ping</code>, <code>tool_traceroute</code>, <code>tool_show_ip_route</code>, <code>tool_show_ip_ospf_neighbor</code>, <code>tool_show_ip_bgp_summary</code>, <code>tool_show_running_config</code>, và <code>tool_check_interface_status</code>.
</p>
<table>
  <tr><th>Nhóm sự cố</th><th>Mã ca</th><th>Số ca</th><th>Kịch bản gieo lỗi tự động (Ground Truth JSON)</th></tr>
  <tr><td><code>Physical_Link</code></td><td>PHY-01..08</td><td>8</td><td>Interface link down, suy hao gói 60–70% bằng <code>tc netem loss</code></td></tr>
  <tr><td><code>OSPF_Error</code></td><td>OSPF-01..08</td><td>8</td><td>Thiếu <code>network</code>, <code>passive-interface</code>, lệch MTU (EXSTART), sai area, lệch timer, thiếu <code>redistribute bgp</code></td></tr>
  <tr><td><code>BGP_Error</code></td><td>BGP-01..08</td><td>8</td><td>Sai <code>remote-as</code>, neighbor shutdown, chặn TCP/179, thiếu network quảng bá, sai neighbor IP</td></tr>
  <tr><td><code>ACL_Error</code></td><td>ACL-01..08</td><td>8</td><td><code>iptables FORWARD DROP</code> chặn ICMP/HTTP/host, bao gồm 2 ca <strong>Rule Shadowing</strong> (ACL-03, ACL-04)</td></tr>
  <tr><td><code>Interface_IP_Error</code></td><td>IFACE-01..08</td><td>8</td><td>Cấu hình sai IP, trùng IP (Duplicate IP), sai subnet mask (<code>/32</code>), <code>shutdown</code> trong FRR</td></tr>
</table>

<h2>3. Thiết kế 3 Kiến trúc Thực nghiệm (LangGraph State Graph)</h2>
<div class="figure">
  <svg width="680" height="150" viewBox="0 0 680 150" xmlns="http://www.w3.org/2000/svg" style="border:1px solid #e2e8f0; border-radius:6px; background:#f8fafc;">
    <rect x="16" y="15" width="290" height="120" rx="6" fill="#fff" stroke="#94a3b8"/>
    <text x="28" y="34" font-size="11" font-weight="bold" fill="#334155">Single-Agent (ReAct Loop)</text>
    <rect x="35" y="58" width="95" height="36" rx="5" fill="#e2e8f0" stroke="#475569"/><text x="53" y="80" font-size="10.5" font-weight="bold">Agent Node</text>
    <rect x="180" y="58" width="95" height="36" rx="5" fill="#dbeafe" stroke="#2563eb"/><text x="198" y="80" font-size="10.5" font-weight="bold">Tools (7 CLI)</text>
    <line x1="130" y1="68" x2="180" y2="68" stroke="#334155" stroke-width="1.8"/>
    <line x1="180" y1="84" x2="130" y2="84" stroke="#2563eb" stroke-width="1.8"/>
    <text x="28" y="120" font-size="9.5" fill="#475569">Cộng dồn output thô · Trần 12 tool calls</text>

    <rect x="330" y="15" width="334" height="120" rx="6" fill="#fff" stroke="#2563eb"/>
    <text x="342" y="34" font-size="11" font-weight="bold" fill="#1e40af">Multi-Agent (Planner · Investigator · Verifier)</text>
    <rect x="344" y="58" width="84" height="36" rx="5" fill="#dbeafe" stroke="#1d4ed8"/><text x="364" y="80" font-size="10" font-weight="bold">Planner</text>
    <rect x="454" y="58" width="92" height="36" rx="5" fill="#dcfce7" stroke="#16a34a"/><text x="467" y="80" font-size="10" font-weight="bold">Investigator</text>
    <rect x="572" y="58" width="78" height="36" rx="5" fill="#fef3c7" stroke="#d97706"/><text x="589" y="80" font-size="10" font-weight="bold">Verifier</text>
    <line x1="428" y1="76" x2="454" y2="76" stroke="#1d4ed8" stroke-width="1.6"/>
    <line x1="546" y1="76" x2="572" y2="76" stroke="#16a34a" stroke-width="1.6"/>
    <text x="342" y="120" font-size="9.5" fill="#475569">Nén context · Tối đa 3 vòng phản biện · Trần 12 tool calls</text>
  </svg>
  <div class="caption">Hình 2: So sánh kiến trúc Single-Agent ReAct và Multi-Agent LangGraph (cùng chiến thuật prompt & ngân sách tool).</div>
</div>

<h2>4. Kết quả Thực nghiệm & Phân tích Định lượng</h2>
<h3>4.1. Bảng tổng hợp hiệu năng toàn bộ 240 lượt đánh giá</h3>
{overall_table}

<h3>4.2. Độ chính xác Strict Joint (%) phân tách theo 5 nhóm sự cố</h3>
{cat_table}

<h3>4.3. Kiểm định cặp McNemar &amp; Mức độ kiểm chứng thực tế của Verifier</h3>
{mcn_table}
{ver_table}
{ver_note}

<div class="figure">
  <img src="results/charts/1_accuracy_comparison.png" alt="Accuracy Comparison">
  <div class="caption">Hình 3: So sánh Top-1 Device, Root Cause, Strict Joint và Evidence-Backed Accuracy.</div>
</div>
<div class="figure">
  <img src="results/charts/2_accuracy_by_category.png" alt="Accuracy by Category">
  <div class="caption">Hình 4: Độ chính xác Strict Joint phân tách theo 5 nhóm sự cố.</div>
</div>
<div class="figure">
  <img src="results/charts/3_tokens_and_latency.png" alt="Tokens and Latency">
  <div class="caption">Hình 5: So sánh lượng Token tiêu thụ và Độ trễ chẩn đoán trung bình (giây).</div>
</div>
<div class="figure">
  <img src="results/charts/4_tool_calls_distribution.png" alt="Tool Calls Distribution">
  <div class="caption">Hình 6: Phân phối số lượt gọi công cụ CLI (trần tối đa 12 tool calls).</div>
</div>
<div class="figure">
  <img src="results/charts/5_failure_modes.png" alt="Failure Modes">
  <div class="caption">Hình 7: Thống kê Failure Modes (chỉ tính trên các ca chẩn đoán thất bại).</div>
</div>

<h2>5. Phân tích Định tính (Case Studies từ Log Thực tế)</h2>
{case_a_html}
{case_b_html}

<h2>6. Thảo luận Giới hạn, Bài học Phương pháp luận & Kết luận</h2>
<ul>
  <li><strong>Bài học thiết kế benchmark mạng:</strong> Ở vòng thử nghiệm đầu tiên, hiện tượng rò rỉ gợi ý trong triệu chứng (<em>Symptom Hint Leakage</em>) và vòng lặp route feedback OSPF↔BGP làm sai lệch kết quả. Phiên bản cuối đã khắc phục triệt để bằng kiểm định <code>traceroute</code> 5 chặng, khử sạch gợi ý trong 40 câu triệu chứng, và áp dụng chung trần <code>MAX_TOOL_CALLS = 12</code>.</li>
  <li><strong>Độ phủ của Verifier:</strong> Chỉ <strong>{verified}/{total_multi} lượt ({coverage_pct}%)</strong> Multi-Agent thực sự đến Verifier; <strong>{not_verified} lượt</strong> hết ngân sách trước khi <code>FINALIZE</code> nên không được kiểm chứng. Bảng Verifier ở mục 4.3 vì vậy chỉ là thống kê quan sát có điều kiện, chưa đủ để kết luận nhân quả về hiệu quả của Verifier.</li>
  <li><strong>Tính dư thừa của chỉ số &amp; Failure Modes:</strong> Trong dữ liệu v3, <code>Evidence-Backed Strict</code> bằng đúng <code>Strict Joint</code> ở cả 240 lượt (82/240 đúng), nên không tạo thêm khả năng phân biệt. Failure Modes là phân loại heuristic theo luật, mỗi ca thất bại một nhãn (ví dụ toàn bộ 26 ca sai của Gemini Single-Agent bị gắn <code>Context_Bloat</code>), không phải chẩn đoán nhân quả độc lập.</li>
  <li><strong>Độ ổn định &amp; khả năng suy rộng:</strong> Mỗi ô chỉ gồm 40 ca, chưa lặp nhiều seed hay tính khoảng tin cậy; McNemar kiểm định khác biệt trên từng cặp ca nhưng không thay thế việc lặp thí nghiệm. Topology 6 router cũng khiến toàn bộ dump chỉ ~15,7–18,2k token, vẫn vừa context window, nên lợi thế của One-Shot không nhất thiết giữ nguyên trên mạng lớn hơn.</li>
  <li><strong>Giới hạn phạm vi:</strong> Topology 6 router chưa bao gồm MPLS/VXLAN hay sự cố đa lỗi đồng thời không liên quan.</li>
  <li><strong>Hướng phát triển:</strong> Kết hợp cơ chế đề xuất bản vá kèm cổng duyệt của con người (Human-in-the-loop) và tự động kiểm chứng sau sửa lỗi.</li>
</ul>

</body>
</html>
"""
    (PROJECT_ROOT / "REPORT_NT539_D3.html").write_text(report_html, encoding="utf-8")
    print("Generated REPORT_NT539_D3.html successfully.")

    # Update SLIDES_NT539_D3.html with a live-synced Results Summary table slide
    slides_path = PROJECT_ROOT / "SLIDES_NT539_D3.html"
    if slides_path.exists():
        slides_txt = slides_path.read_text(encoding="utf-8")
        marker_start = "<!-- SYNC_RESULTS_SLIDE_START -->"
        marker_end = "<!-- SYNC_RESULTS_SLIDE_END -->"
        sync_slide = f"""{marker_start}
<div class="slide">
  <div>
    <div class="slide-header"><h2>6. Bảng Tổng hợp Số liệu Thực nghiệm</h2><span class="tag">Tổng hợp</span></div>
    <div class="slide-body">
      {overall_table}
      <div style="margin-top:10px; font-size:10.5pt;"><strong>McNemar Paired Test (Single vs Multi):</strong></div>
      {mcn_table}
    </div>
  </div>
  <div class="slide-footer"><span>NT539.R11 · Đề tài D3</span><span>7 / 13</span></div>
</div>
{marker_end}"""
        if marker_start in slides_txt and marker_end in slides_txt:
            pre = slides_txt.split(marker_start)[0]
            post = slides_txt.split(marker_end)[1]
            slides_txt = pre + sync_slide + post
        else:
            target = '<div class="slide">\n  <div>\n    <div class="slide-header"><h2>6. Kết quả: Độ chính xác Chẩn đoán</h2>'
            if target in slides_txt:
                slides_txt = slides_txt.replace(target, sync_slide + "\n\n" + target, 1)
        slides_path.write_text(slides_txt, encoding="utf-8")
        print("Updated SLIDES_NT539_D3.html successfully.")


if __name__ == "__main__":
    build_report()
