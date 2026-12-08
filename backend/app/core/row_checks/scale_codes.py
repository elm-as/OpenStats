"""Zéro hors échelle : sur une note de 1 à 5, le 0 code souvent « non concerné ».

Compté comme une note, il tire la moyenne vers le bas et crée une fausse
modalité très insatisfaite. OpenStats ne tranche pas : il pose la question,
une seule fois pour toutes les colonnes concernées.
"""

from __future__ import annotations

import pandas as pd

from app.core.row_checks.findings import Finding
from app.core.row_checks.sentinels import sentinel_cells

# Échelles de Likert (1 à 5, 1 à 7) : au-delà, 0 est souvent une vraie valeur (ancienneté, NPS 0-10).
MAX_SCALE = 7
MIN_LEVELS = 3
MIN_ROWS = 100


def _zero_count(series: pd.Series) -> tuple[int, int]:
    """(nombre de zéros, note maximale) si la colonne est une échelle 1..K avec des 0 à part, sinon (0, 0)."""
    # Une ligne sentinelle (1e8) ne doit pas masquer l'échelle 0..5 du reste de la colonne.
    values = series[~sentinel_cells(series)].dropna()
    if len(values) < MIN_ROWS or values.nunique() > MAX_SCALE + 1 or not (values == values.round()).all():
        return 0, 0
    levels = sorted(int(v) for v in values.unique())
    positive = [v for v in levels if v > 0]
    if 0 not in levels or len(positive) < MIN_LEVELS or levels[0] < 0 or positive[-1] > MAX_SCALE:
        return 0, 0
    if positive != list(range(1, positive[-1] + 1)):
        return 0, 0
    return int((values == 0).sum()), positive[-1]


def zero_outside_scale(df: pd.DataFrame, numeric: list[str]) -> list[Finding]:
    """Un constat regroupant les colonnes de notes 1..K qui contiennent des 0."""
    hits = {col: _zero_count(df[col]) for col in numeric}
    hits = {col: found for col, found in hits.items() if found[0] > 0}
    if not hits:
        return []
    ordered = sorted(hits, key=lambda c: -hits[c][0])
    top = ", ".join(f"{c} ({hits[c][0]})" for c in ordered[:4])
    more = f" et {len(ordered) - 4} autre(s)" if len(ordered) > 4 else ""
    scale = max(found[1] for found in hits.values())
    return [Finding(
        code="zero_outside_scale",
        level="methodo",
        title=f"Zéros hors échelle dans {len(ordered)} colonne(s) de notes 1 à {scale}",
        detail=(f"{top}{more}. Le 0 est en dehors des notes : il code peut-être « non concerné ». "
                "S'il s'agit d'une absence de note, le déclarer manquant ; s'il s'agit d'une vraie note, "
                "ne rien changer."),
        columns=tuple(ordered),
        action="recode_missing",
        params={"values": [0], "counts": {c: hits[c][0] for c in ordered}},
    )]
