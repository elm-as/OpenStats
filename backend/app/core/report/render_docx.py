"""
Rendu Word (python-docx) : même structure que le PDF, styles natifs de Word
(Titre 1, Légende) pour que l'utilisateur puisse reprendre et éditer le
document, tableaux à trois filets, légendes numérotées.
"""

from __future__ import annotations

import io

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from app.core.report.model import Bullets, Figure, Paragraph, Report, Table

INK = RGBColor(0x14, 0x16, 0x1A)
MUTED = RGBColor(0x5D, 0x64, 0x70)
SERIF, SANS = "Cambria", "Calibri"
TEXT_WIDTH_CM = 16.6


def _font(run, name=SANS, size=9, bold=False, italic=False, color=INK):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def _border(cell, edge: str, size: int) -> None:
    """Filet horizontal d'une cellule (taille en huitièmes de point)."""
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    el = OxmlElement(f"w:{edge}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:color"), "14161A")
    borders.append(el)


def _no_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)


def _caption(doc, kind: str, number: int, text: str):
    p = doc.add_paragraph(style="Caption")
    _font(p.add_run(f"{kind} {number}. "), bold=True, size=9)
    _font(p.add_run(text), size=9)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True


def _note(doc, text: str):
    p = doc.add_paragraph()
    _font(p.add_run("Note. "), size=8, italic=True, color=MUTED)
    _font(p.add_run(text), size=8, color=MUTED)
    p.paragraph_format.space_after = Pt(8)


def _table(doc, block: Table, number: int):
    _caption(doc, "Tableau", number, block.caption)
    table = doc.add_table(rows=1 + len(block.rows), cols=len(block.headers))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    _no_borders(table)
    for r, values in enumerate([block.headers] + block.rows):
        style = block.row_styles[r - 1] if 0 < r <= len(block.row_styles) else ""
        for c, value in enumerate(values):
            cell = table.cell(r, c)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c in block.left else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_after = Pt(0)
            _font(p.add_run(str(value)), size=8.5, bold=(r == 0 or "best" in style),
                  italic="ref" in style, color=MUTED if "ref" in style else INK)
            if r == 0:
                _border(cell, "top", 12)
                _border(cell, "bottom", 6)
            if r == len(block.rows):
                _border(cell, "bottom", 12)
            if "sep" in style:
                _border(cell, "top", 4)
    if block.note:
        _note(doc, block.note)


def _figure(doc, block: Figure, number: int):
    _caption(doc, "Figure", number, block.caption)
    doc.add_picture(io.BytesIO(block.png), width=Cm(TEXT_WIDTH_CM * block.width))
    doc.paragraphs[-1].paragraph_format.keep_with_next = bool(block.note)
    if block.note:
        _note(doc, block.note)


def _body(doc, text: str, small: bool = False):
    p = doc.add_paragraph()
    _font(p.add_run(text), name=SANS if small else SERIF, size=8.5 if small else 10.5, color=MUTED if small else INK)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT if small else WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15


def render_docx(report: Report) -> bytes:
    doc = Document()
    for section in doc.sections:
        section.left_margin = section.right_margin = Cm(2.2)
        section.top_margin = section.bottom_margin = Cm(2.1)
        footer = section.footer.paragraphs[0]
        _font(footer.add_run(f"OpenStats · {report.source}"), size=8, color=MUTED)

    title = doc.add_heading(level=0)
    _font(title.add_run(report.title), name=SERIF, size=22, bold=True)
    meta = doc.add_table(rows=2, cols=len(report.meta))
    _no_borders(meta)
    for i, (key, value) in enumerate(report.meta):
        _font(meta.cell(0, i).paragraphs[0].add_run(key), size=8, color=MUTED)
        _font(meta.cell(1, i).paragraphs[0].add_run(value), size=10, bold=True)
        _border(meta.cell(0, i), "top", 12)
        _border(meta.cell(1, i), "bottom", 6)

    if report.essentials:
        head = doc.add_paragraph()
        head.paragraph_format.space_before = Pt(12)
        _font(head.add_run("L’essentiel"), size=9.5, bold=True)
        for text in report.essentials:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.4)
            p.paragraph_format.space_after = Pt(3)
            _font(p.add_run(f"— {text}"), name=SERIF, size=10.5)

    tables = figures = 0
    for number, section in enumerate(report.sections, start=1):
        annex = section.title == "Annexe"
        heading = doc.add_heading(level=1)
        _font(heading.add_run(section.title if annex else f"{number}  {section.title}"), name=SERIF, size=14, bold=True)
        for block in section.blocks:
            if isinstance(block, Paragraph):
                _body(doc, block.text, small=annex)
            elif isinstance(block, Table):
                tables += 1
                _table(doc, block, tables)
            elif isinstance(block, Figure):
                figures += 1
                _figure(doc, block, figures)
            elif isinstance(block, Bullets):
                style = "List Number" if block.ordered else "List Bullet"
                for item in block.items:
                    p = doc.add_paragraph(style=style)
                    _font(p.add_run(item), name=SERIF, size=10.5)

    doc.core_properties.title = report.title
    doc.core_properties.author = "OpenStats"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
