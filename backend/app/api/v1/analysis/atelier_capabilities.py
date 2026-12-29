"""Analyses de l'Atelier proposees aussi dans Analyser.

Chaque entree reprend l'executeur du bloc correspondant de l'Atelier : memes
calculs, memes resultats. Les noms des champs sont ceux des blocs.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from app.core.count_models import est_comptage

# Cles executables par la route /analysis/advanced, en plus des analyses avancees.
CLES_ATELIER = (
    "bootstrap", "outliers", "testNormality", "chowTest", "granger", "cointegration",
    "clustering", "hierarchicalClustering", "explainability", "regressionDiagnostics",
    "tsDecomposition", "garch", "countModel", "manifold", "testAnova", "insights",
)


def _champ(key: str, label: str, options: list[str], *, multi: bool = False, optional: bool = False,
           libelles: dict[str, str] | None = None) -> dict[str, Any]:
    """Champ de réglage. `libelles` donne le texte affiché quand l'option est un code."""
    champ: dict[str, Any] = {"key": key, "label": label, "type": "multiselect" if multi else "select", "options": options}
    if optional:
        champ["optional"] = True
    if libelles:
        champ["option_labels"] = libelles
    return champ


def champ_nombre(key: str, label: str) -> dict[str, Any]:
    """Champ libre pour un nombre. Vide, le moteur prend sa valeur par défaut."""
    return {"key": key, "label": label, "type": "number", "options": [], "optional": True}


def _entree(key, label, description, category, icon, ok, requires, fields):
    return {
        "key": key, "label": label, "description": description, "category": category, "icon": icon,
        "available": ok, "requires": requires, "config_fields": fields,
        "reason": None if ok else f"Nécessite {requires}",
    }


def build_atelier_capabilities(
    numeric_cols: list[str], temporal_cols: list[str], all_cols: list[str], grouping_cols: list[str],
    df: pd.DataFrame,
) -> list[dict[str, Any]]:
    """Construit les capacites des analyses de l'Atelier absentes d'Analyser."""
    n_num = len(numeric_cols)
    # Le modèle refuse le reste : autant ne pas le proposer.
    comptages = [c for c in numeric_cols if c in df.columns and est_comptage(df[c], c)]
    a_date = len(temporal_cols) >= 1
    return [
        _entree("bootstrap", "Intervalle de confiance (bootstrap)",
                "Intervalle de confiance d'une moyenne ou d'une médiane par rééchantillonnage",
                "descriptive", "bar_chart", n_num >= 1, "1 variable numérique",
                [_champ("column", "Variable", numeric_cols),
                 _champ("statistic", "Statistique", ["mean", "median", "std"],
                        libelles={"mean": "moyenne", "median": "médiane", "std": "écart-type"})]),
        _entree("insights", "Constats rédigés",
                "Résume en phrases les points marquants du jeu : liens forts, asymétries, redondances",
                "descriptive", "sparkles", n_num >= 1, "1 variable numérique", []),
        _entree("outliers", "Valeurs atypiques (Isolation Forest)",
                "Repère les individus atypiques sur l'ensemble des variables numériques",
                "descriptive", "alert_triangle", n_num >= 1, "1 variable numérique", []),
        _entree("testNormality", "Test de normalité",
                "Shapiro-Wilk, Jarque-Bera et d'Agostino sur une variable",
                "hypothesis", "activity", n_num >= 1, "1 variable numérique",
                [_champ("col", "Variable à tester", numeric_cols)]),
        _entree("testAnova", "ANOVA et comparaisons par paires",
                "ANOVA et Kruskal-Wallis, puis quels groupes diffèrent (test post-hoc)",
                "hypothesis", "git_compare", n_num >= 1 and len(grouping_cols) >= 1,
                "1 variable de groupe et 1 variable numérique",
                [_champ("groupCol", "Variable de groupe", grouping_cols),
                 _champ("valueCol", "Variable à comparer", numeric_cols)]),
        _entree("granger", "Causalité de Granger",
                "Une série aide-t-elle à prévoir une autre ?",
                "timeseries", "trending_up", n_num >= 2, "2 variables numériques",
                [_champ("valueCols", "Séries à tester", numeric_cols, multi=True),
                 _champ("maxLag", "Retard maximum", ["1", "2", "3", "4", "6", "8", "12"], optional=True)]),
        _entree("cointegration", "Cointégration (Johansen)",
                "Relation de long terme entre plusieurs séries",
                "timeseries", "trending_up", n_num >= 2 and a_date, "1 date et 2 variables numériques",
                [_champ("dateCol", "Variable date", temporal_cols),
                 _champ("valueCols", "Séries", numeric_cols, multi=True)]),
        _entree("chowTest", "Rupture structurelle (Chow)",
                "La relation change-t-elle à une date donnée ?",
                "timeseries", "trending_up", n_num >= 2 and a_date, "1 date et 2 variables numériques",
                [_champ("dateCol", "Variable date", temporal_cols),
                 _champ("targetCol", "Variable expliquée", numeric_cols),
                 _champ("featureCols", "Variables explicatives", numeric_cols, multi=True, optional=True)]),
        _entree("tsDecomposition", "Saisonnalité (décomposition)",
                "Sépare tendance, saisonnalité et résidus",
                "timeseries", "trending_up", n_num >= 1 and a_date, "1 date et 1 variable numérique",
                [_champ("dateCol", "Variable date", temporal_cols),
                 _champ("valueCol", "Variable", numeric_cols),
                 _champ("period", "Période", ["4", "7", "12", "24", "52"])]),
        _entree("garch", "Volatilité (GARCH)",
                "Volatilité conditionnelle d'une série de rendements",
                "timeseries", "trending_up", n_num >= 1, "1 variable numérique",
                [_champ("valueCol", "Variable", numeric_cols)]),
        _entree("regressionDiagnostics", "Diagnostics de régression",
                "Vérifie les hypothèses d'une régression linéaire (résidus, hétéroscédasticité)",
                "diagnostic", "alert_triangle", n_num >= 2, "2 variables numériques",
                [_champ("targetCol", "Variable expliquée", numeric_cols),
                 _champ("featureCols", "Variables explicatives", numeric_cols, multi=True, optional=True)]),
        _entree("explainability", "Explication du modèle (SHAP)",
                "Quelles variables pèsent le plus dans les prédictions ?",
                "modeling", "sparkles", n_num >= 2, "2 variables",
                [_champ("targetCol", "Variable cible", [c for c in all_cols if c not in temporal_cols])]),
        _entree("countModel", "Modèle de comptage (Poisson)",
                "Expliquer un nombre d'événements, avec binomiale négative si surdispersion",
                "modeling", "trending_up", n_num >= 2 and len(comptages) >= 1,
                "1 variable de comptage (entiers positifs) et 1 variable explicative",
                [_champ("targetCol", "Variable de comptage", comptages),
                 _champ("covariates", "Variables explicatives", numeric_cols, multi=True, optional=True),
                 _champ("exposureCol", "Exposition", numeric_cols, optional=True)]),
        _entree("clustering", "Groupes automatiques",
                "Regroupe les individus qui se ressemblent",
                "factorielle", "layers", n_num >= 2, "2 variables numériques",
                [_champ("method", "Méthode", ["kmeans", "dbscan", "gmm"],
                        libelles={"kmeans": "k-means", "dbscan": "DBSCAN (densité)", "gmm": "mélange gaussien"})]),
        _entree("hierarchicalClustering", "Groupes (CAH)",
                "Classification ascendante hiérarchique avec dendrogramme",
                "factorielle", "layers", n_num >= 2, "2 variables numériques",
                [_champ("n_clusters", "Nombre de groupes", ["2", "3", "4", "5", "6", "7", "8"], optional=True),
                 _champ("method", "Liaison", ["ward", "complete", "average", "single"], optional=True,
                        libelles={"ward": "Ward", "complete": "complète", "average": "moyenne", "single": "simple"})]),
        _entree("manifold", "Projection (t-SNE)",
                "Représente les individus sur un plan pour voir des groupes",
                "factorielle", "layers", n_num >= 2, "2 variables numériques", []),
    ]
