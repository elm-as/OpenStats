"""Contrôles par ligne et par modalité (module B1 de la feuille de route).

Désigne précisément ce qui cloche (la ligne 249, la modalité « MMMMM ») au
lieu de laisser les symptômes se répandre dans toutes les analyses.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from app.core.identifier_typing import identifier_columns
from app.core.row_checks.duplicates import duplicates_without_identifiers
from app.core.row_checks.findings import LEVELS, Finding
from app.core.row_checks.influence import correlation_shift
from app.core.row_checks.modalities import rare_modalities
from app.core.row_checks.scale_codes import zero_outside_scale
from app.core.row_checks.sentinels import sentinel_rows
from app.core.temporal_typing import is_temporal_series


def check_rows(df: pd.DataFrame) -> list[Finding]:
    """Tous les contrôles, du plus grave au moins grave."""
    identifiers = identifier_columns(df)
    usable = [c for c in df.columns if c not in identifiers and not is_temporal_series(df[c], str(c))]
    numeric = [c for c in usable if pd.api.types.is_numeric_dtype(df[c])]
    categorical = [c for c in usable if not pd.api.types.is_numeric_dtype(df[c])]
    findings = (sentinel_rows(df, numeric) + rare_modalities(df, categorical)
                + zero_outside_scale(df, numeric) + duplicates_without_identifiers(df, identifiers))
    return sorted(findings, key=lambda f: LEVELS.index(f.level))


def row_checks_report(df: pd.DataFrame) -> dict[str, Any]:
    """Constats et, pour les lignes sentinelles, ce qu'elles changent aux corrélations."""
    findings = check_rows(df)
    labels = [ref["index"] for f in findings if f.code == "sentinel_row" for ref in f.rows]
    return {
        "findings": [f.to_dict() for f in findings],
        "counts": {level: sum(1 for f in findings if f.level == level) for level in LEVELS},
        "influence": correlation_shift(df, labels) if labels else None,
    }


__all__ = ["Finding", "check_rows", "row_checks_report"]
