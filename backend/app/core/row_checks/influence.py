"""Influence de quelques lignes : ce que leur retrait change aux corrélations."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

MAX_ROWS = 50_000


def correlation_shift(df: pd.DataFrame, labels: list) -> dict[str, Any] | None:
    """Plus grand écart de corrélation de Pearson entre le jeu complet et le jeu sans ces lignes."""
    numeric = df.select_dtypes(include=[np.number])
    numeric = numeric.loc[:, numeric.nunique() > 2]
    if numeric.shape[1] < 2:
        return None
    if len(numeric) > MAX_ROWS:
        keep = numeric.drop(index=labels, errors="ignore").sample(MAX_ROWS, random_state=0).index
        numeric = numeric.loc[list(keep) + [l for l in labels if l in numeric.index]]
    with_rows = numeric.corr()
    without = numeric.drop(index=labels, errors="ignore").corr()
    shift = (with_rows - without).abs()
    pair = shift.stack().idxmax()
    return {
        "rows": len(labels),
        "max_shift": round(float(shift.max().max()), 4),
        "pair": [str(pair[0]), str(pair[1])],
        "with_rows": round(float(with_rows.loc[pair]), 4),
        "without_rows": round(float(without.loc[pair]), 4),
    }
