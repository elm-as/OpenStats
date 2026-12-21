"""Rapport Word au format mémoire : police, interligne, sommaire, numéros en champs."""

from __future__ import annotations

import io

from docx import Document

from app.core.report.model import Paragraph, Report, Section, Table
from app.core.report.render_docx import render_docx


def _rapport():
    return Report(
        title="Mémoire", source="enquete.csv", meta=[("Lignes", "120")],
        essentials=["Le revenu explique la dépense."],
        sections=[Section("Résultats", [Paragraph("Texte."), Table("Moyennes", ["Variable", "Moyenne"], [["âge", "31,2"]])])],
    )


def _xml(blob: bytes) -> str:
    doc = Document(io.BytesIO(blob))
    return doc.element.xml + doc.sections[0].footer._element.xml


def test_memoire():
    blob = render_docx(_rapport(), memoire=True)
    doc = Document(io.BytesIO(blob))
    xml = _xml(blob)
    assert 'TOC \\o "1-3"' in xml and 'TOC \\h \\z \\c "Tableau"' in xml
    assert "SEQ Tableau" in xml and " PAGE " in xml
    corps = next(p for p in doc.paragraphs if p.text == "Texte.")
    assert corps.paragraph_format.line_spacing == 1.5
    assert corps.runs[0].font.name == "Times New Roman"
    assert abs(doc.sections[0].left_margin.cm - 2.5) < 0.01


def test_rapport_normal_inchange():
    doc = Document(io.BytesIO(render_docx(_rapport())))
    assert not any(p.text == "Sommaire" for p in doc.paragraphs)
    corps = next(p for p in doc.paragraphs if p.text == "Texte.")
    assert corps.paragraph_format.line_spacing == 1.15
