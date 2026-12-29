"""Dựng video MP4 1080p30 (không tiếng) từ 11 slide + đoạn demo app.py chạy live.

Nguồn:
  - slides/S*.png + slides_meta.json       : slide nội dung (1920x1080)
  - shots/*.png (lượt chạy thứ 2, EXIT 0)  : ảnh chụp màn hình thật từ Edge/Playwright
  - frames/f_*.jpg (69 frame, ~142s chờ)   : chuỗi ảnh JPEG thật trong lúc app chạy live
  - live_frames/ (sinh bởi script này)     : ảnh đã phủ caption/khung
  - concat_list.txt                        : danh sách file + duration cho ffmpeg

Kết quả: ../final/NT539_D3_live_demo_6arch_app_1080p.mp4
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WORK = Path(__file__).resolve().parent
SLIDES = WORK / "slides"
SHOTS = WORK / "shots"
FRAMES = WORK / "frames"
LIVE = WORK / "live_frames"
FINAL_DIR = WORK.parent / "final"
FINAL_DIR.mkdir(parents=True, exist_ok=True)
LIVE.mkdir(parents=True, exist_ok=True)
for old in LIVE.glob("*.png"):
    old.unlink()

W, H = 1920, 1080
FONT_DIR = Path(r"C:\Windows\Fonts")


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


def f_reg(size):
    return _font("segoeui.ttf", size)


def f_semi(size):
    return _font("seguisb.ttf", size)


def f_bold(size):
    return _font("segoeuib.ttf", size)


# Bảng màu đồng bộ với slide: nền navy, nhấn teal
NAVY = (10, 16, 30)
TEAL = (94, 234, 212)
WHITE = (248, 250, 252)
MUTED = (148, 163, 184)
AMBER = (251, 191, 36)
RED = (248, 113, 113)
GREEN = (110, 231, 183)


def wrap(draw: ImageDraw.ImageDraw, text: str, font, max_w: int):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if draw.textlength(cand, font=font) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def bottom_bar(base: Image.Image, kicker: str, caption: str, right_note: str = "") -> Image.Image:
    """Phủ gradient tối ở đáy + kicker teal + caption trắng (tối đa 2 dòng)."""
    base = base.convert("RGBA")
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    ys = np.arange(H, dtype=np.float32)
    # Gradient đủ đậm để chữ caption luôn tách khỏi giao diện phía sau
    alpha = np.clip((ys - 870) / (935 - 870), 0, 1) ** 1.15 * 244.0
    arr[..., 0], arr[..., 1], arr[..., 2] = 9, 14, 27
    arr[..., 3] = alpha[:, None].astype(np.uint8)
    base = Image.alpha_composite(base, Image.fromarray(arr, "RGBA"))
    d = ImageDraw.Draw(base)
    d.rectangle([64, 930, 71, 958], fill=TEAL)
    d.text((86, 928), kicker, font=f_semi(24), fill=TEAL)
    if right_note:
        w = d.textlength(right_note, font=f_reg(22))
        d.text((W - 64 - w, 931), right_note, font=f_reg(22), fill=MUTED)
    cap_font = f_bold(34)
    lines = wrap(d, caption, cap_font, W - 128)[:2]
    y = 966
    for ln in lines:
        d.text((64, y), ln, font=cap_font, fill=WHITE)
        y += 43
    return base.convert("RGB")


# ── 1. Thẻ tiêu đề đoạn LIVE DEMO ─────────────────────────────────────────────
def render_title_card(bg_path: Path, out_path: Path, real_wait: float = 443.0) -> None:
    bg = Image.open(bg_path).convert("RGB").resize((W, H))
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3] = 8, 13, 26, 232
    card = Image.alpha_composite(bg.convert("RGBA"), Image.fromarray(arr, "RGBA"))
    d = ImageDraw.Draw(card)
    # viền teal mảnh bên trái
    d.rectangle([0, 0, 14, H], fill=TEAL)
    d.text((110, 168), "05 · LIVE DEMO — APP.PY TRÊN WEB (http://localhost:8501)", font=f_semi(28), fill=TEAL)
    d.text((110, 222), "Chạy thật trên web:", font=f_bold(88), fill=WHITE)
    d.text((110, 322), "tiêm lỗi OSPF-06 và", font=f_bold(88), fill=WHITE)
    d.text((110, 422), "chẩn đoán bằng agent", font=f_bold(88), fill=TEAL)
    d.text(
        (110, 548),
        "Phiên chạy live thật: Playwright (Edge headless) chụp màn hình từ app.py — không dựng lại giao diện, không sửa kết quả.",
        font=f_reg(30),
        fill=(203, 213, 225),
    )
    chips = [
        "1920×1080 · Edge headless",
        "Containerlab · 12 container FRRouting",
        "Model: google/gemini-3.5-flash-lite",
        "Đủ 6 kiến trúc (One-Shot → V4 Relay)",
    ]
    x, y = 110, 628
    chip_font = f_semi(24)
    for text in chips:
        tw = d.textlength(text, font=chip_font)
        cw = int(tw) + 44
        if x + cw > W - 110:
            x, y = 110, y + 68
        d.rounded_rectangle([x, y, x + cw, y + 52], radius=26, fill=(15, 23, 42), outline=(45, 212, 191), width=2)
        d.text((x + 22, y + 11), text, font=chip_font, fill=TEAL)
        x += cw + 14
    d.text(
        (110, 856),
        f"Đoạn dưới gồm: ảnh chụp màn hình thật cho từng thao tác → timelapse phần chờ ~{real_wait:.0f} giây → kết quả đủ 6 kiến trúc.",
        font=f_reg(26),
        fill=MUTED,
    )
    d.text(
        (110, 900),
        "Ghi chú: kết quả web lượt này có thể khác lượt CLI 6 kiến trúc — giải thích minh bạch ở cuối đoạn demo.",
        font=f_reg(26),
        fill=AMBER,
    )
    card.convert("RGB").save(out_path)


# ── 2. Ảnh chụp thật + caption ────────────────────────────────────────────────
def render_shot(shot_name: str, out_name: str, kicker: str, caption: str, right_note: str = "") -> None:
    img = Image.open(SHOTS / shot_name).convert("RGB")
    if img.size != (W, H):
        img = img.resize((W, H))
    framed = bottom_bar(img, kicker, caption, right_note)
    framed.save(LIVE / out_name)


# ── 3. Timelapse phần chờ ─────────────────────────────────────────────────────
def render_timelapse(frames, total_seconds: float, real_seconds: float):
    """Trả về danh sách (đường dẫn, duration mỗi frame)."""
    n = len(frames)
    per = total_seconds / n
    badge_font = f_semi(24)
    for i, fp in enumerate(frames):
        img = Image.open(fp).convert("RGB")
        if img.size != (W, H):
            img = img.resize((W, H))
        base = bottom_bar(
            img,
            "app.py LIVE · Đủ 6 kiến trúc đang lần lượt chạy trên lab thật",
            "Đang gọi model + 7 read-only tool trên 12 container FRRouting (Containerlab)",
            right_note=f"t ≈ {i / max(1, n - 1) * real_seconds:3.0f}s / {real_seconds:.0f}s",
        )
        rgba = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        label = f"TIMELAPSE ~{real_seconds / total_seconds:.0f}× · phần chờ {real_seconds:.0f} giây → {total_seconds:.0f} giây"
        tw = d.textlength(label, font=badge_font)
        d.rounded_rectangle([44, 28, 44 + int(tw) + 44, 84], radius=28, fill=(10, 16, 30, 220), outline=TEAL + (255,), width=2)
        d.text((66, 42), label, font=badge_font, fill=TEAL + (255,))
        # thanh tiến trình mảnh ngay trên caption bar
        frac = (i + 1) / n
        d.rectangle([0, 910, W, 916], fill=(30, 41, 59, 255))
        d.rectangle([0, 910, int(W * frac), 916], fill=TEAL + (255,))
        composed = Image.alpha_composite(rgba, ov).convert("RGB")
        composed.save(LIVE / f"tl_{i:03d}.png")
    return [(LIVE / f"tl_{i:03d}.png", per) for i in range(n)]


# ── 4. Thẻ ghi chú trung thực ────────────────────────────────────────────────
def render_honest_card(out_path: Path) -> None:
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=TEAL)
    d.text((96, 104), "GHI CHÚ TRUNG THỰC · HAI LƯỢT GỌI ĐỘC LẬP", font=f_semi(28), fill=TEAL)
    d.text((96, 152), "Kết quả web lượt này khác kết quả CLI ở slide sau", font=f_bold(64), fill=WHITE)
    d.text(
        (96, 248),
        "Cùng ca OSPF-06, cùng model google/gemini-3.5-flash-lite — nhưng mỗi lần gọi LLM là một mẫu sinh ngẫu nhiên.",
        font=f_reg(28),
        fill=MUTED,
    )
    cards = [
        (
            GREEN,
            "LƯỢT CLI — 6 KIẾN TRÚC (slide 07)",
            "Single-Agent, Multi-Agent V1, V3 Panel, V4 Relay: R4 / OSPF_Error → Strict Joint PASS (4/6). One-Shot và V2 FAIL.",
        ),
        (
            TEAL,
            "LƯỢT WEB NÀY — ĐỦ 6 KIẾN TRÚC TRÊN APP.PY (ảnh chụp phía trên)",
            "Đạt 3/6 STRICT JOINT PASS (V1, V2, V4 Relay đều đúng R4 / OSPF_Error). One-Shot (R5 / Physical_Link), Single-Agent (R6 / neighbor_down) và V3 Panel (R2 / missing_redistribution) FAIL.",
        ),
        (
            AMBER,
            "CÁCH VIDEO BÁO CÁO",
            "Không hậu xử lý, không chọn lọc: ảnh chụp nguyên trạng màn hình. Video nêu rõ cả hai lượt; khác biệt là biến thiên của LLM, không phải lỗi hiển thị.",
        ),
    ]
    y = 330
    for color, heading, body in cards:
        h = 168
        d.rounded_rectangle([96, y, W - 96, y + h], radius=18, fill=(17, 26, 46), outline=(51, 65, 85), width=2)
        d.rectangle([96, y + 22, 104, y + h - 22], fill=color)
        d.text((136, y + 24), heading, font=f_semi(26), fill=color)
        lines = wrap(d, body, f_reg(30), W - 96 - 136 - 40)[:3]
        ty = y + 70
        for ln in lines:
            d.text((136, ty), ln, font=f_reg(30), fill=(226, 232, 240))
            ty += 40
        y += h + 22
    d.line([96, 952, W - 96, 952], fill=(51, 65, 85), width=2)
    footer = (
        "Nguồn: live_6arch_results.json (CLI, 6 kiến trúc) và shots/app_run_text.txt + ảnh chụp màn hình (web, đủ 6 kiến trúc trên app.py)."
    )
    fy = 970
    for ln in wrap(d, footer, f_reg(23), W - 192)[:2]:
        d.text((96, fy), ln, font=f_reg(23), fill=MUTED)
        fy += 30
    img.save(out_path)


# ── 5. Lắp danh sách segment + gọi ffmpeg ─────────────────────────────────────
def main() -> None:
    meta = json.loads((SLIDES / "slides_meta.json").read_text(encoding="utf-8"))
    dur = {m["id"]: float(m["duration_s"]) for m in meta}
    frames = sorted(FRAMES.glob("f_*.jpg"))
    tl = json.loads((SHOTS / "timeline.json").read_text(encoding="utf-8"))
    marks = {m["label"]: m["t"] for m in tl}
    real_wait = round(marks.get("ground_truth_visible", 142.0) - marks.get("clicked_run", 47.0), 1)

    segments = []  # (Path, duration_s, note)

    def add(path: Path, d: float, note: str):
        segments.append((path, d, note))

    # S0..S5
    for sid in ["S0", "S1", "S2", "S3", "S4", "S5"]:
        add(SLIDES / f"{sid}.png", dur[sid], f"slide {sid}")

    # ── Đoạn LIVE DEMO ───────────────────────────────────────────────────────
    render_title_card(SHOTS / "01_full40_top.png", LIVE / "00_title.png", real_wait=real_wait)
    add(LIVE / "00_title.png", 6.0, "live: title card")

    render_shot("01_full40_top.png", "01.png", "app.py LIVE · tab Full40",
                "Tab Full40: ma trận 6 kiến trúc × 40 ca × 2 model = 480 ô đã khóa (đọc tĩnh từ artifact, không gọi API).",
                "http://localhost:8501")
    add(LIVE / "01.png", 5.0, "live: Full40 top")

    render_shot("02_full40_benchmark.png", "02.png", "app.py LIVE · tab Full40 (cuộn xuống)",
                "Phần benchmark & tài nguyên đã khóa — nguyên trạng giao diện, không chỉnh sửa.",
                "http://localhost:8501")
    add(LIVE / "02.png", 5.0, "live: Full40 benchmark")

    render_shot("03_live_tab.png", "03.png", "app.py LIVE · chuyển sang Live Lab Experiment",
                "Tab Live Lab Experiment: chọn kịch bản, model, kiến trúc rồi chạy trực tiếp trên Containerlab.",
                "http://localhost:8501")
    add(LIVE / "03.png", 4.0, "live: Live tab")

    render_shot("04a_select_open.png", "04a.png", "app.py LIVE · chọn kịch bản OSPF-06",
                "Mở danh sách 40 ca benchmark và chọn OSPF-06 | OSPF_Error.",
                "http://localhost:8501")
    add(LIVE / "04a.png", 2.8, "live: select open")

    render_shot("04_selected_ospf06.png", "04b.png", "app.py LIVE · đã chọn ca + model + đủ 6 kiến trúc",
                "Đã chọn OSPF-06 | OSPF_Error · google/gemini-3.5-flash-lite · đủ cả 6 kiến trúc (One-Shot → V4 Relay).",
                "http://localhost:8501")
    add(LIVE / "04b.png", 4.5, "live: selected")

    render_shot("05_before_click.png", "05.png", "app.py LIVE · sẵn sàng chạy",
                "Alert thật của ca OSPF-06 (backup R5–R6 đang bảo trì) — bấm Inject Fault & Run Live Diagnosis.",
                "http://localhost:8501")
    add(LIVE / "05.png", 3.2, "live: before click")

    render_shot("06_running.png", "06.png", "app.py LIVE · vừa bấm chạy",
                "App kiểm tra lab, gieo lỗi thật bằng vtysh rồi gọi lần lượt 6 kiến trúc — trạng thái hiển thị trực tiếp trong st.status.",
                "http://localhost:8501")
    add(LIVE / "06.png", 4.8, "live: running")

    # Timelapse phần chờ
    tl_dur = 16.0
    tl_items = render_timelapse(frames, tl_dur, real_wait)
    for idx, (p, d) in enumerate(tl_items):
        add(p, d, f"live: timelapse {idx + 1}/{len(tl_items)}")

    render_shot("07_results_top.png", "07.png", "app.py LIVE · kết quả thật lượt này (sau khi revert lab)",
                "Hoàn tất & revert lab sạch sẽ → Ground Truth: R4 · OSPF_Error / Wrong_Area. Lượt web này đạt 3/6 STRICT JOINT PASS.",
                f"phần chờ thật ≈ {real_wait:.0f}s")
    add(LIVE / "07.png", 7.0, "live: results top")

    render_shot("08_results_pair1.png", "08.png", "app.py LIVE · cặp 1/3: Single-Agent ReAct vs Multi-Agent V4 Relay",
                "Single-Agent: FAIL (đoán R6 / neighbor_down, 65.865 tok). V4 Relay: PASS (R4 / wrong_area, 10/12 tools, 74.425 tok).",
                "không hậu xử lý")
    add(LIVE / "08.png", 8.5, "live: results pair1")

    render_shot("09_results_pair2.png", "09.png", "app.py LIVE · cặp 2/3: One-Shot Full Dump vs Multi-Agent V1",
                "One-Shot: FAIL (0 tool, đoán R5 / Physical_Link). Multi-Agent V1: PASS (12/12 tools, R4 / Area_Mismatch, 33.337 tok).",
                "không hậu xử lý")
    add(LIVE / "09.png", 8.5, "live: results pair2")

    render_shot("10_results_pair3.png", "10.png", "app.py LIVE · cặp 3/3: Multi-Agent V2 vs Multi-Agent V3 Panel",
                "V2 Evidence-Grounded: PASS (R4 / area_mismatch, 54.016 tok). V3 Parallel Panel: FAIL (chốt R2 / missing_redistribution).",
                "không hậu xử lý")
    add(LIVE / "10.png", 8.5, "live: results pair3")

    render_shot("11_results_trace.png", "11.png", "app.py LIVE · Multi-Agent Coordination Trace (V4 Relay)",
                "Field Surveyor → Mechanism Analyst → Red-Team Reviewer: trace suy luận thật của V4 Relay hiển thị ngay trên app.py.",
                "đọc từ app.py")
    add(LIVE / "11.png", 6.5, "live: trace")

    render_honest_card(LIVE / "11_honest.png")
    add(LIVE / "11_honest.png", 8.5, "live: honest note")

    # S6..S10
    for sid in ["S6", "S7", "S8", "S9", "S10"]:
        add(SLIDES / f"{sid}.png", dur[sid], f"slide {sid}")

    # ── Ghi concat list ──────────────────────────────────────────────────────
    total = sum(d for _, d, _ in segments)
    list_lines = []
    for p, d, _ in segments:
        pp = str(p.resolve()).replace("\\", "/").replace("'", "'\\''")
        list_lines.append(f"file '{pp}'")
        list_lines.append(f"duration {d:.4f}")
    last = str(segments[-1][0].resolve()).replace("\\", "/").replace("'", "'\\''")
    list_lines.append(f"file '{last}'")
    # Quirk của concat demuxer: dòng lặp ảnh cuối kế thừa duration của dòng trước (14s) nếu không có duration riêng.
    list_lines.append("duration 0.0334")
    (WORK / "concat_list.txt").write_text("\n".join(list_lines) + "\n", encoding="utf-8")

    outline = [{"file": p.name, "duration_s": round(d, 3), "note": n} for p, d, n in segments]
    (WORK / "video_timeline.json").write_text(json.dumps(outline, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Segments: {len(segments)} | tổng thời lượng dự kiến: {total:.1f}s ({total/60:.2f} phút)", flush=True)
    for p, d, n in segments:
        if not p.exists():
            print("MISSING", p, flush=True)
            raise SystemExit(2)

    out = FINAL_DIR / "NT539_D3_live_demo_6arch_app_1080p.mp4"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(WORK / "concat_list.txt"),
        "-vf", "fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an",
        # Cắt đúng tổng thời lượng kế hoạch: concat demuxer kéo dài ảnh lặp cuối thêm 14s.
        "-t", f"{total:.3f}",
        str(out),
    ]
    print("Running ffmpeg...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("ffmpeg rc=", r.returncode, flush=True)
    if r.stderr:
        print(r.stderr[-4000:], flush=True)
    if r.returncode != 0:
        raise SystemExit(r.returncode)
    print("DONE ->", out, out.stat().st_size, "bytes", flush=True)


if __name__ == "__main__":
    main()
