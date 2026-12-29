"""Chaque analyse du Flux existe aussi dans Analyser, et ses réglages y aboutissent."""

import pytest

from app.api.v1.canvas.nodes import NODE_EXECUTORS

# Blocs de données ou de sortie : dans l'application, ce sont les modules
# Données, Rapport et l'assistant, pas des analyses.
HORS_ANALYSE = {
    "dataset", "sql", "python", "typing", "cleaning", "transform", "computeVariable", "output", "ai",
}
# Même analyse sous un autre nom dans Analyser.
EQUIVALENT = {
    "descriptiveNumeric": "descriptive_numeric", "descriptiveCategorical": "descriptive_categorical",
    "correlation": "correlation_pearson", "testCompareMeans": "test_compare_means",
    "testCorrelation": "test_correlation", "testIndependence": "test_independence",
    "testStationarity": "test_stationarity", "regression": "modeling_regression",
    "classification": "modeling_classification", "multivariateTimeseries": "timeseries_multivariate",
    "visualization": "chart_builder", "extension": "user_extension",
}


@pytest.fixture
def analyses(client):
    entetes = {"X-Client-Id": "parite01"}
    jeu = client.post("/api/v1/exemples/clients", headers=entetes).get_json()["dataset_id"]
    corps = client.get(f"/api/v1/datasets/{jeu}/capabilities", headers=entetes).get_json()
    return jeu, entetes, {a["key"]: a for a in corps["analyses"]}


def test_aucune_analyse_du_flux_ne_manque_dans_analyser(analyses):
    _, _, dispo = analyses
    manquantes = {b for b in NODE_EXECUTORS if b not in HORS_ANALYSE and EQUIVALENT.get(b, b) not in dispo}
    assert not manquantes


@pytest.mark.parametrize("cle, reglages", [
    ("testAnova", {"groupCol": "segment", "valueCol": "revenu_annuel"}),
    ("insights", {}),
    ("causal", {"method": "did", "treatmentCol": "groupe_pilote", "timeCol": "periode_post", "outcomeCol": "valeur_client"}),
    ("causal", {"method": "iv2sls", "treatmentCol": "groupe_pilote", "instrumentCol": "distance_agence_km", "outcomeCol": "valeur_client"}),
    ("equivalenceTest", {"groupCol": "churn", "valueCol": "revenu_annuel", "margin": "500"}),
])
def test_les_reglages_ajoutes_donnent_un_resultat(client, analyses, cle, reglages):
    jeu, entetes, dispo = analyses
    assert set(reglages) <= {c["key"] for c in dispo[cle]["config_fields"]}
    rep = client.post(f"/api/v1/datasets/{jeu}/analysis/advanced", headers=entetes,
                      json={"analysis_key": cle, "params": reglages})
    assert rep.status_code == 200, rep.get_json()
    resultat = rep.get_json()["result"]
    assert resultat.get("status") != "error"
    if cle == "insights":
        assert resultat["count"] > 0
    if cle == "equivalenceTest":
        assert resultat["marge_equivalence"] == 500
