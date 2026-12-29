"""Modèle de comptage : choix de la colonne d'exposition."""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.core.count_models import ajuster_modele_comptage


def test_l_exposition_peut_aussi_etre_une_covariable():
    """La colonne était prise deux fois et l'analyse plantait."""
    rng = np.random.default_rng(3)
    df = pd.DataFrame({"duree": rng.uniform(1, 5, 80), "age": rng.normal(40, 8, 80)})
    df["visites"] = rng.poisson(df["duree"])
    resultat = ajuster_modele_comptage(df, "visites", ["duree", "age"], exposure_col="duree")
    assert resultat["status"] == "success"
    refuse = ajuster_modele_comptage(df, "visites", ["age"], exposure_col="visites")
    assert refuse["status"] == "error" and "autre colonne" in refuse["error"]
