#!/usr/bin/env python3
"""Kiểm định độc lập đầu ra báo cáo/slide và ghi manifest bàn giao NT539.R11 D3.

Chỉ đọc tệp cục bộ. Không gọi API, model, lab hay mạng; không sửa artifact nguồn.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

from docx import Document
from pptx import Presentation
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "results" / "arch_compare"
DELIV = ROOT / "deliverables" / "NT539_D3_2026"
ASSETS = DELIV / "assets"

GEM = "google/gemini-3.5-flash-lite"
NANO = "openai/gpt-5.4-nano-2026-03-17"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def norm(s: str) -> str:
    return " ".join(s.replace("\u00ad", "").split())


def metadata(path: Path) -> dict:
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size, "sha256": sha256(path)}


# 1) Đối chiếu nguồn đã khóa với thống kê bổ sung và hằng số đã công bố.
expected_source_sha = {
    "full40_six_systems_v1.jsonl": "88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8",
    "full40_six_systems_v1_manifest.json": "e1b8cc53749884ce95a7586390bce90c6808e006c00f42657fd3631b03899ded",
    "full40_extra_stats.json": "39ccb3432165c54d86cc9de78b545e0677ea7fe313fc3ad9a7ef2f867a05980e",
}
for name, expected in expected_source_sha.items():
    actual = sha256(ARCH / name)
    assert actual == expected, (name, actual)

extra = json.loads((ARCH / "full40_extra_stats.json").read_text(encoding="utf-8"))
manifest_src = json.loads((ARCH / "full40_six_systems_v1_manifest.json").read_text(encoding="utf-8"))
assert manifest_src["combined_raw"]["rows"] == 480
assert manifest_src["combined_raw"]["unique_keys"] == 480
assert manifest_src["combined_raw"]["errors"] == 0
assert manifest_src["combined_raw"]["sha256"] == expected_source_sha["full40_six_systems_v1.jsonl"]
assert extra["n_rows"] == 480 and len(extra["wilson_cells"]) == 12
assert extra["n_pairs_main_strict_each"] == 40 and extra["multiplicity_family_strict"] == 10

expected_k = {
    ("oneshot", GEM): 21, ("oneshot", NANO): 13,
    ("single_agent", GEM): 19, ("single_agent", NANO): 6,
    ("multi_agent", GEM): 17, ("multi_agent", NANO): 10,
    ("multi_agent_v2", GEM): 16, ("multi_agent_v2", NANO): 5,
    ("multi_agent_v3_panel", GEM): 24, ("multi_agent_v3_panel", NANO): 7,
    ("multi_agent_v4_relay", GEM): 28, ("multi_agent_v4_relay", NANO): 14,
}
cells = {(c["system"], c["model"]): c for c in extra["wilson_cells"]}
assert set(cells) == set(expected_k)
for key, k in expected_k.items():
    c = cells[key]
    assert c["n"] == 40 and c["strict_joint_correct"]["k"] == k
    assert abs(c["strict_joint_correct"]["pct"] - k / 40 * 100) < 1e-9
    assert 0 <= c["strict_joint_correct"]["low_pct"] < c["strict_joint_correct"]["pct"] < c["strict_joint_correct"]["high_pct"] <= 100

assert extra["token_total_sum"] == 20639795
assert abs(extra["cost_total_sum_usd"] - 6.345362) < 5e-7
assert abs(extra["new_extension_cost_sum_usd"] - 3.804903) < 5e-7
resources = {(r["system"], r["model"]): r for r in extra["resources_and_status"]}
assert set(resources) == set(expected_k)
assert sum(r["total_tokens_total"] for r in resources.values()) == 20639795
assert abs(sum(r["cost_usd_total"] for r in resources.values()) - 6.345362) < 5e-7
assert all(r["error_count"] == 0 and r["abstention_count"] == 0 for r in resources.values())
assert all(r.get("infra_retries_total", 0) == 0 and r.get("infra_timeouts_total", 0) == 0 for r in resources.values())

# 2) Đối chiếu ghép cặp, KTC và hiệu chỉnh đa kiểm định.
paired = extra["paired_strict_n40"]
assert len(paired) == 10
assert all(p["metric"] == "strict_joint_correct" and p["n_pairs"] == 40 for p in paired)
assert all(abs(p["mcnemar_recomputed_independently"] - p["mcnemar_exact_p"]) < 1e-15 for p in paired)
assert all(p["mcnemar_alpha_0_05"] is (p["mcnemar_exact_p"] < 0.05) for p in paired)
assert all(p["holm_reject_fwer_0_05"] is False for p in paired)
assert all(p["holm_p"] >= 0.05 and p["bonferroni_p"] >= 0.05 for p in paired)
assert round(min(p["holm_p"] for p in paired), 5) == 0.35156
assert round(min(p["bonferroni_p"] for p in paired), 6) == 0.351562
assert sum(p["mcnemar_exact_p"] < 0.05 for p in paired) == 2
pg = {(p["candidate"], p["model"]): p for p in paired}
v4g = pg[("multi_agent_v4_relay", GEM)]
v4n = pg[("multi_agent_v4_relay", NANO)]
assert v4g["delta_pp"] == 22.5 and v4n["delta_pp"] == 20.0
assert v4g["delta_ci_low_pp"] > 0 and v4n["delta_ci_low_pp"] > 0
assert round(v4g["mcnemar_exact_p"], 6) == 0.035156 and round(v4n["mcnemar_exact_p"], 6) == 0.057373
assert round(v4g["holm_p"], 6) == 0.351562 and round(v4n["holm_p"], 6) == 0.458984
assert v4g["candidate_only"] == 12 and v4g["single_only"] == 3
assert v4n["candidate_only"] == 11 and v4n["single_only"] == 3

# Các tỷ lệ tài nguyên được nêu trên slide và trong báo cáo.
ratio = lambda sys, mod, field: resources[(sys, mod)][field] / resources[("single_agent", mod)][field]
assert round(ratio("multi_agent_v4_relay", GEM, "cost_usd_avg"), 2) == 1.10
assert round(ratio("multi_agent_v4_relay", NANO, "cost_usd_avg"), 2) == 1.84
assert round(ratio("multi_agent_v2", NANO, "cost_usd_avg"), 2) == 3.26
assert round(ratio("multi_agent", GEM, "cost_usd_avg"), 2) == 0.56
assert round(ratio("multi_agent", NANO, "cost_usd_avg"), 2) == 1.32
assert resources[("multi_agent_v3_panel", GEM)]["hit_cutoff_count"] == 40
assert resources[("multi_agent_v4_relay", GEM)]["hit_cutoff_count"] == 36
assert resources[("multi_agent_v2", NANO)]["hit_cutoff_count"] == 40

# 3) Kiểm định bốn tệp bàn giao.
report_docx = DELIV / "REPORT_NT539_D3_2026_A4_10P.docx"
report_pdf = DELIV / "REPORT_NT539_D3_2026_A4_10P.pdf"
slides_pptx = DELIV / "SLIDES_NT539_D3_2026_13S.pptx"
slides_pdf = DELIV / "SLIDES_NT539_D3_2026_13S.pdf"
outs = [report_docx, report_pdf, slides_pptx, slides_pdf]
assert all(p.is_file() and p.stat().st_size > 100_000 for p in outs)

doc = Document(report_docx)
assert abs(doc.sections[0].page_width.cm - 21.0) < 0.05 and abs(doc.sections[0].page_height.cm - 29.7) < 0.05
doc_text = "\n".join([p.text for p in doc.paragraphs] + [c.text for t in doc.tables for row in t.rows for c in row.cells])
doc_norm = norm(doc_text)
assert len(doc.tables) >= 12
assert len(doc.inline_shapes) == 1
for needle in ["1. Giới thiệu và câu hỏi nghiên cứu", "9. Kết luận, khuyến nghị và tái lập", "V4 Relay", "480 khóa duy nhất",
               "20.639.795", "6,345362", "0,35156", "Holm", "Bonferroni", "không phải hóa đơn",
               "không phải bằng chứng xác nhận hay nhân quả", "chỉ rẻ hơn Single trên Gemini (×0,56)", "commit mã nguồn và full40: efd93dc"]:
    assert needle in doc_norm, needle
for forbidden in ["Labược", "**", "commit kết thúc đồ án", "V1 legacy rẻ hơn Single."]:
    assert forbidden not in doc_norm, forbidden
assert "*" not in doc_text

rp = PdfReader(report_pdf)
assert len(rp.pages) == 10
assert abs(float(rp.pages[0].mediabox.width) - 595.303937) < 0.01
assert abs(float(rp.pages[0].mediabox.height) - 841.889764) < 0.01
report_pdf_text = norm(" ".join(p.extract_text() or "" for p in rp.pages))
for needle in ["480 khóa duy nhất", "20.639.795", "6,345362", "chỉ rẻ hơn Single trên Gemini (×0,56)", "commit mã nguồn và full40: efd93dc",
               "nghiên cứu khám phá/độ phủ, không phải", "không phải bằng chứng xác nhận hay nhân quả"]:
    assert needle in report_pdf_text, needle
assert "Labược" not in report_pdf_text
for i, page in enumerate(rp.pages[1:], 2):
    pt = norm(page.extract_text() or "")
    assert f"Trang {i} / 10" in pt, i

pres = Presentation(slides_pptx)
assert len(pres.slides) == 13
assert abs(pres.slide_width.inches - 13.3333) < 0.001 and abs(pres.slide_height.inches - 7.5) < 0.001
slide_texts, note_lengths, pictures = [], [], 0
for s in pres.slides:
    parts = []
    for sh in s.shapes:
        if sh.has_text_frame:
            parts.append(sh.text_frame.text)
        if sh.shape_type == 13:  # MSO_SHAPE_TYPE.PICTURE
            pictures += 1
    slide_texts.append(norm(" ".join(parts)))
    nt = norm(s.notes_slide.notes_text_frame.text)
    assert len(nt) > 40
    note_lengths.append(len(nt))
assert pictures == 4
slides_norm = norm(" ".join(slide_texts))
for needle in ["Đủ dữ liệu để so sánh.", "Đủ minh bạch để không nói quá", "70,0%", "35,0%", "chưa sống sót hiệu chỉnh",
               "20.639.795", "6,345362 USD", "không phải hóa đơn", "0 / 10", "không nói nhân quả",
               "Cảm ơn thầy/cô và hội đồng đã lắng nghe."]:
    assert needle in slides_norm, needle
assert "ACCORDING TO RESOURCE" not in slides_norm and "**" not in slides_norm
for txt in slide_texts:
    assert txt

sp = PdfReader(slides_pdf)
assert len(sp.pages) == 13
for i, page in enumerate(sp.pages, 1):
    assert abs(float(page.mediabox.width) - 960.0) < 0.05 and abs(float(page.mediabox.height) - 540.0) < 0.05, (i, page.mediabox)
    pt = norm(page.extract_text() or "")
    assert pt, i
    if i not in (1, 13):
        assert f"{i:02d} / 13" in pt, i

# 4) Ghi manifest. Manifest không tự băm chính nó.
output_entries = []
for p in outs:
    e = metadata(p)
    e["role"] = {"REPORT_NT539_D3_2026_A4_10P.docx": "Báo cáo Word gốc A4, 10 trang thiết kế",
                 "REPORT_NT539_D3_2026_A4_10P.pdf": "Báo cáo PDF để nộp/đọc, 10 trang A4",
                 "SLIDES_NT539_D3_2026_13S.pptx": "Bộ slide PowerPoint gốc 16:9, 13 slide, kèm ghi chú",
                 "SLIDES_NT539_D3_2026_13S.pdf": "Bộ slide PDF để trình chiếu, 13 trang 16:9"}[p.name]
    e["pages"] = 10 if "REPORT" in p.name else 13
    output_entries.append(e)

OUT = {
    "schema": "nt539.d3.2026.deliverables.v1",
    "project": "NT539.R11 – Đồ án cuối kỳ – Đề tài D3: Single-Agent vs Multi-Agent cho chẩn đoán nguyên nhân gốc sự cố mạng",
    "group": "Nhóm 15 – Nguyễn Duy Quốc Bảo (23520119), Huỳnh Vũ Khánh Hưng (24520592)",
    "verified_at_local": datetime.now().astimezone().isoformat(timespec="seconds"),
    "source_commit": "efd93dcdd776df75f56889311868dd3123d98651",
    "scope_note": "Báo cáo và slide tổng hợp mới; không commit/push các tệp này; không sửa artifact nguồn hay báo cáo/slide mẫu cũ. Không gọi API/model/lab khi dựng tài liệu.",
    "deliverables": output_entries,
    "assets": [metadata(p) for p in sorted(ASSETS.glob("*.png"))],
    "build_and_verify_scripts": [metadata(ROOT / "scripts" / name) for name in [
        "build_report_assets_2026.py", "build_project_report_docx_2026.py",
        "build_project_slides_pptx_2026.py", "finalize_report_slides_2026.py"]],
    "locked_sources": [metadata(ARCH / name) for name in expected_source_sha],
    "evidence_summary": {
        "matrix": "6 hệ × 40 ca × 2 model = 480 khóa duy nhất; 0 lỗi; 0 trùng; 0 abstention",
        "strict_correct_k_over_40": {f"{mod} / {sys}": k for (sys, mod), k in sorted(expected_k.items())},
        "paired_family_size": 10, "paired_n_per_model": 40,
        "paired_v4_vs_single_gemini": {"delta_pp": v4g["delta_pp"], "ci95_pp": [v4g["delta_ci_low_pp"], v4g["delta_ci_high_pp"]],
                                      "mcnemar_exact_p": v4g["mcnemar_exact_p"], "holm_p": v4g["holm_p"], "bonferroni_p": v4g["bonferroni_p"]},
        "paired_v4_vs_single_nano": {"delta_pp": v4n["delta_pp"], "ci95_pp": [v4n["delta_ci_low_pp"], v4n["delta_ci_high_pp"]],
                                    "mcnemar_exact_p": v4n["mcnemar_exact_p"], "holm_p": v4n["holm_p"], "bonferroni_p": v4n["bonferroni_p"]},
        "paired_holm_rejections": 0, "paired_bonferroni_rejections": 0, "min_holm_p": min(p["holm_p"] for p in paired),
        "total_tokens_metadata": extra["token_total_sum"], "total_cost_usd_metadata": extra["cost_total_sum_usd"],
        "new_extension_cost_usd_metadata": extra["new_extension_cost_sum_usd"],
        "cost_note": "USD ước tính từ usage metadata, không phải hóa đơn/quota; chưa gồm chuẩn bị dump One-Shot.",
        "inference_note": "Thiết kế khám phá/độ phủ, không phải holdout mù; 480 ô không xác nhận vượt trội, không nhân quả, không tương đương.",
    },
    "validation": {
        "source_hashes_match_locked": True,
        "report_docx_a4": True, "report_pdf_pages": 10, "report_pdf_size_pt": [595.303937, 841.889764],
        "report_docx_tables": len(doc.tables), "report_inline_chart_images": len(doc.inline_shapes),
        "slides_pptx_count": len(pres.slides), "slides_pptx_aspect": "16:9 (13.3333 × 7.5 in)",
        "slides_pdf_pages": 13, "slides_pdf_size_pt": [960.0, 540.0],
        "slides_picture_shapes": pictures, "slides_with_speaker_notes": len(note_lengths),
        "notes_characters_min_max": [min(note_lengths), max(note_lengths)],
        "visual_review": "Đã render và soát 10 trang báo cáo cùng 13 slide; không phát hiện tràn/cắt chữ; trang bìa và trang kết có dải thông điệp khóa.",
        "automated_checks": "PASS – giữ nguyên nguồn; giới hạn trang; tọa độ giấy; khóa chuỗi số liệu và caveat; cấm câu chữ sai.",
    },
    "manifest_self_hash": None,
}
assert len(OUT["assets"]) == 4
(DELIV / "manifest.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("PASS: nguồn khóa nguyên vẹn; 12 ô strict, 10 so sánh ghép cặp, tài nguyên và caveat khớp JSON.")
print(f"REPORT: DOCX A4 {len(doc.tables)} bảng + {len(doc.inline_shapes)} biểu đồ; PDF 10 trang A4.")
print(f"SLIDES: PPTX {len(pres.slides)} slide 16:9, {pictures} ảnh biểu đồ, {len(note_lengths)} slide có ghi chú; PDF 13 trang 16:9.")
for p in outs:
    print(f"  {p.name}  {p.stat().st_size:,} bytes  sha256={sha256(p)}")
print(f"MANIFEST: {(DELIV / 'manifest.json').relative_to(ROOT)}  {(DELIV / 'manifest.json').stat().st_size:,} bytes")
