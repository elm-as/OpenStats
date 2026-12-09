"""Corrections apprises dans chaque pli de la validation croisée.

Une médiane d'imputation, des bornes de winsorisation ou un lambda de Box-Cox
calculés sur toutes les lignes laissent fuir l'information du test vers
l'entraînement. Ici, chaque correction est apprise sur le pli d'entraînement
puis rejouée telle quelle sur le pli de test.

Les transformations du catalogue sont des fonctions monotones de la valeur,
dont seuls les paramètres dépendent des données : on les rejoue par
interpolation entre les valeurs apprises, ce qui reproduit aussi un
plafonnement aux bords (pente nulle au-delà des bornes de winsorisation).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

# Corrections qui touchent aux lignes ou aux colonnes, sans paramètre appris :
# appliquées une fois avant la validation, comme dans la boucle de correction.
STRUCTURAL = {"drop_rows", "recode_missing", "drop_duplicates", "drop_columns", "robust_se"}
# Transformations qui dépendent de l'ordre des lignes : non rejouables pli par pli.
ORDER_DEPENDENT = {"diff", "diff2", "seasonal_diff", "detrend"}


def kept_remedies(correction_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Remèdes appliqués et conservés par la boucle de correction, dans l'ordre."""
    return [a for it in correction_data.get("iterations", []) if it.get("kept", True)
            for a in it.get("applied", []) if a.get("ok")]


def split_remedies(remedies: list[dict[str, Any]]) -> tuple[list[dict], list[dict], list[dict]]:
    """(structurelles, à apprendre dans chaque pli, non rejouables)."""
    structural = [r for r in remedies if r["action"] in STRUCTURAL]
    unreplayable = [r for r in remedies if r["action"] in ORDER_DEPENDENT]
    learned = [r for r in remedies if r not in structural and r not in unreplayable]
    return structural, learned, unreplayable


def _monotone_map(raw: pd.Series, transformed: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    pairs = pd.DataFrame({"x": raw.to_numpy(dtype=float), "y": transformed.to_numpy(dtype=float)}).dropna()
    grouped = pairs.groupby("x")["y"].mean()
    return grouped.index.to_numpy(), grouped.to_numpy()


def _replay(values: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    """Interpolation avec prolongement linéaire au-delà des valeurs apprises (pente des bords)."""
    if len(xs) < 2:
        return np.full_like(values, ys[0] if len(ys) else np.nan, dtype=float)
    out = np.interp(values, xs, ys)
    low, high = values < xs[0], values > xs[-1]
    out[low] = ys[0] + (values[low] - xs[0]) * (ys[1] - ys[0]) / (xs[1] - xs[0])
    out[high] = ys[-1] + (values[high] - xs[-1]) * (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    return out


class FoldCorrections(BaseEstimator, TransformerMixin):
    """Rejoue sur le test les corrections apprises sur le pli d'entraînement."""

    def __init__(self, steps: list[dict[str, Any]] | None = None):
        self.steps = steps

    def fit(self, X: pd.DataFrame, y=None):
        from app.core.transformations_apply import apply_transform

        work = pd.DataFrame(X).copy()
        self.learned_: list[tuple[str, str, Any]] = []
        for step in self.steps or []:
            for col in [c for c in step["columns"] if c in work.columns]:
                if step["action"] == "impute":
                    fill = self._fill_value(work[col], step.get("params") or {})
                    work[col] = work[col].fillna(fill)
                    self.learned_.append(("impute", col, fill))
                    continue
                transformed, meta = apply_transform(work[col].astype(float), step["action"], step.get("params") or None)
                if meta.get("error"):
                    continue
                self.learned_.append(("map", col, _monotone_map(work[col], transformed)))
                work[col] = transformed.to_numpy()
        return self

    @staticmethod
    def _fill_value(series: pd.Series, params: dict[str, Any]) -> float:
        if params.get("strategy", "median") == "median" and pd.api.types.is_numeric_dtype(series):
            return float(series.median())
        mode = series.mode()
        return mode.iloc[0] if not mode.empty else 0.0

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        work = pd.DataFrame(X).copy()
        for kind, col, learned in self.learned_:
            if kind == "impute":
                work[col] = work[col].fillna(learned)
            else:
                work[col] = _replay(work[col].to_numpy(dtype=float), *learned)
        return work.replace([np.inf, -np.inf], np.nan).fillna(0.0)


def with_fold_corrections(estimator, learned: list[dict[str, Any]]):
    """Le modèle précédé des corrections, apprises dans chaque pli."""
    if not learned:
        return estimator
    from sklearn.pipeline import make_pipeline
    return make_pipeline(FoldCorrections(learned), estimator)
