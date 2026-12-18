"""Skrip utama pembangun Laporan_Revisi_KMeans_FSVA_2025.docx."""

from __future__ import annotations

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
FINAL_DIR = TOOLS_DIR.parent
ROOT_DIR = FINAL_DIR.parent

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from docx_helpers import add_cover, add_toc, setup_document  # noqa: E402
from report_appendices import build_appendices  # noqa: E402
from report_sections import build_main_sections  # noqa: E402


def main() -> None:
    doc = setup_document()
    add_cover(doc)
    add_toc(doc)
    build_main_sections(doc, FINAL_DIR, ROOT_DIR)
    build_appendices(doc, FINAL_DIR)

    out_docx = FINAL_DIR / "Laporan_Revisi_KMeans_FSVA_2025.docx"
    doc.save(str(out_docx))
    print(f"DOCX berhasil dibuat: {out_docx}")


if __name__ == "__main__":
    main()
