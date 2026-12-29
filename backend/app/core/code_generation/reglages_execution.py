"""
Choix faits par l'application pendant une analyse automatique, transmis au script.

Le script reproductible ne doit pas refaire ses propres choix : il reprend ceux
de l'exécution (transformations appliquées, variables retenues, découpage,
modèle gagnant, ordre ARIMA, régime du VAR) pour retrouver les mêmes chiffres.
"""

from __future__ import annotations

import copy
from typing import Any


def _par_operation(resultats: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for cle, etape in (resultats or {}).items():
        if not isinstance(etape, dict) or etape.get("status") != "success":
            continue
        res = etape.get("result")
        if isinstance(res, dict):
            out[etape.get("operation") or cle] = res
    return out


def _reglages_modele(res: dict[str, Any], donnees: dict[str, Any]) -> dict[str, Any] | None:
    from app.core.modeling_registry import CLASSIFICATION_MODELS, REGRESSION_MODELS

    split = res.get("data_split") or {}
    best = res.get("best") or (res.get("ranking") or [{}])[0]
    task = res.get("task_type") or best.get("task_type") or "regression"
    cle = best.get("model_key") or res.get("best_model_key") or ""
    info = (REGRESSION_MODELS if task == "regression" else CLASSIFICATION_MODELS).get(cle)
    if not info or not split.get("features") or not res.get("target"):
        return None
    cls = info["class"]
    taille_test = lire_decimal(donnees, "testSize", 20.0)
    contrat = (res.get("information_contract") or {}).get("excluded") or []
    return {
        "target": res["target"],
        "task_type": task,
        "model_key": cle,
        "features": list(split["features"]),
        "temporal_column": split.get("temporal_column") if split.get("strategy") == "time" else None,
        "test_size": taille_test / 100.0 if taille_test > 1 else taille_test,
        "train_size": int(split.get("train_size") or 0),
        "competitive": True,
        "model_name": best.get("model_name"),
        # XGBoost et LightGBM exposent leurs classes à la racine du paquet.
        "module": cls.__module__.split(".")[0] if cls and not cls.__module__.startswith("sklearn")
        else (cls.__module__.rsplit("._", 1)[0] if cls else None),
        "classe": cls.__name__ if cls else None,
        "params": dict(best.get("best_params") or {}),
        "needs_scaling": bool(info.get("needs_scaling")),
        "exclues": [str(v.get("column") or v.get("name")) if isinstance(v, dict) else str(v) for v in contrat],
    }


def lire_decimal(data: dict[str, Any], cle: str, defaut: float) -> float:
    try:
        return float(data.get(cle) or defaut)
    except (TypeError, ValueError):
        return defaut


# Choix automatiques de l'application, que le script R reprend au lieu de les refaire.
_CHOIX_REPRIS = {
    "clustering": ("k",), "cluster": ("k",), "pca": ("variables",), "tsDecomposition": ("column",),
    "panel": ("entity_column", "time_column", "target_column", "pooled_ols"),
}


def injecter_reglages(nodes: list[dict[str, Any]], resultats: dict[str, Any]) -> list[dict[str, Any]]:
    """Copie des nœuds, complétés des choix faits pendant l'exécution.

    `resultats` est indexé par étape (Auto) ou par identifiant de bloc (Flux).
    """
    par_op = _par_operation(resultats)
    out = copy.deepcopy(nodes)
    for node in out:
        op = node.get("type")
        du_bloc = resultats.get(str(node.get("id")))
        res = du_bloc.get("result") if isinstance(du_bloc, dict) else par_op.get(op)
        if not isinstance(res, dict):
            continue
        data = node.setdefault("data", {})
        if op in _CHOIX_REPRIS:
            data["_choix"] = {k: v for k, v in res.items() if k in _CHOIX_REPRIS[op]}
        if op == "transform" and res.get("logs") and isinstance(data.get("transforms"), list):
            data["transforms"] = [
                {"column": log["column"], "transform": log["transform"], "new_column": log.get("new_column"),
                 "replace": log.get("new_column") == log["column"]}
                for log in res.get("logs") or []
                if isinstance(log, dict) and log.get("success") and log.get("column")
            ]
        elif op in ("model", "regression", "classification"):
            reglages = _reglages_modele(res, data)
            if reglages:
                data["_app"] = reglages
        # Choix repris par le script R, qui n'embarque pas le moteur.
        elif op == "timeseries":
            ordre = ((res.get("models") or {}).get("arima") or {}).get("order")
            if ordre:
                data["_ordre_arima"] = list(ordre)
        elif op in ("timeseries_multivariate", "multivariateTimeseries"):
            regime = (res.get("granger_causality") or res).get("data_regime")
            if regime:
                data["_regime_granger"] = regime
    return out
