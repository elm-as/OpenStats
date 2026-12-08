"""
Projection non linéaire 2D (t-SNE) et groupes par densité (DBSCAN).

Appelé par le nœud canvas `manifold` et par l'auto-pipeline.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler

from app.core.analysis_scope import variables_analysables
from app.core.density_clustering import run_dbscan

_MAX_ROWS = 500
_MAX_POINTS = 300


def _sample(df: pd.DataFrame) -> pd.DataFrame:
    sub = df.dropna()
    if len(sub) > _MAX_ROWS:
        return sub.sample(n=_MAX_ROWS, random_state=42)
    return sub.copy()


def run_manifold_projection(df: pd.DataFrame) -> dict[str, Any]:
    """t-SNE 2D sur les variables analysables, DBSCAN sur les données standardisées."""
    analysables = variables_analysables(df)
    num_cols = analysables.columns.tolist()
    if len(num_cols) < 2:
        return {"status": "error", "message": "Au moins 2 variables numériques requises pour la projection"}

    sub = _sample(analysables)
    scaled = StandardScaler().fit_transform(sub)
    perplexity = min(30, max(5, len(sub) - 1))
    coords = TSNE(n_components=2, perplexity=perplexity, random_state=42).fit_transform(scaled)
    density = run_dbscan(scaled)
    labels = density["labels"]

    points = [
        {"x": round(float(x), 4), "y": round(float(y), 4), "cluster": int(label)}
        for (x, y), label in zip(coords, labels)
    ]
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    n_noise = int(np.sum(labels == -1))
    return {
        "status": "success",
        "message": (f"Projection t-SNE 2D effectuée sur {len(sub)} obs "
                    f"({n_clusters} clusters DBSCAN, {n_noise} bruit)"),
        "method": "t-SNE + DBSCAN Density Clustering",
        "n_observations": len(sub),
        "n_features": len(num_cols),
        "n_clusters": n_clusters,
        "n_noise_points": n_noise,
        "dbscan_eps": density["eps"],
        "warnings": density["warnings"],
        "points": points[:_MAX_POINTS],
    }
