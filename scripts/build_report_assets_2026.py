#!/usr/bin/env python3
"""Sinh bốn hình cho báo cáo/slide NT539.R11 D3 từ JSON full40 đã khóa.

Chỉ đọc artifact và ghi PNG vào deliverables/NT539_D3_2026/assets.
Không gọi mạng, không gọi model, không chạm lab, không sửa dữ liệu nghiên cứu.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "results" / "arch_compare"
OUT = ROOT / "deliverables" / "NT539_D3_2026" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

EXTRA = json.loads((ARCH / "full40_extra_stats.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((ARCH / "full40_six_systems_v1_manifest.json").read_text(encoding="utf-8"))

FONT_DIR = Path("C:/Windows/Fonts")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / ("calibrib.ttf" if bold else "calibri.ttf")), size)


def rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


NAVY = rgb("12284C")
DARK = rgb("172033")
SLATE = rgb("475569")
MUTED = rgb("64748B")
GRID = rgb("DCE5EF")
BLUE = rgb("2563EB")
ORANGE = rgb("D97706")
TEAL = rgb("0D9488")
AMBER = rgb("B98A1E")

MODELS = {
    "nano": "openai/gpt-5.4-nano-2026-03-17",
    "gemini": "google/gemini-3.5-flash-lite",
}
SYSTEM_LABEL = {
    "oneshot": "One-Shot Dump",
    "single_agent": "Single-Agent",
    "multi_agent": "V1 legacy",
    "multi_agent_v2": "V2 Evidence",
    "multi_agent_v3_panel": "V3 Panel",
    "multi_agent_v4_relay": "V4 Relay",
}
CANDIDATE_LABEL = {
    "oneshot": "One-Shot",
    "multi_agent": "V1 legacy",
    "multi_agent_v2": "V2 Evidence",
    "multi_agent_v3_panel": "V3 Panel",
    "multi_agent_v4_relay": "V4 Relay",
}


def vn(value: float, decimals: int = 1) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


def text_w(draw: ImageDraw.ImageDraw, s: str, f: ImageFont.FreeTypeFont) -> int:
    box = draw.textbbox((0, 0), s, font=f)
    return box[2] - box[0]


def dashed_v(draw: ImageDraw.ImageDraw, x: float, y0: float, y1: float, color, width=3, dash=13, gap=10):
    y = y0
    while y < y1:
        draw.line((x, y, x, min(y + dash, y1)), fill=color, width=width)
        y += dash + gap


def dashed_h(draw: ImageDraw.ImageDraw, y: float, x0: float, x1: float, color, width=3, dash=14, gap=11):
    x = x0
    while x < x1:
        draw.line((x, y, min(x + dash, x1), y), fill=color, width=width)
        x += dash + gap


def save(img: Image.Image, name: str):
    img.save(OUT / name, optimize=True)
    print("WROTE", (OUT / name).relative_to(ROOT), img.size)


def chart_strict():
    W, H = 1800, 1020
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    wilson = {(r["model"], r["system"]): r for r in EXTRA["wilson_cells"]}
    order = [
        ("multi_agent_v4_relay", "V4 Relay"),
        ("multi_agent_v3_panel", "V3 Panel"),
        ("oneshot", "One-Shot Dump"),
        ("single_agent", "Single-Agent"),
        ("multi_agent", "V1 legacy"),
        ("multi_agent_v2", "V2 Evidence"),
    ]
    x0, x1 = 335, 1690
    top, bottom = 182, 900
    max_pct = 80.0
    # lưới + nhãn trục
    for tick in range(0, 81, 20):
        x = x0 + (x1 - x0) * tick / max_pct
        d.line((x, top - 4, x, bottom + 3), fill=GRID, width=2)
        lab = f"{tick}%"
        f = font(25)
        d.text((x - text_w(d, lab, f) / 2, bottom + 15), lab, font=f, fill=MUTED)
    # tiêu đề cột + legend
    d.text((x0, 44), "Tỷ lệ strict joint đúng (%)", font=font(30, True), fill=NAVY)
    lx = 900
    for col, name in [(BLUE, "Gemini 3.5 Flash-Lite"), (ORANGE, "GPT-5.4 Nano")]:
        d.rounded_rectangle((lx, 53, lx + 30, 77), radius=7, fill=col)
        d.text((lx + 43, 45), name, font=font(28, True), fill=DARK)
        lx += 405
    group_h = (bottom - top) / len(order)
    bar_h, pair_gap = 38, 9
    for i, (sysname, label) in enumerate(order):
        gy = top + i * group_h
        pair_total = 2 * bar_h + pair_gap
        by = gy + (group_h - pair_total) / 2 - 4
        f_label = font(30, True)
        d.text((x0 - 24 - text_w(d, label, f_label), by + (pair_total - 30) / 2 - 1), label, font=f_label, fill=NAVY)
        for j, (mk, col) in enumerate([("gemini", BLUE), ("nano", ORANGE)]):
            r = wilson[(MODELS[mk], sysname)]
            pct = r["strict_joint_correct"]["pct"]
            y = by + j * (bar_h + pair_gap)
            xe = x0 + (x1 - x0) * pct / max_pct
            d.rounded_rectangle((x0, y, xe, y + bar_h), radius=9, fill=col)
            val = f"{vn(pct)}%"
            fv = font(29, True)
            d.text((xe + 13, y + 0), val, font=fv, fill=col)
            # k trong n nhỏ, đặt phía trong đầu thanh đủ dài
            k = r["strict_joint_correct"]["k"]
            if xe - x0 > 170:
                d.text((x0 + 14, y + 1), f"{k}/40", font=font(26, True), fill="white")
    d.text((62, 968), "Strict = đúng thiết bị và đúng nhóm nguyên nhân gốc · n = 40 ca mỗi ô · 12 ô, 480 dòng, 0 lỗi",
           font=font(25), fill=SLATE)
    d.line((62, 953, 1740, 953), fill=GRID, width=2)
    save(img, "strict_accuracy.png")


def chart_paired():
    W, H = 2050, 1000
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    rows = {(r["model"], r["candidate"]): r for r in EXTRA["paired_strict_n40"]}
    order = [
        ("gemini", "multi_agent_v4_relay"),
        ("nano", "multi_agent_v4_relay"),
        ("gemini", "multi_agent_v3_panel"),
        ("nano", "multi_agent_v3_panel"),
        ("gemini", "oneshot"),
        ("nano", "oneshot"),
        ("gemini", "multi_agent"),
        ("nano", "multi_agent"),
        ("gemini", "multi_agent_v2"),
        ("nano", "multi_agent_v2"),
    ]
    lox, hix = -35.0, 55.0
    x0, x1 = 440, 1690

    def xm(v: float) -> float:
        return x0 + (v - lox) / (hix - lox) * (x1 - x0)

    top, step = 164, 70
    d.text((60, 47), "KTC Newcombe 95% cho Δ strict so với Single-Agent (điểm %)", font=font(31, True), fill=NAVY)
    d.text((1790, 51), "Δ", font=font(30, True), fill=SLATE)
    # nền xen kẽ + nhóm V4 nổi nhẹ
    for i, (mk, cand) in enumerate(order):
        ymid = top + i * step + 24
        if cand == "multi_agent_v4_relay":
            tint = rgb("EFF6FF") if mk == "gemini" else rgb("FFF7ED")
            d.rounded_rectangle((42, ymid - 30, W - 46, ymid + 31), radius=13, fill=tint)
        elif i % 2 == 0:
            d.rectangle((60, ymid - 28, W - 55, ymid + 28), fill=rgb("F8FAFC"))
    for tick in [-30, -15, 0, 15, 30, 45]:
        x = xm(tick)
        if tick == 0:
            dashed_v(d, x, top - 12, top + step * 10 - 24, MUTED, width=4, dash=12, gap=10)
        else:
            d.line((x, top - 12, x, top + step * 10 - 24), fill=GRID, width=2)
        lab = f"{tick:+d}%".replace("-", "−") if tick else "0"
        d.text((x - text_w(d, lab, font(25)) / 2, top + step * 10 - 8), lab, font=font(25), fill=MUTED)
    for i, (mk, cand) in enumerate(order):
        r = rows[(MODELS[mk], cand)]
        ymid = top + i * step + 24
        col = BLUE if mk == "gemini" else ORANGE
        model_lab = "Gemini" if mk == "gemini" else "Nano"
        label = f"{model_lab} · {CANDIDATE_LABEL[cand]}"
        f = font(29, True if cand == "multi_agent_v4_relay" else False)
        d.ellipse((66, ymid - 7, 80, ymid + 7), fill=col)
        d.text((94, ymid - 20), label, font=f, fill=DARK if cand == "multi_agent_v4_relay" else SLATE)
        lo, hi = r["delta_ci_low_pp"], r["delta_ci_high_pp"]
        xlo, xhi = xm(lo), xm(hi)
        d.line((xlo, ymid, xhi, ymid), fill=col, width=6)
        d.line((xlo, ymid - 12, xlo, ymid + 12), fill=col, width=4)
        d.line((xhi, ymid - 12, xhi, ymid + 12), fill=col, width=4)
        xd = xm(r["delta_pp"])
        rad = 12 if cand == "multi_agent_v4_relay" else 9
        d.ellipse((xd - rad, ymid - rad, xd + rad, ymid + rad), fill=col, outline="white", width=3)
        delta_s = f"{r['delta_pp']:+.1f}".replace(".", ",")
        d.text((1810, ymid - 22), delta_s, font=font(29, True if cand == "multi_agent_v4_relay" else False), fill=col)
    d.line((62, 904, W - 62, 904), fill=GRID, width=2)
    d.text((62, 930), "Δ > 0: ứng viên đúng nhiều hơn Single trên cùng 40 ca · 10 kiểm định khám phá; không so sánh nào sống sót Holm/Bonferroni",
           font=font(25), fill=SLATE)
    save(img, "paired_forest.png")


def chart_slices():
    W, H = 1800, 960
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    slices = {}
    for key in ("final20_main_only_n20", "extension_remaining20_main_only_n20"):
        for r in EXTRA["slices"][key]:
            slices[(key, r["model"], r["candidate"])] = r
    systems = [
        ("single_agent", "Single"),
        ("multi_agent_v2", "V2 Evidence"),
        ("multi_agent_v3_panel", "V3 Panel"),
        ("multi_agent_v4_relay", "V4 Relay"),
    ]
    # Legend chung
    lx = 500
    for col, lab in [(rgb("1E3A8A"), "final20 (đã biết)"), (TEAL, "extension20 (mới)")]:
        d.rounded_rectangle((lx, 23, lx + 34, 49), radius=7, fill=col)
        d.text((lx + 46, 17), lab, font=font(28, True), fill=DARK)
        lx += 460
    panels = [("gemini", "Gemini 3.5 Flash-Lite", BLUE, 60), ("nano", "GPT-5.4 Nano", ORANGE, 920)]
    pw = 800
    for mk, title, title_col, px in panels:
        d.text((px + 10, 78), title, font=font(31, True), fill=title_col)
        ptop, pbot = 169, 748
        vmax = 20
        left = px + 50
        right = px + pw - 22
        for tick in range(0, 21, 5):
            y = pbot - (pbot - ptop) * tick / vmax
            d.line((left, y, right, y), fill=GRID, width=2)
            lab = str(tick)
            d.text((left - 16 - text_w(d, lab, font(24)), y - 16), lab, font=font(24), fill=MUTED)
        gw = (right - left) / 4
        barw = 47
        for gi, (sysname, glabel) in enumerate(systems):
            center = left + gw * (gi + 0.5)
            vals = []
            for key, col in [
                ("final20_main_only_n20", rgb("1E3A8A")),
                ("extension_remaining20_main_only_n20", TEAL),
            ]:
                # Bảng paired chỉ có ứng viên V2/V3/V4; Single là baseline
                # nên lấy trường single_correct của bất kỳ cặp nào cùng model/lát.
                if sysname == "single_agent":
                    val = slices[(key, MODELS[mk], "multi_agent_v2")]["single_correct"]
                else:
                    val = slices[(key, MODELS[mk], sysname)]["candidate_correct"]
                vals.append((val, col))
            for bi, (val, col) in enumerate(vals):
                bx = center - 53 + bi * (barw + 12)
                bh = (pbot - ptop) * val / vmax
                by = pbot - bh
                d.rounded_rectangle((bx, by, bx + barw, pbot), radius=8, fill=col)
                s = str(val)
                d.text((bx + barw / 2 - text_w(d, s, font(25, True)) / 2, by - 34), s, font=font(25, True), fill=col)
            fg = font(26, bool(sysname == "multi_agent_v4_relay"))
            d.text((center - text_w(d, glabel, fg) / 2, 766), glabel, font=fg, fill=NAVY)
    d.line((900, 70, 900, 820), fill=GRID, width=2)
    d.line((62, 869, W - 62, 869), fill=GRID, width=2)
    d.text((62, 886), "Số ca strict đúng / 20 ca mỗi lát cắt · V4 tăng +4, +5, +2, +6 ca so với Single; mô tả, không phải nhân bản độc lập",
           font=font(25), fill=SLATE)
    save(img, "slices.png")


def chart_resources():
    W, H = 1800, 960
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    rs = {(r["model"], r["system"]): r for r in EXTRA["resources_and_status"]}
    order = [
        ("multi_agent_v4_relay", "V4 Relay"),
        ("multi_agent_v3_panel", "V3 Panel"),
        ("multi_agent_v2", "V2 Evidence"),
        ("multi_agent", "V1 legacy"),
    ]
    x0, x1 = 330, 1640
    vmax = 3.6
    top, bottom = 177, 856

    def xm(v: float) -> float:
        return x0 + (x1 - x0) * v / vmax

    d.text((60, 35), "Chi phí API metadata trung bình / lượt, tỷ lệ so với Single-Agent (×)", font=font(30, True), fill=NAVY)
    lx = 900
    for col, name in [(BLUE, "Gemini 3.5 Flash-Lite"), (ORANGE, "GPT-5.4 Nano")]:
        d.rounded_rectangle((lx, 93, lx + 30, 117), radius=7, fill=col)
        d.text((lx + 43, 85), name, font=font(28, True), fill=DARK)
        lx += 420
    for i in range(8):
        v = i * 0.5
        x = xm(v)
        d.line((x, top - 8, x, bottom + 3), fill=GRID, width=2)
        lab = f"{vn(v,1)}×"
        d.text((x - text_w(d, lab, font(24)) / 2, bottom + 12), lab, font=font(24), fill=MUTED)
    # Đường baseline Single = 1.0×
    bx = xm(1.0)
    dashed_v(d, bx, top - 10, bottom + 2, AMBER, width=4, dash=13, gap=9)
    fbase = font(24, True)
    d.rounded_rectangle((bx - 179, bottom - 45, bx + 4, bottom - 8), radius=8, fill=rgb("FFF7E6"))
    d.text((bx - 170, bottom - 43), "Single = 1,0×", font=fbase, fill=AMBER)
    gh = (bottom - top) / len(order)
    bh, gap = 37, 9
    for gi, (sysname, label) in enumerate(order):
        gy = top + gi * gh
        pair_h = bh * 2 + gap
        by = gy + (gh - pair_h) / 2 - 3
        d.text((x0 - 25 - text_w(d, label, font(30, True)), by + (pair_h - 31) / 2), label, font=font(30, True), fill=NAVY)
        for j, (mk, col) in enumerate([("gemini", BLUE), ("nano", ORANGE)]):
            r = rs[(MODELS[mk], sysname)]
            single = rs[(MODELS[mk], "single_agent")]
            ratio = r["cost_usd_avg"] / single["cost_usd_avg"]
            y = by + j * (bh + gap)
            xe = xm(ratio)
            d.rounded_rectangle((x0, y, xe, y + bh), radius=8, fill=col)
            lab = f"{vn(ratio,2)}×"
            d.text((xe + 15, y - 2), lab, font=font(28, True), fill=col)
    d.line((62, 895, W - 62, 895), fill=GRID, width=2)
    d.text((62, 910), "Cost metadata ước tính từ usage token, không phải hóa đơn/quota · chưa gồm thời gian và chi phí thu thập dump cho One-Shot",
           font=font(24), fill=SLATE)
    save(img, "resources.png")


def main():
    # Bảo đảm hình chỉ được dựng từ nguồn khóa, không phải số nhập tay rời.
    assert MANIFEST["combined_raw"]["rows"] == 480
    assert MANIFEST["combined_raw"]["errors"] == 0
    assert EXTRA["n_rows"] == 480
    assert abs(EXTRA["cost_total_sum_usd"] - 6.345362) < 1e-9
    assert EXTRA["token_total_sum"] == 20639795
    chart_strict()
    chart_paired()
    chart_slices()
    chart_resources()


if __name__ == "__main__":
    main()
