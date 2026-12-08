"""Contrat d'information : ce que l'on sait au moment de la décision.

Une variable connue après l'événement à prédire (la durée observée jusqu'au
départ d'un client, le motif de résiliation) donne un score excellent et un
modèle inutilisable : au moment de décider, elle n'existe pas encore. Le
contrat dit, pour chaque variable, si elle est connue avant ou après.

L'utilisateur déclare ; à défaut, OpenStats suggère à partir du nom et d'un
score à lui seul trop beau, et le dit.
"""

from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

BEFORE, AFTER = "avant", "apres"
# Mots qui désignent une mesure prise à l'issue de la période : « observée »
# (durée observée jusqu'à l'événement), résiliation, clôture, statut final.
_AFTER_NAME = re.compile(r"observ|resili|résili|clotur|clôtur|final|apres_evenement|after_event", re.IGNORECASE)
TOO_GOOD_AUC = 0.97
MIN_ROWS = 50


def _single_variable_auc(feature: pd.Series, target: pd.Series) -> float | None:
    """AUC d'une variable numérique seule pour une cible binaire (orientation ignorée)."""
    pair = pd.DataFrame({"x": pd.to_numeric(feature, errors="coerce"), "y": target}).dropna()
    if len(pair) < MIN_ROWS or pair["y"].nunique() != 2 or pair["x"].nunique() < 2:
        return None
    positive = pair["y"] == sorted(pair["y"].unique(), key=str)[1]
    ranks = pair["x"].rank()
    n_pos, n_neg = int(positive.sum()), int((~positive).sum())
    auc = (ranks[positive].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)
    return float(max(auc, 1 - auc))


def suggest_after_event(df: pd.DataFrame, target: str) -> dict[str, str]:
    """Variables probablement connues après l'événement, avec la raison."""
    suggestions: dict[str, str] = {}
    for col in df.columns:
        if col == target:
            continue
        if _AFTER_NAME.search(str(col)):
            suggestions[col] = "nom évoquant une mesure prise après l'événement"
            continue
        if target in df and df[target].nunique(dropna=True) == 2 and pd.api.types.is_numeric_dtype(df[col]):
            auc = _single_variable_auc(df[col], df[target])
            if auc is not None and auc >= TOO_GOOD_AUC:
                suggestions[col] = f"prédit à elle seule la cible (AUC {auc:.2f}) : trop beau pour une information préalable"
    return suggestions


def resolve_contract(df: pd.DataFrame, target: str, declared: dict[str, str] | None) -> list[dict[str, Any]]:
    """Variables à écarter de la modélisation, avec leur source (déclarée ou suggérée).

    Une déclaration « avant » de l'utilisateur l'emporte toujours sur la suggestion.
    """
    declared = declared or {}
    excluded = [{"column": col, "source": "declaree", "reason": "déclarée connue après l'événement"}
                for col, timing in declared.items() if timing == AFTER and col in df.columns and col != target]
    known = {item["column"] for item in excluded}
    for col, reason in suggest_after_event(df, target).items():
        if col not in known and declared.get(col) != BEFORE:
            excluded.append({"column": col, "source": "suggeree", "reason": reason})
    return excluded


def apply_contract(df: pd.DataFrame, target: str, declared: dict[str, str] | None) -> tuple[pd.DataFrame, list[dict]]:
    """Retire les variables connues après l'événement ; renvoie la table et la liste écartée."""
    excluded = resolve_contract(df, target, declared)
    return df.drop(columns=[item["column"] for item in excluded]), excluded


def clean_declarations(columns: list[str], declared: dict[str, Any]) -> dict[str, str]:
    """Ne garde que les déclarations valides sur des colonnes existantes."""
    valid = set(columns)
    return {str(c): t for c, t in (declared or {}).items() if c in valid and t in (BEFORE, AFTER)}


__all__ = ["AFTER", "BEFORE", "apply_contract", "clean_declarations", "resolve_contract", "suggest_after_event"]
