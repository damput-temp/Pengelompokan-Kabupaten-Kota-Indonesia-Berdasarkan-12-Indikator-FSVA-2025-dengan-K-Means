"""Pustaka pemformatan laporan revisi (python-docx).

Berisi helper gaya dokumen, sampul, daftar isi otomatis, tabel, gambar,
blok kode, kotak sorotan, header/footer, dan penomoran halaman.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent.parent
CONTENT_W = 16.0
BODY_FONT = "Times New Roman"
CODE_FONT = "Consolas"

NAVY = "12355B"
BLUE = "1F4E79"
MID_BLUE = "2E6DA4"
GOLD = "C9A227"
DARK = "1F2937"
GRAY = "5B6573"
LIGHT = "F3F6FA"
LIGHTER = "F8FAFC"
BORDER = "C9D3DF"
CALLOUT_BG = "EAF2FB"
WARN_BG = "FFF8E1"
WARN_BORDER = "D9A400"
OK_BG = "EAF7EE"

_ALIGN = {
    "L": WD_ALIGN_PARAGRAPH.LEFT,
    "C": WD_ALIGN_PARAGRAPH.CENTER,
    "R": WD_ALIGN_PARAGRAPH.RIGHT,
    "J": WD_ALIGN_PARAGRAPH.JUSTIFY,
}


# ---------------------------------------------------------------------------
# XML level helpers
# ---------------------------------------------------------------------------
def _set_run_fonts(run_or_style_element, font_name: str) -> None:
    rpr = run_or_style_element
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), font_name)


def set_cell_shading(cell, fill: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell_margins(cell, top=40, start=80, bottom=40, end=80) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    mar = OxmlElement("w:tcMar")
    for tag, val in (("top", top), ("left", start), ("bottom", bottom), ("right", end)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tcPr.append(mar)


def set_table_borders(table, color=BORDER, sz=4, inside=True, outer=True,
                      left_color=None, left_sz=None) -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    spec = [
        ("top", outer, sz, color),
        ("left", outer, left_sz or sz, left_color or color),
        ("bottom", outer, sz, color),
        ("right", outer, sz, color),
        ("insideH", inside, sz, color),
        ("insideV", inside, sz, color),
    ]
    for edge, show, size, col in spec:
        node = OxmlElement(f"w:{edge}")
        if show:
            node.set(qn("w:val"), "single")
            node.set(qn("w:sz"), str(size))
            node.set(qn("w:space"), "0")
            node.set(qn("w:color"), col)
        else:
            node.set(qn("w:val"), "nil")
        borders.append(node)
    tblPr.append(borders)


def _set_table_layout_fixed(table) -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(old)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(int(CONTENT_W * 567)))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)


def set_col_widths(table, widths_cm) -> None:
    _set_table_layout_fixed(table)
    for row in table.rows:
        for idx, width in enumerate(widths_cm):
            if idx < len(row.cells):
                row.cells[idx].width = Cm(width)
    # tblGrid
    grid = table._tbl.tblGrid
    if grid is not None:
        for idx, gc in enumerate(grid.findall(qn("w:gridCol"))):
            if idx < len(widths_cm):
                gc.set(qn("w:w"), str(int(widths_cm[idx] * 567)))


def set_repeat_table_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:tblHeader")
    node.set(qn("w:val"), "true")
    trPr.append(node)


def set_row_cant_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    node = OxmlElement("w:cantSplit")
    node.set(qn("w:val"), "true")
    trPr.append(node)


def _para_border(paragraph, edge="bottom", color=GOLD, sz=12, space=4) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pbdr = pPr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        pPr.append(pbdr)
    node = OxmlElement(f"w:{edge}")
    node.set(qn("w:val"), "single")
    node.set(qn("w:sz"), str(sz))
    node.set(qn("w:space"), str(space))
    node.set(qn("w:color"), color)
    pbdr.append(node)


def add_field(paragraph, instr: str, placeholder: str = "1", size=None,
              color=None, bold=False) -> None:
    """Sisipkan field Word kompleks (PAGE, TOC, dll.)."""
    run = paragraph.add_run()
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    run.bold = bold
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    fld_begin.set(qn("w:dirty"), "true")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text_el = OxmlElement("w:t")
    text_el.text = placeholder
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr_el)
    run._r.append(fld_sep)
    run._r.append(text_el)
    run._r.append(fld_end)


def add_hyperlink(paragraph, url: str, text: str, color=MID_BLUE,
                  underline=True, bold=False, size=None) -> None:
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), BODY_FONT)
    rFonts.set(qn("w:hAnsi"), BODY_FONT)
    rPr.append(rFonts)
    c = OxmlElement("w:color")
    c.set(qn("w:val"), color)
    rPr.append(c)
    if underline:
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rPr.append(u)
    if bold:
        rPr.append(OxmlElement("w:b"))
    if size:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rPr.append(sz)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


# ---------------------------------------------------------------------------
# Rich text & paragraphs
# ---------------------------------------------------------------------------
_RICH_RE = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def add_rich_text(paragraph, text: str, size=None, color=None, bold=False,
                  italic=False, font=None) -> None:
    for token in _RICH_RE.split(str(text)):
        if not token:
            continue
        is_bold = bold
        is_code = False
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            token = token[2:-2]
            is_bold = True
        elif token.startswith("`") and token.endswith("`") and len(token) > 2:
            token = token[1:-1]
            is_code = True
        run = paragraph.add_run(token)
        run.bold = is_bold
        run.italic = italic
        if color:
            run.font.color.rgb = RGBColor.from_string(color)
        if is_code:
            run.font.name = CODE_FONT
            _set_run_fonts(run._r.get_or_add_rPr(), CODE_FONT)
            if size:
                run.font.size = Pt(max(7.0, size - 1.0))
            run.font.color.rgb = RGBColor.from_string("1F3A5F")
        else:
            if font:
                run.font.name = font
            if size:
                run.font.size = Pt(size)


def add_par(doc, text="", size=None, color=None, bold=False, italic=False,
            align="J", space_before=0, space_after=4, line_spacing=None,
            left_indent=None, first_line_indent=None, keep_with_next=False,
            style=None, font=None):
    p = doc.add_paragraph(style=style)
    pf = p.paragraph_format
    pf.alignment = _ALIGN[align]
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if line_spacing is not None:
        pf.line_spacing = line_spacing
    if left_indent is not None:
        pf.left_indent = Cm(left_indent)
    if first_line_indent is not None:
        pf.first_line_indent = Cm(first_line_indent)
    pf.keep_with_next = keep_with_next
    if text:
        add_rich_text(p, text, size=size, color=color, bold=bold, italic=italic, font=font)
    return p


def bullets(doc, items, numbered=False, size=None, space_after=2):
    out = []
    for idx, item in enumerate(items, start=1):
        prefix = f"{idx}.  " if numbered else "•  "
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.left_indent = Cm(0.85)
        pf.first_line_indent = Cm(-0.5)
        pf.space_before = Pt(0)
        pf.space_after = Pt(space_after)
        pf.line_spacing = 1.18
        add_rich_text(p, prefix, size=size, color=NAVY, bold=numbered or prefix.startswith("•"))
        add_rich_text(p, item, size=size)
        out.append(p)
    return out


def add_formula(doc, formula: str, note: str = ""):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(4)
    pf.space_after = Pt(5 if not note else 1)
    run = p.add_run(formula)
    run.italic = True
    run.font.name = "Cambria Math"
    _set_run_fonts(run._r.get_or_add_rPr(), "Cambria Math")
    run.font.size = Pt(11.5)
    run.font.color.rgb = RGBColor.from_string(NAVY)
    if note:
        n = doc.add_paragraph()
        n.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        n.paragraph_format.space_before = Pt(0)
        n.paragraph_format.space_after = Pt(6)
        add_rich_text(n, note, size=8.5, color=GRAY, italic=True)
    return p


# ---------------------------------------------------------------------------
# Document & style setup
# ---------------------------------------------------------------------------
def _page_setup(section) -> None:
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(1.05)
    section.footer_distance = Cm(0.95)


def _set_pgnum(section, fmt="decimal", start=1) -> None:
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), str(start))
    cols = sectPr.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(pg)
    else:
        sectPr.append(pg)


def new_section(doc, fmt="decimal", start=1):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    _page_setup(section)
    _set_pgnum(section, fmt=fmt, start=start)
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    return section


def add_header_footer(section) -> None:
    # header
    header = section.header
    p = header.paragraphs[0]
    p.text = ""
    pf = p.paragraph_format
    pf.tab_stops.add_tab_stop(Cm(CONTENT_W), WD_TAB_ALIGNMENT.RIGHT)
    pf.space_after = Pt(0)
    r1 = p.add_run("Laporan Revisi K-Means FSVA 2025")
    r2 = p.add_run("\tDanil Amrulloh · NIM 362458302131")
    for r in (r1, r2):
        r.font.name = BODY_FONT
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor.from_string(GRAY)
    _para_border(p, "bottom", color=BORDER, sz=4, space=3)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.text = ""
    fp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    r = fp.add_run("—  ")
    r.font.name = BODY_FONT
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor.from_string(GRAY)
    add_field(fp, " PAGE ", placeholder="1", size=8.5, color=GRAY)
    r = fp.add_run("  —")
    r.font.name = BODY_FONT
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor.from_string(GRAY)


def setup_document() -> Document:
    doc = Document()
    _page_setup(doc.sections[0])

    # Normal
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(11.5)
    _set_run_fonts(normal.element.get_or_add_rPr(), BODY_FONT)
    pf = normal.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.18

    # Headings
    h1 = doc.styles["Heading 1"]
    h1.font.name = BODY_FONT
    h1.font.size = Pt(15)
    h1.font.bold = True
    h1.font.italic = False
    h1.font.color.rgb = RGBColor.from_string(NAVY)
    _set_run_fonts(h1.element.get_or_add_rPr(), BODY_FONT)
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(10)
    h1.paragraph_format.keep_with_next = True
    h1.paragraph_format.line_spacing = 1.05
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    h2 = doc.styles["Heading 2"]
    h2.font.name = BODY_FONT
    h2.font.size = Pt(12.5)
    h2.font.bold = True
    h2.font.italic = False
    h2.font.color.rgb = RGBColor.from_string(BLUE)
    _set_run_fonts(h2.element.get_or_add_rPr(), BODY_FONT)
    h2.paragraph_format.space_before = Pt(11)
    h2.paragraph_format.space_after = Pt(4)
    h2.paragraph_format.keep_with_next = True
    h2.paragraph_format.line_spacing = 1.05
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    h3 = doc.styles["Heading 3"]
    h3.font.name = BODY_FONT
    h3.font.size = Pt(11)
    h3.font.bold = True
    h3.font.italic = False
    h3.font.color.rgb = RGBColor.from_string(DARK)
    _set_run_fonts(h3.element.get_or_add_rPr(), BODY_FONT)
    h3.paragraph_format.space_before = Pt(7)
    h3.paragraph_format.space_after = Pt(2)
    h3.paragraph_format.keep_with_next = True
    h3.paragraph_format.line_spacing = 1.05
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Custom styles
    def add_style(name, size, bold=False, color=DARK, font=BODY_FONT,
                  align="L", before=0, after=3, spacing=1.08, italic=False,
                  keep_next=False):
        st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = doc.styles["Normal"]
        st.font.name = font
        st.font.size = Pt(size)
        st.font.bold = bold
        st.font.italic = italic
        st.font.color.rgb = RGBColor.from_string(color)
        _set_run_fonts(st.element.get_or_add_rPr(), font)
        pf = st.paragraph_format
        pf.alignment = _ALIGN[align]
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.line_spacing = spacing
        pf.keep_with_next = keep_next
        return st

    add_style("JudulTabel", 9.5, bold=False, color=NAVY, align="L",
              before=6, after=3, spacing=1.0, keep_next=True)
    add_style("JudulGambar", 9.0, bold=False, color=GRAY, align="C",
              before=2, after=8, spacing=1.05)
    add_style("KodeBaris", 7.6, color=DARK, font=CODE_FONT, align="L",
              before=0, after=0, spacing=1.0)
    add_style("SubLampiran", 10.5, bold=True, color=BLUE, align="L",
              before=10, after=3, spacing=1.05, keep_next=True)
    return doc


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------
def h1(doc, text, page_break=True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    p.add_run(text)
    _para_border(p, "bottom", color=GOLD, sz=12, space=4)
    return p


def h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    p.add_run(text)
    return p


def h3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    p.add_run(text)
    return p


def caption_table(doc, number: str, title: str):
    p = doc.add_paragraph(style="JudulTabel")
    r = p.add_run(f"{number}  ")
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(NAVY)
    add_rich_text(p, title, size=9.5, color=NAVY)
    return p


def add_table(doc, headers, rows, widths, align=None, font_size=8.5,
              header_bg=NAVY, header_color="FFFFFF", zebra=True,
              first_col_bold=False, bold_rows=(), row_fills=None,
              cell_bold_cols=(), cell_colors=None, borders=BORDER,
              margins=(32, 70, 32, 70), header_size=None, row_align=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, color=borders, sz=4)
    set_col_widths(table, widths)

    if align is None:
        align = ["L"] + ["C"] * (len(headers) - 1)
    if row_align is None:
        row_align = []
    hsz = header_size or font_size
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    set_row_cant_split(hdr)
    for j, text in enumerate(headers):
        cell = hdr.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, header_bg)
        set_cell_margins(cell, *margins)
        p = cell.paragraphs[0]
        p.paragraph_format.alignment = _ALIGN["C"]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        add_rich_text(p, text, size=hsz, color=header_color, bold=True)

    for i, row in enumerate(rows, start=1):
        tr = table.rows[i]
        set_row_cant_split(tr)
        fill = None
        if row_fills and i - 1 < len(row_fills) and row_fills[i - 1]:
            fill = row_fills[i - 1]
        elif zebra and i % 2 == 0:
            fill = LIGHTER
        if i - 1 in bold_rows:
            fill = fill or "E4ECF6"
        row_is_bold = (i - 1) in bold_rows
        for j, val in enumerate(row):
            cell = tr.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, *margins)
            if fill:
                set_cell_shading(cell, fill)
            p = cell.paragraphs[0]
            p.paragraph_format.alignment = _ALIGN[row_align[i - 1] if i - 1 < len(row_align) else align[j]]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            color = None
            if cell_colors and i - 1 < len(cell_colors) and j < len(cell_colors[i - 1]):
                color = cell_colors[i - 1][j]
            add_rich_text(
                p, str(val), size=font_size,
                bold=row_is_bold or (first_col_bold and j == 0) or (j in cell_bold_cols),
                color=color,
            )
    return table


def add_figure(doc, image_path, number, title, width_cm, source="",
               space_before=6):
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(path)
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph(style="JudulGambar")
    r = cap.add_run(f"{number}  ")
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(NAVY)
    add_rich_text(cap, title, size=9.0, color=GRAY)
    if source:
        cap.add_run(f"  ({source})").italic = True
    cap.paragraph_format.keep_with_next = False
    return p


def add_callout(doc, title, body_lines, kind="info", width_cm=CONTENT_W):
    if kind == "warn":
        bg, accent = WARN_BG, WARN_BORDER
    elif kind == "ok":
        bg, accent = OK_BG, "2E8B57"
    else:
        bg, accent = CALLOUT_BG, MID_BLUE
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, color=bg, sz=4, inside=False, outer=False,
                      left_color=accent, left_sz=24)
    cell = table.rows[0].cells[0]
    set_col_widths(table, [width_cm])
    set_cell_shading(cell, bg)
    set_cell_margins(cell, 110, 170, 110, 150)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.08
    add_rich_text(p, title, size=10.0, color=NAVY, bold=True)
    for line in body_lines:
        q = cell.add_paragraph()
        q.paragraph_format.space_before = Pt(0)
        q.paragraph_format.space_after = Pt(2)
        q.paragraph_format.line_spacing = 1.13
        q.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_rich_text(q, line, size=9.5, color=DARK)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 1.0
    return table


def _style_code_paragraph(p, font_pt):
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if pf.line_spacing_rule is None:
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE


def add_code_box(doc, title, code, font_pt=7.6, width_cm=CONTENT_W,
                 title_bg=NAVY, body_bg="F6F8FB", border=BORDER):
    lines = str(code).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[-1] == "" and len(lines) > 1:
        lines = lines[:-1]
    nrows = 2 if title else 1
    table = doc.add_table(rows=nrows, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, color=border, sz=4, inside=True, outer=True)
    set_col_widths(table, [width_cm])
    start_row = 0
    if title:
        tc = table.rows[0].cells[0]
        set_cell_shading(tc, title_bg)
        set_cell_margins(tc, 45, 100, 45, 100)
        tp = tc.paragraphs[0]
        tp.paragraph_format.space_before = Pt(0)
        tp.paragraph_format.space_after = Pt(0)
        tp.paragraph_format.line_spacing = 1.0
        tp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_rich_text(tp, title, size=font_pt + 1.0, color="FFFFFF", bold=True)
        start_row = 1
    cc = table.rows[start_row].cells[0]
    set_cell_shading(cc, body_bg)
    set_cell_margins(cc, 70, 110, 70, 110)
    first = True
    for line in lines:
        p = cc.paragraphs[0] if first else cc.add_paragraph()
        first = False
        _style_code_paragraph(p, font_pt)
        text = line.replace("\t", "    ")
        run = p.add_run(text if text else " ")
        run.font.name = CODE_FONT
        _set_run_fonts(run._r.get_or_add_rPr(), CODE_FONT)
        run.font.size = Pt(font_pt)
        run.font.color.rgb = RGBColor.from_string("1F2937")
        t = run._r.find(qn("w:t"))
        if t is not None:
            t.set(qn("xml:space"), "preserve")
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(3)
    spacer.paragraph_format.line_spacing = 1.0
    return table


def add_spacer(doc, pt=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(pt)
    return p


def add_toc(doc):
    # Judul tidak memakai style Heading agar tidak muncul di daftar isi
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("DAFTAR ISI")
    r.bold = True
    r.font.size = Pt(15)
    r.font.color.rgb = RGBColor.from_string(NAVY)
    _para_border(p, "bottom", color=GOLD, sz=12, space=4)

    tip = doc.add_paragraph()
    tip.paragraph_format.space_before = Pt(0)
    tip.paragraph_format.space_after = Pt(8)
    add_rich_text(
        tip,
        "Daftar isi, nomor halaman, dan penomoran bab diperbarui otomatis oleh Microsoft Word.",
        size=8.5, color=GRAY, italic=True,
    )
    toc_p = doc.add_paragraph()
    toc_p.paragraph_format.space_before = Pt(0)
    toc_p.paragraph_format.space_after = Pt(0)
    add_field(toc_p, ' TOC \\o "1-2" \\h \\z \\u ',
              placeholder="Daftar isi akan diperbarui saat dokumen dibuka di Microsoft Word.")


def build_cover(doc) -> None:
    """Sampul laporan satu halaman penuh (tanpa header/footer)."""
    # Pita atas
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t, color=NAVY, sz=4, inside=False, outer=False)
    set_col_widths(t, [CONTENT_W])
    c = t.rows[0].cells[0]
    set_cell_shading(c, NAVY)
    set_cell_margins(c, 95, 100, 95, 100)
    p = c.paragraphs[0]
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("LAPORAN REVISI PROYEK TUGAS AKHIR  ·  2026")
    r.bold = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor.from_string("FFFFFF")

    add_spacer(doc, 26)
    add_par(doc, "PENGELOMPOKAN WILAYAH BERDASARKAN KETAHANAN PANGAN",
            size=10, color=MID_BLUE, bold=True, align="C", space_after=6)
    add_par(
        doc,
        "Pengelompokan Kabupaten/Kota di Indonesia "
        "Berdasarkan 12 Indikator FSVA 2025 "
        "dengan Algoritma K-Means",
        size=23, color=NAVY, bold=True, align="C",
        space_after=6, line_spacing=1.04,
    )
    # garis aksen
    line = doc.add_paragraph()
    line.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    line.paragraph_format.space_before = Pt(2)
    line.paragraph_format.space_after = Pt(10)
    for _ in range(34):
        run = line.add_run("━")
        run.font.size = Pt(7.5)
        run.font.color.rgb = RGBColor.from_string(GOLD)

    add_par(
        doc,
        "Implementasi Native Python + NumPy Tanpa scikit-learn dan "
        "Deployment Streamlit Tanpa Input Data Manual",
        size=12.5, color="334155", italic=True, align="C",
        space_after=18, line_spacing=1.16,
    )

    # Tiga kartu statistik
    cards = [("514", "kabupaten/kota · 38 provinsi"),
             ("12", "indikator FSVA 2025 (z-score)"),
             ("K = 2", "klaster · 422 dan 92 wilayah")]
    ct = doc.add_table(rows=1, cols=3)
    ct.alignment = WD_TABLE_ALIGNMENT.CENTER
    ct.autofit = False
    set_table_borders(ct, color="FFFFFF", sz=18, inside=True, outer=False)
    set_col_widths(ct, [CONTENT_W / 3] * 3)
    for i, (big, small) in enumerate(cards):
        cc = ct.rows[0].cells[i]
        set_cell_shading(cc, "EDF3FA")
        set_cell_margins(cc, 110, 80, 110, 80)
        p = cc.paragraphs[0]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(big)
        r.bold = True
        r.font.size = Pt(19)
        r.font.color.rgb = RGBColor.from_string(NAVY)
        q = cc.add_paragraph()
        q.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.space_before = Pt(0)
        q.paragraph_format.space_after = Pt(0)
        add_rich_text(q, small, size=8.3, color=GRAY)

    add_spacer(doc, 26)
    # Kartu identitas
    ident = [
        ("Disusun oleh", "Danil Amrulloh"),
        ("NIM", "362458302131"),
        ("Program Studi", "Teknologi Rekayasa Perangkat Lunak"),
        ("Kelas", "TRPL 3B"),
        ("Institusi", "Politeknik Negeri Banyuwangi"),
        ("Dosen Pengampu", "Lutfi Hakim, S.Pd., M.T."),
        ("Mata Kuliah", "Sistem Pendukung Keputusan & Karya Tulis Ilmiah"),
        ("Tahun", "2026"),
    ]
    it = doc.add_table(rows=len(ident), cols=2)
    it.alignment = WD_TABLE_ALIGNMENT.CENTER
    it.autofit = False
    set_table_borders(it, color="D5DEE8", sz=4, inside=True, outer=True)
    set_col_widths(it, [4.4, CONTENT_W - 4.4])
    for idx, (label, value) in enumerate(ident):
        row = it.rows[idx]
        set_row_cant_split(row)
        lc, vc = row.cells
        set_cell_shading(lc, "F1F5F9")
        set_cell_margins(lc, 70, 120, 70, 100)
        set_cell_margins(vc, 70, 120, 70, 100)
        lp = lc.paragraphs[0]
        lp.paragraph_format.space_before = Pt(0)
        lp.paragraph_format.space_after = Pt(0)
        r = lp.add_run(label)
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor.from_string("475569")
        vp = vc.paragraphs[0]
        vp.paragraph_format.space_before = Pt(0)
        vp.paragraph_format.space_after = Pt(0)
        add_rich_text(vp, value, size=10.5 if label != "Disusun oleh" else 12,
                      color=DARK, bold=(label in ("Disusun oleh", "NIM")))

    add_spacer(doc, 28)
    add_par(doc, "PROGRAM STUDI TEKNOLOGI REKAYASA PERANGKAT LUNAK",
            size=10.5, color=NAVY, bold=True, align="C", space_after=2)
    add_par(doc, "POLITEKNIK NEGERI BANYUWANGI", size=12.5, color=NAVY,
            bold=True, align="C", space_after=2)
    add_par(doc, "2026", size=11, color=NAVY, bold=True, align="C", space_after=0)
