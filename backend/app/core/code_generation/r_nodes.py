"""
Traduction des noeuds du canvas en blocs de code R.

Regles identiques au generateur Python :
- Chaque bloc declare ses packages necessaires
- Les identifiants passent par des litteraux echappes
- Les parametres du noeud sont lus et valides
- Un noeud non pris en charge signale son incompatibilite
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, r_literal
from app.core.code_generation.r_nodes_analysis import (
    emit_classification,
    emit_correlation,
    emit_descriptive_categorical,
    emit_descriptive_numeric,
    emit_explainability,
    emit_regression,
)
from app.core.code_generation.r_nodes_base import (
    STATS,
    TIDY,
    columns_helper as _columns,
    loader,
    numeric_subset_helper as _numeric_subset,
    target_helper as _target,
)
from app.core.code_generation.r_nodes_econometrics import (
    emit_cointegration,
    emit_multivariate_timeseries,
    emit_stationarity,
    emit_timeseries,
)
from app.core.code_generation.r_nodes_effets import (
    SEULEMENT_PYTHON,
    emit_causal,
    emit_chow,
    emit_cluster,
    emit_decomposition,
    emit_survival,
)
from app.core.code_generation.r_nodes_modeles import (
    emit_ca,
    emit_compute,
    emit_count,
    emit_diagnostics,
    emit_hierarchical,
    emit_mca,
    emit_panel,
    emit_pca,
    emit_quantile,
    emit_vif,
)
from app.core.code_generation.r_nodes_tests import (
    emit_anova,
    emit_bootstrap,
    emit_compare_means,
    emit_equivalence,
    emit_independence,
    emit_normality,
    emit_power,
    emit_test_correlation,
)
from app.core.code_generation.r_nodes_prep import (
    emit_cleaning,
    emit_transform,
    emit_typing,
)
from app.core.code_generation.r_node_builders import (
    emit_chart,
    emit_insights,
    emit_output,
    emit_r_code,
    emit_sql,
)

_HANDLERS = {
    "typing": emit_typing,
    "cleaning": emit_cleaning, "clean": emit_cleaning,
    "transform": emit_transform, "transform_recommend": emit_transform,
    "stationarization_transform": emit_transform,
    "descriptiveNumeric": emit_descriptive_numeric, "descriptive": emit_descriptive_numeric,
    "descriptiveCategorical": emit_descriptive_categorical,
    "correlation": emit_correlation, "correlations": emit_correlation,
    "vif": emit_vif,
    "pca": emit_pca, "cluster": emit_cluster, "clustering": emit_cluster,
    "regression": emit_regression, "classification": emit_classification, "model": emit_regression,
    "explainability": emit_explainability,
    "testStationarity": emit_stationarity, "stationarity": emit_stationarity,
    "timeseries_stationarity": emit_stationarity,
    "cointegration": emit_cointegration, "timeseries_cointegration": emit_cointegration,
    "timeseries": emit_timeseries,
    "multivariateTimeseries": emit_multivariate_timeseries,
    "timeseries_multivariate": emit_multivariate_timeseries,
    "survival": emit_survival, "causal": emit_causal, "hypothesis": emit_compare_means,
    "testCompareMeans": emit_compare_means, "testCorrelation": emit_test_correlation,
    "testIndependence": emit_independence, "testNormality": emit_normality, "testAnova": emit_anova,
    "bootstrap": emit_bootstrap, "powerAnalysis": emit_power, "equivalenceTest": emit_equivalence,
    "countModel": emit_count, "count_model": emit_count, "panel": emit_panel,
    "regressionDiagnostics": emit_diagnostics, "regression_diagnostics": emit_diagnostics,
    "quantileRegression": emit_quantile, "ca": emit_ca, "mca": emit_mca,
    "hierarchicalClustering": emit_hierarchical, "computeVariable": emit_compute,
    "granger": emit_multivariate_timeseries, "tsDecomposition": emit_decomposition, "chowTest": emit_chow,
    "visualization": emit_chart, **SEULEMENT_PYTHON,
    "sql": emit_sql, "python": emit_r_code, "chart": emit_chart,
    "insights": emit_insights, "output": emit_output, "report": emit_output,
}

SUPPORTED_NODE_TYPES = sorted(_HANDLERS)


def emit(node_type: str, params: dict[str, Any], dataset_name: str) -> CodeBlock:
    """Bloc de code R pour un noeud. `supported=False` si non traduisible."""
    handler = _HANDLERS.get(node_type)
    if handler is None:
        return CodeBlock(
            body=[
                f"# NON TRADUIT : le noeud '{node_type}' n'a pas d'equivalent R.",
                f"warning({r_literal(f'Etape non reproduite dans ce script : {node_type}')}, call. = FALSE)",
            ],
            supported=False,
            note=f"aucune traduction R pour '{node_type}'",
        )
    return handler(params)


__all__ = [
    "emit",
    "loader",
    "SUPPORTED_NODE_TYPES",
    "TIDY",
    "STATS",
    "_columns",
    "_target",
    "_numeric_subset",
]
