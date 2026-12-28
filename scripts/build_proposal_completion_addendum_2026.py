"""Append an evidence-backed proposal-completion appendix to a COPY of the
10-page full40 report. The canonical report, raw rows and original slides are
never overwritten.
"""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40.docx"
OUT = ROOT / "deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40_V2.docx"
AUDIT = ROOT / "results/arch_compare/proposal_completion_audit_v1.json"

NAVY = "1E3A5F"
TEAL = "0F766E"
LIGHT = "EAF2F8"
ZEBRA = "F4F7FA"
INK = RGBColor(15, 23, 42)
MUTED = RGBColor(71, 85, 105)

SYSTEM_LABELS = {
    "oneshot": "One-shot",
    "single_agent": "Single-Agent",
    "multi_agent": "V1 legacy",
    "multi_agent_v2": "V2 Evidence",
    "multi_agent_v3_panel": "V3 Panel",
    "multi_agent_v4_relay": "V4 Relay",
}


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tc_pr.append(shd)


def cell_margins(cell, top=70, bottom=70, left=85, right=85) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = tc_pr.find(qn("w:tcMar"))
    if mar is None:
        mar = OxmlElement("w:tcMar")
        tc_pr.append(mar)
    for tag, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)


def repeat_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:tblHeader")
    node.set(qn("w:val"), "true")
    tr_pr.append(node)


def no_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:cantSplit")
    node.set(qn("w:val"), "true")
    tr_pr.append(node)


def style_para(p, size=11, color=INK, bold=False, italic=False, before=0, after=4, line=1.08, align=None):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if align is not None:
        pf.alignment = align
    for run in p.runs:
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.bold = bold
        run.font.italic = italic


def add_body(doc, text, *, size=11, bold_lead=None, before=0, after=4, color=INK, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text[len(bold_lead):])
    else:
        p.add_run(text)
    style_para(p, size=size, color=color, before=before, after=after, align=align)
    return p


def add_bullet(doc, text, *, lead=None, size=10.5):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.add_run("• ")
    if lead and text.startswith(lead):
        p.add_run(lead).bold = True
        p.add_run(text[len(lead):])
    else:
        p.add_run(text)
    style_para(p, size=size, color=INK, after=2.5, line=1.06, align=WD_ALIGN_PARAGRAPH.LEFT)
    return p


def add_heading(doc, text, level):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.add_run(text)
    pf = p.paragraph_format
    pf.keep_with_next = True
    pf.space_before = Pt(10 if level == 1 else 7)
    pf.space_after = Pt(4)
    for r in p.runs:
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        r.font.color.rgb = RGBColor(30, 58, 95) if level == 1 else RGBColor(15, 118, 110)
        r.font.size = Pt(14 if level == 1 else 12)
        r.bold = True
    return p


def add_caption(doc, text):
    p = doc.add_paragraph(style="Caption")
    p.add_run(text)
    style_para(p, size=9.5, color=MUTED, bold=True, before=5, after=2.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.keep_with_next = True
    return p


def add_table(doc, headers, rows, widths_cm, *, align_center_cols=(), size=9.2):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    header = table.rows[0]
    repeat_header(header)
    no_split(header)
    for i, (cell, text) in enumerate(zip(header.cells, headers)):
        cell.width = Cm(widths_cm[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell_margins(cell)
        shade(cell, NAVY)
        p = cell.paragraphs[0]
        p.add_run(str(text))
        style_para(p, size=size, color=RGBColor(255, 255, 255), bold=True, after=0, line=1.0,
                   align=WD_ALIGN_PARAGRAPH.CENTER if i in align_center_cols or i == 0 and False else WD_ALIGN_PARAGRAPH.LEFT)
    for ridx, rowdata in enumerate(rows):
        row = table.add_row()
        no_split(row)
        for i, (cell, text) in enumerate(zip(row.cells, rowdata)):
            cell.width = Cm(widths_cm[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell_margins(cell)
            if ridx % 2 == 1:
                shade(cell, ZEBRA)
            p = cell.paragraphs[0]
            p.add_run(str(text))
            style_para(p, size=size, color=INK, bold=(i == 0), after=0, line=1.03,
                       align=WD_ALIGN_PARAGRAPH.CENTER if i in align_center_cols else WD_ALIGN_PARAGRAPH.LEFT)
    return table


def add_note_box(doc, title, lines, fill="FFF7E6"):
    """Single-cell shaded callout; compact and accessible in print."""
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    cell.width = Cm(15.9)
    shade(cell, fill)
    cell_margins(cell, top=100, bottom=100, left=130, right=130)
    first = cell.paragraphs[0]
    first.add_run(title).bold = True
    style_para(first, size=10.3, color=RGBColor(120, 53, 15), bold=True, after=2)
    for text in lines:
        p = cell.add_paragraph()
        p.add_run(text)
        style_para(p, size=10.0, color=RGBColor(66, 32, 6), after=1.5, line=1.06)
    return table


def build() -> Path:
    if not BASE.exists():
        raise FileNotFoundError(BASE)
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    oc, fs = audit["output_contract"], audit["failure_signals"]
    doc = Document(BASE)
    doc.core_properties.title = "NT539 D3 – Báo cáo full40 V2 kèm phụ lục hoàn thiện proposal"
    doc.core_properties.subject = "Đối chiếu proposal 2 trang, kiểm toán hợp đồng đầu ra và failure modes"

    # ---------- Cover-like appendix opener ----------
    pb = doc.add_paragraph()
    pb.add_run().add_break()
    # python-docx cannot add page break via empty run.add_break easily with type; use builtin.
    pb._element.getparent().remove(pb._element)
    doc.add_page_break()
    title = doc.add_paragraph()
    title.add_run("PHỤ LỤC A")
    style_para(title, size=12, color=RGBColor(15, 118, 110), bold=True, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    subtitle = doc.add_paragraph()
    subtitle.add_run("HOÀN THIỆN HỒ SƠ ĐỐI CHIẾU PROPOSAL\nKIỂM TOÁN ĐẦU RA VÀ FAILURE MODES")
    style_para(subtitle, size=16, color=RGBColor(30, 58, 95), bold=True, after=4, line=1.12, align=WD_ALIGN_PARAGRAPH.CENTER)
    meta = doc.add_paragraph()
    meta.add_run("NT539.R11 · Đề tài D3 · Nhóm 15 · Bản bổ sung ngày 28/12/2026")
    style_para(meta, size=10.5, color=MUTED, italic=True, after=9, align=WD_ALIGN_PARAGRAPH.CENTER)

    add_body(doc, "Phụ lục này trả lời trực tiếp câu hỏi: so với proposal hai trang ban đầu, nhóm đã làm đúng và đủ đến đâu, phần nào vượt phạm vi, phần nào còn là giới hạn. Mọi số liệu được tính lại offline từ raw full40 đã khóa; không gọi API/model/lab và không sửa raw. Báo cáo chính mười trang đi trước được giữ nguyên; phụ lục chỉ bổ sung kiểm toán và diễn giải.")

    # ---------- A.1 ----------
    add_heading(doc, "A.1. Đối chiếu từng cam kết trong proposal", 1)
    add_body(doc, "Bảng A1 phân biệt ba mức: đạt theo đề cương; đạt nhưng có điều chỉnh thiết kế; và phần chưa thể tuyên bố hoàn tất. Video được người yêu cầu tạm tách khỏi đợt hoàn thiện này nhưng vẫn được ghi nhận trung thực là chưa có.")
    add_caption(doc, "Bảng A1. Proposal hai trang và sản phẩm thực tế tại thời điểm khóa hồ sơ.")
    rows_a1 = [
        ("1. Lab, topology, công cụ",
         "Containerlab + FRRouting, 6 router R1–R6, H1/H2, OSPF, eBGP, ACL; 7 wrapper CLI read-only.",
         "Lab mặc định N10 gồm R1–R10 và H1/H2; vẫn là FRRouting, OSPF, eBGP, iptables. Có đúng 7 công cụ đề nêu, timeout và chuẩn hóa đầu ra. Các ca lỗi vẫn nhắm lõi R1–R6. Đây là mở rộng quy mô, không phải giữ nguyên N6."),
        ("2. Bộ dữ liệu và ground truth",
         "40 ca độc lập, chia đều 5 nhóm × 8, mỗi ca có nhãn đáp án và bằng chứng.",
         "Đủ 40 ca, 5 nhóm × 8; ground truth có thiết bị, nhóm, giải thích, lệnh bằng chứng, khắc phục. Một số chi tiết khác proposal: packet loss 60–70% thay vì 50%; không có link flap; admin shutdown xếp vào nhóm Interface/IP."),
        ("3. Single-Agent và Multi-Agent gốc",
         "Single ReAct một tác tử, ngưỡng 10 bước; Multi LangGraph Planner–Investigator–Verifier, Planner chia đôi đường đi, Investigator nén output, Verifier tối đa 3 vòng.",
         "Có thật trong mã nguồn. Single dùng ReAct cộng dồn output, ngân sách 12 tool. V1 dùng StateGraph ba vai; Investigator tóm tắt, Planner tối đa 5 lượt, Verifier tối đa 3 vòng. Binary-search là chỉ dẫn trong prompt, không phải thuật toán chia đôi được mã hóa cứng."),
        ("4. Mô hình, quy mô và ngân sách",
         "Một backbone dự kiến gpt-4o-mini hoặc Qwen local; so sánh cùng môi trường, cùng bộ tool.",
         "Dùng hai model API Gemini 3.5 Flash-Lite và GPT-5.4 Nano; đây là thay đổi có chủ đích, không phải model local như dự kiến. Cùng 7 tool và trần 12 tool; rollback mục tiêu kèm health-check thay vì destroy/deploy lại toàn lab mỗi ca."),
        ("5. Đầu vào và đầu ra",
         "Triệu chứng + topology metadata; structured JSON gồm 6 trường: thiết bị, nhóm, subcategory, giải thích, lệnh bằng chứng, khuyến nghị sửa.",
         "Đủ đầu vào. Cả 480/480 dự đoán có đủ 6 trường, đúng kiểu, không rỗng; V2–V4 thêm evidence_ids. Tuy nhiên chỉ thiết bị và nhóm lỗi được chấm; chất lượng ngữ nghĩa bốn trường còn lại chưa được chứng minh tự động."),
        ("6. Đánh giá và giả thuyết",
         "Top-1, Root Cause, Strict Joint; token, latency, tool steps; phân tích 4 nhóm failure modes. Kỳ vọng Multi hơn Single 15–25 điểm %, token 1,8–2,5 lần, latency tăng 30–50%.",
         "Đủ ba metric lõi và tài nguyên. Kỳ vọng không được xác nhận trên V1 gốc; V4 bổ sung sau có tín hiệu dương nhưng sau Holm/Bonferroni không so sánh nào đạt 0,05. Failure modes cũ là heuristic; mục A.3 bổ sung tín hiệu kiểm toán rõ hơn."),
        ("7. Sản phẩm bàn giao",
         "Báo cáo 8–10 trang, slide, code/log/dữ liệu GitHub, video demo tình huống thực tế.",
         "Báo cáo lõi 10 trang + phụ lục này; slide 13 trang + slide phụ lục; raw/manifest/code đã push. Video chưa quay: tệp kế hoạch tự ghi chưa có video. App cập nhật thêm góc nhìn full40, đồng thời giữ nhãn lịch sử cho Benchmark v3."),
    ]
    add_table(doc, ["Hạng mục", "Cam kết trong proposal", "Sản phẩm thực tế và mức đáp ứng"], rows_a1, [2.8, 4.65, 8.45], size=8.8)
    add_body(doc, "Kết luận mục A.1: phần lõi kỹ thuật và học thuật đã hoàn thành, thậm chí vượt về số kiến trúc, số model và phân tích thống kê. Sáu điểm cần diễn đạt chính xác khi bảo vệ là: N10 thay vì N6; hai model API thay vì một model dự kiến; trần 12 thay vì 10; binary-search chỉ là chiến lược được nhắc trong prompt; ground truth và output phụ mới được kiểm tra một phần; kết quả là khám phá chứ chưa xác nhận. Các khác biệt này không làm mất giá trị công trình nhưng phải được nói rõ thay vì gọi là 'giống hệt proposal'.",
             bold_lead="Kết luận mục A.1:", before=4)

    # ---------- A.2 ----------
    add_heading(doc, "A.2. Hợp đồng đầu ra JSON: đủ cấu trúc, chưa đủ bảo chứng ngữ nghĩa", 1)
    add_body(doc, f"Tầng kiểm toán mới kiểm tra từng dự đoán mà không gọi lại model. Kết quả: {oc['rows_valid']}/{oc['rows_total']} ({oc['valid_rate_pct']:.1f}%) dự đoán hợp lệ về cấu trúc. Mỗi dòng có đủ faulty_device, fault_category, fault_subcategory, root_cause_explanation, evidence_commands, recommended_fix; không có trường bắt buộc nào rỗng hay sai kiểu. evidence_commands luôn là danh sách không rỗng (từ 1 đến 8 mục); lời giải thích dài 82–1.412 ký tự, khuyến nghị sửa dài 40–492 ký tự. V2–V4 có thêm evidence_ids ở cả 240 dòng tương ứng.")
    by_system = []
    for system in SYSTEM_LABELS:
        cells = [x for x in oc["by_cell"] if x["system"] == system]
        by_system.append((
            SYSTEM_LABELS[system],
            f"{sum(x['contract_valid'] for x in cells)}/80",
            f"{sum(x['strict_correct'] for x in cells)}/80",
            f"{sum(x['strict_and_subcategory_exact'] for x in cells)}/{sum(x['strict_correct'] for x in cells)}",
            f"{sum(x['subcategory_exact_normalized'] for x in cells)}/80",
        ))
    add_caption(doc, "Bảng A2. Kiểm toán cấu trúc và mức khớp nhãn phân loại con; gộp hai model, mỗi hệ 80 lượt.")
    add_table(doc, ["Hệ", "Hợp lệ cấu trúc", "Strict đúng", "Strict đúng & subcategory khớp", "Subcategory khớp sau chuẩn hóa"], by_system, [3.35, 2.8, 2.3, 3.5, 3.9], align_center_cols=(1, 2, 3, 4), size=9.5)
    add_body(doc, f"Dấu hiệu cần nói thẳng: fault_subcategory là nhãn tự do do model sinh, không được ràng buộc vào bộ nhãn chuẩn. Sau khi bỏ khác biệt hoa/thường và dấu gạch, chỉ {oc['subcategory_exact_normalized']}/{oc['rows_total']} ({oc['subcategory_exact_pct']:.2f}%) dự đoán trùng nguyên văn ground truth; ngay trong {oc['strict_correct_total']} ca strict đúng cũng chỉ {oc['strict_and_subcategory_exact']} ca trùng nhãn con. Ví dụ model trả tc_netem_loss thay vì Packet_Loss, hoặc iptables_drop_port_80 thay vì ACL_Deny_HTTP. Vì vậy không được dùng từ 'đủ' để nói rằng các trường phụ đã đạt chất lượng ground truth.",
             bold_lead="Dấu hiệu cần nói thẳng:", before=5)
    add_note_box(doc, "Phạm vi kết luận về đầu ra", [
        "ĐẠT: cấu trúc, kiểu dữ liệu, độ đầy đủ của sáu trường; đây là điều kiện cần để chấm tự động và lưu vết.",
        "CHƯA CHỨNG MINH: tính đúng ngữ nghĩa của giải thích, danh sách bằng chứng và khuyến nghị sửa. Evaluator gốc chỉ chấm thiết bị và nhóm lỗi; evidence-backed chỉ kiểm tra tên thiết bị ground truth có xuất hiện trong đối số tool.",
        "ĐÃ BỔ SUNG: evaluator mới gắn cờ prediction_contract_valid, subcategory_exact_correct và failure_signals cho các lượt chạy tương lai. Raw full40 cũ được giữ nguyên, không hậu xử lý để làm đẹp điểm.",
    ])

    # ---------- A.3 ----------
    add_heading(doc, "A.3. Failure modes: kiểm toán đa tín hiệu từ raw khóa", 1)
    add_body(doc, "Evaluator cũ gán đúng một failure mode cho ca sai, ưu tiên chạm trần rồi mới tới lặp lệnh hay gọi đúng thiết bị chưa. Cách đó tiện cho biểu đồ nhưng dễ gộp cơ chế khác nhau vào cùng một nhãn: 100% ca sai đều bị ép vào một trong bốn nhãn, trong khi ca sai có thể vừa hết ngân sách vừa gọi lặp vừa bỏ sót thiết bị. Đặc biệt nhãn Context_Bloat cũ chỉ dựa trên tổng prompt_tokens tích lũy qua các lượt, không phải bằng chứng một cửa sổ ngữ cảnh bị tràn.")
    defs = {
        "API_OR_PARSE_ERROR": "Lỗi gọi API hoặc không có prediction để chấm.",
        "STATIC_DIAGNOSIS_MISMATCH": "One-Shot sai với dump tĩnh; không có chuỗi gọi tool để quy kết.",
        "BUDGET_EXHAUSTED": "Ca tương tác sai và chạm trần ngân sách.",
        "EARLY_STOP_MISDIAGNOSIS": "Ca tương tác sai nhưng tự dừng trước trần ngân sách.",
        "REPEATED_IDENTICAL_TOOL_CALL": "Cùng tên tool, cùng đối số được gọi lặp ít nhất hai lần trong tool_trace.",
        "GROUND_TRUTH_DEVICE_NOT_PROBED": "Thiết bị ground truth không xuất hiện trong node/src của bất kỳ tool call nào.",
        "VERIFIER_ACCEPTED_WRONG_DIAGNOSIS": "V2 APPROVED hoặc V4 UPHELD nhưng chẩn đoán cuối vẫn strict sai.",
    }
    sig_rows = [(code, defs[code], fs["signal_totals_on_failed_rows"][code]) for code in defs]
    add_caption(doc, "Bảng A3. Tín hiệu thất bại trên 300 ca strict sai; một ca có thể mang nhiều tín hiệu.")
    add_table(doc, ["Mã tín hiệu", "Điều kiện quan sát được", "Số ca sai"], sig_rows, [4.35, 9.75, 1.8], align_center_cols=(2,), size=8.7)
    add_body(doc, "Nhãn cũ vẫn được giữ nguyên trong raw để bảo toàn artifact: Budget_Exhausted 133, Infinite_Loop 87, Context_Bloat 53, Misdiagnosis_Reasoning 27; tổng 300 nhãn đơn. Kiểm toán mới không xóa các nhãn này mà bổ sung góc nhìn đa tín hiệu. Trong 300 ca sai không có lỗi API/parse; 46 ca là One-Shot sai kiểu tĩnh. Với 254 ca tương tác còn lại, mọi ca đều thuộc đúng một trong hai trạng thái dừng: 220 ca chạm trần, 34 ca tự dừng sớm nhưng sai.", bold_lead="Nhãn cũ vẫn được giữ nguyên", before=4)
    agg_fail = []
    for system in SYSTEM_LABELS:
        cells = [x for x in fs["by_cell"] if x["system"] == system]
        def sig(code):
            return sum(x["signals"].get(code, 0) for x in cells)
        agg_fail.append((
            SYSTEM_LABELS[system], sum(x["failed"] for x in cells), sig("BUDGET_EXHAUSTED"),
            sig("EARLY_STOP_MISDIAGNOSIS"), sig("REPEATED_IDENTICAL_TOOL_CALL"),
            sig("GROUND_TRUTH_DEVICE_NOT_PROBED"), sig("VERIFIER_ACCEPTED_WRONG_DIAGNOSIS"),
        ))
    add_caption(doc, "Bảng A4. Phân bố tín hiệu theo hệ, gộp hai model; các cột tín hiệu không cộng thành tổng vì chồng lấn.")
    add_table(doc, ["Hệ", "Sai", "Chạm trần", "Dừng sớm", "Gọi lặp y hệt", "GT chưa gọi", "Duyệt sai"], agg_fail, [3.05, 1.45, 1.75, 1.65, 2.05, 2.0, 1.9], align_center_cols=(1, 2, 3, 4, 5, 6), size=8.7)
    add_bullet(doc, "V2 Evidence có 24/24 ca sai ở Gemini và 1/35 ca sai ở Nano vẫn được APPROVED; tổng 25 ca được duyệt sai. Với Nano, 34/35 ca sai bị REJECTED nhưng hệ vẫn không tìm được đáp án đúng trong ngân sách. Do đó 'Verifier không duyệt bừa' không đồng nghĩa 'hệ chẩn đoán đúng'.", lead="Kiểm chứng có giới hạn: ")
    add_bullet(doc, "V4 Relay có 9 ca Gemini và 2 ca Nano được UPHELD nhưng sai, tổng 11 ca; phần còn lại của ca sai nằm ở REVISED hoặc fallback. Kiểm chứng làm giảm lỗi nhưng chưa loại hết chấp nhận sai.", lead="V4 vẫn chấp nhận sai: ")
    add_bullet(doc, "91 ca sai có ít nhất một lệnh gọi lặp y hệt; 48 ca tương tác sai chưa từng gọi đúng thiết bị ground truth. Đây là tín hiệu về hành vi tìm kiếm/chọn tool, chưa phải nhãn hallucination hay coordination failure do người chấm độc lập.", lead="Hai tín hiệu hành vi đáng chú ý: ")
    add_bullet(doc, "Không biến tương quan thành nguyên nhân: gọi lặp có thể là kiểm chứng hợp lệ; chạm trần vẫn có thể đúng; đã gọi đúng thiết bị vẫn có thể suy luận sai. Các tín hiệu mới là proxy quan sát được, không thay thế đọc trace hoặc thí nghiệm ablation.", lead="Giới hạn khoa học: ")

    # ---------- A.4 ----------
    add_heading(doc, "A.4. Giả thuyết ban đầu và cách phát biểu trước hội đồng", 1)
    hyp = [
        ("V1 gốc hơn Single 15–25 điểm %", "Gemini: 17/40 so với 19/40 = −5,0 điểm %, p thô 0,75391. Nano: 10/40 so với 6/40 = +10,0 điểm %, p thô 0,28906.", "Không xác nhận giả thuyết trên kiến trúc gốc; nói rõ đây là kết quả âm/không rõ, không che bằng kết quả V4."),
        ("Multi tốn token 1,8–2,5 lần, latency tăng 30–50%", "V4 so Single: token ×0,99 (Gemini), ×1,69 (Nano); độ trễ ×0,99 và ×1,13. V2 Nano token ×2,93, chi phí ×3,26 nhưng strict thấp hơn Single một ca.", "Không có quan hệ đánh đổi chung thỏa dự đoán; đánh đổi phụ thuộc kiến trúc và model. Báo cáo bằng tỷ số thực, không hứa mức tiết kiệm."),
        ("V4 dẫn đầu mẫu khám phá", "Gemini 28/40 = 70,0%, Nano 14/40 = 35,0%. Hơn Single +22,5 và +20,0 điểm %. Chỉ Gemini p thô 0,03516 < 0,05; p Holm lần lượt 0,35156 và 0,45898.", "Được nói 'tín hiệu dương cần kiểm chứng'. Không nói đã vượt trội có ý nghĩa sau hiệu chỉnh, không nhân quả, không suy rộng sản xuất."),
        ("Dữ liệu đủ để xác nhận", "480/480 ô khóa sạch; nhưng final20 đã quan sát, extension20 chỉ 11 ca hoàn toàn mới, mỗi ô một lần, không nhiều seed; V4 là ứng viên chọn từ cùng tập.", "Đủ cho mô tả/khám phá và đóng góp quy trình; chưa phải thí nghiệm xác nhận hay holdout mù. Hướng tiếp theo là đăng ký trước và thu thập độc lập."),
    ]
    add_caption(doc, "Bảng A5. Đối chiếu giả thuyết, số liệu khóa và giới hạn phát biểu.")
    add_table(doc, ["Điều proposal kỳ vọng", "Số liệu thực tế", "Được phép kết luận"], hyp, [3.75, 6.2, 5.95], size=8.8)

    # ---------- A.5 ----------
    add_heading(doc, "A.5. Những gì đã hoàn thiện trong đợt bổ sung và phần còn giới hạn", 1)
    done = [
        ("Mã kiểm toán: ", "src/evaluator.py và src/schemas.py được mở rộng theo hướng additive: kiểm tra đủ sáu trường, kiểm tra kiểu/nội dung rỗng, chuẩn hóa subcategory để so khớp, gắn failure_signals đa nhãn. Các trường legacy failure_modes, điểm strict và raw cũ không bị thay đổi."),
        ("Biên bản offline: ", "scripts/audit_full40_proposal_outputs.py tạo proposal_completion_audit_v1.json và FAILURE_MODES_AND_OUTPUT_CONTRACT_AUDIT.md. Script kiểm tra SHA-256 raw trước khi đọc, sau đó ghi riêng sản phẩm dẫn xuất; raw khóa vẫn giữ SHA-88a978b7…811f8."),
        ("Kiểm thử: ", "tests/test_proposal_completion.py kiểm tra hợp đồng đầu ra, trường hợp thiếu/rỗng, chuẩn hóa nhãn, tín hiệu đa nhãn, việc giữ nguyên failure_modes cũ và tính tái lập của các con số kiểm toán."),
        ("Tài liệu và trình diễn: ", "Phụ lục A này được nối vào bản sao báo cáo full40, tạo REPORT_..._V2; slide có trang phụ lục về đầu ra và failure modes. README và ứng dụng Streamlit được cập nhật để bản full40 sáu kiến trúc là nền chính thức, còn Benchmark v3 cũ được ghi rõ là lịch sử."),
    ]
    for lead, text in done:
        add_bullet(doc, lead + text, lead=lead, size=10.2)
    limits = [
        ("Chưa chứng minh ngữ nghĩa bốn trường phụ: ", "audit chỉ xác nhận cấu trúc; cần rubric người chấm hoặc chuyên gia mạng đối chiếu explanation, evidence, fix với ground truth. Không biến 480/480 cấu trúc thành 480/480 nội dung đúng."),
        ("Subcategory lịch sử còn tự do: ", "39/480 khớp sau chuẩn hóa. Muốn cải thiện ở lượt chạy mới cần ép enum taxonomy hoặc yêu cầu sửa JSON khi thiếu; không được sửa tay raw đã khóa. Kết quả chính vẫn là Root Cause theo nhóm như proposal định nghĩa."),
        ("Chưa chạy lại xác nhận: ", "đợt này chỉ kiểm toán offline dữ liệu hiện có. Muốn nâng từ khám phá lên xác nhận cần protocol độc lập, nhiều lần lặp/seed, đủ model và ca mới; không tuyên bố trước khi có dữ liệu."),
        ("Video: ", "không thuộc phạm vi đợt bổ sung theo yêu cầu; trạng thái vẫn là chưa quay. Kế hoạch sản xuất video riêng đã có, không được xem kế hoạch là sản phẩm video."),
    ]
    add_body(doc, "Phần còn giới hạn", bold_lead="Phần còn giới hạn", before=6, size=11.5, color=RGBColor(120, 53, 15), after=2, align=WD_ALIGN_PARAGRAPH.LEFT)
    for lead, text in limits:
        add_bullet(doc, lead + text, lead=lead, size=10.0)
    add_body(doc, "Kết luận cuối cùng: với đợt bổ sung này, hồ sơ đã trả lời đầy đủ các câu hỏi về cấu trúc đầu ra và cơ chế thất bại có thể quan sát từ raw; đã tách bạch cái đã làm được với cái chưa được xác nhận. Khoảng trống còn lại không phải lỗi hình thức có thể che bằng cách đổi câu chữ, mà là ranh giới thực nghiệm và bảo chứng ngữ nghĩa. Bảo vệ trung thực với các ranh giới này là cách hoàn thiện proposal đúng nghĩa khoa học.",
             bold_lead="Kết luận cuối cùng:", before=8, size=10.8)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    print(build())
