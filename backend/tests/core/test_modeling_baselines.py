"""Références naïves et diagnostic d'un classement de modèles."""

import numpy as np
import pandas as pd

from app.core.modeling_baselines import regression_baselines, regression_diagnostics


def _trend_data():
    """Cible en forte tendance, découpage chronologique : le test dépasse l'entraînement."""
    y = pd.Series(np.linspace(100, 300, 30))
    return {
        "y_train": y.iloc[:24], "y_test": y.iloc[24:],
        "split_info": {"strategy": "time"},
    }


def test_time_split_adds_last_value_reference():
    keys = [b["model_key"] for b in regression_baselines(_trend_data())]
    assert keys == ["baseline_last_value", "baseline_mean"]


def test_random_split_only_mean_reference():
    data = _trend_data() | {"split_info": {"strategy": "random"}}
    assert [b["model_key"] for b in regression_baselines(data)] == ["baseline_mean"]


def test_model_worse_than_persistence_is_critical_and_explained():
    data = _trend_data()
    baselines = regression_baselines(data)
    flat = np.full(6, data["y_train"].mean())
    ranking = [{"metrics": {"rmse": float(np.sqrt(((data["y_test"] - flat) ** 2).mean())) + 1, "r2": -3.0}}]
    diag = regression_diagnostics(data, ranking, baselines)
    assert diag["quality_flag"] == "critical"
    assert diag["beats_baseline"] is False
    assert ranking[0]["beats_baseline"] is False
    text = " ".join(diag["messages"])
    assert "dernière valeur connue" in text
    assert "extrapoler" in text
    assert "6 observations de test" in text


def test_model_better_than_references_is_ok():
    data = _trend_data()
    ranking = [{"metrics": {"rmse": 0.5, "r2": 0.99}}]
    diag = regression_diagnostics(data, ranking, regression_baselines(data))
    assert diag["beats_baseline"] is True
    assert diag["quality_flag"] == "ok"


def test_test_winner_contradicted_by_cv_is_flagged():
    data = _trend_data()
    ranking = [
        {"model_name": "Poly", "metrics": {"rmse": 0.5, "r2": 0.9}, "cv_scores": {"mean": -40.0}},
        {"model_name": "Lin", "metrics": {"rmse": 0.6, "r2": 0.8}, "cv_scores": {"mean": 0.5}},
        {"model_name": "RF", "metrics": {"rmse": 0.7, "r2": 0.7}, "cv_scores": {"mean": 0.2}},
    ]
    diag = regression_diagnostics(data, ranking, regression_baselines(data))
    assert any("Lin est plus stable" in m for m in diag["messages"])
