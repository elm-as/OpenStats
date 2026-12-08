"""
Cache mémoire LRU pour les DataFrames.
"""

from __future__ import annotations

import collections
import threading
import pandas as pd
from app.services.storage_service import storage

_DF_CACHE: collections.OrderedDict[str, pd.DataFrame] = collections.OrderedDict()
_DF_CACHE_LOCK = threading.Lock()
_DF_CACHE_MAX = 20


def cached_read_parquet(dataset_id: str, version: int) -> pd.DataFrame:
    """Lit un Parquet avec mise en cache mémoire LRU."""
    key = f"{dataset_id}:v{version}"
    with _DF_CACHE_LOCK:
        if key in _DF_CACHE:
            _DF_CACHE.move_to_end(key)
            return _DF_CACHE[key]
    df = storage.load_dataframe(dataset_id, version)
    with _DF_CACHE_LOCK:
        if len(_DF_CACHE) >= _DF_CACHE_MAX:
            _DF_CACHE.popitem(last=False)
        _DF_CACHE[key] = df
    return df


def invalidate_df_cache(dataset_id: str, version: int | None = None) -> None:
    """Invalide les entrées de cache pour un dataset."""
    prefix = f"{dataset_id}:v{version}" if version is not None else f"{dataset_id}:"
    with _DF_CACHE_LOCK:
        keys = [k for k in _DF_CACHE if k.startswith(prefix)]
        for k in keys:
            del _DF_CACHE[k]


RESULT_KEYS = ("analysis_results", "model_results", "timeseries_results",
               "multivariate_ts_results", "factor_results", "cleaning_log", "transform_logs")


def attach_session_results(data: dict, cache: dict) -> None:
    """Expose dans la fiche d'un jeu, par référence, les résultats du cache de session."""
    for key in RESULT_KEYS:
        if key in cache:
            data[key] = cache[key]


_CORRELATION_METHODS = ("pearson", "spearman", "kendall")


def merge_correlations(previous: dict | None, result: dict) -> dict:
    """Range une matrice de corrélation dans le format unique `{méthode: résultat}`.

    Le canvas et l'auto-pipeline la rangeaient à plat : l'export Excel
    parcourait alors `columns` ou `matrix` comme s'il s'agissait de méthodes.
    """
    kept = {m: v for m, v in (previous or {}).items() if m in _CORRELATION_METHODS}
    return {**kept, result.get("method", "pearson"): result}


def describe_simulated_model(model_results: dict) -> dict:
    """Ce qu'une simulation a réellement simulé, à afficher avec son résultat."""
    ranking = model_results.get("ranking") or [{}]
    return {
        "target": model_results.get("target"),
        "model": ranking[0].get("model_name"),
        "task_type": model_results.get("task_type"),
        "output": "probabilité de la classe positive" if model_results.get("task_type") == "classification"
        else "valeur prédite",
    }
