"""Doublons hors identifiants : deux lignes identiques à leur numéro près."""

from __future__ import annotations

import pandas as pd

from app.core.row_checks.findings import Finding, row_reference

MIN_COLUMNS = 3


def duplicates_without_identifiers(df: pd.DataFrame, identifiers: list[str]) -> list[Finding]:
    """Un numéro de ligne différent ne fait pas deux observations différentes."""
    content = df.drop(columns=[c for c in identifiers if c in df.columns])
    # Sur une ou deux colonnes, des valeurs répétées sont normales : pas des doublons de lignes.
    if content.empty or content.shape[1] < MIN_COLUMNS:
        return []
    repeated = content.duplicated(keep="first")
    count = int(repeated.sum())
    if count == 0:
        return []
    labels = df.index[repeated][:10]
    via_id = f" (en ignorant {', '.join(identifiers)})" if identifiers else ""
    return [Finding(
        code="duplicate_rows",
        level="attention",
        title=f"{count} ligne(s) en double{via_id}",
        detail=("Une observation répétée compte deux fois : elle gonfle l'effectif et peut se retrouver à la fois "
                "dans l'entraînement et dans le test."),
        columns=(),
        rows=tuple(row_reference(df, label) for label in labels),
        action="drop_duplicates",
        params={"ignore": list(identifiers)},
    )]
