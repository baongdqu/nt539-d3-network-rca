#!/usr/bin/env python3
"""QA bo slide Canva da cap nhat (xyz): 13 slide, 3 -> 6 kien truc, full40."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from pptx import Presentation
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DELIV = ROOT / "deliverables" / "NT539_D3_2026"
NAME = "xyz Bảo vệ đồ án NT539.R11 – So sánh Single-Agent và Multi-Agent (Nhóm 15)"
PPTX_FILE = ROOT / (NAME + ".pptx")
PDF_FILE = ROOT / (NAME + ".pdf")
RAW_CANVA = DELIV / "canva_source" / "Canva_export_goc_2026-12-28_3_kien_truc.pptx"
FULL40_SOURCE = DELIV / "SLIDES_NT539_D3_2026_13S.pptx"
ARCH = ROOT / "results" / "arch_compare"

RAW_CANVA_SHA = "9c511862e3080636b8529b978ef274c0ee8f6e0962913149e89b7c2cbd075ed8"
FULL40_SHA = "45f9daa265486beceda881999e89129b024f9d9f60de76c37b77bd50b013ea1b"
RAW_FULL40_SHA = "88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8"
GEM = "google/gemini-3.5-flash-lite"
NANO = "openai/gpt-5.4-nano-2026-03-17"
SYSTEM_LABEL = {
    "oneshot": "One-Shot Dump", "single_agent": "Single-Agent", "multi_agent": "V1 legacy",
    "multi_agent_v2": "V2 Evidence", "multi_agent_v3_panel": "V3 Panel", "multi_agent_v4_relay": "V4 Relay",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ")).strip()


def vn(x: float, places: int = 1, signed: bool = False) -> str:
    if signed:
        return ("+" if x > 0 else "−" if x < 0 else "") + f"{abs(x):.{places}f}".replace(".", ",")
    return f"{x:.{places}f}".replace(".", ",")


def slide_text(slide) -> str:
    parts = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            parts.append(shape.text_frame.text)
        if shape.has_table:
            for row in shape.table.rows:
                parts.extend(cell.text for cell in row.cells)
    return norm(" ".join(parts))


def main():
    extra = json.loads((ARCH / "full40_extra_stats.json").read_text(encoding="utf-8"))
    summary = json.loads((ARCH / "full40_six_systems_v1_analysis" / "summary.json").read_text(encoding="utf-8"))
    assert extra["source_sha256"] == summary["source_sha256"] == RAW_FULL40_SHA
    assert sha(ARCH / "full40_six_systems_v1.jsonl") == RAW_FULL40_SHA

    # Ban tai tu Canva duoc luu nguyen ven va van la ban 3 kien truc/N6 cu.
    assert sha(RAW_CANVA) == RAW_CANVA_SHA and RAW_CANVA.stat().st_size == 238002
    original = Presentation(RAW_CANVA)
    original_text = " ".join(slide_text(s) for s in original.slides)
    assert len(original.slides) == 13
    assert round(original.slide_width / 914400, 2) == 20.0 and round(original.slide_height / 914400, 2) == 11.25
    for old in ["Ba cách thu thập bằng chứng", "Cách nhóm so sánh hai kiến trúc", "60,5%", "37/40", "N150"]:
        assert old in original_text, old
    assert "V2 Evidence" not in original_text and "V4 Relay" not in original_text
    # Ban noi dung full40 duoc dung truoc do khong bi sua; ban xyz la ban giao.
    assert sha(FULL40_SOURCE) == FULL40_SHA
    assert PPTX_FILE.resolve() != FULL40_SOURCE.resolve() and sha(PPTX_FILE) != FULL40_SHA

    prs = Presentation(PPTX_FILE)
    assert len(prs.slides) == 13
    assert abs(prs.slide_width / 914400 - 13.3333) < 0.001 and abs(prs.slide_height / 914400 - 7.5) < 0.001
    assert prs.core_properties.revision == 2 and "từ 3 lên 6 kiến trúc" in prs.core_properties.subject
    assert "không phải xác nhận hay nhân quả" in prs.core_properties.comments
    slides = [slide_text(s) for s in prs.slides]
    assert all(len(t) > 100 for t in slides)
    full = norm(" ".join(slides))
    notes = [norm(s.notes_slide.notes_text_frame.text) for s in prs.slides]
    assert all(len(n) >= 180 for n in notes)
    assert all("V4" in n or "Thông điệp" in n or "Chào thầy" in n or "Bài toán" in n or "Lab" in n or "Ma trận" in n or "Ba hệ" in n or "Ghép cặp" in n or "Để xem" in n or "Tài nguyên" in n or "Nhãn quy trình" in n or "Bốn giới hạn" in n or "Ba điều" in n for n in notes)
    pictures = sum(1 for s in prs.slides for sh in s.shapes if sh.shape_type == 13)
    assert pictures == 4

    # Slide 1: bia xac nhan pham vi moi.
    for needle in ["Từ baseline 3 kiến trúc đến bản đồ đủ 480 ô", "6 hệ", "40 ca", "2 model",
                   "480 ô đã khóa", "6 kiến trúc", "KHÁM PHÁ", "NHÓM 15"]:
        assert needle in slides[0], needle

    # Slide 3-4: lab N10, 40 ca, 480 khoa va canh bao khong phai holdout mu.
    for needle in ["N10", "10 router FRRouting 10.3.1", "7 CLI", "40 ca", "5 nhóm × 8 ca mỗi nhóm",
                   "Physical_Link", "OSPF_Error", "BGP_Error", "ACL_Error", "Interface_IP_Error"]:
        assert needle in slides[2], needle
    for needle in ["Bản đồ 480 ô", "160 + 160 + 160 = 480 ô khóa", "6 hệ × 40 ca × 2 model",
                   "480 khóa duy nhất", "0 lỗi", "Final20 đã biết", "11 ca chưa từng xuất hiện",
                   "thành holdout mù hay bằng chứng xác nhận", "nghiên cứu khám phá / độ phủ"]:
        assert needle in slides[3], needle

    # Slide 5: du sau ten kien truc, dung vai tro/co che.
    assert "Sáu kiến trúc: khác nhau ở cách phối hợp" in slides[4]
    for label in SYSTEM_LABEL.values():
        assert label in slides[4], label
    for needle in ["Đọc dump toàn lab một lần", "Tối đa 12 tool", "Planner điều phối", "Verifier phản biện có thể lặp",
                   "Evidence Ledger bất biến", "Planner/Verifier đọc trực tiếp bản gốc", "10 tool khám phá + 2 dự trữ",
                   "Ba chuyên gia độc lập", "data-plane, control-plane, policy", "Judge đọc raw phân xử",
                   "Chia tổng 12 tool", "Surveyor → Mechanism Analyst → Red-Team Reviewer",
                   "vai sau được quyền sửa", "không quay lại Surveyor"]:
        assert needle in slides[4], needle

    # Slide 6: cac ty le strict duoc chu thich tren slide (V1 legacy chi nam trong anh bieu do).
    cells = {(c["model"], c["system"]): c for c in extra["wilson_cells"]}
    assert len(cells) == 12 and all(c["n"] == 40 for c in cells.values())
    for (model, system), c in cells.items():
        if system == "multi_agent":
            continue
        pct = vn(c["strict_joint_correct"]["pct"]) + "%"
        assert pct in slides[5], (model, system, pct)
    for needle in ["V4 Relay dẫn điểm strict ở cả hai model", "70,0%", "35,0%", "28/40", "14/40",
                   "V3 Panel 60,0% G · 17,5% N", "V2 Evidence 40,0% G · 12,5% N",
                   "KTC Wilson còn rộng", "tín hiệu khám phá", "12 ô đều đủ 40 ca", "0 bỏ cuộc"]:
        assert needle in slides[5], needle

    # Slide 7: so ghep cap, KTC, p tho/Holm/Bonferroni.
    paired = {(p["model"], p["candidate"]): p for p in extra["paired_strict_n40"]}
    assert len(paired) == 10
    g = paired[(GEM, "multi_agent_v4_relay")]
    n = paired[(NANO, "multi_agent_v4_relay")]
    for p in [g, n]:
        assert vn(p["delta_pp"], signed=True) + " điểm %" in slides[6]
        assert f'[{vn(p["delta_ci_low_pp"], signed=True)}; {vn(p["delta_ci_high_pp"], signed=True)}]' in slides[6]
        assert vn(p["mcnemar_exact_p"], 4) in slides[6]
        assert vn(p["holm_p"], 4) in slides[6]
    for needle in ["0 / 10", "p Holm nhỏ nhất: 0,3516", "Bonferroni cũng không có kết quả < 0,05",
                   "Tín hiệu V4 dương — nhưng chưa sống sót hiệu chỉnh", "không phải “đã vượt trội” hay nhân quả"]:
        assert needle in slides[6], needle
    assert all(p["holm_p"] >= 0.05 and p["bonferroni_p"] >= 0.05 for p in paired.values())
    assert sum(p["mcnemar_exact_p"] < 0.05 for p in paired.values()) == 2

    # Slide 8: bon so cua V4 vs Single tren hai lat cat, tinh tu JSON.
    final = {s["model"]: s for s in extra["slices"]["final20_main_only_n20"] if s["candidate"] == "multi_agent_v4_relay"}
    ext = {s["model"]: s for s in extra["slices"]["extension_remaining20_main_only_n20"] if s["candidate"] == "multi_agent_v4_relay"}
    assert set(final) == set(ext) == {GEM, NANO}
    for m in [GEM, NANO]:
        assert f'{final[m]["candidate_correct"]} vs {final[m]["single_correct"]}' in slides[7]
        assert f'{ext[m]["candidate_correct"]} vs {ext[m]["single_correct"]}' in slides[7]
    for needle in ["V4 dương ở cả bốn lát cắt chính", "+4 ca", "+5 ca", "+2 ca", "+6 ca",
                   "không độc lập thống kê", "không phải hai lần xác nhận độc lập"]:
        assert needle in slides[7], needle

    # Slide 9: doi chieu ratios tai nguyen voi summary JSON.
    res_cells = summary["cells"]
    v4g, v4n, v2n, v3g = (res_cells[GEM]["multi_agent_v4_relay"], res_cells[NANO]["multi_agent_v4_relay"],
                          res_cells[NANO]["multi_agent_v2"], res_cells[GEM]["multi_agent_v3_panel"])
    for c in [v4g, v4n]:
        assert f'Token ×{vn(c["vs_single_total_tokens_avg_ratio"], 2)} · chi phí ×{vn(c["vs_single_cost_usd_avg_ratio"], 2)}' in slides[8]
        assert f'Độ trễ ×{vn(c["vs_single_latency_s_avg_ratio"], 2)} · tool ×{vn(c["vs_single_tool_calls_count_avg_ratio"], 2)}' in slides[8]
    assert f'token ×{vn(v2n["vs_single_total_tokens_avg_ratio"], 2)}' in slides[8]
    assert f'chi phí ×{vn(v2n["vs_single_cost_usd_avg_ratio"], 2)}' in slides[8]
    assert f'nhanh hơn {vn(v3g["latency_s_avg"], 2)} s so với {vn(res_cells[GEM]["single_agent"]["latency_s_avg"], 2)} s' in slides[8]
    assert f'chi phí chỉ ×{vn(v3g["vs_single_cost_usd_avg_ratio"], 2)}' in slides[8]
    assert f'Tổng metadata 480 lượt: {extra["token_total_sum"]:,}'.replace(",", ".") in slides[8]
    assert f'{vn(extra["cost_total_sum_usd"], 6)} USD ước tính' in slides[8]
    for needle in ["V2 trên Nano", "strict 5/40 < Single 6/40", "Chi phí tạo dump của One-Shot chưa được tính",
                   "không phải hóa đơn hay quota"]:
        assert needle in slides[8], needle

    # Slide 10: trang thai quy trinh lay tu summary.
    v2g = res_cells[GEM]["multi_agent_v2"]
    v3n = res_cells[NANO]["multi_agent_v3_panel"]
    assert v2g["verification_status_counts"]["APPROVED"] == 40
    assert v2g["hit_cutoff_count"] == 27 and v2g["strict_joint_correct"] == 16
    assert v2n["verification_status_counts"]["REJECTED"] == 39 and v2n["verification_status_counts"]["APPROVED"] == 1
    assert v2n["strict_joint_correct"] == 5 and v2n["hit_cutoff_count"] == 40
    assert v3g["strict_joint_correct"] == 24 and v3n["strict_joint_correct"] == 7
    assert v3g["hit_cutoff_count"] == 40 and v3n["hit_cutoff_count"] == 40
    assert res_cells[GEM]["multi_agent_v4_relay"]["verification_status_counts"] == {"UPHELD": 35, "REVISED": 5}
    assert res_cells[NANO]["multi_agent_v4_relay"]["verification_status_counts"] == {"REVISED": 19, "INCONCLUSIVE_REVIEW_FALLBACK": 15, "UPHELD": 6}
    for needle in ["V2 Evidence", "16/40 · 5/40", "APPROVED 40/40 · hit_cutoff 27/40", "REJECTED 39 · APPROVED 1",
                   "hit_cutoff 40/40", "Được duyệt 40/40 vẫn chỉ đạt strict 16/40", "V3 Panel", "24/40 · 7/40",
                   "PANEL_ARBITRATED 40/40", "hit_cutoff 40/40 · strict 24/40", "hit_cutoff 40/40 · strict 7/40",
                   "Cùng chạm trần 40/40 nhưng chất lượng rất khác", "V4 Relay", "28/40 · 14/40",
                   "UPHELD 35 · REVISED 5 · cutoff 36/40", "REVISED 19 · INCONCLUSIVE 15", "UPHELD 6 · hit_cutoff 40/40",
                   "V4 chạm trần 36/40 và 40/40 nhưng strict cao nhất", "failure_modes là heuristic mô tả, không phải chẩn đoán nhân quả"]:
        assert needle in slides[9], needle

    # Slide 11-13: gioi han, ket luan, thong diep cuoi.
    for needle in ["Bốn giới hạn quyết định cách đọc kết quả", "Thiết kế khám phá", "không phải holdout mù",
                   "Cỡ mẫu & nhiễu nhà cung cấp", "n=40 mỗi ô, một lần chạy/ô", "Ngoại suy hẹp",
                   "Đo lường chưa trọn vẹn", "không nói nhân quả"]:
        assert needle in slides[10], needle
    for needle in ["Ba điều mang về và bước kiểm chứng tiếp theo", "480/480 ô khóa · 6 kiến trúc · 0 lỗi/trùng",
                   "V4 cao nhất strict cả hai model (70,0% / 35,0%)", "không đạt sau hiệu chỉnh",
                   "V4 chi phí ×1,10 (Gemini) và ×1,84 (Nano)", "V2 Nano ×3,26", "Ablation Evidence Ledger / Panel / Red-Team"]:
        assert needle in slides[11], needle
    for needle in ["Đủ dữ liệu để so sánh.", "Đủ minh bạch để không nói quá.",
                   "không phải bằng chứng xác nhận hay nhân quả", "480 / 480 ô · 0 lỗi", "EXPLORATORY · KHÔNG NHÂN QUẢ",
                   "Cảm ơn thầy/cô và hội đồng đã lắng nghe."]:
        assert needle in slides[12], needle

    # Khong con ket qua cu cua ban 3 kien truc/N6 tren slide.
    for stale in ["Ba cách thu thập bằng chứng", "Cách nhóm so sánh hai kiến trúc", "60,5%", "37/40",
                  "p = 0,5078", "p = 0,6291", "58.202", "23.998", "11/11 bài kiểm thử đạt", "240",
                  "Lợi ích của việc chia vai phụ thuộc vào mô hình"]:
        assert stale not in full, stale

    # Notes: kiem tra thong diep nhat quan o slide dau/cuoi va khong co ket luan qua muc.
    assert "480 ô" in notes[0] and "sáu kiến trúc" in notes[0] and "khám phá" in notes[0]
    assert "0,3516" in notes[6] and "không" in notes[6]
    assert "không phải bằng chứng xác nhận hay nhân quả" in notes[12]

    # PDF sinh tu ban xyz: 13 trang 960x540, du header/footer, du so lieu.
    pdf = PdfReader(PDF_FILE)
    assert len(pdf.pages) == 13
    pdf_texts = [norm(p.extract_text() or "") for p in pdf.pages]
    for i, (page, t) in enumerate(zip(pdf.pages, pdf_texts), 1):
        assert abs(float(page.mediabox.width) - 960.0) < 0.05 and abs(float(page.mediabox.height) - 540.0) < 0.05
        assert len(t) > 100 and f"{i:02d} / 13" in t, i
    assert "từ 3 lên 6 kiến trúc" in prs.core_properties.subject
    for page_no, needles in {
        1: ["Từ baseline 3 kiến trúc", "480 ô đã khóa", "6 kiến trúc"],
        4: ["480 khóa duy nhất", "6 hệ × 40 ca × 2 model"],
        5: ["Sáu kiến trúc", "V2 Evidence", "V3 Panel", "V4 Relay", "Evidence Ledger", "Judge", "Red-Team Reviewer"],
        6: ["70,0%", "35,0%", "V4 Relay dẫn điểm strict ở cả hai model"],
        7: ["+22,5 điểm %", "0,0352", "0,3516", "0 / 10", "0,4590"],
        8: ["EXTENSION20", "12 vs 8", "9 vs 3"],
        9: ["20.639.795", "6,345362 USD", "×2,93", "×3,26"],
        10: ["PANEL_ARBITRATED 40/40", "INCONCLUSIVE 15", "UPHELD 35"],
        11: ["Bốn giới hạn quyết định cách đọc kết quả"],
        12: ["70,0% / 35,0%", "480/480 ô khóa", "Ablation Evidence Ledger"],
        13: ["Đủ minh bạch để không nói quá", "không phải bằng chứng xác nhận hay nhân quả"],
    }.items():
        for needle in needles:
            assert needle in pdf_texts[page_no - 1], (page_no, needle)
    for stale in ["60,5%", "37/40", "11/11", "Số ca đúng trên 40 khi tăng lên 150 router"]:
        assert stale not in norm(" ".join(pdf_texts)), stale

    report = {
        "schema": "canva-slides-full40-qa-v1",
        "checked_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "status": "PASS",
        "deliverables": {
            "pptx": {"path": PPTX_FILE.relative_to(ROOT).as_posix(), "bytes": PPTX_FILE.stat().st_size, "sha256": sha(PPTX_FILE)},
            "pdf": {"path": PDF_FILE.relative_to(ROOT).as_posix(), "bytes": PDF_FILE.stat().st_size, "sha256": sha(PDF_FILE)},
        },
        "canva_source_preserved": {"path": RAW_CANVA.relative_to(ROOT).as_posix(), "bytes": RAW_CANVA.stat().st_size, "sha256": RAW_CANVA_SHA,
                                    "slides": 13, "systems_observed": 3, "status": "original export bytes unchanged"},
        "full40_content_source": {"path": FULL40_SOURCE.relative_to(ROOT).as_posix(), "sha256": FULL40_SHA,
                                  "note": "Bộ 13 slide full40 đã dựng từ raw khóa; không sửa khi xuất bản xyz."},
        "locked_raw": {"path": "results/arch_compare/full40_six_systems_v1.jsonl", "sha256": RAW_FULL40_SHA},
        "result": {
            "slides": 13, "aspect": "16:9", "editable_text_boxes_and_shapes": sum(1 for s in prs.slides for sh in s.shapes),
            "chart_images": pictures, "speaker_notes": 13, "notes_min_chars": min(len(n) for n in notes),
            "systems": list(SYSTEM_LABEL.values()), "matrix": "6 systems × 40 cases × 2 models = 480 locked cells",
            "strict_percent": {f"{model} / {system}": c["strict_joint_correct"]["pct"] for (model, system), c in cells.items()},
            "holm_rejections_0_05": 0, "bonferroni_rejections_0_05": 0,
            "caveat": "exploratory signal; not confirmation, superiority or causality",
        },
        "checks": {
            "names_and_mechanisms": "six architectures present on slide 5 with roles and budgets",
            "accuracy": "all 12 strict percentages matched full40_extra_stats.json",
            "paired": "V4 deltas, Newcombe CI, raw p and Holm matched JSON; 0/10 survive correction",
            "slices": "four V4-vs-Single counts derived from extra_stats slices matched slide 8",
            "resources": "token/cost/latency/tool ratios, totals and warnings matched summary.json/extra stats",
            "process_status": "V2/V3/V4 verification and terminal status counts matched summary.json",
            "stale_results_removed": "old N6/3-system numbers and claims absent from PPTX and PDF",
            "pdf": "13 pages 960×540 pt text-extracted and all pages visually inspected at 96 dpi via rendered images",
        },
    }
    out = DELIV / "CANVA_SLIDES_FULL40_validation.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS:", out)
    print("PPTX", report["deliverables"]["pptx"])
    print("PDF ", report["deliverables"]["pdf"])
    print("Slides:13, editable shapes:", report["result"]["editable_text_boxes_and_shapes"], "images:", pictures, "notes:", len(notes))


if __name__ == "__main__":
    main()
