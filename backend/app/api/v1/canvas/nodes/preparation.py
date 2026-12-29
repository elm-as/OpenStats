"""
Nœuds de préparation — Typage, Nettoyage, Transformation, Calcul.
"""

import json
import logging
from app.services.dataset_service import dataset_manager
from ._shared import _sanitize

logger = logging.getLogger(__name__)

def execute_typing(data, dataset_id):
    overrides = data.get("typeOverrides", {})
    if isinstance(overrides, str):
        try:
            overrides = json.loads(overrides)
        except (json.JSONDecodeError, ValueError):
            overrides = {}
    if overrides and dataset_id:
        for col, new_type in overrides.items():
            if new_type and new_type != "auto":
                try:
                    dataset_manager.update_column_type(dataset_id, col, new_type)
                except Exception as e:
                    logger.warning("Type non appliqué à %s : %s", col, e)

    raw_excluded = data.get("excludedColumns", "[]")
    if isinstance(raw_excluded, str):
        try:
            excluded = json.loads(raw_excluded)
        except (json.JSONDecodeError, ValueError):
            excluded = []
    elif isinstance(raw_excluded, list):
        excluded = raw_excluded
    else:
        excluded = []
    if excluded and dataset_id:
        try:
            dataset_manager.set_excluded_columns(dataset_id, excluded)
        except Exception as e:
            logger.warning("Colonnes non exclues : %s", e)

    ds = dataset_manager.get(dataset_id)
    if ds and ds.get("profile", {}).get("dictionary"):
        types_summary = {}
        for col in ds["profile"]["dictionary"]:
            t = col.get("type_statistique", "inconnu")
            types_summary[t] = types_summary.get(t, 0) + 1
        return {
            "status": "success",
            "message": f"Types détectés: {types_summary}",
            "dataset_id": dataset_id,
            "result": {"types": types_summary, "columns": len(ds["profile"]["dictionary"])},
        }
    return {"status": "success", "message": "Profil de types déjà calculé lors de l'import", "dataset_id": dataset_id}


def _build_cleaning_pipeline_from_actions(actions):
    pipeline = []
    if "drop_duplicates" in actions:
        pipeline.append({"step": "deduplication", "config": {}})
    # Avant l'imputation : une colonne presque vide se retire, elle ne se remplit pas.
    if "drop_high_missing" in actions or "drop_near_constant" in actions:
        pipeline.append({"step": "columns", "config": {
            "max_missing": 0.5 if "drop_high_missing" in actions else None,
            "near_constant": "drop_near_constant" in actions}})
    na_action = None
    for a in actions:
        if a.startswith("fill_") or a == "drop_nulls":
            na_action = a
            break
    if na_action:
        if na_action == "drop_nulls":
            pipeline.append({"step": "missing_values", "config": {"default_strategy": "drop"}})
        elif na_action == "fill_mean":
            pipeline.append({"step": "missing_values", "config": {"default_strategy": "mean"}})
        elif na_action == "fill_median":
            pipeline.append({"step": "missing_values", "config": {"default_strategy": "median"}})
        elif na_action == "fill_knn":
            pipeline.append({"step": "missing_values", "config": {"default_strategy": "knn"}})
    if "iqr_clipping" in actions or "winsorize_1_99" in actions:
        methode = "iqr" if "iqr_clipping" in actions else "percentile"
        pipeline.append({"step": "outliers", "config": {"method": methode, "treatment": "cap", "threshold": 1.5}})
    return pipeline


def execute_cleaning(data, dataset_id):
    mode = data.get("mode", "auto")
    if mode == "auto":
        pipeline = [
            {"step": "deduplication", "config": {}},
            {"step": "missing_values", "config": {"default_strategy": "median"}},
            {"step": "outliers", "config": {"method": "iqr", "treatment": "cap", "threshold": 1.5}},
        ]
    else:
        actions_str = data.get("actions", "")
        actions = [a.strip() for a in actions_str.split(",") if a.strip()]
        pipeline = _build_cleaning_pipeline_from_actions(actions)

    if not pipeline:
        return {"status": "skipped", "message": "Aucune action de nettoyage configurée", "dataset_id": dataset_id}

    result = dataset_manager.clean(dataset_id, pipeline)
    return {
        "status": "success",
        "message": f"Nettoyage appliqué ({len(pipeline)} étapes)",
        "dataset_id": dataset_id,
        "result": _sanitize(result),
    }


def execute_transform(data, dataset_id):
    mode = data.get("mode", "auto")
    action = data.get("action", "")
    actions_str = data.get("actions", "")
    columns_str = data.get("columns", "")

    actions = [a.strip() for a in actions_str.split(",") if a.strip()]
    if not actions and action and action != "auto_recommend":
        actions = [action]

    if mode == "auto" or not actions:
        from app.core.transformations import recommend_transforms
        df = dataset_manager.get_df(dataset_id)
        ds = dataset_manager.get(dataset_id)
        analysis_results = ds.get("analysis_results", {}) if ds else {}
        recs = recommend_transforms(df, analysis_results, None)
        return {
            "status": "success",
            "message": f"{len(recs)} recommandation(s) de transformation",
            "dataset_id": dataset_id,
            "result": _sanitize(recs),
        }
    else:
        from app.core.transformations import apply_transforms_to_df
        df = dataset_manager.get_df(dataset_id, respect_exclusions=False)
        if df is None:
            return {"status": "error", "error": "Dataset introuvable"}

        cols = [c.strip() for c in columns_str.split(",") if c.strip()] if columns_str else df.select_dtypes("number").columns.tolist()
        transforms = [{"column": c, "transform": act, "params": {}} for act in actions for c in cols]
        df_result, logs = apply_transforms_to_df(df, transforms)

        new_dataset_id = dataset_manager.ingerer_derive(df_result, dataset_id, f"Transformed_{dataset_id}")

        reussies = sum(1 for log in logs if log.get("success"))
        echecs = len(logs) - reussies
        return {
            "status": "success",
            "message": f"{reussies} transformation(s) appliquée(s)" + (f", {echecs} en échec" if echecs else ""),
            "dataset_id": new_dataset_id,
            "result": _sanitize({"logs": logs, "shape": {"rows": df_result.shape[0], "columns": df_result.shape[1]}}),
        }


def execute_compute_variable(data, dataset_id):
    new_col = data.get("newColumn", "")
    formula = data.get("formula", "")
    if not new_col or not formula:
        return {"status": "error", "error": "Nom de colonne et formule requis"}
    from app.core.compute_variable import compute_new_variable
    df = dataset_manager.get_df(dataset_id, respect_exclusions=False)
    if df is None:
        return {"status": "error", "error": "Dataset introuvable"}

    df_result, log = compute_new_variable(df, new_col, formula)
    if not log["success"]:
        return {"status": "error", "error": log.get("error", "Erreur de calcul")}

    new_dataset_id = dataset_manager.ingerer_derive(df_result, dataset_id, f"Computed_{new_col}")

    return {
        "status": "success",
        "message": f"Variable '{new_col}' créée",
        "dataset_id": new_dataset_id,
        "result": _sanitize(log),
    }
