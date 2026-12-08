"""DBSCAN avec un rayon choisi d'après les données.

Un rayon fixe (eps = 0,5) ne dit rien d'un jeu standardisé à 12 dimensions :
la distance typique entre voisins y dépasse 1, et tout devient bruit. On lit
le rayon sur la courbe des distances au k-ième voisin, à son coude.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.neighbors import NearestNeighbors

NOISE_WARNING_SHARE = 0.5


def knee_radius(X: np.ndarray, min_samples: int) -> float:
    """Rayon au coude de la courbe triée des distances au `min_samples`-ième voisin."""
    distances, _ = NearestNeighbors(n_neighbors=min_samples).fit(X).kneighbors(X)
    curve = np.sort(distances[:, -1])
    positions = np.linspace(0.0, 1.0, curve.size)
    span = curve[-1] - curve[0]
    if span <= 0:
        return float(curve[-1]) or 0.5
    # Coude : le point le plus éloigné, sous la corde, de la droite qui joint les extrémités.
    gap = positions - (curve - curve[0]) / span
    return float(curve[int(np.argmax(gap))])


def run_dbscan(X: np.ndarray) -> dict[str, Any]:
    """Groupes de densité, avec le rayon retenu et un avertissement si le bruit domine."""
    min_samples = max(5, 2 * X.shape[1])
    eps = knee_radius(X, min_samples)
    labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(X)
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    noise = int(np.sum(labels == -1))
    warnings = []
    if n_clusters == 0 or noise > NOISE_WARNING_SHARE * len(labels):
        warnings.append(f"{noise} points sur {len(labels)} classés bruit : "
                        "pas de structure de densité nette, préférer k-means ou un mélange gaussien")
    elif n_clusters == 1:
        warnings.append("Un seul groupe dense : les données ne se séparent pas par densité")
    return {"labels": labels, "eps": round(eps, 4), "min_samples": min_samples,
            "n_clusters": n_clusters, "noise_points": noise, "warnings": warnings}
