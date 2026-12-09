"""Tableau numérique de modélisation : cible encodée, lignes sans cible écartées."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _encode_target(target: pd.Series, problem: str) -> pd.Series:
    """Encode une cible déjà privée de ses valeurs manquantes."""
    if pd.api.types.is_numeric_dtype(target):
        return target
    if problem != "regression":
        return pd.Series(pd.Categorical(target).codes, index=target.index)
    from app.core.statistical_types import safe_convert_numeric
    converted, _ = safe_convert_numeric(target, col_name=target.name)
    return converted


def _model_frame(
    df: pd.DataFrame, features: list[str], target: str, problem: str,
    keep_missing: frozenset[str] = frozenset(),
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Tableau numérique pour la modélisation, avec le compte des lignes écartées.

    Les lignes sans cible sont retirées avant tout encodage : une cible
    manquante ne devient jamais une classe et n'est jamais imputée.
    `keep_missing` : colonnes dont les manquants seront imputés dans chaque pli.
    """
    with_target = df.loc[df[target].notna(), features + [target]]
    frame = with_target.copy()
    for col in features:
        if not pd.api.types.is_numeric_dtype(frame[col]):
            frame[col] = pd.Categorical(frame[col]).codes
    frame[target] = _encode_target(frame[target], problem)
    frame = frame.apply(pd.to_numeric, errors="coerce")
    frame = frame.replace([np.inf, -np.inf], np.nan)
    frame = frame.dropna(subset=[c for c in frame.columns if c not in keep_missing])
    dropped = {
        "without_target": int(len(df) - len(with_target)),
        "incomplete": int(len(with_target) - len(frame)),
    }
    return frame, dropped


def _dropped_notes(dropped: dict[str, int]) -> list[str]:
    notes = []
    if dropped["without_target"]:
        notes.append(f"{dropped['without_target']} ligne(s) sans valeur de cible écartée(s), jamais imputée(s).")
    if dropped["incomplete"]:
        notes.append(f"{dropped['incomplete']} ligne(s) incomplète(s) écartée(s) avant l'entraînement.")
    return notes
