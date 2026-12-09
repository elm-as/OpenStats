"""Comparateur de protocoles appliqué au meilleur modèle de l'entraînement compétitif."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from app.core.protocols.structure import group_column, time_column, time_order

MAX_ROWS = 25000


def protocols_for_training(df: pd.DataFrame, data: dict[str, Any], results: dict[str, Any]) -> dict[str, Any] | None:
    """Réévalue le meilleur modèle (pipeline complet, prétraitement compris) selon chaque protocole."""
    from sklearn.base import clone

    from app.core.protocols import compare_protocols

    if results.get("best_model") is None:
        return None
    X = pd.concat([data["X_train"], data["X_test"]])
    y = pd.concat([data["y_train"], data["y_test"]])
    if len(X) > MAX_ROWS:
        X = X.iloc[np.sort(np.random.default_rng(0).choice(len(X), MAX_ROWS, replace=False))]
        y = y.loc[X.index]
    encoder = results.get("label_encoder")
    if encoder is not None:
        y = pd.Series(encoder.transform(y), index=y.index)
    target = str(y.name) if y.name is not None else ""
    group_name = group_column(df, target)
    order_name = (data.get("split_info") or {}).get("temporal_column") or time_column(df, target)
    regression = data["task_type"] == "regression"
    return compare_protocols(lambda: clone(results["best_model"]), X, y, {
        "problem": "regression" if regression else "classification",
        "scoring": "r2" if regression else "balanced_accuracy",
        "metric": "R²" if regression else "exactitude équilibrée",
        "groups": df.loc[X.index, group_name] if group_name else None, "group_name": group_name,
        "order": time_order(df.loc[X.index, order_name]) if order_name else None, "order_name": order_name,
    })
