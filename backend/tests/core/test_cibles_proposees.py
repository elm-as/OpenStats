"""Les cibles proposées dans Analyser sont celles que les modèles acceptent."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.api.v1.analysis.atelier_capabilities import build_atelier_capabilities
from app.core.modeling_preparation import prepare_data


def _jeu() -> pd.DataFrame:
    rng = np.random.default_rng(1)
    n = 120
    return pd.DataFrame({
        "date": pd.date_range("2024-01-01", periods=n).strftime("%Y-%m-%d"),
        "prix": rng.normal(100, 10, n), "surface": rng.normal(50, 5, n), "visites": rng.poisson(3, n),
    })


def test_seuls_les_comptages_et_pas_les_dates_sont_proposes():
    df = _jeu()
    nombres = ["prix", "surface", "visites"]
    entrees = {e["key"]: e for e in build_atelier_capabilities(nombres, ["date"], [*nombres, "date"], [], df)}
    assert entrees["countModel"]["config_fields"][0]["options"] == ["visites"]
    assert "date" not in entrees["explainability"]["config_fields"][0]["options"]
    sans = {e["key"]: e for e in build_atelier_capabilities(["prix", "surface"], ["date"], ["prix"], [], df)}
    assert not sans["countModel"]["available"]


def test_une_cible_a_trop_de_valeurs_est_refusee_avec_la_raison():
    with pytest.raises(ValueError, match="120 valeurs différentes"):
        prepare_data(_jeu(), "date")
