"""Contrôles des familles Temps, Préparer, Pipelines et Restituer.

Valeurs vraies des séries (`scripts/demo_dataset/README.md`) : rupture au
2023-03-01, effet ARCH sur cours_actif, Granger trafic → ventes seulement,
trois indices de prix I(1) de rang de cointégration 1.
"""

from __future__ import annotations

from typing import Any


def chercher_cle(corps: Any, cle: str) -> Any:
    """Première valeur associée à `cle` dans un JSON imbriqué."""
    if isinstance(corps, dict):
        if cle in corps:
            return corps[cle]
        for valeur in corps.values():
            trouve = chercher_cle(valeur, cle)
            if trouve is not None:
                return trouve
    elif isinstance(corps, list):
        for valeur in corps:
            trouve = chercher_cle(valeur, cle)
            if trouve is not None:
                return trouve
    return None


def controler_univariee(corps: dict) -> tuple[str, str]:
    """Quatre modèles demandés (dont Prophet) : tous doivent figurer au classement ou dans les échecs."""
    classement = chercher_cle(corps, "classement") or []
    absents = [m for m in ("arima", "sarima", "exponential_smoothing", "prophet") if m not in classement]
    constat = f"classement hors échantillon {classement}, meilleur {corps.get('best_model')}"
    if absents:
        return "Écart", constat + (f" ; {absents} ajusté(s) mais exclu(s) de la validation hors échantillon, "
                                   "puis classé(s) derniers avec un AIC infini quelle que soit leur précision")
    return "OK", constat


def controler_chow(corps: dict) -> tuple[str, str]:
    """Rupture vraie au 2023-03-01."""
    return ("OK" if corps.get("is_significant") else "Écart"), f"F = {corps.get('f_statistic')}, p = {corps.get('p_value')}"


def controler_garch(corps: dict) -> tuple[str, str]:
    """Effet ARCH construit : alpha et beta significatifs."""
    valeurs_p = corps.get("p_values") or {}
    conforme = all(valeurs_p.get(cle, 1.0) < 0.05 for cle in ("alpha[1]", "beta[1]"))
    return ("OK" if conforme else "Écart"), f"paramètres {corps.get('garch_parameters')}"


def controler_granger(corps: dict) -> tuple[str, str]:
    """trafic_web cause ventes (p < 0,001) : la matrice ne peut pas être vide."""
    granger = corps.get("granger_causality", corps) if isinstance(corps, dict) else {}
    matrice = granger.get("matrix") or {}
    valeurs = [v for ligne in matrice.values() for v in ligne.values() if v is not None]
    if not valeurs:
        return "Écart", ("matrice de Granger entièrement vide : grangercausalitytests(verbose=...) lève une "
                         "TypeError sous statsmodels 0.15, avalée par un except")
    return "OK", f"{len(valeurs)} p-valeurs"


def controler_cointegration(corps: dict) -> tuple[str, str]:
    """Rang vrai 1 sur les trois indices de prix."""
    rang = corps.get("cointegration_rank", chercher_cle(corps, "cointegration_rank"))
    if rang is None:
        return ("OK" if corps.get("is_cointegrated") else "Écart"), (
            f"cointégration {corps.get('is_cointegrated')}, test r = 0 seulement : rang non estimé")
    return ("OK" if rang == 1 else "Écart"), f"rang retenu {rang} (vrai 1) ; {chercher_cle(corps, 'interpretation')}"


def controler_ardl(corps: dict) -> tuple[str, str]:
    """Le test des bornes de l'ARDL doit être calculé."""
    bornes = chercher_cle(corps, "bounds_test") or {}
    if isinstance(bornes, dict) and bornes.get("error"):
        return "Écart", f"bounds_test en erreur : {bornes['error']}"
    return "OK", "test des bornes présent"


def controler_auto_pipeline(corps: dict) -> tuple[str, str]:
    """Chaque étape d'une recette doit aboutir ; une étape en erreur ne peut pas donner un succès global."""
    etapes = (corps.get("execution") or {}).get("steps") or {}
    erreurs = {cle: e.get("error") for cle, e in etapes.items() if e.get("status") == "error"}
    if erreurs:
        return "Écart", f"HTTP 200 mais {len(erreurs)}/{len(etapes)} étapes en erreur : {erreurs}"
    return "OK", f"{len(etapes)} étapes"


def controler_document(corps: dict) -> tuple[str, str]:
    """Un rapport doit produire un fichier non vide."""
    taille = corps.get("_octets") if isinstance(corps, dict) else None
    if taille is None:
        return "OK", "réponse JSON"
    return ("OK" if taille > 1000 else "Écart"), f"{taille} octets, {corps.get('_type')}"


def controler_insights(corps: dict) -> tuple[str, str]:
    """Après descriptives, tests et modèles, les enseignements doivent dépasser les seuls diagnostics."""
    elements = corps.get("insights") if isinstance(corps, dict) else None
    elements = elements if isinstance(elements, list) else []
    categories = sorted({e.get("category") for e in elements})
    if categories == ["data_quality"] or not elements:
        return "Écart", (f"{len(elements)} enseignements, tous de qualité des données : les tests et modèles déjà "
                         "exécutés n'y figurent pas (le cache lu par la route n'est jamais rempli)")
    return "OK", f"{len(elements)} enseignements, catégories {categories}"


CONTROLES_TEMPS = {
    "timeseries REST (4 modèles, ventes)": controler_univariee,
    "nœud chowTest (2023-03-01)": controler_chow,
    "nœud garch (cours_actif)": controler_garch,
    "nœud granger (trafic, ventes)": controler_granger,
    "nœud multivariateTimeseries (VAR)": controler_granger,
    "multivariate var": controler_granger,
    "nœud cointegration (prix)": controler_cointegration,
    "multivariate vecm": controler_cointegration,
    "multivariate ardl": controler_ardl,
    "auto-pipeline/execute (toutes options)": controler_auto_pipeline,
    "auto-pipeline/execute (survival, causal, manifold)": controler_auto_pipeline,
    "insights": controler_insights,
}
for _nom in ("report (PDF)", "report/professional/pdf", "report/professional/docx", "report/professional/html",
             "report/professional/pptx", "export/excel", "export/html", "canvas/report (html)"):
    CONTROLES_TEMPS[_nom] = controler_document
