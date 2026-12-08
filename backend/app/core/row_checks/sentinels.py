"""Lignes sentinelles : des valeurs hors de toute échelle (1e8 sur une note de 0 à 5).

Un code de saisie comme 99999999 n'est pas une valeur extrême de la variable,
c'est une absence déguisée. Il fausse moyennes, corrélations et modèles : une
seule ligne suffit à fabriquer des dizaines de colinéarités et d'asymétries.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.core.row_checks.findings import Finding, row_reference

# Une valeur est sentinelle si elle dépasse cent fois l'amplitude du reste de la colonne,
# et si rien ne comble l'écart : une longue traîne continue (dépôts bancaires) n'en est pas une.
SCALE_FACTOR = 100.0
GAP_FACTOR = 10.0
MIN_VALUES = 20
MAX_SENTINEL_SHARE = 0.001


def sentinel_cells(series: pd.Series) -> pd.Series:
    """Masque des cellules sentinelles d'une colonne numérique."""
    values = series.dropna()
    if len(values) < MIN_VALUES or not pd.api.types.is_numeric_dtype(values):
        return pd.Series(False, index=series.index)
    bulk = values.abs().quantile(0.99)
    reference = max(float(bulk), 1.0)
    flagged = (series.abs() > SCALE_FACTOR * reference).fillna(False)
    if not flagged.any() or values.abs()[~flagged.loc[values.index]].max() > GAP_FACTOR * reference:
        return pd.Series(False, index=series.index)
    # Au-delà d'une poignée de lignes, ce n'est plus un code isolé mais la forme de la variable.
    if flagged.sum() > max(3, MAX_SENTINEL_SHARE * len(values)):
        return pd.Series(False, index=series.index)
    return flagged


def sentinel_rows(df: pd.DataFrame, numeric: list[str]) -> list[Finding]:
    """Une ligne par constat, avec les colonnes touchées et leurs valeurs."""
    if not numeric:
        return []
    mask = pd.DataFrame({col: sentinel_cells(df[col]) for col in numeric})
    hits = mask.sum(axis=1)
    findings = []
    for label in hits[hits > 0].sort_values(ascending=False).index:
        columns = [c for c in numeric if mask.at[label, c]]
        ref = row_reference(df, label)
        sample = ", ".join(f"{c} = {_compact(df.at[label, c])}" for c in columns[:3])
        findings.append(Finding(
            code="sentinel_row",
            level="critique" if len(columns) > 1 else "attention",
            title=f"Ligne {ref['line']} : valeurs hors d'échelle sur {len(columns)} colonne(s)",
            detail=(f"{sample}{f' (et {len(columns) - 3} autres)' if len(columns) > 3 else ''}. Ces valeurs dépassent cent fois l'amplitude "
                    f"du reste de la colonne, sans valeur intermédiaire : {_reading(df, label, columns)}. "
                    "Une seule ligne de ce type suffit à fausser moyennes, corrélations et modèles."),
            columns=tuple(columns),
            rows=(ref,),
            action="drop_rows",
            params={"rows": [ref["index"]]},
        ))
    return findings


def _looks_like_code(value) -> bool:
    """1e8, 1e11, 99999 : une valeur ronde ou faite de 9 trahit un code de saisie."""
    number = abs(float(value))
    if number <= 0:
        return False
    digits = f"{number:.0f}".rstrip("0")
    return digits in ("1", "") or set(digits) == {"9"}


def _reading(df: pd.DataFrame, label, columns: list[str]) -> str:
    if any(_looks_like_code(df.at[label, c]) for c in columns):
        return "code de saisie probable (valeur absente), pas une mesure"
    return "valeur réelle très atypique ou erreur de saisie, à vérifier"


def _compact(value) -> str:
    number = float(value)
    return f"{number:.0e}" if abs(number) >= 1e6 else f"{number:g}"
