"""Contrôles des familles Modéliser, Simuler et Économétrie.

Valeurs vraies (`scripts/demo_dataset/README.md`, générateurs `clients.py`
et `panel.py`) : R² ≈ 0,81 sur valeur_client, AUC ≈ 0,77 sur churn, ATT 45
(clients) et 38 (panel), effet du conseil 14 (MCO biaisés ≈ 39), FE
budget 2,4 / effectif 8,4 / concurrence −1,9, Hausman en faveur des FE,
Cox : satisfaction HR ≈ 0,69, produits HR ≈ 0,65, distance HR ≈ 1,03.
"""

from __future__ import annotations

from scripts.audit_catalogue.verites_exploration import _resultat

DUREE_CHURN = "duree_relation_observee"


def _meilleur(corps: dict) -> dict:
    cle = corps.get("best_model_key")
    return next((m for m in corps.get("ranking", []) if m.get("model_key") == cle), {})


def controler_classification(corps: dict) -> tuple[str, str]:
    """AUC ≈ 0,77 attendue ; la durée observée jusqu'au départ ne doit pas servir à prédire le départ."""
    meilleur = _meilleur(corps)
    auc = (meilleur.get("metrics") or {}).get("auc_roc")
    variables = (corps.get("data_split") or {}).get("features", [])
    premieres = [f["feature"] for f in (meilleur.get("feature_importance") or [])[:3]]
    constat = f"meilleur {corps.get('best_model_key')}, AUC test {auc}, 3 premières variables {premieres}"
    problemes = []
    if DUREE_CHURN in variables:
        problemes.append(f"{DUREE_CHURN} (connue après le départ) utilisée sans alerte")
    cv_meilleur = (meilleur.get("cv_scores") or {}).get("mean") or 0
    cv_max = max(((m.get("cv_scores") or {}).get("mean") or 0) for m in corps.get("ranking", []) or [{}])
    if cv_max > cv_meilleur + 0.005:
        problemes.append(f"modèle retenu sur le jeu de test (CV {cv_meilleur:.3f} < meilleure CV {cv_max:.3f})")
    if not corps.get("diagnostics"):
        problemes.append("aucun diagnostic de classification (comparaison à la référence absente)")
    if corps.get("failed"):
        problemes.append("modèles en échec : " + ", ".join(f["model_key"] for f in corps["failed"]))
    return ("Écart" if problemes else "OK"), constat + ("; " + " ; ".join(problemes) if problemes else "")


def controler_regression(corps: dict) -> tuple[str, str]:
    """R² ≈ 0,81 attendu (validation croisée)."""
    meilleur = _meilleur(corps)
    r2_cv = (meilleur.get("cv_scores") or {}).get("mean")
    r2_test = (meilleur.get("metrics") or {}).get("r2")
    constat = f"{corps.get('best_model_key')} : R² CV {r2_cv}, R² test {r2_test} (vrai ≈ 0,81)"
    return ("OK" if r2_cv and abs(r2_cv - 0.81) < 0.05 else "Écart"), constat


def controler_logistique(corps: dict) -> tuple[str, str]:
    """Les rapports de cotes des modalités ne doivent pas avoir des écarts-types de 10^6 (piège des indicatrices)."""
    logistique = next((m for m in corps.get("ranking", []) if m.get("model_key") == "logistic_regression"), {})
    lignes = (logistique.get("model_summary") or {}).get("odds_ratios") or []
    aberrantes = [l["variable"] for l in lignes if (l.get("std_error") or 0) > 1e3]
    if aberrantes:
        return "Écart", (f"{len(aberrantes)} indicatrices avec écart-type > 10^3 et p = 1 (ex. {aberrantes[:2]}) : "
                         "toutes les modalités + constante, colinéarité parfaite")
    return "OK", f"{len(lignes)} coefficients lisibles"


def controler_simulation(corps: dict) -> tuple[str, str]:
    """Les simulations doivent porter sur le dernier modèle demandé par l'utilisateur : la régression (≈ 540)."""
    if "distribution" in corps:
        niveau = (corps.get("distribution") or {}).get("mean") or 0
    elif "bars" in corps:
        niveau = max(max(b.get("pred_low") or 0, b.get("pred_high") or 0) for b in corps["bars"]) if corps["bars"] else 0
    else:
        scenarios = (corps.get("comparison") or {}).get("scenarios") or []
        niveau = max((s.get("predictions_mean") or 0) for s in scenarios) if scenarios else 0
    if niveau <= 1.0:
        return "Écart", (f"niveau prédit {niveau:.3f} : le modèle simulé est le classifieur de churn entraîné par le "
                         "nœud canvas exécuté après la régression (cache de session partagé), et ses sorties sont "
                         "des classes 0/1 et non des probabilités")
    return "OK", f"niveau prédit {niveau:.1f}, échelle de valeur_client"


def controler_stress(corps: dict) -> tuple[str, str]:
    """Un choc de −2σ sur un revenu ne doit pas produire un revenu négatif."""
    negatifs = [c for v in corps.get("variables", []) for c in v.get("shocks", []) if (c.get("value") or 0) < 0
                and v.get("mean", 0) > 0]
    if negatifs:
        return "Écart", f"{len(negatifs)} chocs produisent des valeurs négatives impossibles (ex. revenu {negatifs[0]['value']:.0f})"
    return "OK", "valeurs choquées dans le domaine"


def controler_did(attendu: float, tolerance: float):
    """ATT estimé dans la tolérance de l'effet vrai."""

    def controler(corps: dict) -> tuple[str, str]:
        resultat = _resultat(corps)
        att = resultat.get("att_estimate")
        constat = f"ATT {att} (vrai {attendu}, erreur type {resultat.get('std_error')})"
        return ("OK" if att is not None and abs(att - attendu) <= tolerance else "Écart"), constat

    return controler


def controler_iv(corps: dict) -> tuple[str, str]:
    """2SLS ≈ 14 alors que les MCO donnent ≈ 39."""
    resultat = _resultat(corps)
    coefficient, mco = resultat.get("coefficient"), resultat.get("ols_coefficient")
    constat = f"2SLS {coefficient}, MCO {mco}, F 1re étape {resultat.get('first_stage_f')} (vrai 14)"
    return ("OK" if coefficient and abs(coefficient - 14) < 3 else "Écart"), constat


def controler_panel(corps: dict) -> tuple[str, str]:
    """Hausman doit retenir les FE ; coefficients within proches des vrais."""
    resultat = _resultat(corps)
    vrais = {"effectif": 8.4, "budget_marketing": 2.4, "indice_concurrence": -1.9}
    estimes = {c["variable"]: c["coefficient"] for c in (resultat.get("fixed_effects") or {}).get("coefficients", [])}
    hausman = (resultat.get("hausman_test") or {}).get("prefer_fixed_effects")
    constat = f"FE {estimes}, Hausman FE = {hausman}"
    proches = all(abs(estimes.get(k, 1e9) - v) < max(0.6, abs(v) * 0.25) for k, v in vrais.items())
    return ("OK" if hausman and proches else "Écart"), constat


def controler_cox(corps: dict) -> tuple[str, str]:
    """Les trois covariables vraies (satisfaction, produits, distance) doivent pouvoir entrer dans le Cox."""
    cox = _resultat(corps).get("cox_regression") or {}
    variables = cox.get("features") or []
    manquantes = [v for v in ("indice_satisfaction", "distance_agence_km") if v not in variables]
    constat = f"covariables imposées {variables}, HR produits {cox.get('hazard_ratios', {}).get('nb_produits_detenus')}"
    if manquantes:
        return "Écart", constat + f" ; {manquantes} exclues : le Cox prend les 5 premières colonnes numériques"
    return "OK", constat


def controler_explicabilite(corps: dict) -> tuple[str, str]:
    """Sur une cible 0/1, SHAP doit expliquer un classifieur : le modèle entraîné ou une forêt de classification."""
    explique = str(corps.get("explained_model") or "")
    premiere = (corps.get("global_importance") or [{}])[0].get("feature")
    constat = f"{corps.get('n_samples_used')} lignes, modèle expliqué : {explique or 'non précisé'} ; 1re variable {premiere}"
    return ("Écart" if not explique or "régression" in explique else "OK"), constat


CONTROLES_MODELISATION = {
    "model/train classification (churn)": controler_classification,
    "model/results (classification)": controler_logistique,
    "model/train régression (valeur_client)": controler_regression,
    "nœud explainability (cible churn)": controler_explicabilite,
    "scenarios/run": controler_simulation,
    "scenarios/compare": controler_simulation,
    "tornado": controler_simulation,
    "monte-carlo": controler_simulation,
    "nœud simulation monte_carlo": controler_simulation,
    "nœud simulation scenarios": controler_simulation,
    "nœud simulation tornado": controler_simulation,
    "nœud simulation stress_test": controler_stress,
    "stress-test": controler_stress,
    "causal did (clients)": controler_did(45, 10),
    "causal did (panel)": controler_did(38, 8),
    "causal iv (2SLS)": controler_iv,
    "panel (REST)": controler_panel,
    "panel (avancée)": controler_panel,
    "survival (KM + log-rank + Cox)": controler_cox,
}
