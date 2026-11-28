"""
Style and OOXML formatting helpers matching the KL University Cluster A
approved reference report layout (C2R-122 style specification):
- Real Word built-in Heading 1, Heading 2, Heading 3, Caption styles
- Live SEQ fields for Figure/Table captions and PAGEREF + Bookmark fields for TOC/LOF/LOT
- Zero yellow highlighting in final outputs
"""
from __future__ import annotations

import re
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Mm, Pt, RGBColor

NAVY = RGBColor(0x17, 0x36, 0x5D)
SEC_BLUE = RGBColor(0x2F, 0x75, 0xB5)
HDR_GRAY = RGBColor(0x5B, 0x65, 0x73)
BLACK = RGBColor(0x00, 0x00, 0x00)

TBL_HDR_FILL = "DCE6F1"
BOX_FILL = "EDF2F8"
TBL_BORDER_HEX = "9AB2D4"
BOX_BORDER_HEX = "2F75B5"

# Printable width: A4 (210mm) - left (38mm) - right (24mm) = 148mm
CONTENT_WIDTH_MM = 148.0

_BM_COUNTER = 0


def reset_bookmark_counter() -> None:
    global _BM_COUNTER
    _BM_COUNTER = 0


def _next_bm_id() -> str:
    global _BM_COUNTER
    _BM_COUNTER += 1
    return str(_BM_COUNTER)


def wrap_paragraph_with_bookmark(paragraph, bm_name: str) -> None:
    """Wrap all runs inside a paragraph with Word bookmarkStart / bookmarkEnd."""
    bm_id = _next_bm_id()
    p_elm = paragraph._p
    bm_start = OxmlElement("w:bookmarkStart")
    bm_start.set(qn("w:id"), bm_id)
    bm_start.set(qn("w:name"), bm_name)

    bm_end = OxmlElement("w:bookmarkEnd")
    bm_end.set(qn("w:id"), bm_id)

    pPr = p_elm.find(qn("w:pPr"))
    if pPr is not None:
        pPr.addnext(bm_start)
    else:
        p_elm.insert(0, bm_start)
    p_elm.append(bm_end)


def append_complex_field(
    paragraph,
    instr_text: str,
    cached_text: str = "",
    font_name: str = "Times New Roman",
    size_pt: float = 12,
    bold: bool = False,
    color: RGBColor = BLACK,
) -> None:
    """Append a native Word complex field (e.g., PAGE, SEQ, PAGEREF) with cached display value."""
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin = paragraph.add_run()
    r_begin._r.append(fld_begin)

    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instr_text.strip()} "
    r_instr = paragraph.add_run()
    r_instr._r.append(instr)

    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep = paragraph.add_run()
    r_sep._r.append(fld_sep)

    r_val = paragraph.add_run(cached_text)
    r_val.font.name = font_name
    r_val.font.size = Pt(size_pt)
    r_val.font.bold = bold
    r_val.font.color.rgb = color

    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end = paragraph.add_run()
    r_end._r.append(fld_end)


def _configure_style(style, font_name: str, size_pt: float, bold: bool, color: RGBColor,
                     align=None, line_spacing: float = 1.15, space_before: float = 0, space_after: float = 6,
                     keep_with_next: bool = False, page_break_before: bool = False) -> None:
    style.font.name = font_name
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    style.font.italic = False
    style.font.color.rgb = color
    rPr = style._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)
    pf = style.paragraph_format
    if align is not None:
        pf.alignment = align
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.keep_with_next = keep_with_next
    pf.page_break_before = page_break_before


def setup_page_and_styles(doc: Document) -> None:
    """Configure A4 page, exact C2R-122 margins, built-in Word styles, and header/footer."""
    reset_bookmark_counter()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.left_margin = Mm(38)
    sec.right_margin = Mm(24)
    sec.top_margin = Mm(25)
    sec.bottom_margin = Mm(25)
    sec.header_distance = Mm(12)
    sec.footer_distance = Mm(12)
    sec.different_first_page_header_footer = True

    _configure_style(
        doc.styles["Normal"],
        font_name="Times New Roman",
        size_pt=12,
        bold=False,
        color=BLACK,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        line_spacing=1.5,
        space_before=0,
        space_after=6,
    )
    _configure_style(
        doc.styles["Heading 1"],
        font_name="Times New Roman",
        size_pt=16,
        bold=True,
        color=NAVY,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.2,
        space_before=0,
        space_after=12,
        keep_with_next=True,
        page_break_before=True,
    )
    _configure_style(
        doc.styles["Heading 2"],
        font_name="Times New Roman",
        size_pt=14,
        bold=True,
        color=SEC_BLUE,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.15,
        space_before=10,
        space_after=4,
        keep_with_next=True,
    )
    _configure_style(
        doc.styles["Heading 3"],
        font_name="Times New Roman",
        size_pt=12,
        bold=True,
        color=BLACK,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.15,
        space_before=8,
        space_after=3,
        keep_with_next=True,
    )
    if "Caption" in doc.styles:
        _configure_style(
            doc.styles["Caption"],
            font_name="Times New Roman",
            size_pt=11,
            bold=False,
            color=BLACK,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            line_spacing=1.15,
            space_before=3,
            space_after=8,
        )

    # Header (pages 2+): small-caps style grey Cambria 8pt matching reference
    hdr = sec.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    hr = hp.add_run("KL UNIVERSITY  |  CAPSTONE FINAL REPORT  |  CLUSTER A - SOFTWARE SYSTEMS ENGINEERING")
    hr.font.name = "Cambria"
    hr.font.size = Pt(8)
    hr.font.bold = True
    hr.font.color.rgb = HDR_GRAY

    # Footer (pages 2+): right-aligned "Page N"
    ftr = sec.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    r_lbl = fp.add_run("Page ")
    r_lbl.font.name = "Cambria"
    r_lbl.font.size = Pt(8)
    r_lbl.font.color.rgb = HDR_GRAY
    add_page_number_field(fp, font_name="Cambria", size_pt=9, color=HDR_GRAY)


def add_page_number_field(paragraph, font_name: str = "Cambria", size_pt: int = 9, color: RGBColor = HDR_GRAY) -> None:
    """Append a dynamic OOXML PAGE field to a paragraph."""
    append_complex_field(paragraph, "PAGE", cached_text="1", font_name=font_name, size_pt=size_pt, bold=False, color=color)


def add_rich_text(paragraph, text: str, font_name: str = "Times New Roman", size_pt: float = 12,
                  bold: bool = False, italic: bool = False, color: RGBColor = BLACK) -> None:
    """Add text to a paragraph supporting inline **bold** segments with zero yellow highlights."""
    subparts = re.split(r"(\*\*[^*]+\*\*)", text)
    for sp in subparts:
        if not sp:
            continue
        is_b = bold
        txt = sp
        if sp.startswith("**") and sp.endswith("**") and len(sp) > 4:
            is_b = True
            txt = sp[2:-2]
        r = paragraph.add_run(txt)
        r.font.name = font_name
        r.font.size = Pt(size_pt)
        r.font.bold = is_b
        r.font.italic = italic
        r.font.color.rgb = color


def add_body(doc: Document, text: str, space_after: float = 6.0) -> None:
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    add_rich_text(p, text, size_pt=12)


def add_runin_body(doc: Document, label: str, text: str, space_after: float = 6.0, line_spacing: float = 1.5) -> None:
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    r_lbl = p.add_run(label)
    r_lbl.font.name = "Times New Roman"
    r_lbl.font.size = Pt(12)
    r_lbl.font.bold = True
    r_lbl.font.color.rgb = BLACK
    add_rich_text(p, text, size_pt=12)


def add_bullet(doc: Document, text: str, lead_bold: str | None = None, space_after: float = 3.0) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if lead_bold:
        rb = p.add_run(lead_bold)
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
        rb.font.bold = True
        rb.font.color.rgb = BLACK
    add_rich_text(p, text, size_pt=12)


def add_front_title(
    doc: Document,
    title: str,
    uppercase: bool = True,
    page_break: bool = True,
    bookmark_name: str | None = None,
    use_heading_1: bool = False,
) -> None:
    p = doc.add_paragraph(style="Heading 1" if use_heading_1 else "Normal")
    p.paragraph_format.page_break_before = page_break
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title.upper() if uppercase else title)
    r.font.name = "Times New Roman"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = NAVY
    if bookmark_name:
        wrap_paragraph_with_bookmark(p, bookmark_name)


def add_chapter_title(doc: Document, chapter_num: int, title: str, bookmark_name: str | None = None) -> None:
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.page_break_before = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(f"CHAPTER {chapter_num}")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(16)
    r1.font.bold = True
    r1.font.color.rgb = NAVY
    r1.add_break()
    r2 = p.add_run(title.upper())
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(16)
    r2.font.bold = True
    r2.font.color.rgb = NAVY
    wrap_paragraph_with_bookmark(p, bookmark_name or f"_Toc_ch{chapter_num}")


def add_section_heading(doc: Document, sec_id: str, title: str, bookmark_name: str | None = None) -> None:
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"{sec_id} {title}")
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = SEC_BLUE
    wrap_paragraph_with_bookmark(p, bookmark_name or ("_Toc_" + sec_id.replace(".", "_")))


def add_sub_heading(doc: Document, title: str, navy: bool = False) -> None:
    p = doc.add_paragraph(style="Heading 3")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = NAVY if navy else BLACK


def set_cell_shading(cell, hex_color: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top_dxa: int = 70, bottom_dxa: int = 70, left_dxa: int = 90, right_dxa: int = 90) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top_dxa), ("bottom", bottom_dxa), ("left", left_dxa), ("right", right_dxa)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color_hex: str = TBL_BORDER_HEX, sz: str = "4") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def prevent_row_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_repeat_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def _add_caption_paragraph(
    doc: Document,
    label_prefix: str,
    seq_name: str | None,
    cached_num: str | None,
    body_text: str,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    bookmark_name: str | None = None,
) -> None:
    style_name = "Caption" if "Caption" in doc.styles else "Normal"
    cp = doc.add_paragraph(style=style_name)
    cp.alignment = align
    cp.paragraph_format.line_spacing = 1.15
    cp.paragraph_format.space_before = Pt(3)
    cp.paragraph_format.space_after = Pt(8)

    r1 = cp.add_run(f"{label_prefix} ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.font.bold = False
    r1.font.italic = False
    r1.font.color.rgb = BLACK

    if seq_name and cached_num is not None:
        append_complex_field(cp, f"SEQ {seq_name} \\* ARABIC", cached_text=cached_num, font_name="Times New Roman", size_pt=11, bold=False, color=BLACK)
        r_dot = cp.add_run(f". {body_text}")
    else:
        r_dot = cp.add_run(f"{cached_num}. {body_text}" if cached_num else body_text)
    r_dot.font.name = "Times New Roman"
    r_dot.font.size = Pt(11)
    r_dot.font.bold = False
    r_dot.font.italic = False
    r_dot.font.color.rgb = BLACK

    if bookmark_name:
        wrap_paragraph_with_bookmark(cp, bookmark_name)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_mm: list[float],
    caption: str | None = None,
    font_pt: float = 9.0,
    bookmark_name: str | None = None,
    seq_table: bool = True,
    table_label_override: str | None = None,
) -> None:
    """
    Create a table matching C2R-122 style:
    - pale-blue header row (#DCE6F1), NAVY bold 9.5pt centered text, repeats on page breaks
    - single spacing, Times New Roman 9pt, centered text, thin light-blue borders (#9AB2D4)
    - rows never split across pages
    - optional Word Caption + SEQ Table field placed BELOW the table
    """
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, TBL_BORDER_HEX, "4")

    # Header row
    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Mm(col_widths_mm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, TBL_HDR_FILL)
        set_cell_margins(cell, top_dxa=75, bottom_dxa=75, left_dxa=80, right_dxa=80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        add_rich_text(p, h_text, size_pt=9.5, bold=True, color=NAVY)

    # Data rows
    for i, r_data in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        is_last = (i == len(rows) - 1)
        for j, val in enumerate(r_data):
            cell = row.cells[j]
            cell.width = Mm(col_widths_mm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top_dxa=65, bottom_dxa=65, left_dxa=80, right_dxa=80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.08
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            if is_last and (caption or table_label_override):
                p.paragraph_format.keep_with_next = True
            add_rich_text(p, str(val), size_pt=font_pt, bold=False, color=BLACK)

    if caption:
        m = re.match(r"^Table\s+(\d+)\.\s*(.+)$", caption)
        if seq_table and m:
            _add_caption_paragraph(
                doc,
                label_prefix="Table",
                seq_name="Table",
                cached_num=m.group(1),
                body_text=m.group(2),
                align=WD_ALIGN_PARAGRAPH.LEFT,
                bookmark_name=bookmark_name or f"_Tbl_tbl{m.group(1)}",
            )
        else:
            _add_caption_paragraph(
                doc,
                label_prefix="Table",
                seq_name=None,
                cached_num=None,
                body_text=caption.replace("Table ", "", 1) if caption.startswith("Table ") else caption,
                align=WD_ALIGN_PARAGRAPH.LEFT,
                bookmark_name=bookmark_name,
            )
    elif table_label_override:
        lbl_body = table_label_override[6:] if table_label_override.startswith("Table ") else table_label_override
        _add_caption_paragraph(
            doc,
            label_prefix="Table",
            seq_name=None,
            cached_num=None,
            body_text=lbl_body,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            bookmark_name=bookmark_name,
        )
    else:
        sp = doc.add_paragraph(style="Normal")
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(4)
        sp.paragraph_format.line_spacing = 1.0


def add_figure(
    doc: Document,
    img_path: Path,
    caption: str,
    width_mm: float = 142.0,
    max_height_mm: float = 165.0,
    bookmark_name: str | None = None,
) -> None:
    """Insert a centred figure with Word Caption + SEQ Figure field below."""
    from PIL import Image
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    aspect = h_px / w_px
    w_mm = width_mm
    h_mm = w_mm * aspect
    if h_mm > max_height_mm:
        h_mm = max_height_mm
        w_mm = h_mm / aspect

    ip = doc.add_paragraph(style="Normal")
    ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ip.paragraph_format.line_spacing = 1.0
    ip.paragraph_format.space_before = Pt(6)
    ip.paragraph_format.space_after = Pt(3)
    ip.paragraph_format.keep_with_next = True
    run = ip.add_run()
    run.add_picture(str(img_path), width=Mm(w_mm), height=Mm(h_mm))

    m = re.match(r"^Figure\s+(\d+)\.\s*(.+)$", caption)
    if m:
        _add_caption_paragraph(
            doc,
            label_prefix="Figure",
            seq_name="Figure",
            cached_num=m.group(1),
            body_text=m.group(2),
            align=WD_ALIGN_PARAGRAPH.CENTER,
            bookmark_name=bookmark_name or f"_Fig_fig{m.group(1)}",
        )
    else:
        _add_caption_paragraph(
            doc,
            label_prefix="Figure",
            seq_name=None,
            cached_num=None,
            body_text=caption.replace("Figure ", "", 1) if caption.startswith("Figure ") else caption,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            bookmark_name=bookmark_name,
        )


def add_toc_entry(
    doc: Document,
    label: str,
    page_num: str,
    indent_mm: float = 0.0,
    bold: bool = False,
    size_pt: float = 11.0,
    space_after: float = 3.5,
    color: RGBColor = BLACK,
    bookmark_ref: str | None = None,
) -> None:
    """Add a dotted-leader TOC / LOF / LOT entry with right-aligned live PAGEREF page number."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.18
    p.paragraph_format.left_indent = Mm(indent_mm)
    p.paragraph_format.right_indent = Mm(10)
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.tab_stops.add_tab_stop(Mm(CONTENT_WIDTH_MM), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

    clean_label = " ".join(label.split())
    r1 = p.add_run(clean_label + "\t")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(size_pt)
    r1.font.bold = bold
    r1.font.color.rgb = color

    if bookmark_ref:
        append_complex_field(p, f"PAGEREF {bookmark_ref} \\h", cached_text=page_num, font_name="Times New Roman", size_pt=size_pt, bold=bold, color=color)
    else:
        r2 = p.add_run(page_num)
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(size_pt)
        r2.font.bold = bold
        r2.font.color.rgb = color


def add_boxed_callout(doc: Document, lines: list[tuple[str, str]], left_accent_only: bool = True) -> None:
    """Create the Project at a Glance structured visual callout box."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.rows[0].cells[0]
    cell.width = Mm(CONTENT_WIDTH_MM)
    set_cell_shading(cell, BOX_FILL)
    set_cell_margins(cell, top_dxa=140, bottom_dxa=140, left_dxa=180, right_dxa=140)
    prevent_row_split(tbl.rows[0])

    tblPr = tbl._tbl.tblPr
    if left_accent_only:
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="none"/>'
            f'<w:bottom w:val="none"/>'
            f'<w:right w:val="none"/>'
            f'<w:left w:val="single" w:sz="18" w:space="0" w:color="{BOX_BORDER_HEX}"/>'
            f'</w:tblBorders>'
        )
    else:
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{TBL_BORDER_HEX}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{TBL_BORDER_HEX}"/>'
            f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{TBL_BORDER_HEX}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{TBL_BORDER_HEX}"/>'
            f'</w:tblBorders>'
        )
    tblPr.append(borders)

    for idx, (label, text) in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6 if idx < len(lines) - 1 else 0)
        r_l = p.add_run(f"{label} \u2192 ")
        r_l.font.name = "Times New Roman"
        r_l.font.size = Pt(11)
        r_l.font.bold = True
        r_l.font.color.rgb = NAVY
        add_rich_text(p, text, size_pt=11)


def scrub_doc_metadata(doc: Document) -> None:
    """Clear all personal metadata fields in DOCX core properties."""
    cp = doc.core_properties
    cp.author = ""
    cp.last_modified_by = ""
    cp.comments = ""
    cp.category = ""
    cp.keywords = ""
    cp.subject = ""
    cp.title = ""
    cp.identifier = ""
