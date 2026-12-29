"""Transformer une colonne de texte donne un refus lisible, sans bloquer les autres."""

import pandas as pd

from app.core.transformations import apply_transforms_to_df


def test_une_colonne_de_texte_est_refusee_en_clair():
    df = pd.DataFrame({"revenu": [10.0, 100.0, 1000.0], "segment": ["Jeune", "Senior", "Jeune"]})
    demandes = [{"column": c, "transform": "log", "params": {}} for c in ("segment", "revenu")]

    resultat, journal = apply_transforms_to_df(df, demandes)

    refus, reussite = journal
    assert refus["success"] is False
    assert "texte" in refus["error"] and "JeuneSenior" not in refus["error"]
    assert reussite["success"] is True
    assert "revenu_log" in resultat.columns and "segment_log" not in resultat.columns


def test_le_bloc_flux_compte_les_echecs_a_part(monkeypatch):
    from app.api.v1.canvas.nodes import preparation

    df = pd.DataFrame({"revenu": [10.0, 100.0], "segment": ["Jeune", "Senior"]})
    monkeypatch.setattr(preparation.dataset_manager, "get_df", lambda *a, **k: df)
    monkeypatch.setattr(preparation.dataset_manager, "ingerer_derive", lambda *a, **k: "derive01")

    rep = preparation.execute_transform(
        {"mode": "manual", "actions": "log", "columns": "revenu,segment,absente"}, "jeu00001",
    )

    assert rep["status"] == "success"
    assert rep["message"] == "1 transformation(s) appliquée(s), 2 en échec"
