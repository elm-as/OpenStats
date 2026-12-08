"""Familles Décrire, Comparer, Puissance et équivalence, Réduire et grouper."""

from __future__ import annotations

from scripts.audit_catalogue.raccourcis import avancee, noeud, route

TYPES_GRAPHIQUES = (
    ("auto", {"x_col": "segment", "y_cols": ["revenu_annuel"]}),
    ("raw_values", {"x_col": "age", "y_cols": ["revenu_annuel"]}),
    ("box", {"x_col": "segment", "y_cols": ["revenu_annuel"]}),
    ("violin", {"x_col": "segment", "y_cols": ["revenu_annuel"]}),
    ("histogram", {"x_col": "revenu_annuel"}),
    ("pie", {"x_col": "segment"}),
    ("scatter", {"x_col": "revenu_annuel", "y_cols": ["valeur_client"]}),
    ("bubble", {"x_col": "revenu_annuel", "y_cols": ["valeur_client"], "size_col": "age"}),
    ("heatmap", {"x_col": "segment", "y_cols": ["canal_prefere"]}),
    ("radar", {"x_col": "segment", "y_cols": ["revenu_annuel", "age", "score_credit"]}),
    ("line", {"x_col": "age", "y_cols": ["valeur_client"]}),
    ("area", {"x_col": "age", "y_cols": ["valeur_client"]}),
    ("bar", {"x_col": "segment", "y_cols": ["valeur_client"]}),
    ("stacked_bar", {"x_col": "segment", "y_cols": ["valeur_client"], "group_col": "genre"}),
)


def cas_decrire() -> list:
    """Statistiques descriptives, corrélations, diagnostics, graphiques."""
    famille = "Décrire"
    cas = [
        route(famille, "analysis (descriptives + corrélations + VIF)", "clients",
              ("POST", "/datasets/{id}/analysis", {"bootstrap_ci": True, "n_bootstrap": 200})),
        route(famille, "descriptive (GET)", "clients", ("GET", "/datasets/{id}/analysis/descriptive", None)),
        route(famille, "diagnostics du jeu", "clients", ("GET", "/datasets/{id}/diagnostics", None)),
        route(famille, "capabilities", "clients", ("GET", "/datasets/{id}/capabilities", None)),
        route(famille, "fiche du jeu (profil)", "clients", ("GET", "/datasets/{id}", None)),
        noeud(famille, "nœud descriptiveNumeric", "clients", ("descriptiveNumeric", {})),
        noeud(famille, "nœud descriptiveCategorical", "clients", ("descriptiveCategorical", {})),
        noeud(famille, "nœud vif", "clients", ("vif", {})),
        noeud(famille, "nœud bootstrap (moyenne du revenu)", "clients",
              ("bootstrap", {"column": "revenu_annuel", "statistic": "mean", "nBootstrap": 500})),
        noeud(famille, "nœud outliers (IsolationForest)", "clients", ("outliers", {})),
    ]
    for methode in ("pearson", "spearman", "kendall"):
        cas.append(route(famille, f"correlations {methode}", "clients",
                         ("GET", f"/datasets/{{id}}/analysis/correlations?method={methode}", None)))
        cas.append(noeud(famille, f"nœud correlation {methode}", "clients", ("correlation", {"method": methode})))
    for type_graphique, options in TYPES_GRAPHIQUES:
        charge = {"chart_type": type_graphique, **options}
        cas.append(route(famille, f"chart-data {type_graphique}", "clients",
                         ("POST", "/datasets/{id}/chart-data", charge)))
    return cas


def cas_comparer() -> list:
    """Tests d'hypothèse, post-hoc, recommandations de tests."""
    famille = "Comparer"
    test = "/datasets/{id}/analysis/test"
    return [
        route(famille, "test compare_means (revenu par segment)", "clients",
              ("POST", test, {"test_type": "compare_means", "group_col": "segment", "value_col": "revenu_annuel"})),
        route(famille, "test compare_means (2 groupes : genre)", "clients",
              ("POST", test, {"test_type": "compare_means", "group_col": "genre", "value_col": "score_credit"})),
        route(famille, "test correlation", "clients",
              ("POST", test, {"test_type": "correlation", "col1": "revenu_annuel", "col2": "score_credit"})),
        route(famille, "test independence (segment × canal)", "clients",
              ("POST", test, {"test_type": "independence", "col1": "segment", "col2": "canal_prefere"})),
        route(famille, "test independence (region × genre, indépendants)", "clients",
              ("POST", test, {"test_type": "independence", "col1": "region", "col2": "genre"})),
        route(famille, "stationarity (ventes)", "series",
              ("POST", "/datasets/{id}/analysis/stationarity", {"col": "ventes_quotidiennes"})),
        route(famille, "stationarity (temperature, piège ADF)", "series",
              ("POST", "/datasets/{id}/analysis/stationarity", {"col": "temperature_moyenne"})),
        noeud(famille, "nœud testNormality (score_credit, revenu)", "clients",
              ("testNormality", {"cols": "score_credit,revenu_annuel"})),
        noeud(famille, "nœud testAnova + post-hoc", "clients",
              ("testAnova", {"groupCol": "segment", "valueCol": "revenu_annuel"})),
        noeud(famille, "nœud testCompareMeans", "clients",
              ("testCompareMeans", {"groupCol": "segment", "valueCol": "revenu_annuel"})),
        noeud(famille, "nœud testCorrelation", "clients",
              ("testCorrelation", {"col1": "revenu_annuel", "col2": "score_credit"})),
        noeud(famille, "nœud testIndependence", "clients",
              ("testIndependence", {"col1": "segment", "col2": "canal_prefere"})),
        noeud(famille, "nœud testStationarity", "series", ("testStationarity", {"cols": "ventes_quotidiennes"})),
        route(famille, "check-assumptions", "clients",
              ("POST", "/datasets/{id}/check-assumptions",
               {"test_type": "compare_means", "value_col": "revenu_annuel", "group_col": "segment"})),
        route(famille, "recommend-tests (2 colonnes)", "clients",
              ("POST", "/datasets/{id}/recommend-tests", {"col1": "segment", "col2": "revenu_annuel"})),
    ]


def cas_puissance() -> list:
    """Puissance statistique et test d'équivalence (TOST)."""
    famille = "Puissance et équivalence"
    parametres = {"groupCol": "groupe_pilote", "valueCol": "depense_mensuelle"}
    return [
        avancee(famille, "powerAnalysis", "clients",
                ("powerAnalysis", {**parametres, "targetPower": 0.8, "alpha": 0.05})),
        avancee(famille, "equivalenceTest (TOST)", "clients",
                ("equivalenceTest", {"groupCol": "genre", "valueCol": "score_credit", "margin": 20, "alpha": 0.05})),
    ]


def cas_reduire() -> list:
    """Analyses factorielles et classification non supervisée."""
    famille = "Réduire et grouper"
    cas = [
        route(famille, "pca (REST)", "clients", ("POST", "/datasets/{id}/factor-analysis/pca", {"exclude": ["valeur_client"]})),
        route(famille, "ca (segment × canal)", "clients",
              ("POST", "/datasets/{id}/factor-analysis/ca", {"row_col": "segment", "col_col": "canal_prefere"})),
        route(famille, "mca", "clients",
              ("POST", "/datasets/{id}/factor-analysis/mca",
               {"columns": ["type_contrat", "region", "niveau_diplome", "genre"]})),
        noeud(famille, "nœud pca", "clients", ("pca", {"nComponents": 3, "targetCol": "valeur_client"})),
        noeud(famille, "nœud ca", "clients", ("ca", {"rowCol": "segment", "colCol": "canal_prefere"})),
        noeud(famille, "nœud mca", "clients", ("mca", {})),
        noeud(famille, "nœud hierarchicalClustering", "clients",
              ("hierarchicalClustering", {"features": "revenu_annuel,score_credit,taux_epargne", "k": 3})),
        noeud(famille, "nœud manifold (t-SNE + DBSCAN)", "clients", ("manifold", {})),
    ]
    for methode in ("kmeans", "gmm", "dbscan", "hierarchical"):
        cas.append(noeud(famille, f"nœud clustering {methode}", "clients", ("clustering", {"method": methode})))
    return cas
