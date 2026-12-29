"""
Traduction des noeuds du canvas en blocs de code Python.

Point d'entree unifie : chaque bloc declare ses imports et ses instructions Python
en s'appuyant sur les modules specialises :
- python_nodes_moteur : analyses, rejouees par le code meme de l'application
- python_nodes_modeles : regression et classification, modele retenu par l'application
- python_nodes_analysis : modele de reference quand le bloc n'a pas ete execute
- python_nodes_prep : typage, nettoyage, transformations d'une recette
- python_node_builders : SQL DuckDB, blocs Python personnalises, visualisations et exports
"""

from __future__ import annotations

from functools import partial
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
    emit_regression,
)
from app.core.code_generation.python_nodes_modeles import emit_importances, emit_modele_retenu
from app.core.code_generation.python_nodes_moteur import (
    ETAPES_AUTO,
    EXECUTEURS,
    emit_correlation,
    emit_descriptives,
    emit_etape_auto,
    emit_executeur,
    emit_vif,
)
from app.core.code_generation.python_node_builders import (
    emit_chart,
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


_TYPAGE = ("app.core.statistical_types", "apply_type_overrides_to_dataframe")
AVERTISSEMENT_MODIFIE = ("ATTENTION : ce jeu a été nettoyé dans l'application, ce script lit le fichier d'origine. "
                         "Pour les mêmes chiffres, exportez les données depuis l'écran Données et chargez ce fichier.")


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
        if lecture.get("separateur", ",") != ",":
            options += f", sep={py_literal(lecture['separateur'])}"
        if lecture.get("encodage", "utf-8") != "utf-8":
            options += f", encoding={py_literal(lecture['encodage'])}"
        call, extra = f"pd.read_csv({name}{options})", ""
        nombres = _nombres_ecrits(lecture)

    # Types changes par l'utilisateur dans l'ecran Donnees
    forces = lecture.get("types") or {}
    types = ([f"df, _ = @{_TYPAGE[1]}@(df, {py_literal(forces)})"] if forces else [])

    return CodeBlock(
        moteur=[_TYPAGE] if forces else [],
        imports=[PANDAS] + (["import re"] if nombres else []) + ([extra] if extra else []),
        body=[
            "# Chargement du jeu de donnees : placez le fichier dans le dossier de ce script",
            f"df = {call}",
            *nombres,
            *types,
            *([f"print({py_literal(AVERTISSEMENT_MODIFIE)})"] if lecture.get("modifie") else []),
            "print(f'Dataset : {df.shape[0]} lignes, {df.shape[1]} colonnes')",
        ],
    )


def emit(node_type: str, params: dict[str, Any], dataset_name: str) -> CodeBlock:
    """Bloc de code Python pour un noeud. `supported=False` si non traduisible."""
    if node_type in ("regression", "classification", "model") and isinstance(params.get("_app"), dict):
        return emit_modele_retenu(params["_app"])
    etape = emit_etape_auto(node_type, params)
    if etape is not None:
        return etape
    if node_type == "explainability" and params.get("target_col"):
        return emit_importances()
    # Une recette (Auto, mode rigoureux) decrit sa preparation par des listes ;
    # le bloc du Flux par du texte, que sa fonction d'execution sait lire.
    recette = isinstance(params.get("actions"), list) or isinstance(params.get("transforms"), list)
    if node_type in ("cleaning", "transform") and recette:
        return emit_cleaning(params) if node_type == "cleaning" else emit_transform(params)
    if _ALIAS.get(node_type, node_type) in EXECUTEURS:
        return emit_executeur(_ALIAS.get(node_type, node_type), params)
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


# Anciens noms de blocs, encore presents dans des modeles enregistres.
_ALIAS = {"cluster": "clustering", "stationarity": "testStationarity", "hypothesis": "testCompareMeans"}

_HANDLERS = {
    "typing": emit_typing,
    "clean": emit_cleaning,
    "transform_recommend": emit_transform,
    "stationarization_transform": emit_transform,
    "descriptiveNumeric": emit_descriptives,
    "descriptive": emit_descriptives,
    "descriptiveCategorical": partial(emit_descriptives, categorielles=True),
    "correlation": emit_correlation,
    "correlations": emit_correlation,
    "vif": emit_vif,
    "regression": emit_regression,
    "classification": emit_classification,
    "model": emit_regression,
    "sql": emit_sql,
    "python": emit_python,
    "chart": emit_chart,
    "output": emit_output,
    "report": emit_output,
}

SUPPORTED_NODE_TYPES = sorted({*_HANDLERS, *EXECUTEURS, *_ALIAS, *ETAPES_AUTO})
