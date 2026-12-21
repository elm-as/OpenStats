"""
Modèle de contenu d'un rapport, indépendant du format de sortie.

Un rapport est une suite de sections numérotées faites de blocs simples
(paragraphe, tableau, figure, liste). Les tableaux et figures portent une
légende sans numéro : le moteur de rendu numérote dans l'ordre d'apparition,
comme dans un article.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Union


@dataclass
class Paragraph:
    text: str


@dataclass
class Table:
    caption: str
    headers: list[str]
    rows: list[list[str]]
    note: str = ""
    # "ref" (ligne de référence, en italique), "best" (gras), "sep" (filet au-dessus)
    row_styles: list[str] = field(default_factory=list)
    # Colonnes alignées à gauche (les autres, numériques, à droite).
    left: tuple[int, ...] = (0,)


@dataclass
class Figure:
    caption: str
    png: bytes
    note: str = ""
    # Largeur relative à la colonne de texte (1.0 = pleine largeur).
    width: float = 1.0


@dataclass
class Bullets:
    items: list[str]
    ordered: bool = False


Block = Union[Paragraph, Table, Figure, Bullets]


@dataclass
class Section:
    title: str
    blocks: list[Block] = field(default_factory=list)


@dataclass
class Finding:
    """Constat chiffré pour « L'essentiel » ; priorité basse = plus important."""

    text: str
    priority: int = 5


@dataclass
class SectionResult:
    """Ce qu'apporte une analyse au rapport."""

    section: Section | None = None
    method: str = ""
    findings: list[Finding] = field(default_factory=list)
    limits: list[str] = field(default_factory=list)
    annex: list[Block] = field(default_factory=list)


@dataclass
class Report:
    title: str
    source: str
    meta: list[tuple[str, str]]
    essentials: list[str]
    sections: list[Section]
    software: str = ""
    # Texte en filigrane sur chaque page du PDF (formule gratuite).
    filigrane: str = ""
