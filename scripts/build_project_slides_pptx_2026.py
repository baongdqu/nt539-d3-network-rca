#!/usr/bin/env python3
"""Dựng bộ slide bảo vệ NT539.R11 D3 bản tổng hợp 2026: 13 slide 16:9.

Chỉ đọc dữ liệu đã khóa và bốn PNG dẫn xuất. Không gọi mạng/model/lab.
Toàn bộ chữ và khối là đối tượng PowerPoint gốc; ảnh chỉ dùng cho biểu đồ.
"""
from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "results" / "arch_compare"
DELIV = ROOT / "deliverables" / "NT539_D3_2026"
ASSETS = DELIV / "assets"
OUT = DELIV / "SLIDES_NT539_D3_2026_13S.pptx"

EXTRA = json.loads((ARCH / "full40_extra_stats.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((ARCH / "full40_six_systems_v1_manifest.json").read_text(encoding="utf-8"))
assert MANIFEST["combined_raw"]["rows"] == 480 and MANIFEST["combined_raw"]["errors"] == 0
assert EXTRA["n_rows"] == 480 and len(EXTRA["paired_strict_n40"]) == 10

W, H = 13.3333, 7.5
NAVY = "12284C"
DEEP = "0B1F3A"
BLUE = "2563EB"
SKY = "38BDF8"
CYAN_LIGHT = "7DD3FC"
TEAL = "0D9488"
TEAL_LIGHT = "5EEAD4"
ORANGE = "D97706"
ORANGE_LIGHT = "FDBA74"
AMBER = "9A6700"
PURPLE = "6D28D9"
DANGER = "B42318"
DARK = "172033"
SLATE = "475569"
MUTED = "64748B"
LIGHT = "F3F7FB"
BORDER = "D6E2EF"
PALE_BLUE = "EAF3FF"
PALE_TEAL = "E7F7F3"
PALE_AMBER = "FFF7E6"
PALE_RED = "FEF1F0"
PALE_PURPLE = "F1ECFF"
WHITE = "FFFFFF"
CHIP_DARK = "1A3A63"


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
prs.core_properties.title = "Single-Agent vs Multi-Agent cho chẩn đoán nguyên nhân gốc sự cố mạng"
prs.core_properties.subject = "NT539.R11 – Đề tài D3 – Bộ slide bảo vệ tổng hợp 2026"
prs.core_properties.author = "Nhóm 15 – Nguyễn Duy Quốc Bảo; Huỳnh Vũ Khánh Hưng"
prs.core_properties.keywords = "Network RCA; multi-agent; V4 Relay; full40; UIT"
prs.core_properties.comments = "13 slide; kết quả khám phá, không phải bằng chứng xác nhận hay nhân quả."


def new_slide():
    return prs.slides.add_slide(prs.slide_layouts[6])


def style_shape(shape, fill=None, line=None, line_w=1.0):
    shape.shadow.inherit = False
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(line_w)
    return shape


def rect(slide, x, y, w, h, fill=WHITE, line=None, line_w=1.0, radius=0.08):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        shp.adjustments[0] = radius
    return style_shape(shp, fill, line, line_w)


def oval(slide, x, y, w, h, fill=None, line=None, line_w=1.5):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    return style_shape(shp, fill, line, line_w)


def rule(slide, x1, y1, x2, y2, color=BORDER, width=1.0):
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = rgb(color)
    ln.line.width = Pt(width)
    return ln


def text(slide, x, y, w, h, paras, *, size=14.0, color=DARK, bold=False, italic=False,
         align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line=1.04, font="Calibri",
         margins=(0.0, 0.0, 0.0, 0.0)):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margins[0])
    tf.margin_top = Inches(margins[1])
    tf.margin_right = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    tf.vertical_anchor = valign
    if isinstance(paras, (str, dict)):
        paras = [paras]
    for i, item in enumerate(paras):
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = item.get("align", align)
        p.space_before = Pt(item.get("before", 0))
        p.space_after = Pt(item.get("after", 0))
        p.line_spacing = item.get("line", line)
        r = p.add_run()
        r.text = item["t"]
        f = r.font
        f.name = item.get("font", font)
        f.size = Pt(item.get("size", size))
        f.bold = item.get("bold", bold)
        f.italic = item.get("italic", italic)
        f.color.rgb = rgb(item.get("color", color))
    return box


def chip(slide, x, y, w, h, label, *, fill=PALE_BLUE, color=NAVY, size=11.0, bold=True,
         line=None, radius=0.28):
    rect(slide, x, y, w, h, fill=fill, line=line, radius=radius)
    text(slide, x, y + 0.01, w, h - 0.02, label, size=size, color=color, bold=bold,
         align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line=1.0)


def header(slide, no, eyebrow, title, idx):
    rect(slide, 0, 0, W, 0.10, fill=NAVY, radius=0)
    rect(slide, 0.62, 0, 1.15, 0.10, fill=SKY, radius=0)
    text(slide, 0.62, 0.26, 8.2, 0.26, f"{no:02d}  ·  {eyebrow}", size=9.6, color=TEAL, bold=True)
    text(slide, 0.62, 0.52, 10.9, 0.62, title, size=25.0, color=NAVY, bold=True, line=1.0)
    text(slide, 11.46, 0.28, 1.25, 0.25, "NT539 · D3", size=8.8, color=MUTED, bold=True,
         align=PP_ALIGN.RIGHT)
    rule(slide, 0.62, 1.20, 12.713, 1.20, color=BORDER, width=1.0)
    rule(slide, 0.62, 7.02, 12.713, 7.02, color="E2E8F0", width=0.8)
    text(slide, 0.62, 7.11, 8.6, 0.2, "NT539.R11  ·  Đồ án cuối kỳ  ·  Đề tài D3  ·  Nhóm 15  ·  UIT – ĐHQG-HCM",
         size=8.2, color=MUTED)
    text(slide, 11.17, 7.105, 1.543, 0.2, f"{idx:02d} / 13", size=8.4, color=SLATE, bold=True,
         align=PP_ALIGN.RIGHT)


def note(slide, content):
    slide.notes_slide.notes_text_frame.text = content


def picture(slide, filename, x, y, w):
    return slide.shapes.add_picture(str(ASSETS / filename), Inches(x), Inches(y), width=Inches(w))


# ================================ 01 BÌA ================================
s = new_slide()
rect(s, 0, 0, W, H, fill=NAVY, radius=0)
oval(s, 10.1, -1.6, 5.0, 5.0, fill="173B68", line=None)
oval(s, 11.65, 0.1, 2.0, 2.0, fill=None, line="2D6A9A", line_w=2.0)
oval(s, 11.05, 5.1, 2.8, 2.8, fill="0E3A55", line=None)
rect(s, 0.85, 0.60, 0.78, 0.065, fill=TEAL_LIGHT, radius=0)
text(s, 0.85, 0.44, 10.3, 0.28, "NT539.R11  ·  AI ỨNG DỤNG TRONG MẠNG & TRUYỀN THÔNG",
     size=10.5, color=CYAN_LIGHT, bold=True)
text(s, 0.85, 0.86, 10.8, 0.28, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN (UIT) – ĐHQG-HCM",
     size=10.0, color="AFC4DB", bold=True)
text(s, 0.85, 1.58, 11.65, 1.95, [
    {"t": "Single-Agent vs Multi-Agent", "size": 38.0, "bold": True, "color": WHITE, "after": 1},
    {"t": "cho chẩn đoán nguyên nhân gốc sự cố mạng", "size": 35.0, "bold": True, "color": WHITE},
], line=1.03)
text(s, 0.85, 3.66, 11.1, 0.76,
     "Từ baseline 3 kiến trúc đến bản đồ đủ 480 ô:  6 hệ  ×  40 ca  ×  2 model.",
     size=17.0, color="BAE6FD", line=1.08)
chip(s, 0.85, 4.63, 2.2, 0.43, "480 ô đã khóa", fill=CHIP_DARK, color=WHITE, size=11.2)
chip(s, 3.21, 4.63, 1.82, 0.43, "6 kiến trúc", fill=CHIP_DARK, color=WHITE, size=11.2)
chip(s, 5.19, 4.63, 1.55, 0.43, "2 model", fill=CHIP_DARK, color=WHITE, size=11.2)
chip(s, 6.90, 4.63, 1.84, 0.43, "KHÁM PHÁ", fill="0F5132", color=TEAL_LIGHT, size=10.6)
rule(s, 0.85, 5.48, 12.0, 5.48, color="31557D", width=1.2)
text(s, 0.85, 5.79, 1.85, 0.26, "NHÓM 15", size=10.3, color=CYAN_LIGHT, bold=True)
text(s, 0.85, 6.10, 9.4, 0.34, "Nguyễn Duy Quốc Bảo (23520119)  ·  Huỳnh Vũ Khánh Hưng (24520592)",
     size=13.0, color=WHITE, bold=True)
text(s, 0.85, 6.67, 8.7, 0.26, "BÁO CÁO ĐỒ ÁN CUỐI KỲ  ·  UIT – ĐHQG-HCM  ·  27 / 12 / 2026",
     size=9.3, color="AFC4DB", bold=True)
text(s, 11.20, 7.095, 1.35, 0.23, "01 / 13", size=9.0, color=CYAN_LIGHT, bold=True, align=PP_ALIGN.RIGHT)
note(s, "Chào thầy/cô và hội đồng. Đề tài D3 so sánh các cách tổ chức agent cho chẩn đoán nguyên nhân gốc sự cố mạng. Điểm mới của bản tổng hợp 2026 là bộ đủ 480 ô cho sáu kiến trúc, hai model; đồng thời giữ ranh giới rõ giữa kết quả khám phá và bằng chứng xác nhận.")

# ================================ 02 BÀI TOÁN ================================
s = new_slide()
header(s, 1, "ĐỘNG LỰC & CÂU HỎI", "Bài toán: từ triệu chứng đến nguyên nhân gốc", 2)
rect(s, 0.62, 1.44, 4.27, 4.17, fill=NAVY, radius=0.045)
rect(s, 0.90, 1.70, 0.52, 0.055, fill=TEAL_LIGHT, radius=0)
text(s, 0.90, 1.87, 3.72, 0.27, "TÌNH HUỐNG NGƯỜI DÙNG", size=10.4, color=CYAN_LIGHT, bold=True)
text(s, 0.90, 2.27, 3.72, 1.5, "H1 không truy cập được HTTP H2:80.", size=27.0, color=WHITE, bold=True, line=1.09)
rule(s, 0.90, 3.77, 4.45, 3.77, color="31557D", width=1.1)
text(s, 0.90, 3.96, 3.74, 0.66, "Chỉ có triệu chứng. Không biết thiết bị hay nhóm lỗi.", size=12.3, color="C7D5E5", line=1.18)
text(s, 0.90, 4.69, 3.74, 0.72, "Agent được phép đọc lab qua 7 CLI chỉ đọc, tối đa 12 lượt.", size=12.8, color=WHITE, bold=True, line=1.16)
rect(s, 5.10, 1.44, 7.613, 2.48, fill=LIGHT, line=BORDER, radius=0.055)
rect(s, 5.10, 1.44, 0.075, 2.48, fill=BLUE, radius=0)
text(s, 5.37, 1.69, 7.05, 0.38, "Câu hỏi nghiên cứu D3", size=18.5, color=NAVY, bold=True)
text(s, 5.37, 2.20, 7.03, 1.42,
     "Cùng một LLM backbone, cùng lab và 7 công cụ chỉ đọc, cùng trần ngân sách: kiến trúc phối hợp nào chẩn đoán đúng hơn — và đánh đổi bằng token, chi phí, độ trễ ra sao?",
     size=16.1, color=DARK, line=1.18)
cards2 = [
    (5.10, PALE_BLUE, BLUE, "Đúng cả hai", "Strict joint: đúng thiết bị và đúng nhóm lỗi."),
    (7.68, PALE_TEAL, TEAL, "Chi phí thật", "Token, USD metadata, độ trễ và số lượt gọi tool."),
    (10.26, PALE_AMBER, AMBER, "Độ tin cậy", "Khoảng tin cậy, ghép cặp, hiệu chỉnh và lát cắt."),
]
for cx, bg, acc, head, body in cards2:
    rect(s, cx, 4.10, 2.453, 1.48, fill=bg, line=None, radius=0.07)
    rect(s, cx + 0.18, 4.27, 0.33, 0.055, fill=acc, radius=0)
    text(s, cx + 0.18, 4.41, 2.08, 0.31, head, size=14.5, color=NAVY, bold=True)
    text(s, cx + 0.18, 4.78, 2.08, 0.67, body, size=10.9, color=SLATE, line=1.12)
rect(s, 5.10, 5.77, 7.613, 0.83, fill=NAVY, radius=0.08)
text(s, 5.33, 5.90, 7.17, 0.58,
     "Không chỉ hỏi “ai cao điểm?” — mà hỏi “tín hiệu có sống sót kiểm định không?”",
     size=13.2, color=WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE, line=1.08)
note(s, "Bài toán thực tế bắt đầu từ một triệu chứng rất ngắn. Agent không được cho biết thiết bị hay nhóm lỗi; nó phải chọn lệnh đọc lab. Đầu ra được chấm strict: đúng cả thiết bị và nhóm lỗi. Ba thước đo là độ chính xác, tài nguyên và độ tin cậy thống kê.")

# ================================ 03 NỀN TẢNG ================================
s = new_slide()
header(s, 2, "MÔI TRƯỜNG & DỮ LIỆU", "Nền tảng thí nghiệm có kiểm soát", 3)


def panel(x, w, accent, bg, eyebrow, big):
    rect(s, x, 1.44, w, 4.26, fill=bg, line=BORDER, radius=0.055)
    rect(s, x, 1.44, w, 0.075, fill=accent, radius=0)
    text(s, x + 0.22, 1.67, w - 0.44, 0.26, eyebrow, size=10.4, color=accent, bold=True)
    text(s, x + 0.22, 1.99, w - 0.44, 0.58, big, size=31.5, color=NAVY, bold=True, line=1.0)


panel(0.62, 3.85, BLUE, WHITE, "LAB ẢO HÓA", "N10")
text(s, 0.84, 2.72, 3.42, 2.15, [
    {"t": "10 router FRRouting 10.3.1", "bold": True, "color": NAVY, "after": 3},
    {"t": "R1–R10  ·  H1 Alpine / H2 Nginx", "after": 3},
    {"t": "AS 65001 ↔ AS 65002", "after": 3},
    {"t": "OSPF nội vùng  ·  eBGP  ·  iptables", "after": 3},
    {"t": "Containerlab trên Linux / WSL2", "after": 3},
], size=12.1, color=SLATE, line=1.16)
text(s, 0.84, 5.03, 3.41, 0.50, "N70/N150 và dữ liệu lịch sử được giữ riêng, không trộn vào đây.",
     size=10.0, color=MUTED, italic=True, line=1.1)

panel(4.65, 3.95, TEAL, WHITE, "7 CLI CHỈ ĐỌC", "7 CLI")
text(s, 4.87, 2.73, 3.51, 0.28, "Trần chung: tối đa 12 lượt gọi tool", size=11.2, color=TEAL, bold=True)
text(s, 4.87, 3.13, 3.52, 2.15, [
    {"t": "•  ping  ·  traceroute", "after": 5},
    {"t": "•  Bảng route  ·  láng giềng OSPF", "after": 5},
    {"t": "•  Phiên eBGP  ·  running-config/iptables", "after": 5},
    {"t": "•  Trạng thái interface  ·  tc/qdisc", "after": 5},
], size=12.2, color=DARK, line=1.14)
text(s, 4.87, 5.03, 3.50, 0.44, "Mọi lượt gọi được ghi trong tool_trace; không sửa cấu hình.",
     size=10.0, color=MUTED, italic=True, line=1.1)

panel(8.77, 3.963, ORANGE, WHITE, "BỘ LỖI SẠCH", "40 ca")
text(s, 8.99, 2.73, 3.52, 0.28, "5 nhóm  ×  8 ca mỗi nhóm", size=11.2, color=ORANGE, bold=True)
groups = [("Physical_Link", "8"), ("OSPF_Error", "8"), ("BGP_Error", "8"), ("ACL_Error", "8"), ("Interface_IP_Error", "8")]
for i, (name, cnt) in enumerate(groups):
    yy = 3.16 + i * 0.345
    oval(s, 8.99, yy + 0.08, 0.085, 0.085, fill=ORANGE)
    text(s, 9.19, yy, 2.86, 0.27, name, size=11.8, color=DARK, bold=False)
    text(s, 11.95, yy, 0.56, 0.27, cnt, size=11.8, color=NAVY, bold=True, align=PP_ALIGN.RIGHT)
text(s, 8.99, 5.03, 3.52, 0.45, "Ground truth có sẵn; khôi phục và hồi phục sau mỗi ca.",
     size=10.0, color=MUTED, italic=True, line=1.1)
rect(s, 0.62, 5.91, 12.113, 0.83, fill=PALE_TEAL, line=None, radius=0.08)
rect(s, 0.62, 5.91, 0.075, 0.83, fill=TEAL, radius=0)
text(s, 0.88, 6.02, 11.60, 0.64,
     "Gieo lỗi → kiểm chứng → revert → health-check. Thiết kế chống rò rỉ: lời nhắc không tiết lộ thiết bị hay nhóm lỗi; không bỏ ca xấu.",
     size=12.4, color=DARK, valign=MSO_ANCHOR.MIDDLE, line=1.1)
note(s, "Lab mặc định N10 gồm mười router FRR và hai host, hai AS chạy OSPF, eBGP và iptables. Bảy công cụ đều read-only, tổng trần 12 lượt. Bộ 40 ca chia đều 5 nhóm, mỗi nhóm 8 ca; có ground truth, revert và health-check. Các mở rộng N70/N150 là nghiên cứu riêng, không trộn vào phân tích full40.")

# ================================ 04 PHẠM VI 480 ================================
s = new_slide()
header(s, 3, "PHẠM VI & TOÀN VẸN", "Bản đồ 480 ô: đủ dữ liệu, nhưng vẫn là khám phá", 4)
src = [
    (0.62, PALE_BLUE, BLUE, "FINAL20 · TÁI SỬ DỤNG", "160", "dòng cũ, giữ nguyên byte",
     "Single · V2 · V3 · V4 trên 20 ca đầu × 2 model. Đã quan sát ở đợt trước."),
    (4.71, PALE_TEAL, TEAL, "EXTENSION20 · MỚI", "160", "dòng bổ sung theo prereg",
     "Cùng bốn hệ trên 20 ca còn lại × 2 model; raw mới được khóa riêng."),
    (8.80, PALE_AMBER, ORANGE, "LEGACY · ĐỦ 40 CA", "160", "dòng cho One-Shot và V1 legacy",
     "Hai hệ cũ trên 40 ca × 2 model, chạy bằng mã hiện tại, giữ raw."),
]
for x, bg, acc, head, big, sub, body in src:
    rect(s, x, 1.43, 3.93, 2.08, fill=bg, line=None, radius=0.06)
    rect(s, x + 0.22, 1.61, 0.32, 0.055, fill=acc, radius=0)
    text(s, x + 0.22, 1.73, 3.49, 0.25, head, size=10.1, color=acc, bold=True)
    text(s, x + 0.22, 2.00, 1.55, 0.57, big, size=32.0, color=NAVY, bold=True, line=1.0)
    text(s, x + 1.70, 2.16, 1.98, 0.31, sub, size=10.7, color=SLATE, bold=True, line=1.05)
    text(s, x + 0.22, 2.77, 3.48, 0.62, body, size=10.6, color=DARK, line=1.12)
rect(s, 0.62, 3.70, 12.113, 0.86, fill=NAVY, radius=0.10)
text(s, 0.90, 3.84, 5.48, 0.56, "160 + 160 + 160  =  480 ô khóa", size=19.0, color=WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)
text(s, 6.35, 3.85, 6.08, 0.54, "6 hệ × 40 ca × 2 model  ·  480 khóa duy nhất  ·  0 lỗi", size=12.6, color="C7D5E5", bold=True, valign=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)
rect(s, 0.62, 4.84, 12.113, 1.67, fill=PALE_AMBER, line=None, radius=0.07)
rect(s, 0.62, 4.84, 0.075, 1.67, fill=AMBER, radius=0)
text(s, 0.92, 5.02, 11.50, 0.28, "CẢNH BÁO PHẠM VI BẰNG CHỨNG", size=11.0, color=AMBER, bold=True)
text(s, 0.92, 5.38, 11.50, 0.99, [
    {"t": "Final20 đã biết. Ở 20 ca bổ sung, chỉ 11 ca chưa từng xuất hiện và 9 ca đã gặp ở pilot/smoke. Đủ 480 ô không biến đây thành holdout mù hay bằng chứng xác nhận.", "size": 13.0},
    {"t": "Đây là nghiên cứu khám phá / độ phủ; mọi phát biểu phải giữ đúng giới hạn này.", "size": 12.0, "bold": True, "color": AMBER, "before": 3},
], color=DARK, line=1.13)
note(s, "Ma trận đích là sáu hệ nhân 40 ca nhân hai model, 480 lượt. Chúng tôi giữ nguyên 160 dòng final20 cũ, bổ sung 160 dòng extension20 cho bốn hệ và 160 dòng legacy cho One-Shot/V1 trên đủ 40 ca. Điểm phải nói rõ: final20 đã biết; chỉ 11 trong 20 ca bổ sung là hoàn toàn mới. Vì vậy đây là khám phá, không phải holdout mù.")

# ================================ 05 KIẾN TRÚC ================================
s = new_slide()
header(s, 4, "THIẾT KẾ HỆ THỐNG", "Sáu kiến trúc: khác nhau ở cách phối hợp", 5)
arch_cards = [
    ("One-Shot Dump", "BASELINE TĨNH · 0 TOOL", "Đọc dump toàn lab một lần rồi dự đoán trực tiếp.", "Dump chuẩn bị sẵn; không gọi công cụ.", "64748B", WHITE),
    ("Single-Agent", "REACT · MỘT TÁC TỬ", "Tự chọn tool, quan sát kết quả rồi lặp đến khi kết luận.", "Tối đa 12 tool · ngữ cảnh tích lũy.", BLUE, WHITE),
    ("V1 legacy", "BASELINE ĐA TÁC TỬ CŨ", "Planner điều phối, Investigator gọi tool, Verifier phản biện có thể lặp.", "Tổng ≤ 12 tool · đã công bố.", "334155", LIGHT),
    ("V2 Evidence", "BẰNG CHỨNG GỐC", "Raw CLI vào Evidence Ledger bất biến; Planner/Verifier đọc trực tiếp bản gốc.", "10 tool khám phá + 2 dự trữ · local free.", TEAL, PALE_TEAL),
    ("V3 Panel", "SONG SONG · PHÂN XỬ", "Ba chuyên gia độc lập: data-plane, control-plane, policy; Judge đọc raw phân xử.", "Chia tổng 12 tool · không vòng retry.", PURPLE, PALE_PURPLE),
    ("V4 Relay", "PHÂN CẤP · PHẢN BIỆN", "Surveyor → Mechanism Analyst → Red-Team Reviewer; vai sau được quyền sửa.", "Ngân sách theo ba chặng · không quay lại Surveyor.", AMBER, PALE_AMBER),
]
for i, (name, tag, body, foot, acc, bg) in enumerate(arch_cards):
    col, row = i % 3, i // 3
    x = 0.62 + col * 4.09
    y = 1.42 + row * 2.64
    w, h = 3.93, 2.48
    rect(s, x, y, w, h, fill=bg, line=BORDER if bg == WHITE else None, radius=0.06)
    rect(s, x, y, 0.07, h, fill=acc, radius=0)
    text(s, x + 0.23, y + 0.16, w - 0.42, 0.23, tag, size=9.2, color=acc if acc != "64748B" else SLATE, bold=True)
    text(s, x + 0.23, y + 0.43, w - 0.42, 0.38, name, size=16.5, color=NAVY, bold=True)
    text(s, x + 0.23, y + 0.90, w - 0.44, 0.92, body, size=12.0, color=DARK, line=1.12)
    text(s, x + 0.23, y + 2.03, w - 0.44, 0.32, foot, size=10.15, color=acc if acc != "64748B" else SLATE, bold=True, line=1.04)
note(s, "Ba hệ đầu là baseline: One-Shot đọc dump tĩnh; Single-Agent ReAct; V1 legacy ba vai. Ba biến thể mới nhắm các giả thuyết khác nhau: V2 lưu bằng chứng gốc và buộc Verifier đối chiếu; V3 chia ba lát độc lập rồi Judge phân xử; V4 chuyển tiếp phân cấp với Red-Team có quyền sửa. Đây là so sánh gói phối hợp, không phải thí nghiệm tách từng nhân tố.")

# ================================ 06 KẾT QUẢ STRICT ================================
s = new_slide()
header(s, 5, "KẾT QUẢ CHÍNH", "V4 Relay dẫn điểm strict ở cả hai model", 6)
picture(s, "strict_accuracy.png", 0.43, 1.34, 8.27)
text(s, 0.64, 6.00, 7.95, 0.25, "Hình 1 · Tỷ lệ strict joint đúng; thanh xếp theo mức của Gemini. Nguồn: raw full40 và thống kê bổ sung đã khóa.",
     size=8.7, color=MUTED, italic=True)
rect(s, 8.90, 1.45, 3.813, 1.63, fill=NAVY, radius=0.07)
text(s, 9.12, 1.62, 3.38, 0.24, "V4 RELAY  ·  STRICT CAO NHẤT", size=9.5, color=CYAN_LIGHT, bold=True)
rule(s, 10.82, 1.98, 10.82, 2.82, color="31557D", width=1.0)
text(s, 9.12, 1.97, 1.58, 0.52, "70,0%", size=29.0, color=WHITE, bold=True, line=1.0)
text(s, 9.12, 2.51, 1.58, 0.29, "Gemini  ·  28/40", size=10.1, color="BFD7EE", bold=True)
text(s, 10.99, 1.97, 1.55, 0.52, "35,0%", size=29.0, color=ORANGE_LIGHT, bold=True, line=1.0)
text(s, 10.99, 2.51, 1.55, 0.29, "Nano  ·  14/40", size=10.1, color="BFD7EE", bold=True)
rect(s, 8.90, 3.22, 3.813, 1.64, fill=WHITE, line=BORDER, radius=0.07)
text(s, 9.12, 3.38, 3.36, 0.27, "Các vị trí tiếp theo", size=12.3, color=NAVY, bold=True)
follow = [
    ("V3 Panel", "60,0% G  ·  17,5% N", PURPLE),
    ("One-Shot", "52,5% G  ·  32,5% N", SLATE),
    ("Single-Agent", "47,5% G  ·  15,0% N", BLUE),
    ("V2 Evidence", "40,0% G  ·  12,5% N (thấp nhất)", DANGER),
]
for i, (nm, val, col) in enumerate(follow):
    yy = 3.72 + i * 0.27
    oval(s, 9.12, yy + 0.075, 0.085, 0.085, fill=col)
    text(s, 9.29, yy - 0.015, 3.20, 0.24, f"{nm}   {val}", size=10.25, color=DARK, bold=(i in (0, 3)), line=1.0)
rect(s, 8.90, 5.01, 3.813, 0.89, fill=PALE_AMBER, line=None, radius=0.07)
rect(s, 8.90, 5.01, 0.065, 0.89, fill=AMBER, radius=0)
text(s, 9.10, 5.13, 3.45, 0.67, "KTC Wilson còn rộng. Đây là tín hiệu khám phá, chưa phải bằng chứng xác nhận.",
     size=10.8, color=AMBER, bold=True, line=1.1, valign=MSO_ANCHOR.MIDDLE)
rect(s, 0.62, 6.32, 12.113, 0.47, fill=PALE_TEAL, line=None, radius=0.13)
text(s, 0.82, 6.37, 11.73, 0.36, "12 ô đều đủ 40 ca  ·  0 lỗi  ·  0 bỏ cuộc  ·  strict = đúng thiết bị và đúng nhóm nguyên nhân gốc",
     size=11.2, color=TEAL, bold=True, valign=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
note(s, "Đây là kết quả chính. V4 Relay cao nhất theo điểm ở cả hai model: Gemini 28/40 tức 70%, Nano 14/40 tức 35%. V3 đứng thứ hai ở Gemini nhưng chỉ 17,5% ở Nano. One-Shot đứng thứ hai ở cả hai model. V2 thấp nhất ở cả hai. Khoảng Wilson vẫn rộng, đây mới là mô tả mẫu khám phá.")

# ================================ 07 GHÉP CẶP ================================
s = new_slide()
header(s, 6, "GHÉP CẶP & ĐA KIỂM ĐỊNH", "Tín hiệu V4 dương — nhưng chưa sống sót hiệu chỉnh", 7)
picture(s, "paired_forest.png", 0.38, 1.34, 8.55)
text(s, 0.64, 5.57, 8.03, 0.29, "Hình 2 · Δ strict so với Single-Agent cùng model; KTC Newcombe 95%; 10 kiểm định McNemar chính xác trong họ khám phá.",
     size=8.7, color=MUTED, italic=True)


def forest_card(x, y, w, h, model, accent, bg, delta, ci, pval, holm):
    rect(s, x, y, w, h, fill=bg, line=None, radius=0.065)
    rect(s, x, y, 0.065, h, fill=accent, radius=0)
    text(s, x + 0.19, y + 0.12, w - 0.33, 0.23, model, size=9.5, color=accent, bold=True)
    text(s, x + 0.19, y + 0.34, w - 0.33, 0.45, delta, size=23.0, color=accent, bold=True, line=1.0)
    text(s, x + 0.19, y + 0.83, w - 0.33, 0.25, ci, size=10.6, color=DARK, line=1.0)
    text(s, x + 0.19, y + 1.10, w - 0.33, 0.26, f"p thô {pval}   ·   Holm {holm}", size=10.5, color=DARK, bold=False, line=1.0)


forest_card(9.16, 1.44, 3.553, 1.50, "GEMINI  ·  V4 SO VỚI SINGLE", BLUE, PALE_BLUE,
            "+22,5 điểm %", "KTC [+1,0; +41,3]", "0,0352", "0,3516")
forest_card(9.16, 3.09, 3.553, 1.50, "NANO  ·  V4 SO VỚI SINGLE", ORANGE, PALE_AMBER,
            "+20,0 điểm %", "KTC [+0,9; +37,4]", "0,0574", "0,4590")
rect(s, 9.16, 4.78, 3.553, 1.73, fill="112B4C", radius=0.065)
text(s, 9.39, 4.95, 3.12, 0.26, "SAU HIỆU CHỈNH", size=10.0, color=CYAN_LIGHT, bold=True)
text(s, 9.39, 5.25, 3.12, 0.43, "0 / 10", size=26.0, color=WHITE, bold=True, line=1.0)
text(s, 9.39, 5.76, 3.12, 0.62, "so sánh bác bỏ H₀. p Holm nhỏ nhất: 0,3516. Bonferroni cũng không có kết quả < 0,05.",
     size=10.4, color="D5E2F0", line=1.1)
rect(s, 0.62, 6.19, 12.113, 0.58, fill=NAVY, radius=0.12)
text(s, 0.82, 6.26, 11.74, 0.44,
     "Kết luận đúng: V4 dẫn điểm trong mẫu khám phá và cần kiểm chứng lại — không phải “đã vượt trội” hay nhân quả.",
     size=12.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
note(s, "Ghép cặp với Single trên cùng ca. V4 có delta dương ở cả hai model, KTC đều trên 0. Nhưng chỉ Gemini có p thô dưới 0,05; Nano p thô 0,0574. Họ mười kiểm định gồm cả One-Shot. Sau Holm hoặc Bonferroni không so sánh nào dưới 0,05; p Holm nhỏ nhất 0,3516. Vì vậy tín hiệu dương nhưng chưa được xác nhận. p lớn cũng không chứng minh tương đương.")

# ================================ 08 LÁT CẮT ================================
s = new_slide()
header(s, 7, "ĐỘ VỮNG THEO LÁT CẮT", "V4 dương ở cả bốn lát cắt chính", 8)
picture(s, "slices.png", 0.48, 1.34, 8.48)
text(s, 0.64, 5.96, 8.05, 0.37, "Hình 3 · Số ca strict đúng / 20 ca mỗi lát cắt. Hai lát nối trực tiếp với tổng 40 và không độc lập thống kê.",
     size=8.8, color=MUTED, italic=True)
rect(s, 9.22, 1.45, 3.493, 1.55, fill=PALE_BLUE, line=None, radius=0.07)
rect(s, 9.22, 1.45, 0.065, 1.55, fill=BLUE, radius=0)
text(s, 9.44, 1.59, 3.06, 0.24, "FINAL20 · ĐÃ BIẾT", size=9.8, color=BLUE, bold=True)
text(s, 9.44, 1.90, 3.06, 0.36, "12  vs  8", size=23.0, color=NAVY, bold=True, line=1.0)
text(s, 9.44, 2.29, 3.06, 0.24, "Gemini · V4 so với Single  (+4 ca)", size=10.2, color=SLATE)
text(s, 9.44, 2.57, 3.06, 0.30, "Nano:  5  vs  3   (+2 ca)", size=11.4, color=NAVY, bold=True)
rect(s, 9.22, 3.15, 3.493, 1.55, fill=PALE_TEAL, line=None, radius=0.07)
rect(s, 9.22, 3.15, 0.065, 1.55, fill=TEAL, radius=0)
text(s, 9.44, 3.29, 3.06, 0.24, "EXTENSION20 · MỚI", size=9.8, color=TEAL, bold=True)
text(s, 9.44, 3.60, 3.06, 0.36, "16  vs  11", size=23.0, color=NAVY, bold=True, line=1.0)
text(s, 9.44, 3.99, 3.06, 0.24, "Gemini · V4 so với Single  (+5 ca)", size=10.2, color=SLATE)
text(s, 9.44, 4.27, 3.06, 0.30, "Nano:  9  vs  3   (+6 ca)", size=11.4, color=NAVY, bold=True)
rect(s, 9.22, 4.87, 3.493, 1.66, fill=PALE_AMBER, line=None, radius=0.07)
text(s, 9.44, 5.01, 3.06, 0.26, "ĐỌC ĐÚNG MỨC ĐỘ VỮNG", size=9.5, color=AMBER, bold=True)
text(s, 9.44, 5.34, 3.06, 1.08, [
    {"t": "V4 dương nhất quán theo mô tả; V2 không cải thiện.", "bold": True, "after": 3},
    {"t": "V3 nhỉnh ở Gemini nhưng không rõ ở Nano.", "after": 3},
    {"t": "n=20/lát, không phải hai lần xác nhận độc lập.", "italic": True, "color": AMBER, "size": 10.0},
], size=10.6, color=DARK, line=1.09)
note(s, "Để xem kết quả có vững không, chúng tôi tách theo hai lát 20 ca. V4 cao hơn Single ở cả bốn phần: Gemini tăng bốn ca ở final20 và năm ca ở extension20; Nano tăng hai và sáu ca. V2 không cải thiện; V3 nhỉnh ở Gemini. Nhưng đây là n=20 mỗi lát, hai lát không độc lập, chỉ mô tả độ vững chứ không xác nhận.")

# ================================ 09 TÀI NGUYÊN ================================
s = new_slide()
header(s, 8, "ĐÁNH ĐỔI TÀI NGUYÊN", "Lợi thế điểm đi kèm chi phí và độ trễ", 9)
picture(s, "resources.png", 0.48, 1.34, 8.32)
text(s, 0.64, 5.87, 8.0, 0.28, "Hình 4 · Chi phí API metadata trung bình/lượt, tỷ lệ so với Single-Agent cùng model. Không phải hóa đơn.",
     size=8.7, color=MUTED, italic=True)
rect(s, 9.08, 1.44, 3.663, 2.10, fill=WHITE, line=BORDER, radius=0.07)
rect(s, 9.08, 1.44, 0.065, 2.10, fill=BLUE, radius=0)
text(s, 9.30, 1.60, 3.22, 0.24, "V4 SO VỚI SINGLE · CÙNG MODEL", size=9.2, color=BLUE, bold=True)
text(s, 9.30, 1.92, 3.20, 0.22, "GEMINI", size=9.2, color=BLUE, bold=True)
text(s, 9.30, 2.15, 3.20, 0.27, "Token ×0,99  ·  chi phí ×1,10", size=11.2, color=DARK)
text(s, 9.30, 2.43, 3.20, 0.27, "Độ trễ ×0,99  ·  tool ×0,83", size=11.2, color=DARK)
text(s, 9.30, 2.79, 3.20, 0.22, "NANO", size=9.2, color=ORANGE, bold=True)
text(s, 9.30, 3.02, 3.20, 0.27, "Token ×1,69  ·  chi phí ×1,84", size=11.2, color=DARK)
text(s, 9.30, 3.27, 3.20, 0.27, "Độ trễ ×1,13  ·  tool ×0,97", size=11.2, color=DARK)
rect(s, 9.08, 3.69, 3.663, 1.99, fill=PALE_AMBER, line=None, radius=0.07)
rect(s, 9.08, 3.69, 0.065, 1.99, fill=AMBER, radius=0)
text(s, 9.30, 3.83, 3.23, 0.25, "CẢNH BÁO CHI PHÍ", size=9.6, color=AMBER, bold=True)
text(s, 9.30, 4.12, 3.23, 1.44, [
    {"t": "V2 trên Nano: token ×2,93, chi phí ×3,26 nhưng strict 5/40 < Single 6/40.", "after": 3},
    {"t": "V3 trên Gemini: nhanh hơn 21,34 s so với 30,11 s, strict 24 so với 19, chi phí chỉ ×1,01.", "after": 3},
    {"t": "Chi phí tạo dump của One-Shot chưa được tính.", "bold": True, "color": AMBER},
], size=10.45, color=DARK, line=1.08)
rect(s, 0.62, 6.24, 12.113, 0.55, fill=PALE_TEAL, line=None, radius=0.12)
text(s, 0.82, 6.29, 11.73, 0.44,
     "Tổng metadata 480 lượt:  20.639.795 token  ·  6,345362 USD ước tính  ·  không phải hóa đơn hay quota.",
     size=11.2, color=TEAL, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
note(s, "Tài nguyên là một phần của câu trả lời. V4 trên Gemini gần như ngang Single về token và độ trễ, chi phí nhỉnh 1,10 lần. Trên Nano, V4 đắt hơn 1,84 lần và chậm hơn 1,13 lần. V2 trên Nano đắt 3,26 lần mà strict còn thấp hơn Single một ca. Tổng metadata là 20,6 triệu token, 6,345362 USD; đây không phải hóa đơn. One-Shot chưa tính chi phí tạo dump.")

# ================================ 10 DẤU VẾT QUY TRÌNH ================================
s = new_slide()
header(s, 9, "DẤU VẾT QUY TRÌNH", "“Chạm trần” hay “được duyệt” không đồng nghĩa chẩn đoán đúng", 10)
text(s, 0.62, 1.35, 12.11, 0.36, "Nhãn quy trình cho biết lượt chạy kết thúc thế nào — không phải nhãn chất lượng độc lập của chẩn đoán.",
     size=13.3, color=SLATE, bold=False, line=1.05)
proc = [
    (0.62, TEAL, PALE_TEAL, "V2 Evidence", "STRICT GEMINI · NANO", "16/40  ·  5/40", [
        ("GEMINI", "APPROVED 40/40  ·  hit_cutoff 27/40", TEAL),
        ("NANO", "REJECTED 39  ·  APPROVED 1", ORANGE),
        ("NANO", "hit_cutoff 40/40", ORANGE),
    ], "Được duyệt 40/40 vẫn chỉ đạt strict 16/40."),
    (4.71, PURPLE, PALE_PURPLE, "V3 Panel", "STRICT GEMINI · NANO", "24/40  ·  7/40", [
        ("CẢ HAI MODEL", "PANEL_ARBITRATED 40/40", PURPLE),
        ("GEMINI", "hit_cutoff 40/40  ·  strict 24/40", PURPLE),
        ("NANO", "hit_cutoff 40/40  ·  strict 7/40", ORANGE),
    ], "Cùng chạm trần 40/40 nhưng chất lượng rất khác."),
    (8.80, AMBER, PALE_AMBER, "V4 Relay", "STRICT GEMINI · NANO", "28/40  ·  14/40", [
        ("GEMINI", "UPHELD 35  ·  REVISED 5  ·  cutoff 36/40", AMBER),
        ("NANO", "REVISED 19  ·  INCONCLUSIVE 15", ORANGE),
        ("NANO", "UPHELD 6  ·  hit_cutoff 40/40", ORANGE),
    ], "Bị sửa nhiều hay ít chưa đủ nói đúng/sai."),
]
for x, acc, bg, name, capt, big, rows, foot in proc:
    rect(s, x, 1.94, 3.93, 3.64, fill=bg, line=None, radius=0.06)
    rect(s, x, 1.94, 3.93, 0.07, fill=acc, radius=0)
    text(s, x + 0.22, 2.14, 3.48, 0.35, name, size=17.5, color=NAVY, bold=True)
    text(s, x + 0.22, 2.59, 3.48, 0.21, capt, size=8.8, color=acc, bold=True)
    text(s, x + 0.22, 2.84, 3.48, 0.50, big, size=26.0, color=acc, bold=True, line=1.0)
    yy = 3.48
    for tag, content, col in rows:
        text(s, x + 0.22, yy, 3.48, 0.19, tag, size=8.3, color=col, bold=True)
        text(s, x + 0.22, yy + 0.20, 3.49, 0.26, content, size=10.35, color=DARK, bold=True if tag == "NANO" else False, line=1.03)
        yy += 0.51
    text(s, x + 0.22, 5.17, 3.48, 0.29, foot, size=10.0, color=acc, bold=True, italic=True, line=1.02)
rect(s, 0.62, 5.78, 12.113, 0.88, fill="112B4C", radius=0.075)
text(s, 0.88, 5.91, 11.58, 0.64,
     "V4 chạm trần 36/40 và 40/40 nhưng strict cao nhất. V3 chạm trần 40/40 cả hai model mà strict chỉ 24/40 và 7/40. failure_modes là heuristic mô tả, không phải chẩn đoán nhân quả.",
     size=12.0, color=WHITE, valign=MSO_ANCHOR.MIDDLE, line=1.12)
note(s, "Nhãn quy trình không phải điểm chất lượng. V2 Gemini được APPROVED cả 40 nhưng strict 16. V3 cả hai model đều PANEL_ARBITRATED và hit_cutoff 40/40, nhưng strict khác nhau 24 và 7. V4 Gemini giữ nguyên 35, sửa 5; Nano sửa 19, bất định 15, giữ 6. Không nên dùng các nhãn này làm bằng chứng nhân quả hay chất lượng tuyệt đối.")

# ================================ 11 GIỚI HẠN ================================
s = new_slide()
header(s, 10, "GIỚI HẠN & PHẢN BIỆN", "Bốn giới hạn quyết định cách đọc kết quả", 11)
limits = [
    (0.62, 1.43, PALE_AMBER, AMBER, "GIỚI HẠN 01", "Thiết kế khám phá", "Final20 đã biết; chỉ 11/20 ca bổ sung là mới. Đây không phải holdout mù và không dùng để xác nhận."),
    (6.67, 1.43, PALE_BLUE, BLUE, "GIỚI HẠN 02", "Cỡ mẫu & nhiễu nhà cung cấp", "n=40 mỗi ô, một lần chạy/ô, không lặp seed. Lát cắt n=20, category n=8; p gần ngưỡng rất dễ đảo dấu."),
    (0.62, 3.84, PALE_TEAL, TEAL, "GIỚI HẠN 03", "Ngoại suy hẹp", "Hai model, một lab N10, 40 ca/5 nhóm lỗi. N70/N150 và pilot lịch sử được giữ riêng, không gộp hay suy rộng."),
    (6.67, 3.84, PALE_PURPLE, PURPLE, "GIỚI HẠN 04", "Đo lường chưa trọn vẹn", "Chi phí metadata khác hóa đơn/quota; chưa tính tạo dump. hit_cutoff và failure_modes là heuristic, không phải nhân quả."),
]
for x, y, bg, acc, num, head, body in limits:
    rect(s, x, y, 6.07, 2.19, fill=bg, line=None, radius=0.065)
    rect(s, x, y, 0.07, 2.19, fill=acc, radius=0)
    text(s, x + 0.26, y + 0.17, 5.54, 0.22, num, size=9.3, color=acc, bold=True)
    text(s, x + 0.26, y + 0.45, 5.54, 0.35, head, size=15.5, color=NAVY, bold=True)
    text(s, x + 0.26, y + 0.94, 5.53, 1.04, body, size=11.7, color=DARK, line=1.15)
rect(s, 0.62, 6.21, 12.113, 0.57, fill=PALE_RED, line=None, radius=0.12)
rect(s, 0.62, 6.21, 0.075, 0.57, fill=DANGER, radius=0)
text(s, 0.90, 6.27, 11.60, 0.45,
     "Không nói V4 đã vượt trội được xác nhận  ·  không nói nhân quả  ·  không suy rộng ngoài dữ liệu đã mô tả.",
     size=12.4, color=DANGER, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
note(s, "Bốn giới hạn cần nhớ. Một: thiết kế khám phá, không phải holdout mù. Hai: cỡ mẫu hữu hạn, một lần chạy mỗi ô, độ bất định nhà cung cấp không tách được. Ba: ngoại suy hẹp hai model, một lab, 40 ca. Bốn: đo lường chưa trọn vẹn chi phí tạo dump, heuristic quy trình. Vì vậy không tuyên bố nhân quả hay tương đương.")

# ================================ 12 KẾT LUẬN ================================
s = new_slide()
header(s, 11, "KẾT LUẬN & KHUYẾN NGHỊ", "Ba điều mang về và bước kiểm chứng tiếp theo", 12)
concl = [
    (1.43, BLUE, PALE_BLUE, "01  ·  KỸ THUẬT", "480/480 ô khóa · 6 kiến trúc · 0 lỗi/trùng. Raw, manifest, test offline và dấu vân tay cuối tạo nền tái lập."),
    (2.51, TEAL, PALE_TEAL, "02  ·  KHOA HỌC", "V4 cao nhất strict cả hai model (70,0% / 35,0%) và Δ ghép cặp dương; nhưng không đạt sau hiệu chỉnh — tín hiệu khám phá, không nhân quả."),
    (3.59, AMBER, PALE_AMBER, "03  ·  ĐÁNH ĐỔI", "V4 chi phí ×1,10 (Gemini) và ×1,84 (Nano) so với Single; V2 Nano ×3,26 mà không tăng strict. One-Shot chưa gồm chi phí tạo dump."),
]
for y, acc, bg, head, body in concl:
    rect(s, 0.62, y, 12.113, 0.92, fill=bg, line=None, radius=0.075)
    rect(s, 0.62, y, 0.075, 0.92, fill=acc, radius=0)
    text(s, 0.90, y + 0.13, 2.05, 0.62, head, size=11.4, color=acc, bold=True, valign=MSO_ANCHOR.MIDDLE, line=1.08)
    text(s, 3.05, y + 0.09, 9.40, 0.74, body, size=12.3, color=DARK, valign=MSO_ANCHOR.MIDDLE, line=1.10)
rect(s, 0.62, 4.74, 12.113, 1.88, fill=NAVY, radius=0.055)
text(s, 0.93, 4.93, 10.0, 0.28, "BƯỚC KIỂM CHỨNG TIẾP THEO", size=10.6, color=CYAN_LIGHT, bold=True)
text(s, 0.93, 5.34, 5.52, 1.12, [
    {"t": "1   Prereg mới, ca độc lập hoặc nhiều seed; báo cáo cả kết quả không thuận lợi.", "after": 5},
    {"t": "2   Nhiều lần lặp/ô để tách biến thiên nhà cung cấp; cố định họ kiểm định trước khi xem dữ liệu.", "after": 0},
], size=11.25, color=WHITE, line=1.12)
text(s, 6.78, 5.34, 5.58, 1.12, [
    {"t": "3   Đo đủ chi phí tạo dump, token, độ trễ, công sức; thử thêm model và quy mô mạng.", "after": 5},
    {"t": "4   Ablation Evidence Ledger / Panel / Red-Team để hiểu cơ chế thay vì chỉ xếp hạng.", "after": 0},
], size=11.25, color=WHITE, line=1.12)
note(s, "Ba điều mang về. Kỹ thuật: bộ 480 ô khóa, tái lập được. Khoa học: V4 dẫn điểm cả hai model, paired dương, nhưng chưa sống sót hiệu chỉnh nên chỉ là tín hiệu cần kiểm chứng. Đánh đổi: chi phí tăng khác nhau theo model; V2 Nano đắt mà không tăng strict. Bước tiếp theo là prereg mới, nhiều seed, đo chi phí đủ và ablation cơ chế.")

# ================================ 13 KẾT ================================
s = new_slide()
rect(s, 0, 0, W, H, fill=NAVY, radius=0)
oval(s, 10.7, -1.5, 4.6, 4.6, fill="173B68", line=None)
oval(s, -1.35, 5.1, 3.3, 3.3, fill="0E3A55", line=None)
rect(s, 0.85, 0.69, 0.78, 0.065, fill=TEAL_LIGHT, radius=0)
text(s, 0.85, 0.80, 10.0, 0.27, "KẾT LUẬN  ·  NT539.R11  ·  ĐỀ TÀI D3  ·  NHÓM 15", size=10.3, color=CYAN_LIGHT, bold=True)
text(s, 0.85, 1.42, 11.6, 2.16, [
    {"t": "Đủ dữ liệu để so sánh.", "size": 37.0, "bold": True, "color": WHITE, "after": 2},
    {"t": "Đủ minh bạch để không nói quá.", "size": 37.0, "bold": True, "color": TEAL_LIGHT},
], line=1.05)
text(s, 0.85, 3.92, 10.95, 0.83,
     "V4 Relay là tín hiệu khám phá đáng kiểm chứng lại — không phải bằng chứng xác nhận hay nhân quả.",
     size=17.2, color="D5E2F0", line=1.14)
chip(s, 0.85, 5.03, 3.10, 0.46, "480 / 480 ô  ·  0 lỗi", fill=CHIP_DARK, color=WHITE, size=11.2)
chip(s, 4.11, 5.03, 3.22, 0.46, "EXPLORATORY  ·  KHÔNG NHÂN QUẢ", fill="0F5132", color=TEAL_LIGHT, size=10.4)
chip(s, 7.49, 5.03, 3.10, 0.46, "Raw + manifest + test", fill=CHIP_DARK, color=WHITE, size=11.1)
rule(s, 0.85, 5.95, 12.0, 5.95, color="31557D", width=1.1)
text(s, 0.85, 6.15, 10.8, 0.41, "Cảm ơn thầy/cô và hội đồng đã lắng nghe.", size=20.0, color=WHITE, bold=True)
text(s, 0.85, 6.65, 9.5, 0.29, "Thảo luận & câu hỏi  ·  Nhóm 15  ·  UIT – ĐHQG-HCM  ·  27 / 12 / 2026", size=11.0, color=CYAN_LIGHT, bold=True)
text(s, 11.2, 7.095, 1.35, 0.23, "13 / 13", size=9.0, color=CYAN_LIGHT, bold=True, align=PP_ALIGN.RIGHT)
note(s, "Thông điệp kết: đủ dữ liệu để so sánh, đủ minh bạch để không nói quá. V4 Relay là tín hiệu khám phá đáng kiểm chứng lại, không phải bằng chứng xác nhận hay nhân quả. Nhóm sẵn sàng thảo luận và nhận câu hỏi.")

assert len(prs.slides) == 13
assert len([p for p in ASSETS.glob("*.png")]) == 4
OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print("WROTE", OUT.relative_to(ROOT), OUT.stat().st_size, "slides", len(prs.slides))
