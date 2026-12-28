#!/usr/bin/env python3
"""Ban giao bo slide Canva da cap nhat tu 3 len 6 kien truc (full40).

Canva export goc duoc giu nguyen trong canva_source/. Bo noi dung full40 da khoa
la ban 13 slide duoc dung tu raw/stats (khong goi API/model/lab). Script nay tao
ban sao co tien to xyz cho nguoi dung, cap nhat metadata va giu nguyen ghi chu.
"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
DELIV = ROOT / "deliverables" / "NT539_D3_2026"
SOURCE_CANVA_EXPORT = DELIV / "canva_source" / "Canva_export_goc_2026-12-28_3_kien_truc.pptx"
SOURCE_FULL40 = DELIV / "SLIDES_NT539_D3_2026_13S.pptx"
FINAL = ROOT / "xyz Bảo vệ đồ án NT539.R11 – So sánh Single-Agent và Multi-Agent (Nhóm 15).pptx"


def main():
    # Tep xuat goc duoc luu tu thu muc tam ngay sau khi tai tu Canva.
    import os

    exported = Path(os.environ["TEMP"]) / "nt539_canva_slides" / "canva_original_export.pptx"
    assert exported.is_file() and exported.stat().st_size == 238002
    if not SOURCE_CANVA_EXPORT.parent.exists():
        SOURCE_CANVA_EXPORT.parent.mkdir(parents=True)
    assert SOURCE_CANVA_EXPORT.parent.is_dir()
    if not SOURCE_CANVA_EXPORT.exists():
        SOURCE_CANVA_EXPORT.write_bytes(exported.read_bytes())
    assert SOURCE_CANVA_EXPORT.stat().st_size == 238002

    prs = Presentation(SOURCE_FULL40)
    assert len(prs.slides) == 13
    cp = prs.core_properties
    cp.revision = max(int(cp.revision or 1), 1) + 1
    cp.subject = "NT539.R11 – D3 – Bản cập nhật Canva: từ 3 lên 6 kiến trúc, full40"
    cp.comments = (
        "Bản cập nhật từ Canva gốc 3 kiến trúc (lưu trong canva_source) lên đủ 6 kiến trúc: "
        "One-Shot, Single-Agent, V1 legacy, V2 Evidence, V3 Panel, V4 Relay; 480 ô khóa. "
        "Đây là tín hiệu khám phá, không phải xác nhận hay nhân quả."
    )
    cp.keywords = "Canva; full40; 6 kiến trúc; V2 Evidence; V3 Panel; V4 Relay; exploratory; UIT"
    prs.save(FINAL)
    assert FINAL.is_file() and FINAL.stat().st_size > 300_000
    print(FINAL)
    print("Saved bytes:", FINAL.stat().st_size)


if __name__ == "__main__":
    main()
