"""Contrôles des familles Décrire, Comparer, Puissance et Réduire.

Chaque contrôle reçoit le corps de la réponse et renvoie (verdict, constat).
Les valeurs de référence viennent de `backend/scripts/demo_dataset/README.md`.
"""

from __future__ import annotations

from typing import Any


def _resultat(corps: Any) -> dict:
    """Déballe {"result": ...} renvoyé par la route des analyses avancées."""
    if isinstance(corps, dict) and isinstance(corps.get("result"), dict):
        return corps["result"]
    return corps if isinstance(corps, dict) else {}


def controler_boite(corps: dict) -> tuple[str, str]:
    """Une boîte à moustaches a besoin de quartiles, pas d'une moyenne par groupe."""
    points = corps.get("data") or []
    cles = set().union(*(p.keys() for p in points)) if points else set()
    if cles & {"q1", "q3", "median", "min", "max", "lower", "upper"}:
        return "OK", "quartiles fournis"
    return "Écart", f"{len(points)} points, une moyenne par groupe ({sorted(cles)}) : pas de quartiles ni d'étendue"


def controler_outliers(corps: dict) -> tuple[str, str]:
    """Le corpus contient 1,5 % de valeurs extrêmes injectées dans un montant."""
    part = corps.get("outlier_percentage")
    if part == 5.0:
        return "Écart", "toujours 5,0 % : contamination IsolationForest fixée à 0,05, le taux annoncé est un paramètre"
    return "OK", f"{part} % de valeurs atypiques"


def controler_normalite(corps: dict) -> tuple[str, str]:
    """score_credit est normale (Shapiro p = 0,28) ; revenu_annuel ne l'est pas."""
    tests = {t.get("column"): t for t in corps.get("tests", [])}
    score, revenu = tests.get("score_credit", {}), tests.get("revenu_annuel", {})
    valeurs_p = f"p(score) = {score.get('p_value')}, p(revenu) = {revenu.get('p_value')}"
    if score.get("is_normal") is None or revenu.get("is_normal") is None:
        return "Écart", f"{valeurs_p} justes, mais is_normal = null (booléen numpy non sérialisé)"
    return "OK", valeurs_p


def controler_anova_noeud(corps: dict) -> tuple[str, str]:
    """F = 404 attendu ; post-hoc présent ; drapeau de significativité lisible."""
    f_stat = corps.get("anova_f") or 0
    posthoc = (corps.get("posthoc") or {}).get("test", "")
    if corps.get("is_significant") is None:
        return "Écart", f"F = {f_stat:.0f}, post-hoc {posthoc}, mais is_significant = null"
    return ("OK" if abs(f_stat - 404) < 5 else "Écart"), f"F = {f_stat:.0f}, post-hoc {posthoc}"


def controler_anova_rest(corps: dict) -> tuple[str, str]:
    """Le revenu est log-normal et les variances diffèrent (Levene p ≈ 0)."""
    test = corps.get("test", "")
    hypothese = corps.get("normality_assumed")
    constat = f"{test}, F = {corps.get('statistic')}, normality_assumed = {hypothese}"
    if hypothese and "Welch" not in test:
        return "Écart", constat + " : ANOVA classique sur une variable asymétrique à variances inégales"
    return "OK", constat


def controler_chi2(attendu_significatif: bool):
    """segment × canal : χ² = 547 ; region × genre : indépendants."""

    def controler(corps: dict) -> tuple[str, str]:
        p_valeur = corps.get("p_value")
        constat = f"χ² = {corps.get('statistic')}, p = {p_valeur}"
        conforme = (p_valeur is not None) and ((p_valeur < 0.05) == attendu_significatif)
        return ("OK" if conforme else "Écart"), constat

    return controler


def controler_hypotheses(corps: dict) -> tuple[str, str]:
    """`compare_means` est le nom de test de /analysis/test : il doit produire des contrôles."""
    controles = corps.get("checks") or []
    if not controles and corps.get("all_passed"):
        return "Écart", ("aucun contrôle et all_passed = true : le type compare_means n'est pas reconnu "
                         "(seuls means_comparison, t_test, anova, correlation le sont)")
    return "OK", f"{len(controles)} contrôles"


def controler_stationnarite_temperature(corps: dict) -> tuple[str, str]:
    """Cas piège documenté : ADF ne rejette pas, KPSS accepte la stationnarité."""
    conclusion = corps.get("conclusion", "")
    return ("OK" if "KPSS ✓" in conclusion else "Écart"), conclusion


def controler_tost(corps: dict) -> tuple[str, str]:
    """Scores de crédit identiques entre genres : équivalence attendue à ±20."""
    resultat = _resultat(corps)
    return ("OK" if resultat.get("equivalent") else "Écart"), resultat.get("interpretation", "")[:160]


def controler_puissance(corps: dict) -> tuple[str, str]:
    """Le d de Cohen observé (≈0,47) doit être qualifié de moyen, pas de petit."""
    resultat = _resultat(corps)
    effet, ampleur = abs(resultat.get("effet_observe_d") or 0), resultat.get("ampleur")
    constat = f"d = {effet:.2f} qualifié « {ampleur} », puissance {resultat.get('puissance_atteinte')}"
    attendu = "petit" if effet < 0.5 else "moyen"
    return ("OK" if ampleur == attendu or effet < 0.45 else "Écart"), constat


def controler_bruit(corps: dict) -> tuple[str, str]:
    """DBSCAN qui classe tous les points en bruit ne produit aucun groupe."""
    groupes = corps.get("n_clusters")
    bruit = corps.get("n_noise_points", corps.get("noise_points"))
    if groupes == 0:
        return "Écart", f"0 groupe, {bruit} points classés bruit, sans avertissement (eps figé à 0,5)"
    return "OK", f"{groupes} groupes, {bruit} points de bruit"


def controler_afc(corps: dict) -> tuple[str, str]:
    """Le couple segment × canal porte une association forte : le 1er axe doit dominer."""
    ratios = corps.get("explained_variance_ratio") or [0]
    return ("OK" if ratios[0] > 0.8 else "Écart"), f"axe 1 = {ratios[0]:.0%} de l'inertie"


def controler_acp(corps: dict) -> tuple[str, str]:
    """Les cibles et indicateurs binaires ne devraient pas entrer dans l'ACP par défaut."""
    variables = set((corps.get("contrib_var") or {}).keys())
    intrus = sorted(variables & {"churn", "valeur_client", "groupe_pilote", "periode_post"})
    if intrus:
        return "Écart", f"{len(variables)} variables dont {intrus} (cibles et indicateurs 0/1)"
    return "OK", f"{len(variables)} variables"


CONTROLES_EXPLORATION = {
    "chart-data box": controler_boite,
    "chart-data violin": controler_boite,
    "nœud outliers (IsolationForest)": controler_outliers,
    "nœud testNormality (score_credit, revenu)": controler_normalite,
    "nœud testAnova + post-hoc": controler_anova_noeud,
    "test compare_means (revenu par segment)": controler_anova_rest,
    "test independence (segment × canal)": controler_chi2(True),
    "test independence (region × genre, indépendants)": controler_chi2(False),
    "check-assumptions": controler_hypotheses,
    "stationarity (temperature, piège ADF)": controler_stationnarite_temperature,
    "equivalenceTest (TOST)": controler_tost,
    "powerAnalysis": controler_puissance,
    "nœud clustering dbscan": controler_bruit,
    "nœud manifold (t-SNE + DBSCAN)": controler_bruit,
    "ca (segment × canal)": controler_afc,
    "pca (REST)": controler_acp,
    "nœud pca": controler_acp,
}
