"""
Rendu PDF (ReportLab) : mise en page d'article, texte en serif, tableaux à
trois filets, légendes numérotées, pied de page paginé.
Polices DejaVu (livrées avec matplotlib) : tous les signes β, −, ≤, η² passent.
"""

from __future__ import annotations

import io
import os
from xml.sax.saxutils import escape

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, Paragraph as P,
                                SimpleDocTemplate, Spacer, Table as T, TableStyle)

from app.core.report.model import Bullets, Figure, Paragraph, Report, Table

INK = colors.HexColor("#14161a")
MUTED = colors.HexColor("#5d6470")
HAIR = colors.HexColor("#d7d9de")
MARGIN = 2.2 * cm
WIDTH = A4[0] - 2 * MARGIN

_FONTS = {"Serif": "DejaVuSerif", "Serif-Bold": "DejaVuSerif-Bold", "Serif-Italic": "DejaVuSerif-Italic",
          "Sans": "DejaVuSans", "Sans-Bold": "DejaVuSans-Bold", "Sans-Italic": "DejaVuSans-Oblique"}


def _register_fonts() -> None:
    if "Serif" in pdfmetrics.getRegisteredFontNames():
        return
    folder = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
    for name, file in _FONTS.items():
        pdfmetrics.registerFont(TTFont(name, os.path.join(folder, f"{file}.ttf")))
    pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic", boldItalic="Serif-Bold")
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic", boldItalic="Sans-Bold")


def _styles() -> dict[str, ParagraphStyle]:
    s = {
        "title": ParagraphStyle("title", fontName="Serif-Bold", fontSize=21, leading=25, textColor=INK, spaceAfter=10),
        "h2": ParagraphStyle("h2", fontName="Serif-Bold", fontSize=13.5, leading=17, textColor=INK, spaceBefore=16, spaceAfter=6,
                             keepWithNext=1),
        "body": ParagraphStyle("body", fontName="Serif", fontSize=10, leading=14.6, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=6),
        "lead": ParagraphStyle("lead", fontName="Serif", fontSize=10.5, leading=15.2, textColor=INK, spaceAfter=3),
        "cap": ParagraphStyle("cap", fontName="Sans", fontSize=8.6, leading=11.5, textColor=INK, spaceBefore=8, spaceAfter=4),
        "note": ParagraphStyle("note", fontName="Sans", fontSize=7.8, leading=10.4, textColor=MUTED, spaceBefore=3, spaceAfter=8),
        "cell": ParagraphStyle("cell", fontName="Sans", fontSize=8.2, leading=10.2, textColor=INK),
        "cellr": ParagraphStyle("cellr", fontName="Sans", fontSize=8.2, leading=10.2, textColor=INK, alignment=TA_RIGHT),
        "meta_k": ParagraphStyle("mk", fontName="Sans", fontSize=7.6, leading=9.5, textColor=MUTED),
        "meta_v": ParagraphStyle("mv", fontName="Sans-Bold", fontSize=9.6, leading=12, textColor=INK),
        "small": ParagraphStyle("small", fontName="Sans", fontSize=8, leading=11, textColor=MUTED, spaceBefore=6),
        "kicker": ParagraphStyle("kicker", fontName="Sans-Bold", fontSize=8.4, leading=11, textColor=INK, spaceBefore=4, spaceAfter=4),
    }
    s["cellh"] = ParagraphStyle("cellh", parent=s["cell"], fontName="Sans-Bold")
    s["cellhr"] = ParagraphStyle("cellhr", parent=s["cellr"], fontName="Sans-Bold")
    return s


def _md(text: str) -> str:
    return escape(text or "")


def column_widths(block: Table, total: float) -> list[float]:
    """Largeurs proportionnelles au texte le plus long de chaque colonne (en-tête par mot)."""
    _register_fonts()
    need = []
    for i, header in enumerate(block.headers):
        cells = [pdfmetrics.stringWidth(str(r[i]), "Sans", 8.2) for r in block.rows if i < len(r)]
        head = max(pdfmetrics.stringWidth(w, "Sans-Bold", 8.2) for w in (header.split() or [""]))
        need.append(max(cells + [head, 18]) + 13)
    scale = total / sum(need)
    if scale < 1:  # trop large : on rogne d'abord les colonnes de texte, qui peuvent passer à la ligne
        text_cols = [i for i in block.left if i < len(need)]
        excess = sum(need) - total
        shrinkable = sum(need[i] for i in text_cols)
        if shrinkable > excess * 1.4:
            for i in text_cols:
                need[i] -= excess * need[i] / shrinkable
            return need
        return [w * scale for w in need]
    # Assez de place : la première colonne de texte prend le reste.
    first = block.left[0] if block.left else 0
    need[first] += total - sum(need)
    return need


class _Counter:
    def __init__(self):
        self.table = 0
        self.figure = 0


def _table(block: Table, st, counter: _Counter):
    counter.table += 1
    widths = column_widths(block, WIDTH)

    def cell(text, i, header=False, style=""):
        left = i in block.left
        base = st["cellh" if header else "cell"] if left else st["cellhr" if header else "cellr"]
        txt = _md(str(text))
        if "best" in style and not header:
            txt = f"<b>{txt}</b>"
        if "ref" in style and not header:
            txt = f"<font color='#5d6470'><i>{txt}</i></font>"
        return P(txt, base)

    data = [[cell(h, i, header=True) for i, h in enumerate(block.headers)]]
    for r, row in enumerate(block.rows):
        style = block.row_styles[r] if r < len(block.row_styles) else ""
        data.append([cell(v, i, style=style) for i, v in enumerate(row)])
    commands = [("LINEABOVE", (0, 0), (-1, 0), 1.1, INK), ("LINEBELOW", (0, 0), (-1, 0), 0.6, INK),
                ("LINEBELOW", (0, -1), (-1, -1), 1.1, INK), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
                ("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (-1, 0), (-1, -1), 0)]
    for r, style in enumerate(block.row_styles, start=1):
        if "sep" in style:
            commands.append(("LINEABOVE", (0, r), (-1, r), 0.4, HAIR))
    table = T(data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle(commands))
    parts = [P(f"<b>Tableau {counter.table}.</b> {_md(block.caption)}", st["cap"]), table]
    if block.note:
        parts.append(P(f"<i>Note.</i> {_md(block.note)}", st["note"]))
    return KeepTogether(parts) if len(block.rows) <= 18 else parts


def _figure(block: Figure, st, counter: _Counter):
    counter.figure += 1
    reader = ImageReader(io.BytesIO(block.png))
    w, h = reader.getSize()
    width = WIDTH * block.width
    height = width * h / w
    if height > 15 * cm:
        width, height = width * 15 * cm / height, 15 * cm
    img = Image(io.BytesIO(block.png), width=width, height=height, hAlign="LEFT")
    parts = [P(f"<b>Figure {counter.figure}.</b> {_md(block.caption)}", st["cap"]), img]
    if block.note:
        parts.append(P(f"<i>Note.</i> {_md(block.note)}", st["note"]))
    return KeepTogether(parts)


def _bullets(block: Bullets, st):
    items = [ListItem(P(_md(t), st["body"]), leftIndent=14) for t in block.items]
    return ListFlowable(items, bulletType="1" if block.ordered else "bullet", start="1" if block.ordered else None,
                        bulletFontName="Serif", bulletFontSize=9.5, leftIndent=14,
                        bulletFormat="%s." if block.ordered else None)


def _meta(report: Report, st):
    cells = [[P(_md(k), st["meta_k"]) for k, _ in report.meta], [P(_md(v), st["meta_v"]) for _, v in report.meta]]
    need = [max(len(v), len(k), 6) for k, v in report.meta]
    table = T(cells, colWidths=[WIDTH * n / sum(need) for n in need])
    table.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1.1, INK), ("LINEBELOW", (0, -1), (-1, -1), 0.6, INK),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, 0), 6),
                               ("BOTTOMPADDING", (0, -1), (-1, -1), 6)]))
    return table


def render_pdf(report: Report) -> bytes:
    _register_fonts()
    st = _styles()
    counter = _Counter()
    story = [P(_md(report.title), st["title"]), _meta(report, st), Spacer(1, 10)]
    if report.essentials:
        box = [P("L’essentiel", st["kicker"])] + [P(f"• {_md(t)}", st["lead"]) for t in report.essentials]
        frame = T([[box]], colWidths=[WIDTH])
        frame.setStyle(TableStyle([("LINEBEFORE", (0, 0), (0, -1), 1.6, INK), ("LEFTPADDING", (0, 0), (-1, -1), 12),
                                   ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
        story += [frame, Spacer(1, 6)]
    for number, section in enumerate(report.sections, start=1):
        annex = section.title == "Annexe"
        story.append(P(_md(section.title if annex else f"{number}  {section.title}"), st["h2"]))
        for block in section.blocks:
            if isinstance(block, Paragraph):
                story.append(P(_md(block.text), st["small"] if annex else st["body"]))
            elif isinstance(block, Table):
                part = _table(block, st, counter)
                story.extend(part if isinstance(part, list) else [part])
            elif isinstance(block, Figure):
                story.append(_figure(block, st, counter))
            elif isinstance(block, Bullets):
                story.append(_bullets(block, st))

    def page(canvas, doc):
        canvas.saveState()
        canvas.setFont("Sans", 7.6)
        canvas.setFillColor(MUTED)
        if doc.page > 1:
            canvas.drawString(MARGIN, A4[1] - 1.4 * cm, "OpenStats · Rapport d’analyse")
            canvas.drawRightString(A4[0] - MARGIN, A4[1] - 1.4 * cm, report.source)
            canvas.setStrokeColor(HAIR)
            canvas.line(MARGIN, A4[1] - 1.55 * cm, A4[0] - MARGIN, A4[1] - 1.55 * cm)
        canvas.drawString(MARGIN, 1.2 * cm, f"OpenStats · {report.source}")
        canvas.drawRightString(A4[0] - MARGIN, 1.2 * cm, f"{doc.page}")
        canvas.restoreState()

    buf = io.BytesIO()
    options = {}
    if report.filigrane:
        # PDF verrouillé : lecture et impression permises, modification interdite.
        import secrets
        from reportlab.lib.pdfencrypt import StandardEncryption
        options["encrypt"] = StandardEncryption(
            "", ownerPassword=secrets.token_hex(16), canPrint=1, canModify=0, canCopy=0, canAnnotate=0,
        )
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=2.1 * cm,
                            bottomMargin=2 * cm, title=report.title, author="OpenStats", subject=report.source,
                            **options)
    if report.filigrane:
        doc.build(story, onFirstPage=page, onLaterPages=page, canvasmaker=_canevas_filigrane(report.filigrane))
    else:
        doc.build(story, onFirstPage=page, onLaterPages=page)
    return buf.getvalue()


def _canevas_filigrane(texte: str):
    """Canevas qui pose le filigrane par-dessus le contenu, à la fin de chaque page."""
    from reportlab.pdfgen.canvas import Canvas

    class CanevasFiligrane(Canvas):
        def showPage(self):
            self.saveState()
            self.setFillColorRGB(0.85, 0.1, 0.1, alpha=0.16)
            largeur, hauteur = A4
            self.translate(largeur / 2, hauteur / 2)
            self.rotate(45)
            self.setFont("Sans", 54)
            self.drawCentredString(0, 30, "OpenStats")
            self.setFont("Sans", 26)
            self.drawCentredString(0, -20, texte)
            self.setFont("Sans", 14)
            for y in (-hauteur * 0.55, hauteur * 0.55):
                self.drawCentredString(0, y, f"{texte} · {texte}")
            self.restoreState()
            super().showPage()

    return CanevasFiligrane


