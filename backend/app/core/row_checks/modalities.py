"""Modalités isolées : codes de saisie (« MMMMM ») et catégories trop rares pour être estimées.

« MMMMM » dans une colonne Female / Male n'est pas une troisième catégorie,
c'est une saisie invalide. Gardée telle quelle, elle devient une indicatrice
à une seule ligne et une classe que le modèle ne peut pas apprendre.
"""

from __future__ import annotations

import re

import pandas as pd

from app.core.row_checks.findings import Finding, row_reference

MIN_ROWS = 200
MAX_CARDINALITY = 50
MAJOR_SHARE = 0.05
RARE_SHARE = 0.01
MAX_RARE_COUNT = 3
_REPEATED = re.compile(r"^(.)\1{2,}$")


def rare_modalities(df: pd.DataFrame, categorical: list[str]) -> list[Finding]:
    """Par colonne : les codes de saisie (à déclarer manquants), puis les catégories simplement rares."""
    findings = []
    for col in categorical:
        rare = _rare_values(df[col])
        if rare is None:
            continue
        typed = rare[[bool(_REPEATED.match(v)) for v in rare.index]]
        legit = rare.drop(typed.index)
        if not typed.empty:
            findings.append(_typed_finding(df, col, typed))
        if not legit.empty:
            findings.append(_rare_finding(col, legit))
    return findings


def _rare_values(series: pd.Series) -> pd.Series | None:
    counts = series.dropna().astype(str).value_counts()
    if counts.sum() < MIN_ROWS or not 2 <= len(counts) <= MAX_CARDINALITY:
        return None
    shares = counts / counts.sum()
    if (shares >= MAJOR_SHARE).sum() < 2:
        return None
    rare = counts[(counts <= MAX_RARE_COUNT) & (shares < RARE_SHARE)]
    return rare if not rare.empty else None


def _listed(rare: pd.Series) -> str:
    return ", ".join(f"« {v} » ({n})" for v, n in rare.items())


def _typed_finding(df: pd.DataFrame, col: str, typed: pd.Series) -> Finding:
    values = list(typed.index)
    labels = df.index[df[col].astype(str).isin(values)][:10]
    return Finding(
        code="rare_modality",
        level="attention",
        title=f"{col} : modalité(s) invalide(s) {_listed(typed)}",
        detail=("Lettre répétée portée par une ou deux lignes : code de saisie probable, pas une catégorie. "
                "Gardée, elle deviendrait une classe sans assez de lignes pour être estimée. "
                "Le nettoyage automatique la déclare manquante."),
        columns=(col,),
        rows=tuple(row_reference(df, label) for label in labels),
        action="recode_missing",
        params={"values": values},
    )


def _rare_finding(col: str, legit: pd.Series) -> Finding:
    return Finding(
        code="rare_category",
        level="methodo",
        title=f"{col} : catégorie(s) très rare(s) {_listed(legit)}",
        detail=("Trop peu de lignes pour estimer un effet propre. Si la catégorie est légitime, "
                "la regrouper avec une voisine avant de modéliser ; rien n'est modifié d'office."),
        columns=(col,),
        params={"values": list(legit.index)},
    )
