"""Section « Protocoles de validation » de l'étape de modélisation (B3)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

MAX_PROTOCOL_ROWS = 25000


def protocol_section(best_key: str, frame: pd.DataFrame, setup: dict[str, Any]) -> dict[str, Any]:
    """Compare les protocoles pour le meilleur modèle.

    setup : features, target, problem, metric, scoring, learned, groups et order (Series
    alignées sur `frame`, ou None), group_name, order_name.
    """
    from app.core.pipeline.models_spec import CATALOG_BY_KEY
    from app.core.protocols import compare_protocols, time_order, with_fold_corrections

    spec = CATALOG_BY_KEY[best_key]
    if len(frame) > MAX_PROTOCOL_ROWS:
        keep = np.sort(np.random.default_rng(0).choice(len(frame), MAX_PROTOCOL_ROWS, replace=False))
        frame = frame.iloc[keep]
    X, y = frame[setup["features"]], frame[setup["target"]]
    build_ctx = {"n_rows": len(X), "n_features": X.shape[1]}
    groups, order = setup.get("groups"), setup.get("order")
    if order is not None:
        order = time_order(order.loc[frame.index])
    result = compare_protocols(
        lambda: with_fold_corrections(spec.build(build_ctx), setup["learned"]), X, y,
        {"problem": setup["problem"], "scoring": setup["scoring"], "metric": setup["metric"],
         "groups": groups.loc[frame.index] if groups is not None else None, "group_name": setup.get("group_name"),
         "order": order, "order_name": setup.get("order_name")},
    )
    result["table"] = {
        "title": "Protocoles de validation",
        "columns": ["Protocole", setup["metric"], "Écart-type", "Ce qu'il teste"],
        "rows": [[p["label"], p.get("score", "—"), p.get("std", "—"), p["reason"]] for p in result["protocols"]],
    }
    return result
