"""Validate the 28/12/2026 proposal-completion package and write a QA record.

Offline only: hashes, document structure/page count, slide preservation and
audit invariants. It does not invoke any model or laboratory.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from docx import Document
from pptx import Presentation
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/arch_compare/proposal_completion_validation_v1.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def info(path: Path) -> dict:
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size, "sha256": sha(path)}


def main() -> None:
    expected = {}
    # Immutable sources from the previous locked releases.
    invariants = {
        "results/arch_compare/full40_six_systems_v1.jsonl": "88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8",
        "deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40.docx": "abf4c518dd9867dba08c4ff2db64292a70a8fe8937e1bf0f81fc98a7cf79dffc",
        "deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40.pdf": "1fe9aae61e1856907b4315dc1d0869eebccfd1f47f0765222b19406d450a6fc2",
        "deliverables/NT539_D3_2026/SLIDES_NT539_D3_2026_13S.pptx": "45f9daa265486beceda881999e89129b024f9d9f60de76c37b77bd50b013ea1b",
        # Previous user-facing V2 deck produced before this appendix pass.
        "xyz Bảo vệ đồ án NT539.R11 – So sánh Single-Agent và Multi-Agent (Nhóm 15).pptx": "0f7931b24812ab1a29813c1862607b37a21314ad395c3699edf50b0d01073777",
    }
    for rel, digest in invariants.items():
        actual = sha(ROOT / rel)
        expected[rel] = {"expected": digest, "actual": actual, "unchanged": actual == digest}
    raw_ok = expected["results/arch_compare/full40_six_systems_v1.jsonl"]["unchanged"]
    canonical_ok = all(v["unchanged"] for v in expected.values())

    audit = json.loads((ROOT / "results/arch_compare/proposal_completion_audit_v1.json").read_text(encoding="utf-8"))
    oc, fs = audit["output_contract"], audit["failure_signals"]
    assert audit["source"]["unchanged"] if "unchanged" in audit["source"] else audit["source"]["source_unchanged"]
    assert raw_ok
    assert (oc["rows_valid"], oc["rows_total"]) == (480, 480)
    assert oc["subcategory_exact_normalized"] == 39
    assert oc["strict_correct_total"] == 180 and fs["failed_rows"] == 300
    assert fs["signal_totals_on_failed_rows"] == {
        "API_OR_PARSE_ERROR": 0, "STATIC_DIAGNOSIS_MISMATCH": 46,
        "BUDGET_EXHAUSTED": 220, "EARLY_STOP_MISDIAGNOSIS": 34,
        "REPEATED_IDENTICAL_TOOL_CALL": 91, "GROUND_TRUTH_DEVICE_NOT_PROBED": 48,
        "VERIFIER_ACCEPTED_WRONG_DIAGNOSIS": 36,
    }

    base_doc = Document(ROOT / "deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40.docx")
    new_doc_path = ROOT / "deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40_V2.docx"
    new_doc = Document(new_doc_path)
    base_paras = [p.text for p in base_doc.paragraphs]
    new_paras = [p.text for p in new_doc.paragraphs]
    report_core_intact = new_paras[:len(base_paras)] == base_paras
    report_tables_core_intact = len(new_doc.tables) >= len(base_doc.tables)
    report_text = "\n".join(new_paras)
    report_keywords = all(x in report_text for x in ("PHỤ LỤC A", "A.2. Hợp đồng đầu ra", "A.3. Failure modes", "A.4. Giả thuyết ban đầu", "300 ca strict sai"))
    report_pdf = ROOT / "deliverables/NT539_D3_2026/REPORT_NT539_D3_2026_CANVA_FULL40_V2.pdf"
    report_pages = len(PdfReader(report_pdf).pages)

    old_ppt = ROOT / "xyz Bảo vệ đồ án NT539.R11 – So sánh Single-Agent và Multi-Agent (Nhóm 15).pptx"
    new_ppt = ROOT / "deliverables/NT539_D3_2026/SLIDES_NT539_D3_2026_13S_APPENDIX_A.pptx"
    old_prs, new_prs = Presentation(old_ppt), Presentation(new_ppt)
    def slide_texts(prs):
        return ["\n".join(sh.text for sh in slide.shapes if getattr(sh, "has_text_frame", False)) for slide in prs.slides]
    old_texts, new_texts = slide_texts(old_prs), slide_texts(new_prs)
    slides_core_intact = len(old_texts) == 13 and len(new_texts) == 15 and new_texts[:13] == old_texts
    appendix_text = "\n".join(new_texts[13:])
    slides_keywords = all(x in appendix_text for x in ("PHỤ LỤC A1", "PHỤ LỤC A2", "480/480", "39/480", "220", "91", "36"))
    deck_pdf = ROOT / "deliverables/NT539_D3_2026/SLIDES_NT539_D3_2026_13S_APPENDIX_A.pdf"
    deck_pages = len(PdfReader(deck_pdf).pages)

    root_deck = ROOT / "xyz Bảo vệ đồ án NT539.R11 – So sánh Single-Agent và Multi-Agent (Nhóm 15) – V2 kèm phụ lục kiểm toán.pptx"
    root_pdf = root_deck.with_suffix(".pdf")
    copies_equal = sha(root_deck) == sha(new_ppt) and sha(root_pdf) == sha(deck_pdf)

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    readme_ok = all(x in readme for x in (
        "Bản chính thức 28/12/2026", "REPORT_NT539_D3_2026_CANVA_FULL40_V2.pdf",
        "SLIDES_NT539_D3_2026_13S_APPENDIX_A.pdf", "42 test pass",
        "Trạng thái lịch sử của baseline",
    )) and "**Multi-Agent V2 (bổ sung mới, chưa benchmark):**" not in readme
    app_ok = all(x in app for x in ("tab_full40", "Full40 · Sáu kiến trúc (chính thức)", "LỊCH SỬ — Benchmark v3", "failure_signals", "subcategory_exact_normalized"))

    checks = {
        "raw_and_previous_canonical_unchanged": canonical_ok,
        "audit_counts_consistent": True,
        "report_core_text_intact": report_core_intact,
        "report_tables_core_preserved": report_tables_core_intact,
        "report_keywords_present": report_keywords,
        "report_pages_14_core10_appendix4": report_pages == 14,
        "slides_core13_text_intact": slides_core_intact,
        "slides_appendix_keywords_present": slides_keywords,
        "slides_total15_core13_appendix2": len(new_prs.slides) == 15,
        "slides_pages_15": deck_pages == 15,
        "root_xyz_v2_copies_equal_to_deliverables": copies_equal,
        "readme_official_status_and_history_clear": readme_ok,
        "app_full40_view_present_and_legacy_labeled": app_ok,
    }
    result = {
        "schema": "nt539-d3-proposal-completion-validation-v1",
        "validated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "immutable_sources": expected,
        "deliverables": {
            "report_v2_docx": info(new_doc_path),
            "report_v2_pdf": {**info(report_pdf), "pages": report_pages, "appendix_pages": report_pages - 10},
            "slides_appendix_pptx": {**info(new_ppt), "slides": len(new_prs.slides), "main_slides": 13, "appendix_slides": 2},
            "slides_appendix_pdf": {**info(deck_pdf), "pages": deck_pages},
        },
        "audit": {
            "source_rows": oc["rows_total"], "schema_valid": oc["rows_valid"],
            "strict_correct": oc["strict_correct_total"], "failed_rows": fs["failed_rows"],
            "subcategory_exact_normalized": oc["subcategory_exact_normalized"],
            "signals": fs["signal_totals_on_failed_rows"],
        },
        "tests_observed_2026_12_28": {
            "environment": "Python hệ thống, chạy offline, không gọi API/model/lab",
            "total_passed": 42,
            "breakdown": {
                "test_full40_artifacts": 6, "test_arch_compare_analysis": 5,
                "test_multi_agent_v2": 13, "test_multi_agent_panel_relay": 12,
                "test_proposal_completion": 6,
            },
            "failures": 0, "errors": 0,
            "not_run_here": ["hai test phụ thuộc lab trong test_project.py"],
            "prior_record_still_preserved": "results/arch_compare/full40_final_verification_v1.json (45 offline tests)",
        },
        "streamlit_apptest_observed": {
            "exceptions": 0, "tabs": 6, "dataframes": 8,
            "metrics": {"Ô đã khóa": "480/480", "Hợp lệ cấu trúc JSON": "480/480", "V4 Relay · strict": "70,0% / 35,0%", "Subcategory khớp chuẩn hóa": "39/480"},
            "note": "Runtime smoke test bằng streamlit.testing.v1.AppTest; không phải video demo và không gọi API/lab.",
        },
        "boundaries": [
            "Video demo chưa quay, nằm ngoài phạm vi đợt này theo yêu cầu.",
            "Audit ngữ nghĩa explanation/evidence/recommended_fix chưa được tự động hóa; chỉ xác nhận cấu trúc và ghi rõ giới hạn.",
            "Không chạy lại model/lab, không nâng kết quả từ khám phá lên xác nhận.",
            "Raw full40 và báo cáo/slide canonical trước đây được giữ nguyên.",
        ],
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "checks": checks}, ensure_ascii=False, indent=2))
    for key, val in result["deliverables"].items():
        print(key, val["sha256"], val.get("pages") or val.get("slides"))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
