"""Append two appendix slides (A1/A2) to a COPY of the 13-slide V2 deck.

The original 13 main slides stay byte-for-byte in the source; output has 15
slides: 13 main + 2 backup/appendix slides for the proposal-completion audit.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "xyz Bảo vệ đồ án NT539.R11 – So sánh Single-Agent và Multi-Agent (Nhóm 15).pptx"
OUT = ROOT / "deliverables/NT539_D3_2026/SLIDES_NT539_D3_2026_13S_APPENDIX_A.pptx"
ROOT_OUT = ROOT / "xyz Bảo vệ đồ án NT539.R11 – So sánh Single-Agent và Multi-Agent (Nhóm 15) – V2 kèm phụ lục kiểm toán.pptx"
AUDIT = ROOT / "results/arch_compare/proposal_completion_audit_v1.json"

NAVY, TEAL, CYAN = "12284C", "0D9488", "38BDF8"
BLUE, AMBER, RED, SLATE, GRAY = "2563EB", "D97706", "B91C1C", "334155", "64748B"
INK, WHITE, MUTED = "172033", "FFFFFF", "475569"
PALE_BLUE, PALE_TEAL, PALE_AMBER = "EAF3FF", "E7F7F3", "FFF7E6"
PALE_RED, PALE_SLATE, PALE_SKY = "FEF2F2", "E2E8F0", "E0F2FE"
FONT = "Calibri"


def rgb(hexcolor: str) -> RGBColor:
    return RGBColor.from_string(hexcolor)


def rect(slide, x, y, w, h, fill, *, rounded=False):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Cm(x), Cm(y), Cm(w), Cm(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.fill.background()
    if rounded:
        try:
            shape.adjustments[0] = 0.08
        except Exception:
            pass
    return shape


def textbox(slide, x, y, w, h, text, *, size=12, color=INK, bold=False, italic=False,
            align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.0, line_spacing=1.0):
    box = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Cm(margin)
    tf.margin_top = tf.margin_bottom = Cm(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = rgb(color)
    return box


def header(slide, *, kicker, title, page):
    W = 33.867
    rect(slide, 0, 0, W, 0.3, NAVY)
    rect(slide, 1.6, 0, 2.9, 0.3, CYAN)
    textbox(slide, 1.6, 0.68, 26.0, 0.55, kicker, size=9.6, color=TEAL, bold=True)
    textbox(slide, 1.6, 1.27, 30.5, 1.38, title, size=24.4, color=NAVY, bold=True)
    textbox(slide, 29.1, 0.72, 3.2, 0.5, "NT539 · D3", size=8.8, color=GRAY, bold=True, align=PP_ALIGN.RIGHT)
    rect(slide, 1.6, 3.0, 30.7, 0.022, "CBD5E1")
    rect(slide, 1.6, 17.8, 30.7, 0.018, "CBD5E1")
    textbox(slide, 1.6, 18.08, 25.0, 0.45,
            "NT539.R11  ·  Đồ án cuối kỳ  ·  Đề tài D3  ·  Nhóm 15  ·  UIT – ĐHQG-HCM",
            size=8.19, color=GRAY)
    textbox(slide, 27.7, 18.05, 4.6, 0.45, page, size=8.4, color=MUTED, bold=True, align=PP_ALIGN.RIGHT)


def set_cell(cell, text, *, fill, color, bold=False, size=10.4, align=PP_ALIGN.LEFT):
    cell.fill.solid()
    cell.fill.fore_color.rgb = rgb(fill)
    cell.margin_left = cell.margin_right = Cm(0.18)
    cell.margin_top = cell.margin_bottom = Cm(0.045)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf = cell.text_frame
    tf.clear()
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = str(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = rgb(color)


def stat_card(slide, x, y, w, h, *, label, number, caption, fill, accent):
    rect(slide, x, y, w, h, fill, rounded=True)
    rect(slide, x, y + 0.16, 0.15, h - 0.32, accent)
    textbox(slide, x + 0.38, y + 0.20, w - 0.62, 0.36, label, size=8.8, color=accent, bold=True)
    textbox(slide, x + 0.38, y + 0.57, w - 0.62, 0.79, str(number), size=24.5, color=accent, bold=True)
    textbox(slide, x + 0.38, y + 1.38, w - 0.62, h - 1.47, caption, size=9.4, color=INK)


def build():
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    oc, fs = audit["output_contract"], audit["failure_signals"]
    prs = Presentation(SOURCE)
    if len(prs.slides) != 13:
        raise RuntimeError(f"Expected 13-slide source, got {len(prs.slides)}")

    # ---------- Appendix A1: output contract ----------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, kicker="PHỤ LỤC A1  ·  HỢP ĐỒNG ĐẦU RA & ĐỐI CHIẾU PROPOSAL",
           title="Đủ cấu trúc 480/480 — chưa đủ bảo chứng ngữ nghĩa", page="PHỤ A1 / A2")
    # left metrics
    rect(s, 1.6, 3.42, 9.4, 3.55, PALE_BLUE, rounded=True)
    rect(s, 1.6, 3.6, 0.15, 3.19, BLUE)
    textbox(s, 2.02, 3.68, 8.65, 0.42, "CẤU TRÚC JSON · 6 TRƯỜNG", size=9.6, color=BLUE, bold=True)
    textbox(s, 2.02, 4.12, 8.55, 1.22, "480/480", size=30.0, color=BLUE, bold=True)
    textbox(s, 2.02, 5.48, 8.52, 1.22, "Hợp lệ kiểu, không rỗng. V2–V4 có thêm evidence_ids ở 240 dòng.", size=11.2, color=INK)

    rect(s, 1.6, 7.2, 9.4, 3.55, PALE_AMBER, rounded=True)
    rect(s, 1.6, 7.38, 0.15, 3.19, AMBER)
    textbox(s, 2.02, 7.46, 8.65, 0.42, "FAULT_SUBCATEGORY · NHÃN TỰ DO", size=9.3, color=AMBER, bold=True)
    textbox(s, 2.02, 7.88, 8.55, 1.22, "39/480", size=30.0, color=AMBER, bold=True)
    textbox(s, 2.02, 9.24, 8.52, 1.28,
            "khớp ground truth sau chuẩn hóa (8,12%); chỉ 34/180 ca strict đúng khớp nhãn con.",
            size=11.2, color=INK)

    # right compact table, aggregated over two models from the locked audit JSON
    textbox(s, 11.45, 3.38, 20.85, 0.45, "THEO HỆ  ·  GỘP HAI MODEL  ·  80 LƯỢT MỖI HỆ",
            size=10.0, color=TEAL, bold=True)
    table_shape = s.shapes.add_table(7, 4, Cm(11.45), Cm(3.96), Cm(20.85), Cm(4.75))
    table = table_shape.table
    widths = [4.85, 4.35, 4.2, 7.45]
    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)
    table.rows[0].height = Cm(0.78)
    for i in range(1, 7):
        table.rows[i].height = Cm(0.61)
    headers = ["Hệ", "Cấu trúc đạt", "Strict đúng", "Subcategory khớp chuẩn hóa"]
    for j, h in enumerate(headers):
        set_cell(table.cell(0, j), h, fill=NAVY, color=WHITE, bold=True, size=9.4,
                 align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
    labels = {"oneshot": "One-shot", "single_agent": "Single-Agent", "multi_agent": "V1 legacy",
              "multi_agent_v2": "V2 Evidence", "multi_agent_v3_panel": "V3 Panel", "multi_agent_v4_relay": "V4 Relay"}
    for i, system in enumerate(labels, start=1):
        cells = [x for x in oc["by_cell"] if x["system"] == system]
        vals = [
            labels[system],
            f"{sum(x['contract_valid'] for x in cells)}/80",
            f"{sum(x['strict_correct'] for x in cells)}/80",
            f"{sum(x['subcategory_exact_normalized'] for x in cells)}/80",
        ]
        for j, val in enumerate(vals):
            set_cell(table.cell(i, j), val, fill="FFFFFF" if i % 2 else "F4F7FA", color=INK,
                     bold=(j == 0), size=10.3, align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
    textbox(s, 11.45, 9.15, 20.85, 1.25,
            "Strict chỉ chấm faulty_device + fault_category. Explanation, evidence_commands và recommended_fix mới được xác nhận hình thức, chưa được chấm ngữ nghĩa.",
            size=10.7, color=MUTED, italic=True, line_spacing=1.05)

    # bottom statement
    rect(s, 1.6, 11.16, 30.7, 5.95, NAVY, rounded=True)
    textbox(s, 2.32, 11.48, 28.8, 0.48, "CÁCH PHÁT BIỂU TRƯỚC HỘI ĐỒNG", size=10.2, color="7DD3FC", bold=True)
    statements = [
        ("✓  ĐẠT", " cấu trúc, kiểu dữ liệu và độ đầy đủ của sáu trường ở cả 480 dự đoán.", "5EEAD4"),
        ("✓  BỔ SUNG", " evaluator gắn cờ hợp đồng đầu ra, subcategory exact và failure_signals đa nhãn cho lượt chạy mới.", "5EEAD4"),
        ("△  CHƯA CHỨNG MINH", " tính đúng của giải thích, lệnh bằng chứng và khuyến nghị sửa; 480/480 cấu trúc không có nghĩa 480/480 nội dung đúng.", "FDBA74"),
        ("■  GIỮ NGUYÊN", " raw khóa và nhãn cũ; không hậu xử lý điểm, không đổi kết quả strict.", "7DD3FC"),
    ]
    ys = [12.06, 12.88, 13.70, 14.88]
    for (lead, rest, lead_color), y in zip(statements, ys):
        tb = s.shapes.add_textbox(Cm(2.32), Cm(y), Cm(29.25), Cm(0.82))
        tf = tb.text_frame
        tf.clear()
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        r1, r2 = p.add_run(), p.add_run()
        r1.text, r2.text = lead, rest
        for r, col, bold in ((r1, lead_color, True), (r2, WHITE, False)):
            r.font.name = FONT
            r.font.size = Pt(13.1)
            r.font.bold = bold
            r.font.color.rgb = rgb(col)
    textbox(s, 2.32, 15.95, 28.9, 0.48,
            "Kiểm toán mô tả offline từ raw đã khóa · không gọi API/model/lab · không sửa artifact gốc",
            size=9.7, color="BFD7EE", italic=True)
    s.notes_slide.notes_text_frame.text = (
        "PHỤ LỤC A1 — Hợp đồng đầu ra. Đây là backup slide, không nằm trong 13 trang trình bày chính. "
        "Nói rõ: cấu trúc JSON đạt 480/480 nhưng không suy ra nội dung đúng; nhãn con tự do chỉ khớp 39/480 sau chuẩn hóa. "
        "Không đổi kết quả strict hay raw đã khóa."
    )

    # ---------- Appendix A2: failure signals ----------
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, kicker="PHỤ LỤC A2  ·  FAILURE MODES KIỂM TOÁN TỪ RAW",
           title="300 ca sai: nhìn tín hiệu, không ép một nhãn", page="PHỤ A2 / A2")
    textbox(s, 1.6, 3.34, 30.7, 0.5,
            "300 ca strict sai  ·  0 lỗi API/parse  ·  tín hiệu đa nhãn, có thể chồng lấn",
            size=12.0, color=MUTED)
    # row 1: four cards
    xs4 = [1.6, 9.3, 17.0, 24.7]
    stat_card(s, xs4[0], 4.02, 7.25, 2.08, label="BUDGET_EXHAUSTED", number="220",
              caption="ca tương tác sai chạm trần ngân sách", fill=PALE_TEAL, accent=TEAL)
    stat_card(s, xs4[1], 4.02, 7.25, 2.08, label="REPEATED_IDENTICAL_TOOL_CALL", number="91",
              caption="ca sai có gọi lặp y hệt một lệnh", fill=PALE_AMBER, accent=AMBER)
    stat_card(s, xs4[2], 4.02, 7.25, 2.08, label="GROUND_TRUTH_DEVICE_NOT_PROBED", number="48",
              caption="ca sai chưa từng gọi đúng thiết bị GT", fill=PALE_BLUE, accent=BLUE)
    stat_card(s, xs4[3], 4.02, 7.25, 2.08, label="VERIFIER_ACCEPTED_WRONG", number="36",
              caption="V2 APPROVED / V4 UPHELD nhưng sai", fill=PALE_RED, accent=RED)
    # row 2: three cards
    stat_card(s, 1.6, 6.34, 9.85, 2.08, label="STATIC_DIAGNOSIS_MISMATCH", number="46",
              caption="One-Shot sai kiểu tĩnh; không có tool trace tương tác", fill=PALE_SLATE, accent=SLATE)
    stat_card(s, 12.0, 6.34, 9.85, 2.08, label="EARLY_STOP_MISDIAGNOSIS", number="34",
              caption="tương tác tự dừng sớm trước trần nhưng vẫn sai", fill=PALE_SKY, accent="0369A1")
    stat_card(s, 22.4, 6.34, 9.85, 2.08, label="API_OR_PARSE_ERROR", number="0",
              caption="không có lỗi API/parse trong 480 dòng", fill=PALE_TEAL, accent=TEAL)

    # interpretation panel
    rect(s, 1.6, 8.78, 30.7, 8.32, NAVY, rounded=True)
    textbox(s, 2.25, 9.08, 28.8, 0.45, "BA ĐIỀU RÚT RA — VÀ BA ĐIỀU KHÔNG ĐƯỢC NÓI QUÁ",
            size=10.3, color="7DD3FC", bold=True)
    rect(s, 2.25, 9.62, 14.45, 0.025, "315A86")
    rect(s, 17.55, 9.62, 14.0, 0.025, "315A86")
    textbox(s, 2.25, 9.76, 14.2, 0.42, "TÍN HIỆU QUAN SÁT ĐƯỢC", size=10.0, color="5EEAD4", bold=True)
    textbox(s, 17.55, 9.76, 14.0, 0.42, "GIỚI HẠN PHẢI NÓI KÈM", size=10.0, color="FDBA74", bold=True)
    left_items = [
        ("220/254", " ca tương tác sai chạm trần; 34 tự dừng sớm nhưng sai."),
        ("91", " ca sai có gọi lặp y hệt; 48 ca chưa từng gọi đúng thiết bị GT."),
        ("25 + 11", " ca lần lượt được V2 APPROVED và V4 UPHELD dù chẩn đoán sai."),
    ]
    right_items = [
        ("Nhãn cũ ép một nhãn/ca:", " Infinite_Loop 87; Context_Bloat 53 chỉ là tổng prompt_tokens >25k, không chứng minh tràn cửa sổ ngữ cảnh."),
        ("Gọi lặp có thể là kiểm chứng hợp lệ:", " tín hiệu là proxy, không phải nhãn hallucination hay quan hệ nhân quả."),
        ("Audit offline là bổ sung mô tả:", " không thay strict joint, không thay một lần chạy xác nhận độc lập."),
    ]
    for items, x, w, accent, ys_col in ((left_items, 2.25, 14.2, "5EEAD4", [10.36, 11.94, 13.54]),
                                        (right_items, 17.55, 14.0, "FDBA74", [10.36, 12.03, 13.94])):
        for (lead, rest), y in zip(items, ys_col):
            tb = s.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(1.48))
            tf = tb.text_frame
            tf.clear()
            tf.word_wrap = True
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            p.line_spacing = 1.03
            r1, r2 = p.add_run(), p.add_run()
            r1.text, r2.text = lead, rest
            for r, col, bold in ((r1, accent, True), (r2, WHITE, False)):
                r.font.name = FONT
                r.font.size = Pt(12.2)
                r.font.bold = bold
                r.font.color.rgb = rgb(col)
    textbox(s, 2.25, 15.88, 28.9, 0.75,
            "Nhãn cũ trong raw vẫn giữ nguyên để tương thích: Budget_Exhausted 133 · Infinite_Loop 87 · Context_Bloat 53 · Misdiagnosis_Reasoning 27.",
            size=9.0, color="BFD7EE", italic=True)
    textbox(s, 2.25, 16.35, 28.9, 0.42,
            "Nguồn: proposal_completion_audit_v1.json  ·  raw SHA-256 88a978b7…811f8  ·  480 dòng, không ghi đè.",
            size=8.7, color="93C5FD")
    s.notes_slide.notes_text_frame.text = (
        "PHỤ LỤC A2 — Failure modes. Không nói đây là nhãn nhân quả hay hallucination do người chấm. "
        "Nhấn mạnh tín hiệu đa nhãn: 220 chạm trần, 34 dừng sớm, 91 gọi lặp, 48 chưa gọi đúng thiết bị, 36 verifier chấp nhận sai. "
        "Các tín hiệu chồng lấn, không cộng thành 300. Nhãn cũ vẫn giữ trong raw."
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.core_properties.title = "NT539 D3 – Bản trình bày full40 V2 kèm phụ lục kiểm toán"
    prs.core_properties.subject = "13 trang chính + phụ lục A1/A2 về hợp đồng đầu ra và failure modes"
    prs.save(OUT)
    shutil.copyfile(OUT, ROOT_OUT)
    return OUT, ROOT_OUT


if __name__ == "__main__":
    a, b = build()
    print(a)
    print(b)
