"""Familles Modéliser, Économétrie et Simuler.

L'ordre compte : les routes de simulation lisent le `best_model` gardé en
mémoire par le dernier entraînement sur le même jeu. La classification est
donc entraînée avant la régression, qui reste le modèle actif pour Simuler.
"""

from __future__ import annotations

import pandas as pd

from scripts.audit_catalogue.appels import appeler_route
from scripts.audit_catalogue.cas import Cas
from scripts.audit_catalogue.raccourcis import avancee, noeud, route

VARIABLES_PANEL = ["effectif", "budget_marketing", "indice_concurrence"]
CIBLE_REGRESSION = "valeur_client"


def _cas_prediction(famille: str) -> Cas:
    """Prédiction sur la première ligne du jeu, cible retirée."""

    def lancer(contexte, jeu_id):
        chemin, _ = contexte.chemins["clients"]
        ligne = pd.read_csv(chemin, nrows=1).drop(columns=[CIBLE_REGRESSION]).iloc[0]
        caracteristiques = {cle: (valeur.item() if hasattr(valeur, "item") else valeur) for cle, valeur in ligne.items()}
        return appeler_route(contexte.client, "POST", f"/datasets/{jeu_id}/model/predict",
                             {"features": caracteristiques})

    return Cas(famille, "model/predict (une ligne)", "clients", lancer)


def cas_modeliser() -> list:
    """Entraînement compétitif, nœuds de modélisation, diagnostics, SHAP."""
    famille = "Modéliser"
    entrainer = "/datasets/{id}/model/train"
    return [
        route(famille, "model/train classification (churn)", "clients",
              ("POST", entrainer, {"target_column": "churn", "split_strategy": "auto"})),
        route(famille, "model/results (classification)", "clients", ("GET", "/datasets/{id}/model/results", None)),
        route(famille, "model/train régression (valeur_client)", "clients",
              ("POST", entrainer, {"target_column": CIBLE_REGRESSION, "split_strategy": "auto"})),
        route(famille, "model/results (régression)", "clients", ("GET", "/datasets/{id}/model/results", None)),
        route(famille, "model/feature-ranges", "clients", ("GET", "/datasets/{id}/model/feature-ranges", None)),
        _cas_prediction(famille),
        route(famille, "recommend-models", "clients",
              ("POST", "/datasets/{id}/recommend-models", {"target_column": CIBLE_REGRESSION})),
        noeud(famille, "nœud regression", "clients",
              ("regression", {"targetCol": CIBLE_REGRESSION, "models": "linear_regression,random_forest,lightgbm"})),
        noeud(famille, "nœud classification", "clients",
              ("classification", {"targetCol": "churn", "models": "logistic_regression,random_forest,lightgbm"})),
        noeud(famille, "nœud explainability (cible churn)", "clients", ("explainability", {"targetCol": "churn"})),
        noeud(famille, "nœud regressionDiagnostics", "clients",
              ("regressionDiagnostics", {"targetCol": CIBLE_REGRESSION,
                                         "featureCols": "revenu_annuel,score_credit,indice_satisfaction,heures_conseil_annuel"})),
        avancee(famille, "quantileRegression", "clients",
                ("quantileRegression", {"targetCol": CIBLE_REGRESSION, "featureCols": "revenu_annuel,score_credit",
                                        "quantiles": "10,50,90"})),
        noeud(famille, "nœud countModel (transactions)", "clients",
              ("countModel", {"targetCol": "nb_transactions_trimestre", "covariates": "age,revenu_annuel,nb_produits_detenus"})),
    ]


def cas_econometrie() -> list:
    """Panel, survie, inférence causale (DiD, 2SLS, PSM)."""
    famille = "Économétrie"
    panel = {"entity_col": "agence_id", "time_col": "periode", "target_col": "chiffre_affaires",
             "covariates": VARIABLES_PANEL}
    return [
        route(famille, "panel (REST)", "panel", ("POST", "/datasets/{id}/analysis/panel", panel)),
        avancee(famille, "panel (avancée)", "panel",
                ("panel", {"entityCol": "agence_id", "timeCol": "periode", "targetCol": "chiffre_affaires",
                           "covariates": ",".join(VARIABLES_PANEL)})),
        avancee(famille, "survival (KM + log-rank + Cox)", "clients",
                ("survival", {"durationCol": "duree_relation_observee", "eventCol": "churn", "groupCol": "segment"})),
        avancee(famille, "causal did (clients)", "clients",
                ("causal", {"method": "did", "outcomeCol": "depense_mensuelle", "treatmentCol": "groupe_pilote",
                            "timeCol": "periode_post"})),
        avancee(famille, "causal did (panel)", "panel",
                ("causal", {"method": "did", "outcomeCol": "chiffre_affaires", "treatmentCol": "groupe_traite",
                            "timeCol": "apres_lancement"})),
        avancee(famille, "causal iv (2SLS)", "clients",
                ("causal", {"method": "iv", "outcomeCol": "valeur_client", "treatmentCol": "heures_conseil_annuel",
                            "instrumentCol": "distance_agence_km"})),
        avancee(famille, "causal psm", "clients",
                ("causal", {"method": "psm", "outcomeCol": "depense_mensuelle", "treatmentCol": "groupe_pilote",
                            "covariates": "revenu_annuel,age,score_credit", "caliper": 0.05})),
    ]


def cas_simuler() -> list:
    """Scénarios et simulations sur le modèle de régression, désigné par sa cible."""
    famille = "Simuler"
    base = "/datasets/{id}"
    cas = [
        route(famille, "scenarios/presets", "clients", ("POST", base + "/scenarios/presets", {})),
        route(famille, "scenarios/create (+10 % revenu)", "clients",
              ("POST", base + "/scenarios/create",
               {"name": "revenu_plus_10", "modifications": {"revenu_annuel": {"shift": 0.10}}})),
        route(famille, "scenarios (liste)", "clients", ("GET", base + "/scenarios", None)),
        route(famille, "scenarios/run", "clients", ("POST", base + "/scenarios/run", {"target": CIBLE_REGRESSION})),
        route(famille, "scenarios/compare", "clients", ("POST", base + "/scenarios/compare", {"target": CIBLE_REGRESSION})),
        route(famille, "sensitivity", "clients", ("POST", base + "/sensitivity", {"target": CIBLE_REGRESSION, "n_points": 10, "range_pct": 0.3})),
        route(famille, "tornado", "clients", ("POST", base + "/tornado", {"target": CIBLE_REGRESSION, "sigma": 1.0})),
        route(famille, "partial-dependence", "clients",
              ("POST", base + "/partial-dependence", {"target": CIBLE_REGRESSION, "features": ["heures_conseil_annuel"], "n_points": 15})),
        route(famille, "monte-carlo", "clients",
              ("POST", base + "/monte-carlo", {"target": CIBLE_REGRESSION, "n_simulations": 500, "noise_type": "gaussian", "seed": 42})),
        route(famille, "stress-test", "clients", ("POST", base + "/stress-test", {"target": CIBLE_REGRESSION, "sigmas": [1.0, 2.0, 3.0]})),
    ]
    for type_simulation in ("monte_carlo", "sensitivity", "tornado", "stress_test", "scenarios", "prediction"):
        cas.append(noeud(famille, f"nœud simulation {type_simulation}", "clients",
                         ("simulation", {"simulationType": type_simulation, "target": CIBLE_REGRESSION, "nSimulations": 300})))
    return cas
