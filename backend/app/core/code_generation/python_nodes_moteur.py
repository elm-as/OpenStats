"""
Blocs dont le script embarque le calcul même de l'application.

Chaque bloc du Flux est rejoué par sa propre fonction d'exécution, avec ses
réglages. Les étapes d'Auto appellent directement la fonction du moteur, avec
les paramètres de la recette. Dans le corps d'un bloc, `@nom@` désigne une
fonction embarquée : son nom définitif est connu à l'assemblage.
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, py_literal
from app.core.code_generation.moteur_embarque import Repere

PANDAS = "import pandas as pd"
PLT = "import matplotlib.pyplot as plt"
_BLOCS = "app.api.v1.canvas.nodes."

# Type de bloc -> fonction d'exécution dans l'application.
EXECUTEURS: dict[str, Repere] = {
    "cleaning": (_BLOCS + "preparation", "execute_cleaning"),
    "transform": (_BLOCS + "preparation", "execute_transform"),
    "computeVariable": (_BLOCS + "preparation", "execute_compute_variable"),
    "bootstrap": (_BLOCS + "descriptive", "execute_bootstrap"),
    "outliers": (_BLOCS + "descriptive", "execute_outliers"),
    "testCompareMeans": (_BLOCS + "tests", "execute_test_compare_means"),
    "testCorrelation": (_BLOCS + "tests", "execute_test_correlation"),
    "testIndependence": (_BLOCS + "tests", "execute_test_independence"),
    "testStationarity": (_BLOCS + "tests", "execute_test_stationarity"),
    "testNormality": (_BLOCS + "tests", "execute_test_normality"),
    "testAnova": (_BLOCS + "tests", "execute_test_anova"),
    "pca": (_BLOCS + "factorielle", "execute_pca"),
    "ca": (_BLOCS + "factorielle", "execute_ca"),
    "mca": (_BLOCS + "factorielle", "execute_mca"),
    "clustering": (_BLOCS + "modeling_clustering", "execute_clustering"),
    "hierarchicalClustering": (_BLOCS + "modeling_clustering", "execute_hierarchical_clustering"),
    "countModel": (_BLOCS + "modeling_econometrics", "execute_count_model"),
    "panel": (_BLOCS + "modeling_econometrics", "execute_panel"),
    "regressionDiagnostics": (_BLOCS + "inference", "execute_regression_diagnostics"),
    "powerAnalysis": (_BLOCS + "inference", "execute_power_analysis"),
    "quantileRegression": (_BLOCS + "inference", "execute_quantile_regression"),
    "equivalenceTest": (_BLOCS + "inference", "execute_equivalence_test"),
    "explainability": (_BLOCS + "modeling_supervised", "execute_explainability"),
    "survival": (_BLOCS + "advanced_analytics", "execute_survival"),
    "causal": (_BLOCS + "advanced_analytics", "execute_causal"),
    "manifold": (_BLOCS + "advanced_analytics", "execute_manifold"),
    "garch": (_BLOCS + "advanced_analytics", "execute_garch"),
    "timeseries": (_BLOCS + "timeseries", "execute_timeseries"),
    "multivariateTimeseries": (_BLOCS + "timeseries", "execute_multivariate_timeseries"),
    "granger": (_BLOCS + "timeseries", "execute_granger"),
    "cointegration": (_BLOCS + "timeseries", "execute_cointegration"),
    "tsDecomposition": (_BLOCS + "timeseries", "execute_ts_decomposition"),
    "chowTest": (_BLOCS + "timeseries", "execute_chow_test"),
    "simulation": (_BLOCS + "simulation", "execute_simulation"),
    "visualization": (_BLOCS + "visualization", "execute_visualization"),
    "insights": (_BLOCS + "output", "execute_insights"),
}

# Champs d'affichage du bloc, sans effet sur le calcul.
_HORS_CALCUL = {"label", "onChange", "onDelete", "runResult", "runStatus", "runMessage", "category", "description"}

_GRAPHES = {
    "pca": [
        "_points = pd.DataFrame(resultat.get('individuals') or [])",
        "if {'Dim1', 'Dim2'} <= set(_points.columns):",
        "    _points.plot.scatter(x='Dim1', y='Dim2', alpha=0.6, title='ACP'); plt.show()",
    ],
    "visualization": [
        "try:",
        "    import plotly.graph_objects as go",
        "    go.Figure(data=resultat.get('data'), layout=resultat.get('layout')).show()",
        "except ImportError:",
        "    print('Pour voir le graphique : pip install plotly')",
    ],
}


def _reglages(params: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in params.items()
            if k not in _HORS_CALCUL and not k.startswith("_") and isinstance(v, (str, int, float, bool, list, dict))}


def emit_executeur(node_type: str, params: dict[str, Any]) -> CodeBlock:
    """Rejoue un bloc du Flux par sa fonction d'exécution."""
    module, fonction = EXECUTEURS[node_type]
    return CodeBlock(
        imports=[PANDAS] + ([PLT] if node_type == "pca" else []),
        moteur=[(module, fonction)],
        body=[
            f"reglages = {py_literal(_reglages(params))}",
            f"resultat = resultat_du_bloc(@{fonction}@(reglages, 'jeu'))",
            f"afficher(resultat); noter({py_literal(node_type)}, resultat)",
            *_GRAPHES.get(node_type, []),
        ],
    )


def _appel(cle: str, repere: Repere, arguments: str, *, avant: list[str] | None = None,
           apres: list[str] | None = None, moteur: list[Repere] | None = None,
           imports: list[str] | None = None, complete: list[str] | None = None) -> CodeBlock:
    """`complete` ajuste le résultat avant son affichage, `apres` trace les figures."""
    return CodeBlock(
        imports=[PANDAS, *(imports or [])],
        moteur=[repere, *(moteur or [])],
        body=[
            *(avant or []),
            f"resultat = @{repere[1]}@({arguments})",
            *(complete or []),
            f"afficher(resultat); noter({py_literal(cle)}, resultat)",
            *(apres or []),
        ],
    )


def _liste(params: dict[str, Any], *cles: str) -> list[str]:
    for cle in cles:
        valeur = params.get(cle)
        if isinstance(valeur, str) and valeur.strip():
            return [c.strip() for c in valeur.split(",") if c.strip()]
        if isinstance(valeur, list) and valeur:
            return [str(c) for c in valeur]
    return []


def emit_descriptives(params: dict[str, Any], *, categorielles: bool = False) -> CodeBlock:
    colonnes = _liste(params, "columns", "_colonnes")
    choix = "exclude='number'" if categorielles else "include='number'"
    source = f"df[{py_literal(colonnes)}]" if colonnes else (
        "df" if "bootstrap_ci" in params else f"df.select_dtypes({choix})")
    option = ", bootstrap_ci=True" if params.get("bootstrap_ci") else ""
    return _appel("descriptives", ("app.core.analysis", "compute_descriptive_stats"), source + option)


def emit_correlation(params: dict[str, Any]) -> CodeBlock:
    methode = str(params.get("method") or "pearson")
    return _appel(
        "correlation", ("app.core.analysis", "compute_correlation_matrix"),
        f"df, method={py_literal(methode)}",
        imports=[PLT, "import seaborn as sns"],
        apres=[
            "plt.figure(figsize=(9, 7))",
            "sns.heatmap(pd.DataFrame(resultat['matrix']).astype(float), annot=True, fmt='.2f', cmap='coolwarm', center=0)",
            f"plt.title({py_literal(f'Corrélations ({methode})')}); plt.tight_layout(); plt.show()",
        ],
    )


def emit_vif(params: dict[str, Any]) -> CodeBlock:
    return _appel("vif", ("app.core.analysis", "compute_vif"), "df")


def emit_series(operation: str, params: dict[str, Any]) -> CodeBlock:
    """Étapes temporelles d'Auto : même tri et même alignement des dates."""
    date, colonnes = params.get("date_col"), _liste(params, "columns", "value_cols")
    horizon = int(params.get("forecast_steps") or 10)
    if operation == "timeseries":
        return _appel(
            "serie", ("app.core.timeseries.univariate", "run_timeseries_analysis"),
            f"df, date_col={date!r}, value_col={params.get('value_col')!r}, forecast_steps={horizon}")
    if operation == "timeseries_multivariate":
        return _appel(
            "series_multivariees", ("app.core.timeseries.pipeline", "run_multivariate_timeseries_analysis"),
            f"df, date_col={date!r}, value_cols={colonnes!r}, forecast_steps={horizon}",
            # Comme dans l'application : un seul test de Johansen, celui de l'étape dédiée.
            complete=["if 'johansen' in RESULTATS:",
                      "    resultat['johansen_cointegration'] = RESULTATS['johansen']"])
    alignement = ("app.core.timeseries.series_preparation", "_series_alignees")
    avant = [f"series = @_series_alignees@(df, {{'date_col': {date!r}, 'columns': {colonnes!r}}})"]
    if operation == "timeseries_cointegration":
        return _appel("johansen", ("app.core.timeseries.tests_multivariate", "test_johansen_cointegration"),
                      "series.dropna()", avant=avant, moteur=[alignement],
                      complete=["resultat['columns'] = list(series.columns)"])
    return CodeBlock(
        imports=[PANDAS],
        moteur=[alignement, ("app.core.timeseries.stationarity", "test_stationarity")],
        body=[*avant,
              "resultat = {c: @test_stationarity@(series[c].dropna()) for c in list(series.columns)[:10]}",
              "afficher(resultat); noter('stationnarite', resultat)"],
    )


def emit_transformations(params: dict[str, Any]) -> CodeBlock:
    """Transformations déjà choisies par l'application, avec le nom des colonnes créées."""
    return CodeBlock(
        imports=[PANDAS],
        moteur=[("app.core.transformations_apply", "apply_transforms_to_df")],
        body=[
            f"transformations = {py_literal(params['transforms'])}",
            "df, resultat = @apply_transforms_to_df@(df, transformations)",
            "afficher(resultat); noter('transformations', resultat)",
        ],
    )


# Étapes d'Auto qui n'ont pas de bloc du même nom dans le Flux.
ETAPES_AUTO = {"count_model", "regression_diagnostics", "timeseries_multivariate", "timeseries_stationarity",
               "timeseries_cointegration"}


def emit_etape_auto(operation: str, params: dict[str, Any]) -> CodeBlock | None:
    """Étape d'une recette Auto, ou None si ce n'en est pas une."""
    if operation == "pca" and isinstance(params.get("columns"), list):
        n = params.get("n_components")
        return _appel("pca", ("app.core.factor_analysis", "run_pca"),
                      f"df, columns={params['columns']!r}" + (f", n_components={int(n)}" if n else ""),
                      apres=_GRAPHES["pca"], imports=[PLT])
    if operation == "count_model":
        return _appel("comptage", ("app.core.count_models", "ajuster_modele_comptage"),
                      f"df, {params.get('target_col')!r}, {_liste(params, 'covariates')!r}")
    if operation == "regression_diagnostics":
        return _appel("diagnostics", ("app.core.regression_diagnostics", "diagnostiquer_regression"),
                      f"df, {params.get('target_col')!r}, {_liste(params, 'feature_cols')!r}")
    if operation == "panel" and params.get("entity_col"):
        return _appel("panel", ("app.core.panel_models", "fit_panel_models"),
                      f"df, entity_col={params['entity_col']!r}, time_col={params.get('time_col')!r}, "
                      f"target_col={params.get('target_col')!r}, covariates={params.get('covariates')!r}")
    if operation == "timeseries_multivariate" or (operation == "timeseries" and params.get("date_col")) \
            or operation in ("timeseries_stationarity", "timeseries_cointegration"):
        return emit_series(operation, params)
    if operation == "transform" and any(isinstance(t, dict) and t.get("new_column")
                                        for t in params.get("transforms") or []):
        return emit_transformations(params)
    return None
