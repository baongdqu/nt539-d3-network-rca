#!/usr/bin/env python3
"""Dựng báo cáo đồ án NT539.R11 D3 bản tổng hợp 2026 (A4, tối đa 10 trang).

Chỉ đọc dữ liệu đã khóa và asset PNG đã sinh từ cùng dữ liệu. Không gọi mạng,
không gọi model, không chạm lab. Đầu ra là DOCX có thể chỉnh sửa; PDF được
chuyển đổi bằng LibreOffice ở bước sau.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "results" / "arch_compare"
DELIV = ROOT / "deliverables" / "NT539_D3_2026"
ASSETS = DELIV / "assets"
OUT = DELIV / "REPORT_NT539_D3_2026_A4_10P.docx"

EXTRA = json.loads((ARCH / "full40_extra_stats.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((ARCH / "full40_six_systems_v1_manifest.json").read_text(encoding="utf-8"))
STATUS = json.loads((ARCH / "full40_orchestrator_status.json").read_text(encoding="utf-8"))

# Bảng màu học thuật: navy là mực nhấn, xanh dương là liên kết/tiêu đề,
# teal cho dấu kiểm chứng, amber cho cảnh báo diễn giải.
NAVY = "12284C"
BLUE = "1F5F99"
TEAL = "0D9488"
AMBER = "9A6700"
DANGER = "B42318"
DARK = "172033"
SLATE = "475569"
MUTED = "64748B"
GRID = "D6E2EF"
LIGHT = "F3F7FB"
PALE_BLUE = "EAF3FB"
PALE_AMBER = "FFF7E6"
PALE_RED = "FDECEC"
PALE_TEAL = "EAF6F2"
WHITE = "FFFFFF"

BODY_PT = 10.0
TABLE_PT = 8.0
CONTENT_W = 17.7

GEMINI = "google/gemini-3.5-flash-lite"
NANO = "openai/gpt-5.4-nano-2026-03-17"

SYSTEMS = [
    ("oneshot", "One-Shot Dump"),
    ("single_agent", "Single-Agent"),
    ("multi_agent", "V1 legacy"),
    ("multi_agent_v2", "V2 Evidence"),
    ("multi_agent_v3_panel", "V3 Panel"),
    ("multi_agent_v4_relay", "V4 Relay"),
]
SYSTEM_SHORT = dict(SYSTEMS)


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


def set_rfonts(rpr, name: str):
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rfonts.set(qn(f"w:{attr}"), name)


def style_font(run, size: float = BODY_PT, color: str = DARK, bold: bool = False,
               italic: bool = False, name: str = "Calibri"):
    run.font.name = name
    set_rfonts(run._element.get_or_add_rPr(), name)
    run.font.size = Pt(size)
    run.font.color.rgb = rgb(color)
    run.bold = bold
    run.italic = italic


def fmt_p(p, *, before: float = 0, after: float = 2.8, line: float = 1.075,
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep_next: bool = False,
          keep_together: bool = True, left: float | None = None,
          first: float | None = None, right: float | None = None,
          new_page: bool = False):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.alignment = align
    pf.keep_with_next = keep_next
    pf.keep_together = keep_together
    pf.widow_control = True
    if left is not None:
        pf.left_indent = Cm(left)
    if first is not None:
        pf.first_line_indent = Cm(first)
    if right is not None:
        pf.right_indent = Cm(right)
    if new_page:
        pf.page_break_before = True
    return p


def add_rich(p, text: str, size: float = BODY_PT, color: str = DARK,
             bold: bool = False, italic: bool = False):
    """Hỗ trợ **đậm** và `code` trong cùng đoạn văn."""
    parts = re.split(r"(\*\*.*?\*\*|`.*?`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            style_font(r, size, color, bold=True, italic=italic)
        elif part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1])
            style_font(r, max(6.8, size - 0.55), NAVY, bold=bold, italic=False, name="Courier New")
        else:
            r = p.add_run(part)
            style_font(r, size, color, bold=bold, italic=italic)
    return p


def para(text: str, *, size: float = BODY_PT, color: str = DARK,
         before: float = 0, after: float = 3.0, line: float = 1.075,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep_next: bool = False,
         left: float | None = None, first: float | None = None,
         new_page: bool = False, italic: bool = False, bold: bool = False):
    p = doc.add_paragraph()
    fmt_p(p, before=before, after=after, line=line, align=align,
          keep_next=keep_next, left=left, first=first, new_page=new_page)
    add_rich(p, text, size=size, color=color, italic=italic, bold=bold)
    return p


def h1(text: str, *, new_page: bool = False):
    p = doc.add_paragraph(style="Heading 1")
    fmt_p(p, before=0, after=4.2, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT,
          keep_next=True, new_page=new_page)
    r = p.add_run(text)
    style_font(r, 15.8, NAVY, bold=True)
    # đường kẻ xanh dưới tiêu đề trang
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), BLUE)
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def h2(text: str, *, before: float = 4.8):
    p = doc.add_paragraph()
    fmt_p(p, before=before, after=1.8, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT,
          keep_next=True)
    r = p.add_run(text)
    style_font(r, 11.0, BLUE, bold=True)
    return p


def bullet(text: str, *, size: float = BODY_PT, after: float = 2.2,
           color: str = DARK, marker: str = "•", left: float = 0.48):
    p = doc.add_paragraph()
    fmt_p(p, after=after, line=1.06, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
          left=left, first=-0.36)
    r = p.add_run(marker + "  ")
    style_font(r, size + 0.2, TEAL if marker == "•" else BLUE, bold=True)
    add_rich(p, text, size=size, color=color)
    return p


def shade(cell, fill: str):
    tcPr = cell._tc.get_or_add_tcPr()
    old = tcPr.find(qn("w:shd"))
    if old is not None:
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def cell_margins(cell, top=42, left=72, bottom=42, right=72):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for key, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{key}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def table_borders(table, color=GRID, sz="4", inside=True):
    tblPr = table._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    edges = ["top", "left", "bottom", "right"]
    if inside:
        edges += ["insideH", "insideV"]
    for edge in edges:
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def set_table_fixed(table):
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)


def mark_header_row(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


def add_table(headers, rows, widths, *, font_size: float = TABLE_PT,
              align=None, bold_rows=(), highlight_rows=(), header_bg: str = NAVY,
              zebra: bool = True):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_fixed(table)
    table_borders(table)
    align = align or ["left"] * len(headers)
    for j, w in enumerate(widths):
        table.columns[j].width = Cm(w)
    # Header
    hdr = table.rows[0]
    mark_header_row(hdr)
    no_split(hdr)
    for j, head in enumerate(headers):
        c = hdr.cells[j]
        c.width = Cm(widths[j])
        shade(c, header_bg)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell_margins(c, top=52, bottom=50)
        p = c.paragraphs[0]
        fmt_p(p, before=0, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER,
              keep_next=True)
        add_rich(p, head, size=font_size, color=WHITE, bold=True)
    for i, row in enumerate(rows):
        tr = table.rows[i + 1]
        no_split(tr)
        for j, val in enumerate(row):
            c = tr.cells[j]
            c.width = Cm(widths[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell_margins(c)
            fill = WHITE
            if zebra and i % 2 == 1:
                fill = LIGHT
            if i in highlight_rows:
                fill = PALE_BLUE if i not in () else fill
            shade(c, fill)
            p = c.paragraphs[0]
            a = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
                 "right": WD_ALIGN_PARAGRAPH.RIGHT}[align[j]]
            fmt_p(p, before=0, after=0, line=1.0, align=a, keep_together=True)
            add_rich(p, str(val), size=font_size, color=DARK, bold=i in bold_rows)
    return table


def add_callout(title: str, body: str, *, kind: str = "info", width: float = CONTENT_W,
                after: float = 2.6, size: float = BODY_PT):
    styles = {
        "info": (PALE_BLUE, BLUE),
        "warning": (PALE_AMBER, AMBER),
        "danger": (PALE_RED, DANGER),
        "success": (PALE_TEAL, TEAL),
    }
    bg, accent = styles[kind]
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_fixed(table)
    table.columns[0].width = Cm(width)
    cell = table.cell(0, 0)
    cell.width = Cm(width)
    shade(cell, bg)
    cell_margins(cell, top=88, left=154, bottom=88, right=134)
    # Chỉ viền trái nhấn mạnh.
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        if edge == "left":
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "24")
            el.set(qn("w:color"), accent)
        else:
            el.set(qn("w:val"), "nil")
        el.set(qn("w:space"), "0")
        borders.append(el)
    tcPr.append(borders)
    p = cell.paragraphs[0]
    fmt_p(p, before=0, after=1.7 if body else 0, line=1.0,
          align=WD_ALIGN_PARAGRAPH.LEFT, keep_next=True)
    r = p.add_run(title)
    style_font(r, size, accent, bold=True)
    if body:
        lines = body.split("\n")
        for li, line in enumerate(lines):
            p2 = cell.add_paragraph()
            fmt_p(p2, before=0, after=1.0 if li < len(lines) - 1 else 0,
                  line=1.025, align=WD_ALIGN_PARAGRAPH.JUSTIFY if len(lines) == 1 else WD_ALIGN_PARAGRAPH.LEFT)
            add_rich(p2, line, size=size, color=DARK)
    sp = doc.add_paragraph()
    fmt_p(sp, before=0, after=after, line=1.0)
    sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.space_before = Pt(0)
    # Chiều cao đoạn đệm nhỏ, giữ khoảng cách dưới bảng callout.
    style_font(sp.add_run(" "), 1.0, WHITE)
    sp.paragraph_format.line_spacing = Pt(max(1.5, after + 0.8))
    return table


def picture(filename: str, width_cm: float = 17.0):
    p = doc.add_paragraph()
    fmt_p(p, before=2.0, after=1.0, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER,
          keep_next=True)
    p.add_run().add_picture(str(ASSETS / filename), width=Cm(width_cm))
    return p


def caption(text: str):
    p = doc.add_paragraph()
    fmt_p(p, before=0, after=3.0, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_rich(p, text, size=7.9, color=SLATE, italic=True)
    return p


def add_page_field(paragraph, size=7.5):
    def fld(kind):
        r = OxmlElement("w:r")
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), kind)
        r.append(fc)
        paragraph._p.append(r)

    def instr(value):
        r = OxmlElement("w:r")
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = f" {value} "
        r.append(it)
        paragraph._p.append(r)

    fld("begin")
    instr("PAGE")
    fld("separate")
    r = paragraph.add_run("1")
    style_font(r, size, MUTED)
    fld("end")


def nfmt(x, decimals=1, signed=False):
    if signed:
        s = f"{x:+.{decimals}f}"
    else:
        s = f"{x:.{decimals}f}"
    return s.replace(".", ",")


def intfmt(x):
    return f"{int(round(x)):,}".replace(",", ".")


doc = Document()
# Mặc định tài liệu
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(BODY_PT)
normal.font.color.rgb = rgb(DARK)
set_rfonts(normal._element.get_or_add_rPr(), "Calibri")
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.line_spacing = 1.075
for sname in ("Heading 1", "Heading 2", "Heading 3"):
    st = doc.styles[sname]
    st.font.name = "Calibri"
    set_rfonts(st._element.get_or_add_rPr(), "Calibri")
    st.font.color.rgb = rgb(NAVY)

section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.left_margin = Cm(1.65)
section.right_margin = Cm(1.65)
section.top_margin = Cm(1.40)
section.bottom_margin = Cm(1.32)
section.header_distance = Cm(0.58)
section.footer_distance = Cm(0.62)
section.different_first_page_header_footer = True

doc.core_properties.title = "Báo cáo đồ án cuối kỳ NT539.R11 – Đề tài D3 – Bản tổng hợp 2026"
doc.core_properties.subject = "Single-Agent vs Multi-Agent trong chẩn đoán nguyên nhân gốc sự cố mạng"
doc.core_properties.author = "Nhóm 15 – Nguyễn Duy Quốc Bảo; Huỳnh Vũ Khánh Hưng"
doc.core_properties.keywords = "Network RCA; LLM agent; multi-agent; full40; NT539.R11; UIT"
doc.core_properties.comments = "Bản mới tổng hợp 2026; không thay thế báo cáo/số liệu lịch sử."

# Header/footer trang thường
hp = section.header.paragraphs[0]
fmt_p(hp, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT, keep_together=False)
hp.paragraph_format.tab_stops.add_tab_stop(Cm(CONTENT_W), WD_TAB_ALIGNMENT.RIGHT)
r = hp.add_run("NT539.R11  ·  BÁO CÁO ĐỒ ÁN CUỐI KỲ  ·  ĐỀ TÀI D3")
style_font(r, 7.3, MUTED, bold=True)
r = hp.add_run("\tBẢN TỔNG HỢP 2026")
style_font(r, 7.3, BLUE, bold=True)
pPr = hp._p.get_or_add_pPr()
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "5")
bottom.set(qn("w:space"), "3")
bottom.set(qn("w:color"), GRID)
pBdr.append(bottom)
pPr.append(pBdr)

fp = section.footer.paragraphs[0]
fmt_p(fp, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT, keep_together=False)
fp.paragraph_format.tab_stops.add_tab_stop(Cm(CONTENT_W), WD_TAB_ALIGNMENT.RIGHT)
r = fp.add_run("Nhóm 15  ·  Nguyễn Duy Quốc Bảo  ·  Huỳnh Vũ Khánh Hưng")
style_font(r, 7.3, MUTED)
r = fp.add_run("\tTrang ")
style_font(r, 7.3, MUTED)
add_page_field(fp)
r = fp.add_run(" / 10")
style_font(r, 7.3, MUTED)

# Trang bìa dùng header/footer riêng
section.first_page_header.paragraphs[0].text = ""
ffp = section.first_page_footer.paragraphs[0]
fmt_p(ffp, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER, keep_together=False)
r = ffp.add_run("UIT  ·  KHOA MẠNG MÁY TÍNH & TRUYỀN THÔNG  ·  NT539.R11  ·  2026")
style_font(r, 7.1, MUTED)

# ============================== TRANG 1 ==============================
p = para("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN (UIT) – ĐHQG-HCM", size=10.0,
         color=NAVY, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=1.0, line=1.0)
p = para("KHOA MẠNG MÁY TÍNH & TRUYỀN THÔNG", size=9.0, color=BLUE, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=12.0, line=1.0)
p = para("BÁO CÁO ĐỒ ÁN CUỐI KỲ  ·  NT539.R11  ·  AI ỨNG DỤNG TRONG MẠNG & TRUYỀN THÔNG",
         size=9.4, color=TEAL, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=7.0, line=1.0)
p = para("SINGLE-AGENT vs MULTI-AGENT\nTRONG CHẨN ĐOÁN NGUYÊN NHÂN GỐC SỰ CỐ MẠNG",
         size=21.0, color=NAVY, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=5.0, line=1.02)
para("Nghiên cứu thực nghiệm sáu kiến trúc trên 40 kịch bản lỗi có kiểm soát",
     size=11.2, color=BLUE, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=4.0, line=1.0)
p = para(" ", size=1.0, after=3.0, line=1.0)
pPr = p._p.get_or_add_pPr()
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "18")
bottom.set(qn("w:space"), "1")
bottom.set(qn("w:color"), BLUE)
pBdr.append(bottom)
pPr.append(pBdr)

meta = [
    ("Nhóm thực hiện", "Nhóm 15  ·  Nguyễn Duy Quốc Bảo (23520119)  ·  Huỳnh Vũ Khánh Hưng (24520592)"),
    ("Giảng viên hướng dẫn", "Giảng viên môn học NT539.R11"),
    ("Môi trường & mô hình", "Containerlab + FRRouting 10.3.1  ·  N10 (R1–R10, H1–H2)  ·  Gemini 3.5 Flash-Lite và GPT-5.4 Nano"),
    ("Phạm vi báo cáo", "Tổng hợp đồ án; kết quả chính từ đợt đủ 480 ô, các mốc lịch sử được tách biệt và giữ nguyên"),
    ("Ngày hoàn thiện", "27 tháng 12 năm 2026"),
]
t = doc.add_table(rows=len(meta), cols=2)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
t.autofit = False
set_table_fixed(t)
table_borders(t)
for i, (k, v) in enumerate(meta):
    row = t.rows[i]
    no_split(row)
    for j, val in enumerate((k, v)):
        c = row.cells[j]
        c.width = Cm(3.25 if j == 0 else 14.45)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell_margins(c, top=48, left=98, bottom=48, right=98)
        shade(c, PALE_BLUE if j == 0 else WHITE)
        p = c.paragraphs[0]
        fmt_p(p, before=0, after=0, line=1.0,
              align=WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.LEFT)
        add_rich(p, val, size=8.55 if j == 1 else 8.45, color=NAVY if j == 0 else DARK,
                 bold=(j == 0))
t.columns[0].width = Cm(3.25)
t.columns[1].width = Cm(14.45)
sp = para(" ", size=1.0, after=0, line=1.0)
sp.paragraph_format.line_spacing = Pt(6)

add_callout(
    "TÓM TẮT",
    "Đồ án nghiên cứu thực nghiệm đối chứng sáu kiến trúc suy luận cho bài toán tự động chẩn đoán và định vị nguyên nhân gốc sự cố mạng (Network RCA): One-Shot Full Dump, Single-Agent ReAct, Multi-Agent V1 legacy, V2 Evidence-Grounded, V3 Panel và V4 Relay. Mỗi hệ được đánh giá trên 40 kịch bản lỗi sạch thuộc 5 nhóm, cùng hai mô hình Gemini 3.5 Flash-Lite và GPT-5.4 Nano, lab Containerlab + FRRouting, bảy công cụ CLI chỉ đọc và ngân sách tối đa 12 lượt gọi công cụ. Bộ đầy đủ gồm **480 ô**: 160 dòng final20 cũ giữ nguyên, 160 dòng còn lại trên 20 ca mới và 160 dòng lịch sử cho One-Shot/V1 trên đủ 40 ca. Kết quả strict joint cao nhất thuộc **V4 Relay (Gemini 28/40 = 70,0%; Nano 14/40 = 35,0%)**. Tuy nhiên, cả 10 so sánh ghép cặp khám phá đều không đạt sau hiệu chỉnh Holm/Bonferroni; V4 chỉ là tín hiệu dương ở mức mô tả/khám phá, **không phải bằng chứng xác nhận hay nhân quả**. Báo cáo trình bày nền tảng, thiết kế, kết quả, đánh đổi tài nguyên, độ vững và giới hạn diễn giải.",
    kind="info", after=2.0, size=8.95,
)
para("**Từ khóa:** Network Root Cause Analysis; LLM agent; multi-agent; evidence ledger; đánh đổi tài nguyên; hiệu chỉnh đa kiểm định.",
     size=7.8, color=SLATE, align=WD_ALIGN_PARAGRAPH.LEFT, after=0, line=1.0, italic=True)
sp = para(" ", size=1.0, after=0, line=1.0)
sp.paragraph_format.line_spacing = Pt(11)
tiles = doc.add_table(rows=1, cols=3)
tiles.alignment = WD_TABLE_ALIGNMENT.CENTER
tiles.autofit = False
set_table_fixed(tiles)
table_borders(tiles, color="FFFFFF", sz="28")
tile_specs = [
    ("480 / 480", "ô đã khóa  ·  0 lỗi  ·  0 trùng lặp", PALE_BLUE, BLUE),
    ("6 × 40 × 2", "sáu kiến trúc  ·  40 ca  ·  hai model", PALE_TEAL, TEAL),
    ("45 / 45", "kiểm thử offline đạt  ·  dấu vân tay PASS", PALE_AMBER, AMBER),
]
for j, (big, small, bg, accent) in enumerate(tile_specs):
    c = tiles.cell(0, j)
    c.width = Cm(CONTENT_W / 3)
    tiles.columns[j].width = Cm(CONTENT_W / 3)
    shade(c, bg)
    cell_margins(c, top=105, left=130, bottom=102, right=110)
    p = c.paragraphs[0]
    fmt_p(p, before=0, after=1.0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
    r = p.add_run(big)
    style_font(r, 15.0, accent, bold=True)
    p2 = c.add_paragraph()
    fmt_p(p2, before=0, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
    r = p2.add_run(small)
    style_font(r, 7.8, SLATE, bold=True)

# ============================== TRANG 2 ==============================
h1("1. Giới thiệu và câu hỏi nghiên cứu", new_page=True)
para("Trong vận hành mạng doanh nghiệp và trung tâm dữ liệu, sự cố gián đoạn kết nối đòi hỏi kỹ sư phải khoanh vùng, đọc trạng thái nhiều thiết bị và phân biệt lỗi vật lý với lỗi định tuyến hay chính sách chuyển tiếp. Giai đoạn tìm nguyên nhân gốc thường tiêu tốn đáng kể thời gian khôi phục. Các mô hình ngôn ngữ lớn (LLM) mở ra khả năng tự động hóa một phần quy trình này, nhưng một câu trả lời trôi chảy chưa đủ: hệ thống phải gọi đúng công cụ, nhìn đúng thiết bị và kết luận đúng nhóm lỗi.")
para("Đề tài D3 chọn bài toán **chẩn đoán và định vị nguyên nhân gốc sự cố mạng (Network RCA)**. Đầu vào là mô tả sự cố từ góc nhìn người dùng và trạng thái lab có thể quan sát; đầu ra là cặp `(thiết bị lỗi, nhóm nguyên nhân)`. Trên nền một lab ảo hóa, đồ án so sánh kiến trúc tác tử đơn với các cách tổ chức nhiều tác tử dưới cùng bộ công cụ đọc và cùng trần ngân sách. Đóng góp không chỉ là một agent chạy được, mà là **một bộ đo có kiểm soát, có dữ liệu gốc bất biến và có thống kê minh bạch về độ bất định**.")
h2("1.1. Câu hỏi nghiên cứu")
bullet("**RQ1 — Độ chính xác:** Trên cùng 40 kịch bản và mỗi model, sáu kiến trúc đạt tỷ lệ strict joint đến đâu, so với baseline One-Shot và Single-Agent?")
bullet("**RQ2 — Hiệu ứng phối hợp:** V4 Relay và các biến thể multi-agent có cải thiện strict so với Single-Agent ghép cặp trên cùng ca không; hiệu ứng còn sau khi tính bất định và hiệu chỉnh đa kiểm định không?")
bullet("**RQ3 — Đánh đổi:** Mức tăng độ chính xác, nếu có, đi kèm token, chi phí ước tính, độ trễ và số lượt công cụ như thế nào; kết quả có vững qua các lát cắt và có giới hạn diễn giải gì?")
h2("1.2. Đóng góp của đồ án")
bullet("**Nền tảng lab có kiểm chứng:** Containerlab + FRRouting 10.3.1, bảy CLI chỉ đọc, bộ 40 lỗi sạch được gieo và khôi phục tự động; hỗ trợ quy mô N10 và các topology mở rộng N70/N150 cho nghiên cứu khả năng thích ứng.")
bullet("**Sáu kiến trúc và hạ tầng bằng chứng:** từ One-Shot/Single/V1 đến V2 Evidence Ledger, V3 Panel và V4 Relay. Thiết kế V2 lưu raw output vào sổ bằng chứng bất biến; V3 chia việc song song; V4 chuyển tiếp phân cấp có vai Red-Team phản biện.")
bullet("**Bộ đủ 480 ô và phân tích trung thực:** hợp nhất tái sử dụng có kiểm soát với dữ liệu mới, khóa hash, ước lượng Wilson, McNemar/Newcombe và hiệu chỉnh Bonferroni/Holm. Báo cáo tách rõ kết quả khám phá khỏi bằng chứng xác nhận.")
h2("1.3. Quan hệ với các mốc lịch sử")
para("Đồ án phát triển qua nhiều đợt: baseline lab N6, các cấu hình quy mô lớn hơn và gần nhất là đợt tổng hợp sáu hệ trên lab N10. Các tệp lịch sử vẫn được giữ nguyên, không bị ghi đè hay trộn vào 480 dòng phân tích chính. Ở những đợt trước, thứ hạng thay đổi theo quy mô và cách tạo ngữ cảnh; đáng chú ý là One-Shot có lúc mạnh khi toàn bộ dump còn vừa ngân sách, nhưng ở N150 phiên bản Nano bị API từ chối vì đầu vào vượt giới hạn context. Đó là lý do báo cáo không suy rộng thứ hạng từ N6/N10 sang N70/N150 mà xem mỗi cấu hình là một điều kiện thực nghiệm riêng. Bản tổng hợp này lấy **full40** làm kết quả chính, đồng thời giữ các bài học vận hành và giới hạn ngoại suy làm bối cảnh.")

# ============================== TRANG 3 ==============================
h1("2. Nền tảng thực nghiệm: lab, công cụ và bộ lỗi", new_page=True)
h2("2.1. Lab Containerlab + FRRouting")
para("Môi trường mặc định của bản tổng hợp là **N10** gồm mười router FRRouting 10.3.1 (`R1`–`R10`) và hai host `H1` (Alpine) – `H2` (Nginx HTTP:80), chia làm hai vùng tự trị: **AS 65001** (Site A) và **AS 65002** (Site B), chạy OSPF nội vùng, eBGP liên vùng và lọc gói bằng iptables. Lab được vận hành trên Linux/WSL2 Ubuntu 24.04 qua Containerlab; các topology N70 và N150 được sinh riêng để nghiên cứu khả năng mở rộng, không dùng thay cho bộ dữ liệu chính. Mỗi ca thực nghiệm đều có kiểm tra sức khỏe bằng ping, HTTP và traceroute trước và sau khi gieo lỗi.")
h2("2.2. Bảy công cụ CLI chỉ đọc")
para("Mọi tương tác với lab đi qua bảy công cụ chỉ đọc, được ghi lại trong `tool_trace`. Cùng một danh mục này được cung cấp cho các kiến trúc tác tử, nhằm tách khả năng điều phối khỏi khác biệt công cụ.", after=2.0)
tools_rows = [
    ("ping(src, dst)", "Kiểm tra kết nối L3 và mất gói giữa hai đầu", "L1/L3"),
    ("traceroute(src, dst)", "Quan sát lộ trình từng chặng tới đích", "Đường đi"),
    ("show_ip_route(node)", "Bảng định tuyến: connected, OSPF, BGP", "Control plane"),
    ("show_ip_ospf_neighbor(node)", "Trạng thái láng giềng OSPF (Full, Exstart…) và giao diện", "OSPF"),
    ("show_ip_bgp_summary(node)", "Trạng thái phiên eBGP giữa hai AS", "BGP"),
    ("show_running_config(node, section)", "Cấu hình đang chạy và iptables, có chọn phần", "Cấu hình/ACL"),
    ("check_interface_status(node, iface)", "Địa chỉ IP, liên kết, trạng thái giao diện", "Interface/TC"),
]
add_table(["Công cụ", "Thông tin quan sát chính", "Tầng"], tools_rows,
          [5.15, 9.35, 3.2], font_size=8.15, align=["left", "left", "center"])
para(" ", size=1.0, after=0, line=1.0).paragraph_format.line_spacing = Pt(4)
h2("2.3. Bộ 40 kịch bản lỗi sạch")
para("Bộ benchmark gồm **40 ca cố định**, chia đều 5 nhóm × 8 ca. Mỗi ca được sinh có kiểm soát bởi mã Python, có ground truth và hàm khôi phục. Thiết kế chống rò rỉ loại bỏ mọi gợi ý về lỗi; tác tử chỉ nhận triệu chứng từ phía người dùng (ví dụ H1 không truy cập được HTTP H2:80).", after=2.0)
fault_rows = [
    ("Physical_Link", "8", "Tắt liên kết (`ip link set down`) hoặc mất gói 60–70%; làm đứt đường vật lý."),
    ("OSPF_Error", "8", "Xóa cấu hình mạng, đặt passive-interface, lệch MTU/area/timer hoặc sai láng giềng."),
    ("BGP_Error", "8", "Sai remote-as, shutdown phiên, chặn TCP 179, thiếu network advertisement, sai neighbor IP."),
    ("ACL_Error", "8", "Chèn rule `iptables FORWARD DROP` chặn ICMP/HTTP, gồm cả trường hợp rule shadowing."),
    ("Interface_IP_Error", "8", "Sai gateway/địa chỉ IP, trùng IP, sai subnet mask, giao diện bị admin shutdown."),
]
add_table(["Nhóm lỗi", "Số ca", "Cơ chế gieo lỗi tiêu biểu"], fault_rows,
          [3.1, 1.2, 13.4], font_size=8.15, align=["left", "center", "left"])
para(" ", size=1.0, after=0, line=1.0).paragraph_format.line_spacing = Pt(4)
add_callout("Kiểm soát nhiễu thực nghiệm",
            "Sau mỗi ca, hàm revert khôi phục cấu hình và health-check xác nhận lại ping, HTTP, traceroute trước ca kế tiếp. Lượt gọi công cụ là read-only; mọi lỗi hạ tầng được ghi riêng khỏi lỗi suy luận. Mỗi ô của ma trận full40 có đúng 40 ca, không bỏ ca xấu hay thay thế sau khi thấy kết quả.",
            kind="info", after=0, size=8.55)

# ============================== TRANG 4 ==============================
h1("3. Sáu kiến trúc được đánh giá", new_page=True)
para("Ba hệ đầu tiên — One-Shot Full Dump, Single-Agent ReAct và Multi-Agent V1 legacy — là baseline được công bố trong các đợt trước. Đợt full40 giữ nguyên cách chấm và bổ sung ba biến thể mới nhằm kiểm tra các giả thuyết thiết kế khác nhau: bằng chứng gốc (V2), chia việc song song (V3) và chuyển tiếp phân cấp có phản biện (V4). Sự khác biệt được tóm tắt dưới đây; mọi hệ đều nhận cùng định dạng đầu vào/đầu ra và bị chấm bằng cùng evaluator strict.")
arch_rows = [
    ("One-Shot Dump", "Đọc dump tĩnh toàn lab một lần rồi dự đoán trực tiếp; không gọi công cụ.", "0 tool; dump được chuẩn bị trước"),
    ("Single-Agent", "Một tác tử ReAct lặp Thought–Action–Observation, tự chọn công cụ và tự kết luận.", "Tối đa 12 tool; ngữ cảnh tích lũy"),
    ("V1 legacy", "Planner điều phối, Investigator gọi công cụ, Verifier phản biện có thể lặp vòng.", "Tổng ≤12 tool; baseline đã công bố"),
    ("V2 Evidence", "Planner–Investigator–Verifier; raw CLI được lưu vào Evidence Ledger bất biến, Planner/Verifier đọc trực tiếp bản gốc.", "10 tool khám phá + 2 dự trữ Verifier; đọc/tìm local không tính"),
    ("V3 Panel", "Ba chuyên gia song song, độc lập: data-plane/interface, control-plane định tuyến, policy/edge. Judge đọc raw và phân xử.", "Chia tổng 12 tool; không có vòng reject–retry"),
    ("V4 Relay", "Surveyor → Mechanism Analyst → Red-Team Reviewer: chuyển tiếp raw, phân tích cơ chế, vai sau cố bác bỏ và có quyền sửa.", "Ngân sách chặn theo ba chặng; không kênh quay lại Surveyor"),
]
add_table(["Hệ", "Cơ chế phối hợp", "Ngân sách / kiểm chứng"], arch_rows,
          [2.75, 10.65, 4.3], font_size=8.15, align=["left", "left", "left"],
          bold_rows=(), highlight_rows=(5,))
para(" ", size=1.0, after=0, line=1.0).paragraph_format.line_spacing = Pt(5)
h2("3.1. Ý tưởng thiết kế và điều kiện so sánh")
bullet("**Từ tóm tắt sang bằng chứng gốc:** V1 truyền cho nhau tóm tắt do model viết. V2 lưu nguyên output công cụ kèm hash, cho phép mở lại raw và buộc Verifier kiểm tra mọi ứng viên, kể cả ứng viên bị ép kết thúc. V3 và V4 thừa hưởng Evidence Ledger để mọi kết luận truy vết được về quan sát gốc.")
bullet("**Đa dạng nhờ phân vai:** V3 tạo ba lát cắt độc lập và để Judge hòa giải; V4 tạo chiều sâu nhờ ba chặng có mục tiêu khác nhau và quyền sửa ở Red-Team. V4 khác V2 ở chỗ không có vòng lặp Planner–Verifier; khác V3 ở chỗ tuần tự và phân cấp thay vì song song.")
bullet("**Phạm vi so sánh:** Đây là so sánh hiệu năng của **gói phối hợp** dưới cùng ngân sách trần, không phải thí nghiệm tách từng nhân tố nhân quả. Số token, độ trễ và chi phí có thể khác dù cùng trần tool; vì vậy chúng được báo cáo như các đánh đổi, không dùng để tuyên bố một cơ chế đơn lẻ gây ra khác biệt.")
add_callout("Điểm cần lưu ý khi đọc thiết kế",
            "V2, V3 và V4 là những kiến trúc mới được đánh giá **lần đầu trong cùng đợt khám phá**; không có kết luận xác nhận nào được rút ra chỉ từ việc V4 có điểm cao nhất. Các tên gọi V1–V4 là phiên bản kiến trúc, không phải bốn lần lặp độc lập của cùng một quy trình.",
            kind="warning", after=0, size=8.45)

# ============================== TRANG 5 ==============================
h1("4. Giao thức full40, thống kê và toàn vẹn dữ liệu", new_page=True)
h2("4.1. Ma trận 480 ô và ba nguồn raw")
para("Ma trận đích gồm **6 hệ × 40 ca × 2 model = 480 lượt**, mỗi ô đúng 40 ca. Để không chạy lại hay sửa dữ liệu đã quan sát, 160 dòng final20 cũ được tái sử dụng nguyên byte; phần còn thiếu được bổ sung theo prereg mở rộng. Ba tệp raw được nối nguyên byte theo thứ tự để tạo tệp phân tích duy nhất, sau đó kiểm tra số khóa, trùng lặp và lỗi.")
source_rows = [
    ("final_holdout20_v1.jsonl", "160 dòng: Single, V2, V3, V4 trên 20 ca đầu × 2 model", "Tái sử dụng nguyên byte; đã biết, không phải holdout mù"),
    ("final_extension_remaining20_v1.jsonl", "160 dòng: bốn hệ đó trên 20 ca còn lại × 2 model", "Thu mới theo prereg mở rộng"),
    ("legacy_full40_v1.jsonl", "160 dòng: One-Shot và V1 legacy trên đủ 40 ca × 2 model", "Chạy bằng mã hiện tại; giữ raw làm bằng chứng"),
]
add_table(["Tệp nguồn", "Phạm vi dòng", "Vai trò trong thiết kế"], source_rows,
          [5.35, 7.15, 5.2], font_size=8.05, align=["left", "left", "left"])
para(" ", size=1.0, after=0, line=1.0).paragraph_format.line_spacing = Pt(4)
para("Kết quả hợp nhất có **480 dòng, 480 khóa duy nhất, 0 lỗi, 0 trùng lặp, 0 abstention**; tổng 20.639.795 token theo metadata. Đây là dữ liệu một lần chạy trên mỗi ô, không phải nhiều seed; do đó độ bất định của nhà cung cấp theo thời điểm không được ước lượng trực tiếp.", after=3.0)
h2("4.2. Chỉ số, kiểm định và nguyên tắc diễn giải")
bullet("**Strict joint** là tiêu chí chính: dự đoán đúng cả thiết bị lỗi và nhóm nguyên nhân. Các thành phần Top-1 thiết bị, Root cause và bằng chứng gốc được báo cáo kèm; `evidence-backed` đòi hỏi strict và thiết bị ground truth thực sự xuất hiện trong `tool_trace`.")
bullet("**Bất định và ghép cặp:** khoảng Wilson 95% cho từng tỷ lệ; so sánh mỗi ứng viên với Single-Agent trên cùng ca bằng McNemar chính xác hai phía; khác biệt điểm phần trăm có KTC Newcombe 95%. Mười so sánh strict (5 ứng viên × 2 model) tạo thành họ khám phá khai báo trước; kiểm định Bonferroni và Holm kiểm soát FWER ở mức 0,05.")
bullet("**Không hậu kiểm chọn lọc:** không bỏ One-Shot khỏi họ để tìm ý nghĩa, không đổi tiêu chí sau khi thấy p. p > 0,05 không chứng minh hai hệ tương đương; KTC rộng phản ánh n=40. Các lát cắt và category chỉ là mô tả độ vững, không phải xác nhận.")
h2("4.3. Khóa giao thức và sai lệch vận hành")
para("Prereg mở rộng, biên nhận hash, manifest nguồn, raw, CSV, tóm tắt và bản kiểm định cuối đều được lưu. Các phiên bản orchestrator resume v2–v4 chỉ thay cơ chế checkpoint/đường dẫn/cổng ngân sách khởi động, không thay đổi inference hay chấm điểm. Đợt chạy từng có sự cố đường dẫn, deploy WSL nguội và cổng ngân sách tạm dừng; từng sự cố được ghi biên bản và khắc phục trước khi tiếp tục. V4 kết thúc với 10/10 chunk mã thoát 0, trạng thái `all_chunks_complete`.")
add_callout("Cảnh báo phạm vi bằng chứng",
            "Đây là nghiên cứu **khám phá/độ phủ**, không phải một holdout mù mới. Final20 đã được quan sát trong đợt trước; ở 20 ca bổ sung, chỉ 11 ca chưa từng xuất hiện, còn 9 ca đã từng gặp trong pilot/smoke. Vì vậy kể cả khi đủ 480 ô, kết quả không được nâng cấp thành bằng chứng xác nhận hay nhân quả.",
            kind="warning", after=0, size=8.45)

# ============================== TRANG 6 ==============================
h1("5. Kết quả chính trên 480 ô", new_page=True)
para("Mười hai ô đều có đủ 40 ca và không có lỗi/abstention. Bảng 1 tóm tắt tỷ lệ strict, KTC Wilson 95% và các thành phần điểm; Hình 1 xếp các hệ theo mức strict của Gemini. Màu xanh biểu diễn Gemini 3.5 Flash-Lite, màu cam biểu diễn GPT-5.4 Nano.")
wilson = {(r["model"], r["system"]): r for r in EXTRA["wilson_cells"]}
rows = []
for mk, mlabel in ((GEMINI, "Gemini"), (NANO, "Nano")):
    for sysname, slabel in SYSTEMS:
        r = wilson[(mk, sysname)]
        s, t, rc, ev = (r["strict_joint_correct"], r["top1_device_correct"],
                        r["root_cause_correct"], r["evidence_backed_correct"])
        rows.append((
            mlabel, slabel, f"{s['k']}/40", f"{nfmt(s['pct'])}%",
            f"[{nfmt(s['low_pct'])}; {nfmt(s['high_pct'])}]",
            f"{nfmt(t['pct'])}%", f"{nfmt(rc['pct'])}%", f"{nfmt(ev['pct'])}%",
        ))
add_table(["Model", "Hệ", "Strict", "Strict %", "KTC Wilson 95% (%)", "Top-1 thiết bị", "Root cause", "Bằng chứng gốc"],
          rows, [1.25, 2.75, 1.05, 1.45, 3.15, 2.25, 2.05, 2.75], font_size=7.75,
          align=["left", "left", "center", "center", "center", "center", "center", "center"],
          bold_rows=(5, 11), highlight_rows=(5, 11))
para(" ", size=1.0, after=0, line=1.0).paragraph_format.line_spacing = Pt(2)
picture("strict_accuracy.png", width_cm=16.7)
caption("Hình 1. Tỷ lệ strict joint đúng trên 40 ca mỗi ô (12 ô, 480 dòng đã khóa). Nguồn: `full40_extra_stats.json` dẫn xuất từ raw full40.")
bullet("**V4 Relay đứng đầu điểm strict ở cả hai model:** 28/40 (70,0%) với Gemini và 14/40 (35,0%) với Nano. KTC Wilson còn rộng (54,6–81,9% và 22,1–50,5%), phù hợp cỡ mẫu 40; khoảng cách điểm chưa phải bằng chứng xác nhận.")
bullet("**Các vị trí còn lại:** One-Shot đứng thứ hai ở cả hai model (52,5% và 32,5%); V3 Panel đạt 60,0% ở Gemini nhưng chỉ 17,5% ở Nano. V2 Evidence thấp nhất ở cả hai (40,0% và 12,5%). One-Shot không gọi tool nhưng dùng dump dựng sẵn, nên không so chi phí như một quy trình trọn gói.")
bullet("**Bằng chứng gốc:** chỉ một ô lệch giữa strict và evidence-backed: Nano V3 có 7 ca strict đúng nhưng bằng chứng gốc đạt 6/40 (15,0%); các ô còn lại bằng nhau. Đây là cảnh báo chất lượng truy vết, không phải bằng chứng nhân quả của cơ chế nào.")

# ============================== TRANG 7 ==============================
h1("6. So sánh ghép cặp và hiệu chỉnh đa kiểm định", new_page=True)
para("Bảng 2 so sánh từng ứng viên với Single-Agent trên cùng 40 ca và cùng model. Δ là hiệu điểm phần trăm (ứng viên − Single); KTC Newcombe 95% cho Δ phép đo độ bất định của khác biệt. Cột “Chỉ ứng viên / chỉ Single” đếm các ca bất đồng; hai cột đầu là số ca cùng đúng hoặc cùng sai. McNemar chính xác hai phía cho p thô; Bonferroni nhân 10 và Holm hiệu chỉnh theo bậc. Họ 10 kiểm định gồm cả One-Shot được khai báo trước.")
paired = {(r["model"], r["candidate"]): r for r in EXTRA["paired_strict_n40"]}
prows = []
for mk, mlabel in ((GEMINI, "Gemini"), (NANO, "Nano")):
    for sysname in ("oneshot", "multi_agent", "multi_agent_v2", "multi_agent_v3_panel", "multi_agent_v4_relay"):
        r = paired[(mk, sysname)]
        ci = f"[{nfmt(r['delta_ci_low_pp'])}; {nfmt(r['delta_ci_high_pp'])}]"
        pval = f"{r['mcnemar_exact_p']:.5f}".replace(".", ",")
        holm = f"{r['holm_p']:.5f}".replace(".", ",")
        bonf = f"{r['bonferroni_p']:.5f}".replace(".", ",")
        if r["holm_p"] >= 0.999995:
            holm = "1,00000"
        if r["bonferroni_p"] >= 0.999995:
            bonf = "1,00000"
        prows.append((mlabel, SYSTEM_SHORT[sysname], nfmt(r["delta_pp"], 1, True), ci,
                      f"{r['candidate_only']} / {r['single_only']}", pval, holm, bonf))
add_table(["Model", "Ứng viên so với Single", "Δ (điểm %) ", "KTC Newcombe 95% (điểm %)",
           "Chỉ UV / chỉ Single", "p thô", "Holm", "Bonferroni"],
          prows, [1.25, 2.75, 1.65, 3.4, 2.4, 1.85, 2.2, 2.2], font_size=7.95,
          align=["left", "left", "center", "center", "center", "center", "center", "center"],
          bold_rows=(4, 9), highlight_rows=(4, 9))
para(" ", size=1.0, after=0, line=1.0).paragraph_format.line_spacing = Pt(3)
add_callout("Không so sánh nào sống sót sau hiệu chỉnh",
            "V4 có Δ dương rõ về điểm ở cả hai model: Gemini +22,5 điểm % và Nano +20,0 điểm %, với KTC 95% đều nằm trên 0. Tuy nhiên chỉ Gemini có p thô nhỏ hơn 0,05 (0,03516); Nano có p thô 0,05737. Sau Holm/Bonferroni, p nhỏ nhất của cả họ là 0,35156 — lớn hơn 0,05. Vì vậy **không bác bỏ giả thuyết không khác biệt cho bất kỳ so sánh nào**.",
            kind="danger", after=3.0, size=8.45)
bullet("**V4 — tín hiệu dương nhưng chưa xác nhận:** KTC Newcombe dương ở cả hai model; p thô của Gemini < 0,05 còn Nano > 0,05. Sự khác biệt giữa KTC và McNemar gần biên cho thấy không nên dựa vào một ngưỡng đơn lẻ; kết luận sau hiệu chỉnh là chưa đủ bằng chứng xác nhận.")
bullet("**Các ứng viên khác:** V3 có Δ +12,5 điểm % (Gemini) và +2,5 (Nano), KTC đều chứa 0, p thô 0,33231 và 1,00000. V2 âm nhẹ (−7,5 và −2,5) nhưng KTC rộng chứa 0; không thể kết luận V2 kém hơn hay tương đương. V1 và One-Shot có p thô lớn, sau hiệu chỉnh đều bằng 1.")
bullet("**Về phát biểu khoa học:** kết quả cho phép nói V4 “dẫn đầu theo điểm trong mẫu khám phá” và “có tín hiệu cần kiểm chứng lại”, không cho phép nói V4 vượt trội đã được xác nhận, không nói nhân quả, và cũng không nói các hệ tương đương từ p lớn.")

# ============================== TRANG 8 ==============================
h1("7. Đánh đổi tài nguyên và dấu vết quy trình", new_page=True)
para("Bảng 3 báo cáo token, chi phí theo metadata usage, độ trễ trung bình, số công cụ và số lượt chạm trần ngân sách (`hit_cutoff`) cho từng ô. Đây là các đại lượng mô tả; chi phí không phải hóa đơn, độ trễ không tách tuyệt đối thời gian suy luận khỏi lab và hạ tầng.")
rs = {(r["model"], r["system"]): r for r in EXTRA["resources_and_status"]}
rrows = []
for mk, mlabel in ((GEMINI, "Gemini"), (NANO, "Nano")):
    for sysname, slabel in SYSTEMS:
        r = rs[(mk, sysname)]
        rrows.append((
            mlabel, slabel, intfmt(r["total_tokens_avg"]),
            f"{r['cost_usd_avg']:.5f}".replace(".", ","),
            f"{r['cost_usd_total']:.6f}".replace(".", ","),
            nfmt(r["latency_s_avg"], 2), nfmt(r["tool_calls_count_avg"], 2),
            f"{r['hit_cutoff_count']}/40",
        ))
add_table(["Model", "Hệ", "Token TB", "USD TB", "USD tổng", "Độ trễ TB (s)", "Tool TB", "hit_cutoff"],
          rrows, [1.55, 2.2, 2.15, 1.95, 2.15, 2.25, 1.75, 1.7], font_size=7.7,
          align=["left", "left", "right", "right", "right", "right", "right", "center"],
          bold_rows=(5, 11), highlight_rows=(5, 11))
para(" ", size=1.0, after=0, line=1.0).paragraph_format.line_spacing = Pt(3)
para("**Tổng theo metadata:** 20.639.795 token và **6,345362 USD** ước tính cho 480 lượt; phần mới 320 dòng chiếm **3,804903 USD**. Đây là tổng trường chi phí ước tính theo token, không đồng nhất với số dư quota proxy và không thay thế hóa đơn nhà cung cấp.", after=3.0)
bullet("**V4 so với Single cùng model:** Gemini gần như tương đương về tài nguyên (token ×0,99; latency ×0,99; tool ×0,83) nhưng chi phí ước tính ×1,10. Nano tiêu token ×1,69, latency ×1,13, tool ×0,97 và chi phí ×1,84. Tín hiệu điểm của V4 do đó đi kèm mức tăng chi phí nhỏ ở Gemini nhưng đáng kể ở Nano.")
bullet("**Các đánh đổi khác:** V2 tiêu token ×2,93 và chi phí ×3,26 so với Single trên Nano nhưng strict không tăng (5/40 so với 6/40); trên Gemini chi phí ×0,92, strict thấp hơn. V3 trên Gemini tăng chi phí nhẹ ×1,01, nhanh hơn (21,34 s so với 30,11 s) và strict 24/40 so với 19/40; trên Nano chi phí ×1,82 nhưng strict 7/40. Đây là tương quan mô tả, không phải ước lượng nhân quả.")
bullet("**Chạm trần không đồng nghĩa sai:** V4 chạm trần ở 36/40 lượt Gemini và 40/40 lượt Nano, vẫn đạt strict cao nhất. V3 chạm trần 40/40 cả hai model nhưng strict chỉ 24 và 7 ca. `hit_cutoff` là trạng thái quy trình; không dùng nó làm thước đo độ chính xác hay bằng chứng chất lượng cơ chế.")
bullet("**Lưu ý phạm vi chi phí:** One-Shot có token/latency thấp vì nhận dump đã dựng sẵn nhưng chi phí thu thập dump, thời gian chuẩn bị và giới hạn context không nằm trong bảng. Vì vậy không so sánh kinh tế trực tiếp One-Shot với các tác tử truy vấn lab.")

# ============================== TRANG 9 ==============================
h1("8. Độ vững theo lát cắt và các đe dọa diễn giải", new_page=True)
h2("8.1. Hai lát cắt chính trên 20 ca")
slice_keys = {"final20_main_only_n20": "final20", "extension_remaining20_main_only_n20": "extension20"}
slices = {(slice_keys[k], r["model"], r["candidate"]): r for k in slice_keys for r in EXTRA["slices"][k]}
srows = []
for mk, mlabel in ((GEMINI, "Gemini"), (NANO, "Nano")):
    # Single baseline lấy từ single_correct của bất kỳ cặp nào trong cùng lát.
    single_final = slices[("final20", mk, "multi_agent_v2")]["single_correct"]
    single_ext = slices[("extension20", mk, "multi_agent_v2")]["single_correct"]
    srows.append((mlabel, "Single-Agent", f"{single_final}/20", f"{single_ext}/20", f"{single_final + single_ext}/40"))
    for sysname, slabel in (("multi_agent_v2", "V2 Evidence"), ("multi_agent_v3_panel", "V3 Panel"), ("multi_agent_v4_relay", "V4 Relay")):
        rf = slices[("final20", mk, sysname)]
        re_ = slices[("extension20", mk, sysname)]
        srows.append((mlabel, slabel, f"{rf['candidate_correct']}/20", f"{re_['candidate_correct']}/20",
                      f"{rf['candidate_correct'] + re_['candidate_correct']}/40"))
add_table(["Model", "Hệ", "final20 (đã biết)", "extension20 (mới)", "Tổng strict /40"],
          srows, [2.0, 3.8, 4.0, 4.0, 3.9], font_size=8.2,
          align=["left", "left", "center", "center", "center"],
          bold_rows=(3, 7), highlight_rows=(3, 7))
para(" ", size=1.0, after=0, line=1.0).paragraph_format.line_spacing = Pt(3)
para("V4 cao hơn Single ở **cả bốn lát cắt** (12 so với 8; 16 so với 11 trên Gemini; 5 so với 3; 9 so với 3 trên Nano) và là hệ duy nhất có Δ dương nhất quán theo mô tả. V3 nhỉnh hơn ở Gemini nhưng không rõ ở Nano; V2 không cải thiện. Các lát cắt nối trực tiếp với điểm đầy đủ và không độc lập thống kê, nên đây là kiểm tra độ vững mô tả, không phải hai lần nhân bản xác nhận. Phân tích theo năm category (n=8 mỗi ô) chỉ nên đọc như bản đồ ca khó: không hệ nào trội ở mọi nhóm và chênh lệch vài ca không đủ cho kết luận nhân quả.", after=3.0)
h2("8.2. Các đe dọa đối với diễn giải")
bullet("**Không phải holdout mù:** final20 đã được quan sát; trong 20 ca bổ sung chỉ 11 ca chưa từng xuất hiện, 9 ca từng xuất hiện ở pilot/smoke. V4 là ứng viên nổi bật được chọn từ cùng tập dữ liệu khám phá, nên kỳ vọng hiệu ứng có thể bị phóng đại khi lặp lại.")
bullet("**Bất định hữu hạn và nhiễu nhà cung cấp:** n=40 mỗi ô, mỗi ô chỉ một lần chạy; không có nhiều seed hay nhiều lần lặp để tách biến thiên API khỏi kiến trúc. KTC rộng, lát cắt n=20 và category n=8 nhỏ; p gần ngưỡng dễ đảo dấu. Hiệu chỉnh chỉ áp dụng đúng họ 10 kiểm định chính, không biến các phân tích phụ thành xác nhận.")
bullet("**Ngoại suy hạn chế:** chỉ hai model, một lab mô phỏng N10, 40 ca cố định trong năm nhóm lỗi được thiết kế. Các đợt N6/N10/N70/N150 và pilot n=5 cho thấy thứ hạng nhạy với quy mô/ngân sách; không gộp chúng vào đây và không suy rộng sang mạng sản xuất, model khác hay lỗi ngoài phân phối.")
bullet("**Đo lường chưa trọn vẹn:** strict là nhãn nhị phân thô; `failure_modes` và `hit_cutoff` là heuristic mô tả, không phải chẩn đoán nhân quả. Chi phí lấy từ usage metadata, không phải hóa đơn/quota thực; độ trễ phụ thuộc proxy, mạng và lab. Chi phí chuẩn bị dump của One-Shot bị loại khỏi phép so sánh token công cụ.")
add_callout("Điều kiện diễn giải bắt buộc",
            "V4 cao nhất theo điểm ở cả hai model trong bộ 480 ô. Đây là **tín hiệu khám phá**: các KTC ghép cặp dương nhưng không có so sánh nào đạt sau hiệu chỉnh đa kiểm định. Không được phát biểu V4 đã vượt trội được xác nhận, không suy luận nhân quả, và không suy rộng ra ngoài phạm vi dữ liệu đã mô tả.",
            kind="danger", after=0, size=8.5)

# ============================== TRANG 10 ==============================
h1("9. Kết luận, khuyến nghị và tái lập", new_page=True)
h2("9.1. Kết luận")
bullet("**Giá trị kỹ thuật:** đồ án đã xây dựng được một nền tảng lab có kiểm chứng, sáu kiến trúc agent dùng chung bộ công cụ đọc và một quy trình khóa dữ liệu từ raw đến báo cáo. Bộ full40 đạt **480/480 ô, 480 khóa duy nhất, 0 lỗi, 0 trùng lặp**; 45 test offline và kiểm tra dấu vân tay cuối đều đạt. Đây là nền tảng có thể tái lập và mở rộng.")
bullet("**Giá trị khoa học:** V4 Relay đạt strict cao nhất ở cả hai model (Gemini 70,0%; Nano 35,0%) và có Δ ghép cặp dương ở cả hai, tăng ở cả bốn lát cắt. Tuy nhiên chỉ Gemini đạt p thô < 0,05; không so sánh nào sống sót Holm/Bonferroni, và kết luận phải dừng ở mức **tín hiệu khám phá cần kiểm chứng**, không phải xác nhận hay nhân quả. V2 Evidence không cải thiện điểm trung bình dù có hạ tầng truy vết nguyên bản, nhắc rằng cơ chế bằng chứng tốt cần đi cùng ngân sách và chiến lược sử dụng hiệu quả.")
bullet("**Bài học về đánh đổi:** không có kiến trúc nào vừa đúng nhất vừa rẻ nhất trên mọi model. V4 trên Nano tăng chi phí ×1,84 so với Single; V3 có lợi thế riêng ở Gemini; V1 legacy chỉ rẻ hơn Single trên Gemini (×0,56) nhưng đắt hơn trên Nano (×1,32). One-Shot vẫn là baseline mạnh về độ chính xác khi dump tĩnh phù hợp ngân sách context, nhưng không phải quy trình miễn phí chuẩn bị. Vì vậy lựa chọn kiến trúc phải gắn với ngân sách và môi trường triển khai cụ thể.")
h2("9.2. Khuyến nghị nghiên cứu tiếp")
para("**(1) Xác nhận trên dữ liệu mới:** prereg một họ kiểm định nhỏ, hợp lý, rồi thu thập ca độc lập hoặc nhiều seed/lần lặp trên cả hai model; báo cáo toàn bộ thanh ghi, kể cả kết quả không thuận lợi. **(2) Tăng độ chính xác của ước lượng:** nhiều lần lặp mỗi ô để tách biến thiên nhà cung cấp, tiền đăng ký đơn vị phân tích và sức mạnh; không chọn ngưỡng sau khi thấy dữ liệu. **(3) Đánh giá chi phí trọn vòng đời:** tính cả thời gian/công sức thu thập dump, proxy/lab, token và độ trễ; thêm model, quy mô mạng và phân phối lỗi rộng hơn. **(4) Phân tích cơ chế:** ablation có kiểm soát cho Evidence Ledger, Panel và Red-Team sẽ giúp phân biệt vai trò của từng thành phần thay vì chỉ xếp hạng gói phối hợp.")
h2("9.3. Nguồn kiểm chứng trong repo")
artifact_box = (
    "GitHub: https://github.com/baongdqu/nt539-d3-network-rca  ·  commit mã nguồn và full40: efd93dc\n"
    "Raw hợp nhất: results/arch_compare/full40_six_systems_v1.jsonl (480 dòng).\n"
    "Khóa & kiểm định: results/arch_compare/full40_six_systems_v1_manifest.json; full40_final_verification_v1.json.\n"
    "Phân tích & báo cáo: results/arch_compare/REPORT_FULL40_SIX_SYSTEMS.md; full40_extra_stats.json.\n"
    "Đăng ký & vận hành: prereg, receipt, registration v2–v4 và các incident JSON trong cùng thư mục arch_compare."
)
add_callout("Artifact và cách tái lập", artifact_box, kind="success", after=2.0, size=8.15)
h2("Tài liệu tham khảo")
refs = [
    "[1] Y. Yao et al., “ReAct: Synergizing Reasoning and Acting in Language Models,” ICLR 2023, arXiv:2210.03629.",
    "[2] N. Shinn et al., “Reflexion: Language Agents with Verbal Reinforcement Learning,” NeurIPS 2023, arXiv:2303.11366.",
    "[3] Containerlab Documentation. https://containerlab.dev/ (truy cập 27/12/2026).",
    "[4] FRRouting Project. FRRouting User Guide. https://docs.frrouting.org/ (truy cập 27/12/2026).",
    "[5] LangChain & LangGraph Documentation. Multi-agent systems. https://langchain-ai.github.io/langgraph/ (truy cập 27/12/2026).",
    "[6] Nhóm 15. Mã nguồn, raw, prereg và bằng chứng kiểm định NT539.R11 – Đề tài D3. GitHub: baongdqu/nt539-d3-network-rca.",
]
for ref in refs:
    p = para(ref, size=7.9, color=SLATE, after=1.0, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.first_line_indent = Cm(-0.45)

# Sanity: đúng số trang kỳ vọng khi PDF được tính; nội dung dưới đây không ghi đè nguồn.
assert len(doc.element.xpath('.//w:tbl')) >= 8
assert len(doc.element.xpath('.//w:drawing')) == 1
assert MANIFEST["combined_raw"]["rows"] == 480
assert EXTRA["paired_strict_n40"] and len(EXTRA["paired_strict_n40"]) == 10
assert STATUS["stage"] == "all_chunks_complete" and all(c["returncode"] == 0 for c in STATUS["chunks"])
OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print("WROTE", OUT.relative_to(ROOT), OUT.stat().st_size)
