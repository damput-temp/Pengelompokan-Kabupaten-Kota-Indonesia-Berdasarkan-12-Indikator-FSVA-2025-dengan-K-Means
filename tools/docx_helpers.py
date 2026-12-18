"""Helper untuk membangun dokumen DOCX laporan revisi dengan python-docx."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)


def set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color: str = "CBD5E1", sz: str = "4") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_field(run, field_text: str) -> None:
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_text} "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)


def setup_document() -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.4)
    sec.bottom_margin = Cm(2.4)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.4)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = SLATE
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_after = Pt(6)

    for level, size, sb, sa in [(1, 14, 14, 6), (2, 12, 10, 4), (3, 11, 8, 3)]:
        h = doc.styles[f"Heading {level}"]
        h.font.name = "Calibri"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = NAVY if level <= 2 else SLATE
        h.paragraph_format.space_before = Pt(sb)
        h.paragraph_format.space_after = Pt(sa)
        h.paragraph_format.keep_with_next = True

    return doc


def add_cover(doc: Document) -> None:
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(18)
    p_top.paragraph_format.space_after = Pt(14)
    r_badge = p_top.add_run("LAPORAN PROYEK AKHIR (REVISI PASCA UJIAN LISAN)")
    r_badge.bold = True
    r_badge.font.size = Pt(11)
    r_badge.font.color.rgb = NAVY

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(10)
    r_title = p_title.add_run(
        "Pengelompokan Kabupaten/Kota di Indonesia Berdasarkan 12 Indikator FSVA 2025 "
        "Menggunakan Algoritma K-Means (Implementasi Native)"
    )
    r_title.bold = True
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = SLATE

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(28)
    r_sub = p_sub.add_run(
        "Implementasi Native Python & NumPy Tanpa Scikit-Learn serta "
        "Deployment Dashboard Hasil Klasterisasi Berbasis Streamlit"
    )
    r_sub.italic = True
    r_sub.font.size = Pt(11.5)
    r_sub.font.color.rgb = MUTED

    # Tabel identitas
    rows = [
        ("Nama Mahasiswa", "Danil Amrulloh"),
        ("NIM", "362458302131"),
        ("Kelas", "TRPL 3B"),
        ("Program Studi", "Teknologi Rekayasa Perangkat Lunak"),
        ("Mata Kuliah", "Sistem Pendukung Keputusan & Karya Tulis Ilmiah"),
        ("Dosen Pengampu", "Lutfi Hakim, S.Pd., M.T."),
        ("Institusi", "Politeknik Negeri Banyuwangi"),
        ("Tahun", "2026"),
    ]
    tbl = doc.add_table(rows=len(rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1", sz="4")
    for idx, (k, v) in enumerate(rows):
        c0, c1 = tbl.rows[idx].cells
        c0.width = Cm(5.2)
        c1.width = Cm(9.8)
        set_cell_shading(c0, "EFF6FF")
        set_cell_margins(c0, top=90, bottom=90, left=140, right=120)
        set_cell_margins(c1, top=90, bottom=90, left=140, right=120)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(k)
        r0.bold = True
        r0.font.size = Pt(10.5)
        r0.font.color.rgb = NAVY
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        r1 = p1.add_run(v)
        r1.font.size = Pt(10.5)

    p_foot = doc.add_paragraph()
    p_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_foot.paragraph_format.space_before = Pt(48)
    r_foot = p_foot.add_run(
        "JURUSAN BISNIS DAN INFORMATIKA\n"
        "POLITEKNIK NEGERI BANYUWANGI\n"
        "2026"
    )
    r_foot.bold = True
    r_foot.font.size = Pt(12)
    r_foot.font.color.rgb = NAVY

    # Section baru untuk isi laporan dengan nomor halaman
    new_sec = doc.add_section(WD_SECTION.NEW_PAGE)
    new_sec.page_width = Cm(21.0)
    new_sec.page_height = Cm(29.7)
    new_sec.top_margin = Cm(2.4)
    new_sec.bottom_margin = Cm(2.4)
    new_sec.left_margin = Cm(2.8)
    new_sec.right_margin = Cm(2.4)

    footer = new_sec.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_lbl = fp.add_run("Halaman ")
    r_lbl.font.size = Pt(9)
    r_lbl.font.color.rgb = MUTED
    r_pg = fp.add_run()
    r_pg.font.size = Pt(9)
    r_pg.font.color.rgb = MUTED
    add_field(r_pg, "PAGE")


def add_toc(doc: Document) -> None:
    p_h = doc.add_paragraph()
    p_h.paragraph_format.space_after = Pt(8)
    r_h = p_h.add_run("Daftar Isi")
    r_h.bold = True
    r_h.font.size = Pt(14)
    r_h.font.color.rgb = NAVY

    p_toc = doc.add_paragraph()
    r_toc = p_toc.add_run()
    add_field(r_toc, 'TOC \\o "1-3" \\h \\z \\u')
    doc.add_page_break()


def add_para(doc: Document, text: str, bold_prefix: str | None = None, justify: bool = True) -> None:
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
    p.add_run(text)


def add_bullets(doc: Document, items: Iterable[tuple[str, str]]) -> None:
    for lead, body in items:
        p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(3)
        if lead:
            rl = p.add_run(lead)
            rl.bold = True
        p.add_run(body)


def add_numbered(doc: Document, items: Iterable[tuple[str, str]]) -> None:
    for lead, body in items:
        p = doc.add_paragraph(style="List Number")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(3)
        if lead:
            rl = p.add_run(lead)
            rl.bold = True
        p.add_run(body)


def add_callout(doc: Document, title: str, lines: Iterable[str], fill: str = "F0F9FF") -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(15.8)
    set_cell_shading(cell, fill)
    set_table_borders(tbl, color="0284C7", sz="6")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    rt = p.add_run(title)
    rt.bold = True
    rt.font.color.rgb = NAVY
    for line in lines:
        pl = cell.add_paragraph()
        pl.paragraph_format.space_after = Pt(2)
        pl.add_run(line)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_code_block(doc: Document, title: str, code: str) -> None:
    if title:
        pt = doc.add_paragraph()
        pt.paragraph_format.space_before = Pt(6)
        pt.paragraph_format.space_after = Pt(2)
        pt.paragraph_format.keep_with_next = True
        rt = pt.add_run(title)
        rt.bold = True
        rt.font.size = Pt(9.5)
        rt.font.color.rgb = NAVY

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(15.8)
    set_cell_shading(cell, "F1F5F9")
    set_table_borders(tbl, color="CBD5E1", sz="4")
    set_cell_margins(cell, top=90, bottom=90, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code.rstrip())
    r.font.name = "Consolas"
    r.font.size = Pt(7.8)
    r.font.color.rgb = SLATE
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float] | None = None,
    right_align_cols: set[int] | None = None,
    font_size_pt: float = 8.5,
) -> None:
    right_align_cols = right_align_cols or set()
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1", sz="4")

    # Header row
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for j, text in enumerate(headers):
        cell = hdr_row.cells[j]
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "1E3A8A")
        set_cell_margins(cell, top=70, bottom=70, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        if j in right_align_cols:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(font_size_pt)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        bg = "F8FAFC" if i % 2 == 1 else None
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg:
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=55, bottom=55, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            if j in right_align_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r = p.add_run(str(val))
            r.font.size = Pt(font_size_pt)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_figure(doc: Document, img_path: Path, caption: str, width_cm: float = 15.0) -> None:
    if not img_path.exists():
        add_para(doc, f"[Gambar tidak ditemukan: {img_path}]")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.keep_with_next = True
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(9)
    rc.font.color.rgb = MUTED
