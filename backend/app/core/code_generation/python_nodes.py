"""
Traduction des noeuds du canvas en blocs de code Python.

Point d'entree unifie : chaque bloc declare ses imports et ses instructions Python
en s'appuyant sur les modules specialises :
- python_nodes_prep : typage, nettoyage, transformations
- python_nodes_analysis : statistiques descriptives, correlations, VIF, modelisation et explicabilite
- python_nodes_econometrics : tests de stationnarite, cointegration, series temporelles, causalite
- python_node_builders : SQL DuckDB, blocs Python personnalises, visualisations et exports
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, py_literal
from app.core.code_generation.python_nodes_prep import (
    PANDAS,
    emit_cleaning,
    emit_transform,
    emit_typing,
)
from app.core.code_generation.python_nodes_analysis import (
    emit_classification,
    emit_cluster,
    emit_correlation,
    emit_descriptive_categorical,
    emit_descriptive_numeric,
    emit_explainability,
    emit_manifold,
    emit_pca,
    emit_regression,
    emit_vif,
)
from app.core.code_generation.python_nodes_econometrics import (
    emit_causal,
    emit_cointegration,
    emit_hypothesis,
    emit_multivariate_timeseries,
    emit_stationarity,
    emit_survival,
    emit_timeseries,
)
from app.core.code_generation.python_node_builders import (
    emit_chart,
    emit_insights,
    emit_output,
    emit_python,
    emit_sql,
)


def _nombres_ecrits(lecture: dict[str, Any]) -> list[str]:
    """Relit les colonnes de nombres ecrits comme du texte, comme l'application l'a fait."""
    colonnes = lecture.get("colonnes_virgule")
    if not colonnes:
        return []
    # Signe des milliers a retirer, en plus des espaces.
    signes = {nom: lecture.get("milliers", {}).get(nom, "") for nom in colonnes}
    return [
        "# Nombres ecrits comme du texte (1 250,50 ou 75 500 FCFA)",
        "def en_nombre(valeur, milliers):",
        "    if not isinstance(valeur, str):",
        "        return valeur",
        "    chiffres = re.search(r'[+-]?\\d[\\d.,\\s]*', valeur)",
        "    if chiffres is None:",
        "        return None",
        "    nombre = re.sub(r'\\s', '', chiffres.group())",
        "    return float((nombre.replace(milliers, '') if milliers else nombre).replace(',', '.'))",
        "",
        f"for colonne, milliers in {py_literal(signes)}.items():",
        "    df[colonne] = df[colonne].map(lambda valeur: en_nombre(valeur, milliers)).astype(float)",
    ]


def loader(dataset_name: str, lecture: dict[str, Any] | None = None) -> CodeBlock:
    """Chargement du jeu de donnees, selon l'extension reelle du fichier."""
    extension = (
        dataset_name.rsplit(".", 1)[-1].lower() if "." in dataset_name else "csv"
    )
    name = py_literal(dataset_name)
    nombres: list[str] = []

    lecture = lecture or {}

    if extension in ("xlsx", "xls"):
        feuille = f", sheet_name={py_literal(lecture['feuille'])}" if lecture.get("feuille") else ""
        nombres = _nombres_ecrits(lecture)
        call, extra = (
            f"pd.read_excel({name}{feuille})",
            "import openpyxl  # moteur de lecture Excel",
        )
    elif extension == "parquet":
        call, extra = f"pd.read_parquet({name})", "import pyarrow  # moteur Parquet"
    elif extension == "json":
        call, extra = f"pd.read_json({name})", ""
    elif extension == "tsv":
        call, extra = f"pd.read_csv({name}, sep='\\t')", ""
    else:
        options = ""
        if lecture and lecture["separateur"] != ",":
            options += f", sep={py_literal(lecture['separateur'])}"
        if lecture and lecture["encodage"] != "utf-8":
            options += f", encoding={py_literal(lecture['encodage'])}"
        call, extra = f"pd.read_csv({name}{options})", ""
        nombres = _nombres_ecrits(lecture)

    return CodeBlock(
        imports=[PANDAS] + (["import re"] if nombres else []) + ([extra] if extra else []),
        body=[
            "# Chargement du jeu de donnees",
            f"df = {call}",
            *nombres,
            "print(f'Dataset : {df.shape[0]} lignes, {df.shape[1]} colonnes')",
        ],
    )


def emit(node_type: str, params: dict[str, Any], dataset_name: str) -> CodeBlock:
    """Bloc de code Python pour un noeud. `supported=False` si non traduisible."""
    handler = _HANDLERS.get(node_type)
    if handler is None:
        return CodeBlock(
            body=[
                f"# NON TRADUIT : le noeud '{node_type}' n'a pas d'equivalent Python.",
                # Signale a l'execution sans arreter les etapes suivantes.
                f"print({py_literal(f'ATTENTION : etape non reproduite dans ce script : {node_type}')})",
            ],
            supported=False,
            note=f"aucune traduction Python pour '{node_type}'",
        )
    return handler(params)


_HANDLERS = {
    "typing": emit_typing,
    "cleaning": emit_cleaning,
    "clean": emit_cleaning,
    "transform": emit_transform,
    "transform_recommend": emit_transform,
    "stationarization_transform": emit_transform,
    "descriptiveNumeric": emit_descriptive_numeric,
    "descriptive": emit_descriptive_numeric,
    "descriptiveCategorical": emit_descriptive_categorical,
    "correlation": emit_correlation,
    "correlations": emit_correlation,
    "vif": emit_vif,
    "pca": emit_pca,
    "manifold": emit_manifold,
    "cluster": emit_cluster,
    "clustering": emit_cluster,
    "regression": emit_regression,
    "classification": emit_classification,
    "model": emit_regression,
    "explainability": emit_explainability,
    "testStationarity": emit_stationarity,
    "stationarity": emit_stationarity,
    "timeseries_stationarity": emit_stationarity,
    "cointegration": emit_cointegration,
    "timeseries_cointegration": emit_cointegration,
    "timeseries": emit_timeseries,
    "timeseries_forecast": emit_timeseries,
    "multivariateTimeseries": emit_multivariate_timeseries,
    "timeseries_multivariate": emit_multivariate_timeseries,
    "survival": emit_survival,
    "causal": emit_causal,
    "hypothesis": emit_hypothesis,
    "sql": emit_sql,
    "python": emit_python,
    "chart": emit_chart,
    "insights": emit_insights,
    "output": emit_output,
    "report": emit_output,
}

SUPPORTED_NODE_TYPES = sorted(_HANDLERS)
