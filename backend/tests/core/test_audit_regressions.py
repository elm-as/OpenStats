"""Non-régression des défauts relevés par l'audit du catalogue (décembre 2026).

Chaque test reproduit un défaut sur un petit jeu synthétique dont la réponse
est connue. Référence : docs/audits/audit-catalogue-2026-12.md.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from app.core.auto_pipeline import execute_recipe
from app.core.auto_pipeline.recipe import PipelineRecipe, PipelineStep
from app.core.cleaning import run_cleaning_pipeline
from app.core.identifier_typing import is_identifier_series
from app.core.modeling_preparation import prepare_data
from app.core.pipeline.stages.stage_modeling import _model_frame
from app.core.timeseries import test_granger_causality as granger


@pytest.fixture
def survey() -> pd.DataFrame:
    """Enquête : numéro de ligne décimal, notes 0 à 5, retards, cible avec 3 trous."""
    rng = np.random.default_rng(0)
    n = 400
    note = rng.integers(0, 6, n)
    delay = rng.exponential(15, n).round()
    satisfied = np.where(note + rng.normal(0, 1, n) > 2.5, "satisfait", "insatisfait").astype(object)
    satisfied[[5, 50, 300]] = None
    return pd.DataFrame({
        "Numero": np.arange(1, n + 1, dtype=float),
        "note_wifi": note,
        "retard": delay,
        "revenu": rng.lognormal(10, 0.4, n).round(2),
        "satisfaction": satisfied,
    })


# ── C1 : la causalité de Granger n'est plus vide ─────────────────────────

def test_granger_detects_known_direction():
    rng = np.random.default_rng(1)
    n = 400
    cause = rng.normal(size=n)
    effect = np.zeros(n)
    for t in range(2, n):
        effect[t] = 0.4 * effect[t - 1] + 0.9 * cause[t - 2] + rng.normal()
    result = granger(pd.DataFrame({"effet": effect, "cause": cause}), max_lag=4)

    assert result["matrix"]["cause"]["effet"] < 0.001
    assert result["matrix"]["effet"]["cause"] > 0.01
    assert result["errors"] == []


# ── C2 : une cible manquante ne devient jamais une classe ────────────────

def test_prepare_data_drops_missing_target(survey):
    data = prepare_data(survey, "satisfaction")
    classes = set(pd.concat([data["y_train"], data["y_test"]]).astype(str))
    assert classes == {"satisfait", "insatisfait"}
    assert data["rows_without_target"] == 3


def test_methodology_frame_drops_missing_target(survey):
    frame, dropped = _model_frame(survey, ["note_wifi", "retard"], "satisfaction", "classification")
    assert set(frame["satisfaction"].unique()) == {0, 1}
    assert dropped["without_target"] == 3


# ── C5 : une seule règle d'identifiant, numéros décimaux compris ─────────

def test_decimal_row_number_is_identifier(survey):
    assert is_identifier_series(survey["Numero"], "Numero")
    assert not is_identifier_series(survey["revenu"], "revenu")
    assert not is_identifier_series(survey["note_wifi"], "note_wifi")


def test_identifier_never_used_as_feature(survey):
    assert "Numero" not in prepare_data(survey, "satisfaction")["feature_names"]


# ── M16 : le nettoyage ne touche ni la cible ni les valeurs saines ───────

def test_auto_cleaning_keeps_target_and_valid_scores(survey):
    dirty = survey.copy()
    dirty.loc[10, "note_wifi"] = 100_000_000
    steps = [
        {"step": "missing_values", "config": {"default_strategy": "median"}},
        {"step": "outliers", "config": {"method": "iqr", "treatment": "cap", "threshold": 1.5}},
    ]
    cleaned, logs = run_cleaning_pipeline(dirty, steps, protected=["satisfaction"])

    assert cleaned["satisfaction"].isna().sum() == 3
    assert (cleaned["note_wifi"] == 0).sum() == (dirty["note_wifi"] == 0).sum()
    normal = ~dirty["retard"].isin([dirty["retard"].max()])
    assert (cleaned.loc[normal, "retard"] <= dirty.loc[normal, "retard"]).all()
    assert any("satisfaction: protégée" in d for d in logs[0]["details"]["details"])


# ── C10 : l'auto-pipeline ne masque plus un échec ────────────────────────

def _step(key: str, operation: str, params: dict) -> PipelineStep:
    return PipelineStep(key=key, label=key, operation=operation, params=params, rationale="")


def test_auto_pipeline_reports_partial_failure(survey):
    recipe = PipelineRecipe(
        title="t", description="", problem_type="classification", target=None,
        steps=[
            _step("manifold", "manifold", {}),
            _step("survie", "survival", {"durationCol": "colonne_absente"}),
        ],
        estimated_duration_sec=1, confidence="high",
    )
    result = execute_recipe(survey.drop(columns=["satisfaction"]), recipe)

    assert result["steps"]["manifold"]["status"] == "success"
    assert result["steps"]["survie"]["status"] == "error"
    assert result["status"] == "partial"
    assert result["failed_steps"] == ["survie"]


# ── Lot 2 : un score honnête ──────────────────────────────────────────────

@pytest.fixture
def churn() -> pd.DataFrame:
    """Départ rare (environ 20 %) expliqué par la satisfaction, avec un segment qualitatif."""
    rng = np.random.default_rng(2)
    n = 600
    satisfaction = rng.normal(0, 1, n)
    segment = rng.choice(["jeune", "standard", "senior"], n)
    logit = -1.6 - 1.2 * satisfaction + np.where(segment == "senior", 0.6, 0.0)
    return pd.DataFrame({
        "satisfaction": satisfaction,
        "revenu": rng.lognormal(10, 0.4, n),
        "segment": segment,
        "churn": (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int),
    })


def test_methodology_baseline_uses_candidate_metric(churn):
    from app.core.pipeline.models_comparison import compare_models

    X = churn[["satisfaction", "revenu"]]
    result = compare_models(X, churn["churn"], "classification", keys=["logistic"])
    # Classe majoritaire en exactitude équilibrée : 0,5, et non la part de la classe majoritaire.
    assert result["baseline"] == pytest.approx(0.5, abs=1e-9)


def test_competitive_ranking_follows_cross_validation(churn):
    from app.core.modeling import prepare_data as prepare, train_competitive

    data = prepare(churn, "churn", task_type="classification")
    result = train_competitive(data, model_keys=["logistic_regression", "adaboost", "qda", "random_forest"],
                               task_type="classification")
    means = [r["cv_scores"]["mean"] for r in result["ranking"]]

    assert means == sorted(means, reverse=True)
    assert {f["model_key"] for f in result["failed"]}.isdisjoint({"adaboost", "qda"})


def test_logistic_summary_has_readable_standard_errors(churn):
    from app.core.modeling import prepare_data as prepare, train_competitive

    data = prepare(churn, "churn", task_type="classification")
    result = train_competitive(data, model_keys=["logistic_regression"], task_type="classification")
    rows = next(v for v in result["ranking"][0]["model_summary"].values()
                if isinstance(v, list) and v and isinstance(v[0], dict) and "std_error" in v[0])

    assert all(r["std_error"] < 10 for r in rows)
    assert not any(r["variable"] == "segment_jeune" for r in rows)


def test_suspicious_score_is_not_called_healthy():
    from app.core.pipeline.stages.stage_base import StageResult
    from app.core.pipeline.stages.stage_evaluation import stage_validation

    modeling = StageResult(key="modeling", index=9, title="", headline="", data={"score": 0.97})
    correction = StageResult(key="correction", index=8, title="", headline="",
                             data={"final": {"count": 0, "blocking": 0}})
    result = stage_validation(modeling, correction)
    labels = [row[0] for row in result.tables[0]["rows"]]

    assert result.data["healthy"] is False
    assert "Score anormalement élevé" in labels
    assert "Fuite d'information" in labels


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
