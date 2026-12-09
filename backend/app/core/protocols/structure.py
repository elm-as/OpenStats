"""Structure des lignes : groupes répétés (un client, une agence) et ordre du temps.

Une validation aléatoire suppose des lignes indépendantes. Quand plusieurs
lignes viennent du même groupe, ou quand l'ordre du temps compte, elle met
dans l'entraînement des voisins quasi identiques des lignes de test, et le
score devient optimiste.
"""

from __future__ import annotations

import re

import pandas as pd

_GROUP_NAME = re.compile(
    r"(^|_)(id|code|client|agence|magasin|boutique|patient|site|groupe|individu|entreprise|"
    r"compte|foyer|menage|ménage|ecole|école|hopital|hôpital)(_|$)",
    re.IGNORECASE,
)
MIN_REPEAT = 2.0
MAX_GROUP_SHARE = 0.5


def group_column(df: pd.DataFrame, target: str, declared: str | None = None) -> str | None:
    """Colonne de groupe : déclarée, sinon l'unité la plus fine dont les valeurs se répètent.

    Une région ou un pays sont des attributs, pas des unités d'observation :
    les exclure évite de tester la généralisation à une région inconnue.
    """
    if declared and declared in df.columns and declared != target:
        return declared
    best, best_groups = None, 0
    for col in df.columns:
        if col == target or not _GROUP_NAME.search(str(col)):
            continue
        values = df[col].dropna()
        n_groups = values.nunique()
        if n_groups < 5 or n_groups > MAX_GROUP_SHARE * len(values):
            continue
        if len(values) / n_groups >= MIN_REPEAT and n_groups > best_groups:
            best, best_groups = col, n_groups
    return best


def time_column(df: pd.DataFrame, target: str) -> str | None:
    """Première colonne qui ordonne les lignes dans le temps (date, même écrite en texte)."""
    from app.core.temporal_typing import is_temporal_series

    for col in df.columns:
        if col != target and (pd.api.types.is_datetime64_any_dtype(df[col]) or is_temporal_series(df[col], str(col))):
            return col
    return None


def time_order(series: pd.Series) -> pd.Series:
    """Rang chronologique d'une colonne de dates, numérique ou textuelle."""
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(float)
    parsed = series if pd.api.types.is_datetime64_any_dtype(series) else pd.to_datetime(series, errors="coerce")
    return parsed.rank(method="first")
