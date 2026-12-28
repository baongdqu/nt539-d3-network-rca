#!/usr/bin/env python3
"""Dung lai bao cao mau Canva voi ket qua full40 sau kien truc.

Template goc khong bi sua. Phan bia, logo, header/footer, kho giay va vien trang
duoc tai su dung tu `xyz Bao_cao_do_an_mon_hoc.docx`; phan than duoc viet moi
tu cac so lieu da khoa trong deliverables/NT539_D3_2026/manifest.json.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "xyz Bao_cao_do_an_mon_hoc.docx"
OUT_DIR = ROOT / "deliverables" / "NT539_D3_2026"
OUT_DOCX = OUT_DIR / "REPORT_NT539_D3_2026_CANVA_FULL40.docx"
CHART = OUT_DIR / "assets" / "strict_accuracy.png"

# Doi chung voi trang sau khi render; cap nhat tu danh sach heading trong PDF.
TOC_PAGES = {
    "TÓM TẮT": "3",
    "Chương I. TỔNG QUAN.": "3",
    "1. Giới thiệu đề tài.": "3",
    "2. Câu hỏi nghiên cứu và đóng góp.": "3",
    "Chương II. THIẾT KẾ HỆ THỐNG.": "4",
    "1. Môi trường, bộ kịch bản và công cụ.": "4",
    "2. Sáu kiến trúc được đánh giá.": "4",
    "3. Giao thức full40 và thống kê.": "5",
    "Chương III. TRIỂN KHAI VÀ KẾT QUẢ.": "6",
    "1. Kết quả strict trên 480 ô.": "6",
    "2. So sánh ghép cặp với Single-Agent.": "7",
    "3. Đánh đổi tài nguyên.": "8",
    "4. Độ vững và giới hạn diễn giải.": "9",
    "Chương IV. KẾT LUẬN.": "10",
    "1. Kết quả đạt được.": "10",
    "2. Hạn chế và hướng phát triển.": "10",
    "NGUỒN THAM KHẢO": "10",
}

CAPTIONS = {
    "Hình 1. Tỷ lệ strict joint đúng trên 40 ca mỗi ô (12 ô, 480 dòng đã khóa).": "6",
    "Bảng 1. Sáu kiến trúc được đánh giá dưới cùng bộ công cụ và ngân sách.": "5",
    "Bảng 2. Kết quả strict và khoảng tin cậy Wilson 95% trên 40 ca mỗi ô.": "7",
    "Bảng 3. So sánh ghép cặp với Single-Agent và hiệu chỉnh đa kiểm định.": "7",
    "Bảng 4. Đánh đổi tài nguyên của V2–V4 so với Single-Agent cùng model.": "8",
}

TOC_ENTRIES = [
    ("TÓM TẮT", 0, True),
    ("Chương I. TỔNG QUAN.", 0, True),
    ("1. Giới thiệu đề tài.", 1, False),
    ("2. Câu hỏi nghiên cứu và đóng góp.", 1, False),
    ("Chương II. THIẾT KẾ HỆ THỐNG.", 0, True),
    ("1. Môi trường, bộ kịch bản và công cụ.", 1, False),
    ("2. Sáu kiến trúc được đánh giá.", 1, False),
    ("3. Giao thức full40 và thống kê.", 1, False),
    ("Chương III. TRIỂN KHAI VÀ KẾT QUẢ.", 0, True),
    ("1. Kết quả strict trên 480 ô.", 1, False),
    ("2. So sánh ghép cặp với Single-Agent.", 1, False),
    ("3. Đánh đổi tài nguyên.", 1, False),
    ("4. Độ vững và giới hạn diễn giải.", 1, False),
    ("Chương IV. KẾT LUẬN.", 0, True),
    ("1. Kết quả đạt được.", 1, False),
    ("2. Hạn chế và hướng phát triển.", 1, False),
    ("NGUỒN THAM KHẢO", 0, True),
]

ACCENT = "215E99"
HEADER_FILL = "DFEAF2"
LIGHT_FILL = "F3F7FB"
GOLD_FILL = "FFF2CC"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    old = tc_pr.find(qn("w:shd"))
    if old is not None:
        tc_pr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(table, top=20, bottom=20, left=70, right=70):
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    existing = tbl_pr.find(qn("w:tblCellMar"))
    if existing is not None:
        tbl_pr.remove(existing)
    tbl_pr.append(mar)


def fill_cell(cell, text, *, bold=False, size=10.5, align="center", fill=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.style = cell.part.document.styles["Normal"] if False else p.style
    p.alignment = {
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "left": WD_ALIGN_PARAGRAPH.LEFT,
    }[align]
    pf = p.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.0
    pf.keep_together = True
    pf.keep_with_next = False
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if fill:
        shade(cell, fill)


def add_table(doc, caption, headers, rows, widths_cm, *, size=10.5, header_size=None,
              first_col_bold=False, row_fills=None, row_bold=None, aligns=None,
              caption_keep_next=True):
    cp = doc.add_paragraph(style="Caption")
    cp.paragraph_format.keep_with_next = caption_keep_next
    cp.paragraph_format.space_before = Pt(2)
    cp.paragraph_format.space_after = Pt(3)
    cp.add_run(caption)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = doc.styles["Table Grid"]
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_cell_margins(table)
    header_size = header_size or size
    for j, h in enumerate(headers):
        fill_cell(table.cell(0, j), h, bold=True, size=header_size, fill=HEADER_FILL)
    # Lap lai dong tieu de neu bang bi ngat trang.
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tr_pr.append(tbl_header)

    row_fills = row_fills or {}
    row_bold = set(row_bold or [])
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            align = "center"
            if aligns and j < len(aligns):
                align = aligns[j]
            b = (first_col_bold and j == 0) or (i - 1 in row_bold)
            fill_cell(table.cell(i, j), str(val), bold=b, size=size, align=align,
                      fill=row_fills.get(i - 1))

    for j, w in enumerate(widths_cm):
        for cell in table.columns[j].cells:
            cell.width = Cm(w)
    for i, row in enumerate(table.rows):
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        if i > 0:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = i < len(table.rows) - 1
    return table


def body(doc, text):
    p = doc.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.08
    pf.first_line_indent = Cm(0.9)
    pf.widow_control = True
    p.add_run(text)
    return p


def bullet(doc, text, *, after=3.5):
    p = doc.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.06
    pf.left_indent = Cm(0.42)
    pf.first_line_indent = Cm(-0.42)
    pf.keep_together = True
    p.add_run(text)
    return p


def h1(doc, text, *, page_break=False):
    p = doc.add_paragraph(text, style="Heading 1")
    if page_break:
        p.paragraph_format.page_break_before = True
    return p


def h2(doc, text):
    return doc.add_paragraph(text, style="Heading 2")


def toc_line(doc, text, page, *, indent=0, bold=False):
    p = doc.add_paragraph(style="toc 1")
    pf = p.paragraph_format
    pf.left_indent = Cm(0.0 if indent == 0 else 0.55)
    pf.first_line_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.space_before = Pt(1.2 if indent == 0 else 0)
    pf.space_after = Pt(1.2 if indent == 0 else 0.5)
    pf.line_spacing = 1.0
    pf.tab_stops.clear_all()
    pf.tab_stops.add_tab_stop(Cm(15.9), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    run = p.add_run(f"{text}\t{page}")
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(12)
    run.bold = bold
    return p


def spacer(doc, points=2):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(points)
    r = p.add_run("")
    r.font.size = Pt(1)
    return p


def build():
    # Moc noi dung phai co de tranh vo tinh xuat ban mot ban thieu du lieu.
    assert TEMPLATE.exists() and CHART.exists()
    manifest = __import__("json").loads((OUT_DIR / "manifest.json").read_text(encoding="utf-8"))
    # manifest chi duoc doc de xac nhan thu muc dich; so lieu duoc khoa trong bang cosan.
    assert isinstance(manifest, dict)

    doc = Document(TEMPLATE)
    original_body = doc.element.body
    sect_pr = original_body.sectPr
    children = list(original_body.iterchildren())
    # Bia goc nam truoc bookmark/sdt muc luc; giu nguyen dinh dang, logo va relation.
    cover_nodes = [deepcopy(ch) for ch in children[:15]]
    for ch in children:
        if ch is not sect_pr:
            original_body.remove(ch)
    for ch in cover_nodes:
        sect_pr.addprevious(ch)

    # Bo sung nhan ban cap nhat ngay tren bia va dien thoi gian hoan thien.
    title_p = next(p for p in doc.paragraphs if p.text.strip().startswith("ĐỀ TÀI:"))
    badge = doc.add_paragraph(style="Normal")
    badge.alignment = WD_ALIGN_PARAGRAPH.CENTER
    badge.paragraph_format.space_before = Pt(5)
    badge.paragraph_format.space_after = Pt(3)
    br = badge.add_run("BẢN CẬP NHẬT FULL40 – SÁU KIẾN TRÚC")
    br.bold = True
    br.font.size = Pt(11.5)
    br.font.color.rgb = RGBColor(0x21, 0x5E, 0x99)
    title_p._p.addnext(badge._p)
    time_p = next(p for p in doc.paragraphs if p.text.strip().startswith("Thời gian thực hiện:"))
    if len(time_p.runs) >= 2:
        time_p.runs[1].text = "hoàn thiện ngày 28/12/2026."
    else:
        time_p.add_run("hoàn thiện ngày 28/12/2026.")

    # ---------- TRANG 2: MUC LUC TINH ----------
    h1(doc, "MỤC LỤC", page_break=True)
    for name, indent, bold in TOC_ENTRIES:
        toc_line(doc, name, TOC_PAGES[name], indent=indent, bold=bold)
    h1(doc, "DANH SÁCH HÌNH, BẢNG")
    for cap, page in CAPTIONS.items():
        toc_line(doc, cap, page, indent=0, bold=False)

    # ---------- TRANG 3: TOM TAT + CHUONG I ----------
    h1(doc, "TÓM TẮT", page_break=True)
    body(doc,
         "Đồ án so sánh sáu kiến trúc suy luận cho bài toán chẩn đoán và định vị nguyên nhân gốc sự cố mạng: "
         "One-Shot Full Dump, Single-Agent ReAct, Multi-Agent V1 legacy, V2 Evidence, V3 Panel và V4 Relay. "
         "Mỗi kiến trúc được đánh giá trên cùng 40 kịch bản lỗi sạch thuộc 5 nhóm, hai model Gemini 3.5 Flash-Lite "
         "và GPT-5.4 Nano, bảy công cụ chỉ đọc, ngân sách tối đa 12 lượt gọi công cụ. Bộ kết quả chính gồm "
         "480/480 ô khóa, không lỗi, không trùng lặp. V4 Relay dẫn đầu strict ở cả hai model: Gemini 28/40 "
         "(70,0%), Nano 14/40 (35,0%). So với Single-Agent, V4 tăng +22,5 và +20,0 điểm % nhưng không so sánh nào "
         "trong 10 kiểm định khám phá sống sót hiệu chỉnh Holm/Bonferroni. Đây là tín hiệu cần kiểm chứng, "
         "không phải bằng chứng xác nhận hay nhân quả.")
    h1(doc, "Chương I. TỔNG QUAN.")
    h2(doc, "1. Giới thiệu đề tài.")
    body(doc,
         "Khi H1 không truy cập được dịch vụ trên H2, người quản trị phải khoanh vùng giữa nhiều khả năng: liên kết "
         "vật lý, cấu hình OSPF/BGP, chính sách lọc gói hay địa chỉ và trạng thái cổng. Một mô hình ngôn ngữ lớn có "
         "thể tự gọi lệnh kiểm tra và đọc kết quả, nhưng câu trả lời trôi chảy chưa đủ: hệ thống phải đúng cả thiết bị "
         "gây lỗi lẫn nhóm nguyên nhân.")
    body(doc,
         "Đề tài D3 lấy bài toán Network RCA làm trọng tâm. Từ các baseline One-Shot, Single-Agent ReAct và "
         "Multi-Agent V1, nhóm bổ sung V2 Evidence, V3 Panel và V4 Relay để kiểm tra ba hướng thiết kế khác nhau: "
         "bằng chứng gốc thay cho tóm tắt, đa dạng nhờ phân vai song song và chiều sâu nhờ chuyển tiếp phân cấp có "
         "phản biện. Đóng góp chính là bộ đo khóa full40 gồm 480 ô, cùng phân tích tách rõ tín hiệu khám phá khỏi "
         "kết luận xác nhận.")
    h2(doc, "2. Câu hỏi nghiên cứu và đóng góp.")
    bullet(doc, "• RQ1 – Độ chính xác: sáu kiến trúc đạt strict joint đến đâu trên cùng 40 ca, hai model, so với One-Shot và Single-Agent?")
    bullet(doc, "• RQ2 – Hiệu ứng phối hợp: V2–V4 có cải thiện strict so với Single-Agent ghép cùng ca không; tín hiệu còn sau hiệu chỉnh đa kiểm định?")
    bullet(doc, "• RQ3 – Đánh đổi: điểm số đi kèm token, chi phí ước tính, độ trễ và số công cụ ra sao; kết quả bền ở lát cắt nào?")
    body(doc,
         "Đóng góp kỹ thuật gồm lab Containerlab + FRRouting có kiểm tra sức khỏe, bảy công cụ chỉ đọc, bản ghi raw "
         "bất biến và quy trình từ prereg đến khóa artifact. Báo cáo chỉ xem V4 là ứng viên nổi bật trong mẫu khám phá; "
         "không phát biểu V4 vượt trội đã xác nhận, không suy luận nhân quả và không xem p lớn là bằng chứng tương đương.")

    # ---------- CHUONG II ----------
    h1(doc, "Chương II. THIẾT KẾ HỆ THỐNG.", page_break=True)
    h2(doc, "1. Môi trường, bộ kịch bản và công cụ.")
    body(doc,
         "Đợt full40 chạy trên lab N10 gồm mười router FRRouting 10.3.1 (R1–R10), hai host H1/Alpine và H2/Nginx "
         "HTTP:80, chia hai vùng AS 65001 và AS 65002; định tuyến OSPF nội vùng, eBGP liên vùng và lọc gói iptables. "
         "Môi trường Containerlab trên Linux/WSL2 Ubuntu 24.04; mỗi ca có health check ping, HTTP, traceroute trước "
         "và sau khi gieo lỗi.")
    body(doc,
         "Bảy công cụ chỉ đọc dùng chung: ping, traceroute, show_ip_route, show_ip_ospf_neighbor, show_ip_bgp_summary, "
         "show_running_config và check_interface_status. Bộ 40 ca cố định chia đều 5 nhóm × 8: Physical_Link, OSPF_Error, "
         "BGP_Error, ACL_Error, Interface_IP_Error; mỗi ca có ground truth riêng và không gợi ý đáp án. Các đợt "
         "N6/N70/N150 và baseline cũ được giữ làm bối cảnh lịch sử, không trộn vào phân tích chính.")
    h2(doc, "2. Sáu kiến trúc được đánh giá.")
    body(doc,
         "Ba hệ nền One-Shot Full Dump, Single-Agent ReAct và Multi-Agent V1 legacy được giữ làm mốc. Đợt full40 bổ sung "
         "V2 Evidence, V3 Panel và V4 Relay. Mọi hệ nhận cùng đầu vào/ra, cùng bộ công cụ và được chấm bằng một evaluator "
         "strict: chỉ đúng khi cả thiết bị lỗi và nhóm nguyên nhân đều khớp. Bảng 1 tóm tắt cơ chế của sáu hệ.")
    body(doc,
         "Ba hệ mới không phải cùng một quy trình đổi tên. V2 chuyển từ tóm tắt do model viết sang raw CLI kèm hash, "
         "buộc Verifier kiểm chứng mọi ứng viên. V3 không có Planner chung hay vòng từ chối–thử lại; ba chuyên gia "
         "khám phá độc lập rồi Judge phân xử. V4 khác V2 ở chỗ không lặp Planner–Verifier, khác V3 ở chỗ ba chặng tuần "
         "tự và Reviewer có quyền sửa khi raw đủ chứng minh. So sánh đo hiệu năng cả gói dưới cùng ngân sách trần, "
         "không phải thí nghiệm tách từng nhân tố nhân quả.")
    add_table(doc,
        "Bảng 1. Sáu kiến trúc được đánh giá dưới cùng bộ công cụ và ngân sách.",
        ["Hệ", "Cơ chế phối hợp", "Ngân sách / kiểm chứng"],
        [
            ["One-Shot Dump", "Đọc dump tĩnh toàn lab một lần rồi dự đoán trực tiếp; không gọi công cụ.", "0 tool; dump được chuẩn bị trước"],
            ["Single-Agent", "Một tác tử ReAct lặp Thought–Action–Observation, tự chọn công cụ và kết luận.", "Tối đa 12 tool; ngữ cảnh tích lũy"],
            ["V1 legacy", "Planner điều phối, Investigator gọi công cụ, Verifier phản biện có thể lặp vòng.", "Tổng ≤12 tool; baseline đã công bố"],
            ["V2 Evidence", "Planner–Investigator–Verifier; raw CLI lưu trong Evidence Ledger bất biến kèm hash. Planner/Verifier đọc trực tiếp bản gốc; mọi ứng viên phải qua kiểm chứng.", "10 tool khám phá + 2 dự trữ Verifier; đọc/tìm local không tính"],
            ["V3 Panel", "Ba chuyên gia độc lập chạy song song: data-plane/interface, control-plane định tuyến, policy/edge. Judge đọc raw và ba đề xuất để phân xử.", "Chia tổng 12 tool; không có vòng reject–retry"],
            ["V4 Relay", "Ba chặng tuần tự: Surveyor khảo sát → Mechanism Analyst giải thích cơ chế → Red-Team Reviewer tìm phản ví dụ, có quyền sửa.", "Phân bổ giai đoạn (5, 5, 2); không quay lại Surveyor; chỉ sửa khi raw đủ chứng minh"],
        ],
        [2.5, 7.65, 5.75], size=10.3, header_size=10.5, first_col_bold=True,
        row_fills={3: LIGHT_FILL, 4: LIGHT_FILL, 5: GOLD_FILL},
        aligns=["center", "left", "left"])

    h2(doc, "3. Giao thức full40 và thống kê.")
    body(doc,
         "Ma trận đích gồm 6 hệ × 40 ca × 2 model = 480 lượt, mỗi ô đúng 40 ca. Ma trận được hợp nhất từ ba nguồn raw: "
         "160 dòng final20 cũ (Single, V2, V3, V4 trên 20 ca đầu × 2 model) tái sử dụng nguyên byte; 160 dòng thu mới "
         "cho bốn hệ đó trên 20 ca còn lại theo prereg mở rộng; 160 dòng lịch sử cho One-Shot và V1 legacy trên đủ 40 ca. "
         "Các tệp được nối nguyên byte thành full40_six_systems_v1.jsonl rồi kiểm tra khóa và lỗi.")
    body(doc,
         "Kết quả khóa có 480 dòng, 480 khóa duy nhất, 0 lỗi, 0 trùng lặp, 0 abstention; tổng 20.639.795 token theo "
         "metadata. Tổng chi phí ước tính từ metadata là 6,345362 USD cho 480 lượt, trong đó 320 dòng mới chiếm "
         "3,804903 USD; đây không phải hóa đơn hay số dư quota thực. Mỗi ô chỉ chạy một lần, không có nhiều seed, nên "
         "không ước lượng trực tiếp biến thiên nhà cung cấp.")
    body(doc,
         "Strict joint là tiêu chí chính. Báo cáo kèm Top-1 thiết bị, đúng nhóm nguyên nhân và bằng chứng gốc – đòi hỏi "
         "strict và tên thiết bị ground truth thực sự xuất hiện trong tool_trace. Tỷ lệ có khoảng Wilson 95%; mỗi ứng viên "
         "được ghép cùng ca với Single-Agent để tính Δ điểm % và KTC Newcombe 95%, McNemar chính xác hai phía. Họ khám phá "
         "khai báo trước gồm 10 so sánh (5 ứng viên × 2 model, có cả One-Shot); Bonferroni và Holm kiểm soát sai số họ tại "
         "0,05. Các phiên bản orchestrator resume chỉ sửa checkpoint/đường dẫn/cổng ngân sách, không đổi inference hay chấm "
         "điểm; kiểm thử offline cuối đạt 45/45.")

    # ---------- CHUONG III ----------
    h1(doc, "Chương III. TRIỂN KHAI VÀ KẾT QUẢ.", page_break=True)
    h2(doc, "1. Kết quả strict trên 480 ô.")
    body(doc,
         "Mười hai ô đều đủ 40 ca, không lỗi và không abstention. Bảng 2 và Hình 1 trình bày kết quả strict trên 480 dòng "
         "đã khóa; màu xanh ở Hình 1 là Gemini 3.5 Flash-Lite, màu cam là GPT-5.4 Nano. V4 Relay dẫn đầu ở cả hai model; "
         "các khoảng Wilson vẫn rộng và chồng lấn nhiều, nên thứ hạng trong mẫu không phải phân hạng xác nhận.")
    # Hình được căn giữa, độ rộng vừa vùng nội dung 15,92 cm.
    pic_p = doc.add_paragraph(style="Normal")
    pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic_p.paragraph_format.space_before = Pt(1)
    pic_p.paragraph_format.space_after = Pt(1)
    pic_p.paragraph_format.keep_with_next = True
    pic_p.add_run().add_picture(str(CHART), width=Cm(14.0))
    cap = doc.add_paragraph(style="Caption")
    cap.paragraph_format.space_after = Pt(3)
    cap.add_run("Hình 1. Tỷ lệ strict joint đúng trên 40 ca mỗi ô (12 ô, 480 dòng đã khóa).")

    bullet(doc,
           "• V4 Relay đứng đầu strict ở cả hai model: 28/40 (70,0%) với Gemini và 14/40 (35,0%) với Nano; KTC Wilson 95% "
           "lần lượt 54,6–81,9% và 22,1–50,5%. Đây là mức cao nhất trong mẫu khám phá, chưa phải bằng chứng xác nhận.")
    bullet(doc,
           "• One-Shot đứng thứ hai ở cả hai model (52,5% và 32,5%); V3 Panel đạt 60,0% ở Gemini nhưng chỉ 17,5% ở Nano; "
           "V2 Evidence thấp nhất ở cả hai (40,0% và 12,5%). Top-1 thiết bị không đồng nghĩa strict tốt: Nano V3 đúng thiết bị "
           "17/40 nhưng chỉ đúng cả hai trục 7/40. Bằng chứng gốc chỉ lệch strict ở Nano V3 (6/40 so với 7/40) do ca BGP-08 "
           "không ghi trực tiếp thiết bị ground truth trong đối số công cụ; các ô còn lại bằng nhau.")

    add_table(doc,
        "Bảng 2. Kết quả strict và khoảng tin cậy Wilson 95% trên 40 ca mỗi ô.",
        ["Mô hình", "Hệ", "Strict", "Tỷ lệ", "KTC Wilson 95%", "Bằng chứng gốc"],
        [
            ["Gemini", "One-Shot Dump", "21/40", "52,5%", "[37,5; 67,1]", "21/40"],
            ["Gemini", "Single-Agent", "19/40", "47,5%", "[32,9; 62,5]", "19/40"],
            ["Gemini", "V1 legacy", "17/40", "42,5%", "[28,5; 57,8]", "17/40"],
            ["Gemini", "V2 Evidence", "16/40", "40,0%", "[26,3; 55,4]", "16/40"],
            ["Gemini", "V3 Panel", "24/40", "60,0%", "[44,6; 73,7]", "24/40"],
            ["Gemini", "V4 Relay", "28/40", "70,0%", "[54,6; 81,9]", "28/40"],
            ["Nano", "One-Shot Dump", "13/40", "32,5%", "[20,1; 48,0]", "13/40"],
            ["Nano", "Single-Agent", "6/40", "15,0%", "[7,1; 29,1]", "6/40"],
            ["Nano", "V1 legacy", "10/40", "25,0%", "[14,2; 40,2]", "10/40"],
            ["Nano", "V2 Evidence", "5/40", "12,5%", "[5,5; 26,1]", "5/40"],
            ["Nano", "V3 Panel", "7/40", "17,5%", "[8,7; 31,9]", "6/40"],
            ["Nano", "V4 Relay", "14/40", "35,0%", "[22,1; 50,5]", "14/40"],
        ],
        [1.65, 3.75, 1.65, 1.6, 3.55, 3.2], size=9.8, header_size=10,
        row_fills={5: GOLD_FILL, 11: GOLD_FILL}, row_bold=[5, 11])

    h2(doc, "2. So sánh ghép cặp với Single-Agent.")
    body(doc,
         "Bảng 3 so sánh từng ứng viên với Single-Agent trên cùng ca và cùng model. Δ là hiệu điểm % (ứng viên − Single); "
         "KTC Newcombe 95% đo bất định của khác biệt. Hai cột “Chỉ UV / chỉ Single” đếm cặp bất đồng; McNemar chính xác hai "
         "phía cho p thô. Cột Holm và Bonferroni là p sau hiệu chỉnh gia đình 10 so sánh khai báo trước, gồm One-Shot.")
    add_table(doc,
        "Bảng 3. So sánh ghép cặp với Single-Agent và hiệu chỉnh đa kiểm định.",
        ["Mô hình", "Ứng viên", "Δ (điểm %)", "KTC Newcombe 95%", "Chỉ UV / chỉ Single", "p thô", "Holm", "Bonferroni"],
        [
            ["Gemini", "One-Shot", "+5,0", "[−16,2; 25,6]", "7 / 5", "0,77441", "1,00000", "1,00000"],
            ["Gemini", "V1 legacy", "−5,0", "[−25,5; 16,1]", "4 / 6", "0,75391", "1,00000", "1,00000"],
            ["Gemini", "V2 Evidence", "−7,5", "[−27,8; 13,7]", "3 / 6", "0,50781", "1,00000", "1,00000"],
            ["Gemini", "V3 Panel", "+12,5", "[−9,0; 32,5]", "11 / 6", "0,33231", "1,00000", "1,00000"],
            ["Gemini", "V4 Relay", "+22,5", "[1,0; 41,3]", "12 / 3", "0,03516", "0,35156", "0,35156"],
            ["Nano", "One-Shot", "+17,5", "[−1,3; 34,9]", "8 / 1", "0,03906", "0,35156", "0,39062"],
            ["Nano", "V1 legacy", "+10,0", "[−7,7; 27,1]", "6 / 2", "0,28906", "1,00000", "1,00000"],
            ["Nano", "V2 Evidence", "−2,5", "[−18,2; 13,3]", "5 / 6", "1,00000", "1,00000", "1,00000"],
            ["Nano", "V3 Panel", "+2,5", "[−14,1; 19,0]", "3 / 2", "1,00000", "1,00000", "1,00000"],
            ["Nano", "V4 Relay", "+20,0", "[0,9; 37,4]", "11 / 3", "0,05737", "0,45898", "0,57373"],
        ],
        [1.42, 2.45, 1.42, 2.65, 1.75, 1.42, 1.45, 1.6], size=9.35, header_size=9.35,
        row_fills={4: GOLD_FILL, 9: GOLD_FILL}, row_bold=[4, 9])
    body(doc,
         "• V4 Relay – tín hiệu dương nhưng chưa xác nhận: so với Single đạt +22,5 điểm % ở Gemini (28 so với 19/40; KTC "
         "1,0–41,3; 12 ca chỉ V4 đúng, 3 ca chỉ Single đúng) và +20,0 điểm % ở Nano (14 so với 6/40; KTC 0,9–37,4; 11 so "
         "với 3 cặp bất đồng). Chỉ Gemini có p thô 0,03516 < 0,05; Nano p thô 0,05737 > 0,05 dù KTC Newcombe dương. Sau "
         "hiệu chỉnh, Holm của V4 là 0,35156 (Gemini) và 0,45898 (Nano); Bonferroni tương ứng 0,35156 và 0,57373. Không so "
         "sánh nào sống sót kiểm định.")
    body(doc,
         "• Các ứng viên khác: V3 đạt +12,5 điểm % ở Gemini (p thô 0,33231) và +2,5 ở Nano (p = 1,0); V2 âm nhẹ −7,5 và "
         "−2,5 điểm % với KTC rộng chứa 0; V1 âm 5,0 ở Gemini và dương 10,0 ở Nano nhưng p = 0,75391 và 0,28906; One-Shot "
         "dương 5,0 ở Gemini (p = 0,77441) và +17,5 ở Nano (p thô 0,03906, KTC −1,3 đến 34,9 chứa 0, Holm 0,35156). Cả họ "
         "10 so sánh chỉ có hai p thô dưới 0,05 là Gemini-V4 và Nano One-Shot; sau Holm/Bonferroni không còn so sánh nào đạt "
         "0,05, p Holm nhỏ nhất 0,35156.")
    body(doc,
         "• Cách phát biểu: có thể nói V4 dẫn đầu theo điểm trong mẫu khám phá và có tín hiệu dương cần kiểm chứng lại; "
         "không được nói V4 đã vượt trội có ý nghĩa thống kê, không suy ra nhân quả, và không kết luận các hệ tương đương "
         "chỉ vì p thô lớn.")

    h2(doc, "3. Đánh đổi tài nguyên.")
    body(doc,
         "Bảng 4 tóm tắt đánh đổi của ba hệ mới so với Single-Agent (đạt 19/40 strict ở Gemini và 6/40 ở Nano); tỷ số >1 "
         "nghĩa tốn nhiều hơn Single. Tổng theo metadata toàn 480 lượt là 20.639.795 token và 6,345362 USD ước tính, không "
         "phải hóa đơn; phần 320 dòng mới chiếm 3,804903 USD. Các đại lượng là mô tả, chi phí tính từ usage token và độ "
         "trễ không tách tuyệt đối khỏi proxy/lab.")
    add_table(doc,
        "Bảng 4. Đánh đổi tài nguyên của V2–V4 so với Single-Agent cùng model.",
        ["Mô hình", "Hệ so với Single", "Strict", "Token ×", "Chi phí ×", "Độ trễ ×", "Tool ×", "hit_cutoff"],
        [
            ["Gemini", "V2 Evidence", "16/40", "0,79", "0,92", "0,95", "0,93", "27/40"],
            ["Gemini", "V3 Panel", "24/40", "0,85", "1,01", "0,71", "1,27", "40/40"],
            ["Gemini", "V4 Relay", "28/40", "0,99", "1,10", "0,99", "0,83", "36/40"],
            ["Nano", "V2 Evidence", "5/40", "2,93", "3,26", "1,31", "0,91", "40/40"],
            ["Nano", "V3 Panel", "7/40", "1,47", "1,82", "0,76", "1,02", "40/40"],
            ["Nano", "V4 Relay", "14/40", "1,69", "1,84", "1,13", "0,97", "40/40"],
        ],
        [1.6, 3.05, 1.65, 1.55, 1.65, 1.65, 1.45, 2.25], size=9.9, header_size=9.9,
        row_fills={2: GOLD_FILL, 5: GOLD_FILL}, row_bold=[2, 5])
    body(doc,
         "• V4 Relay: ở Gemini gần như ngang Single về token ×0,99, độ trễ ×0,99, dùng ít công cụ hơn ×0,83 nhưng chi phí "
         "ước tính ×1,10. Ở Nano, V4 tốn token ×1,69, độ trễ ×1,13, công cụ ×0,97 và chi phí ×1,84. Tín hiệu điểm của V4 "
         "đi kèm chi phí tăng nhẹ ở Gemini nhưng đáng kể ở Nano; đây không phải lựa chọn tiết kiệm ở Nano.")
    body(doc,
         "• V2 Evidence: ở Nano tốn token ×2,93, chi phí ×3,26, độ trễ ×1,31 nhưng strict chỉ 5/40 so với 6/40 của Single; "
         "ở Gemini chi phí ×0,92 nhưng strict 16/40 thấp hơn 19/40. V3 Panel: Gemini chi phí ×1,01, độ trễ ×0,71, công cụ "
         "×1,27 nhưng strict 24/40 cao hơn 19/40; ở Nano chi phí ×1,82, độ trễ ×0,76, công cụ ×1,02 nhưng strict chỉ 7/40 "
         "so với 6/40. Không hệ nào vừa đúng nhất vừa rẻ nhất trên mọi model; đây là tương quan mô tả, không phải nhân quả.")
    body(doc,
         "• Chạm trần ngân sách (hit_cutoff) không đồng nghĩa sai: V4 chạm trần 36/40 lượt Gemini và 40/40 lượt Nano, V3 "
         "chạm 40/40 cả hai model, nhưng V4 vẫn có strict cao nhất. One-Shot không gọi công cụ vì nhận dump tĩnh dựng sẵn; "
         "công sức thu thập dump và giới hạn context không nằm trong bảng, nên không so kinh tế trực tiếp One-Shot với các "
         "tác tử truy vấn lab.")

    h2(doc, "4. Độ vững và giới hạn diễn giải.")
    body(doc,
         "Chia mỗi ô thành hai lát cắt 20 ca: final20 là dữ liệu đã quan sát trước đó, extension20 gồm 20 ca bổ sung. V4 "
         "đúng 12/20 so với Single 8/20 ở final và 16/20 so với 11/20 ở extension cho Gemini; với Nano là 5/20 so với 3/20 "
         "và 9/20 so với 3/20. V4 là hệ duy nhất có mức tăng dương ở cả bốn lát cắt theo điểm; V3 nhỉnh hơn Single ở Gemini "
         "nhưng không rõ ở Nano, còn V2 không cải thiện. Các lát cắt nối trực tiếp với điểm đầy đủ và không độc lập thống kê "
         "nên chỉ mô tả độ vững, không thay thế kiểm định chính n = 40.")
    body(doc,
         "Trạng thái quy trình cũng không thay thế ground truth. Gemini V2 APPROVED cả 40 ca nhưng chỉ 16/40 strict; Nano V2 "
         "REJECTED 39, APPROVED 1 và vẫn đúng 5/40. V3 PANEL_ARBITRATED 40/40 ở cả hai. Với V4, Gemini UPHELD 35, REVISED 5; "
         "Nano REVISED 19, INCONCLUSIVE_REVIEW_FALLBACK 15, UPHELD 6. REVISED không đồng nghĩa sửa đúng; fallback không phải "
         "lỗi API hay abstention mà là bảo toàn đề xuất khi reviewer không đủ bằng chứng thay thế.")
    body(doc,
         "Giới hạn diễn giải: (i) đây không phải holdout mù mới – final20 đã biết, trong 20 ca extension chỉ 11 ca chưa từng "
         "xuất hiện còn 9 ca đã gặp trong pilot/smoke; V4 là ứng viên được chọn từ cùng tập khám phá nên hiệu ứng có thể bị "
         "phóng đại khi lặp lại. (ii) n = 40 mỗi ô, mỗi ô một lần chạy, không đủ nhiều seed/lần lặp để tách nhiễu nhà cung cấp "
         "khỏi kiến trúc; KTC rộng, lát cắt n = 20 và nhóm n = 8 nhỏ, p gần biên dễ đảo dấu. (iii) chỉ hai model, một lab mô "
         "phỏng N10, 40 ca cố định trong 5 nhóm; không suy rộng sang mạng sản xuất, model khác hay các đợt cũ. (iv) strict là "
         "nhãn nhị phân thô; failure_modes/hit_cutoff chỉ là heuristic mô tả. Chi phí là ước tính metadata, không phải hóa đơn; "
         "độ trễ phụ thuộc proxy, mạng và lab; One-Shot có latency thấp do dump dựng sẵn.")

    # ---------- CHUONG IV + TAI LIEU ----------
    h1(doc, "Chương IV. KẾT LUẬN.", page_break=True)
    h2(doc, "1. Kết quả đạt được.")
    body(doc,
         "Đồ án đã xây dựng nền tảng lab có kiểm chứng, sáu kiến trúc dùng chung bảy công cụ đọc và quy trình khóa dữ liệu từ "
         "raw đến báo cáo. Bộ full40 đạt 480/480 ô, 480 khóa duy nhất, 0 lỗi, 0 trùng lặp; kiểm thử offline cuối đạt 45/45 và "
         "kiểm tra dấu vân tay PASS. Về kết quả, V4 Relay dẫn đầu strict ở cả hai model: Gemini 28/40 = 70,0%, Nano 14/40 = "
         "35,0%, với Δ ghép cặp dương so với Single ở cả hai và tăng theo mô tả ở cả bốn lát cắt. Tuy nhiên chỉ Gemini-V4 có p "
         "thô dưới 0,05; không so sánh nào sống sót Holm/Bonferroni. Kết luận dừng ở tín hiệu khám phá cần kiểm chứng, không "
         "phải khẳng định V4 vượt trội hay quan hệ nhân quả.")
    body(doc,
         "V2 Evidence có hạ tầng truy vết nguyên bản nhưng chưa cải thiện strict trung bình: 16/40 ở Gemini (thấp hơn Single "
         "theo điểm) và 5/40 ở Nano; bằng chứng tốt cần đi cùng ngân sách và chiến lược sử dụng hiệu quả. V3 cho thấy đánh đổi "
         "riêng: ở Gemini strict 24/40, độ trễ thấp hơn nhưng chi phí tăng nhẹ; ở Nano chỉ nhỉnh hơn Single 1 ca (7 so với 6/40). Không "
         "có kiến trúc nào vừa đúng nhất vừa rẻ nhất trên mọi model; lựa chọn phụ thuộc mục tiêu accuracy, ngân sách và môi "
         "trường triển khai.")
    h2(doc, "2. Hạn chế và hướng phát triển.")
    body(doc,
         "(1) Kiểm chứng độc lập: đăng ký trước một họ so sánh nhỏ, thu thập ca mới hoặc nhiều seed/lần lặp trên cả hai model, "
         "báo cáo đủ thanh ghi kể cả kết quả không thuận lợi. (2) Tăng độ chính xác của ước lượng: nhiều lần lặp mỗi ô để tách "
         "nhiễu nhà cung cấp; tiền đăng ký đơn vị phân tích, cỡ mẫu và sức mạnh. (3) Đo chi phí trọn vòng đời: gồm thời gian, "
         "công sức thu thập dump, token, độ trễ và proxy/lab; mở rộng model, quy mô mạng và phân phối lỗi. (4) Phân tích cơ "
         "chế: ablation có kiểm soát Evidence Ledger, Panel và Red-Team thay vì chỉ xếp hạng gói.")
    h1(doc, "NGUỒN THAM KHẢO")
    refs = [
        "[1] S. Yao và cộng sự, “ReAct: Synergizing Reasoning and Acting in Language Models,” ICLR 2023, arXiv:2210.03629.",
        "[2] N. Shinn và cộng sự, “Reflexion: Language Agents with Verbal Reinforcement Learning,” NeurIPS 2023, arXiv:2303.11366.",
        "[3] J. Moy, “OSPF Version 2,” IETF, RFC 2328, 1998, doi:10.17487/RFC2328.",
        "[4] Y. Rekhter, T. Li và S. Hares, “A Border Gateway Protocol 4 (BGP-4),” IETF, RFC 4271, 2006, doi:10.17487/RFC4271.",
        "[5] FRRouting Project, “FRRouting User Guide,” https://docs.frrouting.org/ (FRRouting 10.3.1).",
        "[6] Containerlab, “Containerlab Documentation,” https://containerlab.dev/.",
        "[7] LangChain, “LangGraph Documentation: Multi-agent systems,” https://langchain-ai.github.io/langgraph/.",
        "[8] Statsmodels, “statsmodels.stats.contingency_tables.mcnemar,” tham số exact, mục Parameters.",
    ]
    for ref in refs:
        p = doc.add_paragraph(style="Normal")
        pf = p.paragraph_format
        pf.left_indent = Cm(0.65)
        pf.first_line_indent = Cm(-0.65)
        pf.space_before = Pt(0)
        pf.space_after = Pt(2.5)
        pf.line_spacing = 1.0
        r = p.add_run(ref)
        r.font.size = Pt(10.5)
        r.font.name = "Times New Roman"

    # Metadata phan anh dung phien ban, khong dung ngay sua nhu ngay tao goc.
    cp = doc.core_properties
    cp.title = "NT539.R11 – D3 – Báo cáo full40 sáu kiến trúc (bản cập nhật từ mẫu Canva)"
    cp.author = "Nhóm 15"
    cp.last_modified_by = "Nhóm 15"
    cp.subject = "Đánh giá sáu kiến trúc Single/Multi-Agent trên 480 ô full40"
    cp.comments = "Bản cập nhật giữ khung trình bày Canva; bổ sung V2 Evidence, V3 Panel, V4 Relay và kết quả full40."
    cp.keywords = "NT539.R11; D3; Nhóm 15; full40; V2 Evidence; V3 Panel; V4 Relay; Holm; Bonferroni"
    cp.modified = datetime.now(timezone.utc).replace(microsecond=0)
    cp.revision = (cp.revision or 1) + 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Saved {OUT_DOCX} ({OUT_DOCX.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
