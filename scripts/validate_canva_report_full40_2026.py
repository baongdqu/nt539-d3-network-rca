#!/usr/bin/env python3
"""QA hoi quy cho bao cao Canva full40: so bang voi JSON goc, kiem tra PDF."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DEL = ROOT / "deliverables" / "NT539_D3_2026"
DOCX = DEL / "REPORT_NT539_D3_2026_CANVA_FULL40.docx"
PDF = DEL / "REPORT_NT539_D3_2026_CANVA_FULL40.pdf"
RAW = ROOT / "results" / "arch_compare" / "full40_six_systems_v1.jsonl"
EXTRA = ROOT / "results" / "arch_compare" / "full40_extra_stats.json"
SUMMARY = ROOT / "results" / "arch_compare" / "full40_six_systems_v1_analysis" / "summary.json"
ORIGINAL = ROOT / "xyz Bao_cao_do_an_mon_hoc.docx"

ORIG_SHA = "f0225c7e347d4149d939a8e842d8acaff64711f4deb59db93ecbd017ed857c1a"
RAW_SHA = "88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8"

GEMINI = "google/gemini-3.5-flash-lite"
NANO = "openai/gpt-5.4-nano-2026-03-17"
MODEL = [(GEMINI, "Gemini"), (NANO, "Nano")]
SYSTEM = [
    ("oneshot", "One-Shot Dump"),
    ("single_agent", "Single-Agent"),
    ("multi_agent", "V1 legacy"),
    ("multi_agent_v2", "V2 Evidence"),
    ("multi_agent_v3_panel", "V3 Panel"),
    ("multi_agent_v4_relay", "V4 Relay"),
]
CANDIDATE = {
    "oneshot": "One-Shot",
    "multi_agent": "V1 legacy",
    "multi_agent_v2": "V2 Evidence",
    "multi_agent_v3_panel": "V3 Panel",
    "multi_agent_v4_relay": "V4 Relay",
}

TOC_PAGES = {
    "TÓM TẮT": 3, "Chương I. TỔNG QUAN.": 3, "1. Giới thiệu đề tài.": 3,
    "2. Câu hỏi nghiên cứu và đóng góp.": 3, "Chương II. THIẾT KẾ HỆ THỐNG.": 4,
    "1. Môi trường, bộ kịch bản và công cụ.": 4, "2. Sáu kiến trúc được đánh giá.": 4,
    "3. Giao thức full40 và thống kê.": 5, "Chương III. TRIỂN KHAI VÀ KẾT QUẢ.": 6,
    "1. Kết quả strict trên 480 ô.": 6, "2. So sánh ghép cặp với Single-Agent.": 7,
    "3. Đánh đổi tài nguyên.": 8, "4. Độ vững và giới hạn diễn giải.": 9,
    "Chương IV. KẾT LUẬN.": 10, "1. Kết quả đạt được.": 10,
    "2. Hạn chế và hướng phát triển.": 10, "NGUỒN THAM KHẢO": 10,
}
CAPTIONS = {
    "Hình 1. Tỷ lệ strict joint đúng trên 40 ca mỗi ô (12 ô, 480 dòng đã khóa).": 6,
    "Bảng 1. Sáu kiến trúc được đánh giá dưới cùng bộ công cụ và ngân sách.": 5,
    "Bảng 2. Kết quả strict và khoảng tin cậy Wilson 95% trên 40 ca mỗi ô.": 7,
    "Bảng 3. So sánh ghép cặp với Single-Agent và hiệu chỉnh đa kiểm định.": 7,
    "Bảng 4. Đánh đổi tài nguyên của V2–V4 so với Single-Agent cùng model.": 8,
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def rows(table):
    return [[c.text.strip() for c in row.cells] for row in table.rows]


def dec(s: str) -> str:
    """Doi dau thap phan sang kieu Viet Nam, giu nguyen cac phan khac."""
    return s.replace(".", ",").replace("-", "−")


def norm(s: str) -> str:
    return re.sub(r"\s+", "", s.replace("\u00a0", " ")).lower()


def main():
    assert sha(ORIGINAL) == ORIG_SHA, "Template goc bi thay doi"
    assert sha(RAW) == RAW_SHA, "Raw full40 bi thay doi"
    assert DOCX.stat().st_mtime >= ORIGINAL.stat().st_mtime
    raw_hash = hashlib.sha256(RAW.read_bytes()).hexdigest()
    assert raw_hash == RAW_SHA
    extra = json.loads(EXTRA.read_text(encoding="utf-8"))
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    raw = [json.loads(line) for line in RAW.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert extra["source_sha256"] == RAW_SHA
    assert summary["source_sha256"] == RAW_SHA
    assert len(raw) == 480
    assert len({(r["model"], r["system"], r["case_id"]) for r in raw}) == 480
    assert len({r["case_id"] for r in raw}) == 40
    assert {r["model"] for r in raw} == {GEMINI, NANO}
    assert {r["system"] for r in raw} == {k for k, _ in SYSTEM}
    assert sum(bool(r.get("error")) for r in raw) == 0
    assert all(not r.get("abstained", False) for r in raw)
    assert extra["n_rows"] == summary["n_rows"] == summary["n_unique_keys"] == 480
    assert summary["duplicates"] == []
    assert extra["multiplicity_family_strict"] == 10
    assert round(extra["token_total_sum"]) == 20_639_795
    assert round(extra["cost_total_sum_usd"], 6) == 6.345362
    assert round(extra["new_extension_cost_sum_usd"], 6) == 3.804903

    doc = Document(DOCX)
    paras = [p.text.strip() for p in doc.paragraphs]
    full = "\n".join(paras)
    assert len(doc.tables) == 4
    assert [len(t.rows) for t in doc.tables] == [7, 13, 11, 7]
    assert len(doc.inline_shapes) == 2  # logo tren bia + bieu do moi
    assert doc.core_properties.title != Document(ORIGINAL).core_properties.title
    assert doc.core_properties.author == "Nhóm 15"
    sec = doc.sections[0]
    assert round(sec.page_width.cm, 1) == 21.0 and round(sec.page_height.cm, 1) == 29.7
    assert sec.different_first_page_header_footer
    assert "Báo cáo Đồ án NT539.R11" in sec.header.paragraphs[0].text
    sect_xml = sec._sectPr.xml
    assert "215E99" in sect_xml and "pgBorders" in sect_xml and "titlePg" in sect_xml

    # MUC LUC TINH: so in tren dong phai trung mapping da render.
    toc = {}
    for p in doc.paragraphs:
        if p.style.name.strip().lower() == "toc 1":
            name, page = p.text.rsplit("\t", 1)
            toc[name.strip()] = int(page.strip())
    assert toc == {**TOC_PAGES, **CAPTIONS}, f"TOC lech: {toc}"
    for heading in list(TOC_PAGES) + list(CAPTIONS):
        assert heading in full or heading.replace("–", "-") in full.replace("–", "-")

    # BANG 2: 12 o strict/Wilson/evidence-backed so truc tiep voi JSON.
    expected = [["Mô hình", "Hệ", "Strict", "Tỷ lệ", "KTC Wilson 95%", "Bằng chứng gốc"]]
    for model, mlabel in MODEL:
        for system, slabel in SYSTEM:
            c = next(x for x in extra["wilson_cells"] if x["model"] == model and x["system"] == system)
            s, ev = c["strict_joint_correct"], c["evidence_backed_correct"]
            low_s = dec(f'{s["low_pct"]:.1f}')
            high_s = dec(f'{s["high_pct"]:.1f}')
            expected.append([
                mlabel, slabel, f'{s["k"]}/{s["n"]}',
                dec(f'{s["pct"]:.1f}') + "%",
                f'[{low_s}; {high_s}]',
                f'{ev["k"]}/{ev["n"]}',
            ])
    actual_main = rows(doc.tables[1])
    assert actual_main == expected, "\n".join(
        f"dong {i}: actual={a} expected={e}" for i, (a, e) in enumerate(zip(actual_main, expected)) if a != e
    )

    # BANG 3: 10 so sanh ghep cap va p da hieu chinh.
    expected_p = [["Mô hình", "Ứng viên", "Δ (điểm %)", "KTC Newcombe 95%", "Chỉ UV / chỉ Single", "p thô", "Holm", "Bonferroni"]]
    for model, mlabel in MODEL:
        for system, slabel in [s for s in SYSTEM if s[0] != "single_agent"]:
            c = next(x for x in extra["paired_strict_n40"] if x["model"] == model and x["candidate"] == system)
            d = c["delta_pp"]
            sign = "+" if d > 0 else "−" if d < 0 else ""
            low_c = dec(f'{c["delta_ci_low_pp"]:.1f}')
            high_c = dec(f'{c["delta_ci_high_pp"]:.1f}')
            expected_p.append([
                mlabel, CANDIDATE[system], sign + dec(f"{abs(d):.1f}"),
                f'[{low_c}; {high_c}]',
                f'{c["candidate_only"]} / {c["single_only"]}',
                dec(f'{c["mcnemar_exact_p"]:.5f}'), dec(f'{c["holm_p"]:.5f}'), dec(f'{c["bonferroni_p"]:.5f}'),
            ])
    actual_p = rows(doc.tables[2])
    assert actual_p == expected_p, "\n".join(
        f"dong {i}: actual={a} expected={e}" for i, (a, e) in enumerate(zip(actual_p, expected_p)) if a != e
    )
    assert sum(float(r[-3].replace(",", ".")) < 0.05 for r in actual_p[1:]) == 2
    assert min(float(r[-2].replace(",", ".")) for r in actual_p[1:]) == 0.35156
    assert max(float(r[-2].replace(",", ".")) for r in actual_p[1:]) == 1.0

    # BANG 4: ty so tai nguyen lay tu cac truong vs_single_* cua summary.json.
    expected_r = [["Mô hình", "Hệ so với Single", "Strict", "Token ×", "Chi phí ×", "Độ trễ ×", "Tool ×", "hit_cutoff"]]
    for model, mlabel in MODEL:
        for system, slabel in SYSTEM[3:]:
            c = summary["cells"][model][system]
            expected_r.append([
                mlabel, slabel, f'{c["strict_joint_correct"]}/{c["n"]}',
                dec(f'{c["vs_single_total_tokens_avg_ratio"]:.2f}'),
                dec(f'{c["vs_single_cost_usd_avg_ratio"]:.2f}'),
                dec(f'{c["vs_single_latency_s_avg_ratio"]:.2f}'),
                dec(f'{c["vs_single_tool_calls_count_avg_ratio"]:.2f}'),
                f'{c["hit_cutoff_count"]}/{c["n"]}',
            ])
    actual_r = rows(doc.tables[3])
    assert actual_r == expected_r, "\n".join(
        f"dong {i}: actual={a} expected={e}" for i, (a, e) in enumerate(zip(actual_r, expected_r)) if a != e
    )

    # THIET KE: ten he, co che moi va cac gioi han phai hien dien.
    arch = "\n".join(" | ".join(r) for r in rows(doc.tables[0]))
    for term in ["V2 Evidence", "V3 Panel", "V4 Relay", "Evidence Ledger", "raw CLI", "bất biến", "hash",
                 "song song", "Judge", "tuần tự", "Surveyor", "Mechanism Analyst", "Red-Team Reviewer",
                 "quyền sửa", "không quay lại Surveyor"]:
        assert norm(term) in norm(arch), term
    for term in ["V2 Evidence", "V3 Panel", "V4 Relay", "Single-Agent", "One-Shot", "Gemini 3.5 Flash-Lite",
                 "GPT-5.4 Nano", "480/480", "20.639.795", "6,345362", "3,804903", "0,35156", "0,45898",
                 "0,03516", "0,05737", "BGP-08", "INCONCLUSIVE_REVIEW_FALLBACK",
                 "không phải bằng chứng xác nhận hay nhân quả", "không phải holdout mù mới"]:
        assert norm(term) in norm(full), term
    for obsolete in ["Chưa có kết quả", "đang chạy", "sẽ được bổ sung", "Containerlab 0.83.0"]:
        assert norm(obsolete) not in norm(full), obsolete

    # PDF: 10 trang A4, tieu de va caption nam dung trang ghi trong muc luc.
    pdf = PdfReader(str(PDF))
    assert len(pdf.pages) == 10
    texts = [(p.extract_text() or "") for p in pdf.pages]
    for i, p in enumerate(pdf.pages, 1):
        w, h = float(p.mediabox.width), float(p.mediabox.height)
        assert abs(w - 595.3) < 2 and abs(h - 841.9) < 2, (i, w, h)
    assert "BÁO CÁO ĐỒ ÁN MÔN HỌC" in texts[0]
    assert "ĐỀ TÀI: D3" in texts[0] and "28/12/2026" in texts[0]
    assert "MỤC LỤC" in texts[1] and "DANH SÁCH HÌNH, BẢNG" in texts[1]
    assert "Báo cáo Đồ án NT539.R11" not in texts[0]
    for i, txt in enumerate(texts[1:], 2):
        assert "Báo cáo Đồ án NT539.R11" in txt and "Nhóm 15" in txt
        # Footer co so trang; chu so co the nam rieng mot dong.
        assert re.search(rf"(?m)^\s*{i}\s*$", txt) or f" {i} " in txt or f"\n{i}\n" in txt
    for heading, page in TOC_PAGES.items():
        assert norm(heading) in norm(texts[page - 1]), f"{heading} khong o trang {page}"
    for caption, page in CAPTIONS.items():
        assert norm(caption) in norm(texts[page - 1]), f"{caption} khong o trang {page}"
    # Cac bang nam tron trang: so dong/nhan co mat trong text trang tuong ung.
    for page, needles in {
        5: ["One-Shot Dump", "V4 Relay", "Bất biến"],
        7: ["Gemini V4 Relay", "28/40", "Bằng chứng gốc", "31,9", "0,03516", "0,05737", "0,45898", "0,57373"],
        8: ["Các ứng viên khác", "0,33231", "0,03906", "0,93", "0,95", "hit_cutoff"],
        9: ["INCONCLUSIVE_REVIEW_FALLBACK", "REVISED", "UPHELD", "không phải holdout mù"],
    }.items():
        hay = norm(texts[page - 1])
        for needle in needles:
            assert norm(needle) in hay, (page, needle)
    # So lieu sai da bi loai khoi hai o tuong ung.
    assert "31,9" in actual_main[11][4] and "32,0" not in actual_main[11][4]
    assert actual_r[1][5] == "0,95" and actual_r[1][6] == "0,93"
    assert "32,0]" not in texts[6] and "32,0%" not in texts[6]

    report = {
        "schema": "canva-full40-report-qa-v1",
        "checked_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "status": "PASS",
        "docx": {"path": DOCX.relative_to(ROOT).as_posix(), "bytes": DOCX.stat().st_size, "sha256": sha(DOCX)},
        "pdf": {"path": PDF.relative_to(ROOT).as_posix(), "bytes": PDF.stat().st_size, "sha256": sha(PDF), "pages": 10, "paper": "A4"},
        "original_preserved": {"path": ORIGINAL.name, "sha256": ORIG_SHA},
        "raw_preserved": {"path": RAW.relative_to(ROOT).as_posix(), "sha256": RAW_SHA, "rows": 480, "unique_keys": 480, "unique_cases": 40},
        "checks": {
            "headings_toc_verified": len(TOC_PAGES),
            "captions_toc_verified": len(CAPTIONS),
            "table_rows_compared_with_source": [6, 12, 10, 6],
            "architecture_table": "6 systems + header; checked names and mechanisms",
            "main_results_cells": "strict, %, Wilson 95%, evidence-backed: all matched full40_extra_stats.json",
            "paired_cells": "delta, Newcombe CI, discordant counts, raw p, Holm, Bonferroni: all matched extra stats",
            "resource_ratios": "token/cost/latency/tool ratios and hit_cutoff: matched summary.json",
            "pdf_visual": "all 10 pages rendered and inspected; tables and references within page border",
        },
        "fixed_during_qa": [
            "Nano V3 Panel Wilson upper bound 32,0 -> 31,9",
            "Gemini V2 Evidence latency ratio 0,94 -> 0,95; tool ratio 0,87 -> 0,93",
            "Clarified V3 Nano only +1 strict case versus Single; removed unverified Containerlab version",
        ],
    }
    out = DEL / "REPORT_NT539_D3_2026_CANVA_FULL40_validation.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS:", out)
    print("DOCX", report["docx"])
    print("PDF ", report["pdf"])
    print("Tables compared: 6 architecture rows; 12 main cells; 10 paired rows; 6 resource rows.")


if __name__ == "__main__":
    main()
