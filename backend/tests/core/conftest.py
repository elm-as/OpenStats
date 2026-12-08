"""Jeux synthétiques partagés par les tests de non-régression de l'audit."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def churn() -> pd.DataFrame:
    """Départ rare (environ 20 %) expliqué par la satisfaction, avec un segment qualitatif."""
    rng = np.random.default_rng(2)
    n = 600
    satisfaction = rng.normal(0, 1, n)
    segment = rng.choice(["jeune", "standard", "senior"], n)
    logit = -1.6 - 1.2 * satisfaction + np.where(segment == "senior", 0.6, 0.0)
    return pd.DataFrame({
        "satisfaction": satisfaction,
        "revenu": rng.lognormal(10, 0.4, n),
        "segment": segment,
        "churn": (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int),
    })
