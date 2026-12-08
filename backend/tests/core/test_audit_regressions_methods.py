"""Non-régression de l'audit (décembre 2026), lots 3 et 4 : caches, simulations, méthodes.

Référence : docs/audits/audit-catalogue-2026-12.md.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


# ── Lot 3 : caches, exports et simulations cohérents ─────────────────────

def test_correlations_use_every_row():
    from app.core.analysis import compute_correlation_matrix

    rng = np.random.default_rng(3)
    n = 40_000
    frame = pd.DataFrame({"a": rng.normal(size=n), "b": rng.normal(size=n)})
    frame.loc[0, ["a", "b"]] = 1e8  # une seule ligne aberrante domine Pearson
    result = compute_correlation_matrix(frame, "pearson")

    assert result["matrix"]["a"]["b"] > 0.99
    assert result["sampled_rows"] is None


def test_correlation_cache_has_one_shape():
    from app.services.dataset_cache import merge_correlations

    flat_legacy = {"matrix": {}, "columns": ["a"], "method": "pearson"}
    merged = merge_correlations(flat_legacy, {"method": "spearman", "matrix": {}})
    assert set(merged) == {"spearman"}
    assert set(merge_correlations(merged, {"method": "pearson"})) == {"spearman", "pearson"}


def test_json_export_survives_estimators():
    import json
    from sklearn.linear_model import LinearRegression
    from app.core.export_formatters import _sanitize_for_json

    payload = _sanitize_for_json({"modeling": {"best_model": LinearRegression(), "score": np.float64(0.8)}})
    assert json.loads(json.dumps(payload))["modeling"]["best_model"] == "<LinearRegression>"


def test_session_results_are_attached_by_reference():
    from app.services.dataset_cache import attach_session_results

    cache = {"model_results": {"target": "y"}}
    data = {}
    attach_session_results(data, cache)
    assert data["model_results"] is cache["model_results"]


def _fitted_churn_model(churn):
    from sklearn.linear_model import LogisticRegression

    X = churn[["satisfaction", "revenu"]]
    return LogisticRegression(max_iter=500).fit(X, churn["churn"]), X


def test_classifier_simulations_use_probabilities(churn):
    from app.core.scenarios_base import predict_outcome

    model, X = _fitted_churn_model(churn)
    outcome = predict_outcome(model, X)
    assert 0 < outcome.min() < outcome.max() < 1
    assert not set(np.unique(outcome)) <= {0, 1}


def test_stress_shocks_stay_in_observed_domain(churn):
    from app.core.scenarios_simulation import stress_test

    model, X = _fitted_churn_model(churn)
    result = stress_test(model, X, list(X.columns), "classification", sigmas=[5.0])
    for variable in result["variables"]:
        column = X[variable["variable"]]
        assert all(column.min() <= s["value"] <= column.max() for s in variable["shocks"])


def test_sensitivity_refuses_qualitative_variable(churn):
    from sklearn.compose import make_column_transformer
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import OneHotEncoder
    from sklearn.linear_model import LogisticRegression
    from app.core.scenarios_simulation import sensitivity_analysis

    features = ["satisfaction", "segment"]
    model = make_pipeline(
        make_column_transformer((OneHotEncoder(), ["segment"]), remainder="passthrough"),
        LogisticRegression(max_iter=500),
    ).fit(churn[features], churn["churn"])

    with pytest.raises(ValueError, match="qualitative"):
        sensitivity_analysis(model, churn, features, "segment")
    assert sensitivity_analysis(model, churn, features, "satisfaction")["points"]


def test_reference_explanation_uses_a_classifier_for_binary_target(churn):
    from app.api.v1.canvas.nodes.modeling_supervised import _explain_reference

    _, explained = _explain_reference(churn.drop(columns=["segment"]), "churn")
    assert "classification" in explained


# ── Lot 4 : méthodes ─────────────────────────────────────────────────────

def test_box_chart_gives_quartiles_per_group():
    from app.api.v1.analysis.chart_data_builder import build_chart_data

    frame = pd.DataFrame({"g": list("aabbb") * 20, "y": np.arange(100.0)})
    result = build_chart_data(frame, "box", x_col="g", y_cols=["y"])
    assert [row["name"] for row in result["data"]] == ["a", "b"]
    assert {"q1", "median", "q3", "min", "max"} <= set(result["data"][0])
    assert sum(len(g["values"]) for g in result["groups"]) == 100


def test_unequal_variances_use_welch_anova():
    from app.core.hypothesis_testing import _compare_means, _welch_anova
    from statsmodels.stats.oneway import anova_oneway

    rng = np.random.default_rng(1)
    groups = [rng.normal(0, 1, 80), rng.normal(0.5, 3, 80), rng.normal(1, 6, 80)]
    reference = anova_oneway(groups, use_var="unequal")
    assert _welch_anova(groups) == pytest.approx((reference.statistic, reference.pvalue))

    frame = pd.DataFrame({"g": np.repeat(["a", "b", "c"], 80), "v": np.concatenate(groups)})
    assert "Welch" in _compare_means(frame, "g", "v")["test"]


def test_compare_means_assumptions_are_checked(churn):
    from app.core.recommendations import check_assumptions_for_test

    checks = check_assumptions_for_test(churn, "compare_means", {"value_col": "revenu", "group_col": "segment"})
    assert checks


def test_numpy_booleans_survive_serialisation():
    from app.api.v1.canvas.nodes._shared import _sanitize
    from app.api.v1.analysis.chart_serialization import sanitize_for_json

    assert _sanitize({"ok": np.bool_(True)}) == {"ok": True}
    assert sanitize_for_json({"ok": np.bool_(False)}) == {"ok": False}


def test_pca_leaves_out_targets_and_indicators():
    from app.core.factor_analysis import run_pca

    rng = np.random.default_rng(0)
    frame = pd.DataFrame(rng.normal(size=(200, 3)), columns=["a", "b", "c"])
    frame["flag"] = rng.integers(0, 2, 200)
    frame["cible"] = frame["a"] * 2
    result = run_pca(frame, exclude=["cible"])
    assert set(result["variables"]) == {"a", "b", "c"}
    assert set(result["excluded_variables"]) == {"flag", "cible"}


def test_dbscan_radius_follows_the_data():
    from sklearn.datasets import make_blobs
    from app.core.density_clustering import run_dbscan

    X, _ = make_blobs(600, centers=[[0, 0], [20, 20]], cluster_std=1.0, random_state=0)
    assert run_dbscan(X * 100)["n_clusters"] == 2
    noise = run_dbscan(np.random.default_rng(0).uniform(size=(300, 8)))
    assert noise["warnings"]


def test_cox_uses_every_analysable_covariate():
    from app.core.survival_analysis import run_survival_analysis

    rng = np.random.default_rng(0)
    frame = pd.DataFrame(rng.normal(size=(300, 7)), columns=[f"x{i}" for i in range(7)])
    frame["duree"] = rng.exponential(10, 300)
    frame["evenement"] = rng.integers(0, 2, 300)
    cox = run_survival_analysis(frame, "duree", "evenement")["cox_regression"]
    assert cox["features"] == [f"x{i}" for i in range(7)]
    chosen = run_survival_analysis(frame, "duree", "evenement", covariates="x6, x1")["cox_regression"]
    assert chosen["features"] == ["x6", "x1"]


def test_random_walks_are_integrated_of_order_one():
    from app.core.timeseries.stationarity import _difference_until_stationary

    rng = np.random.default_rng(4)
    steps = rng.normal(size=1500) * np.where(np.arange(1500) < 750, 1.0, 3.0)
    frame = pd.DataFrame({"marche": np.cumsum(steps)})
    assert _difference_until_stationary(frame)[1] == {"marche": 1}
