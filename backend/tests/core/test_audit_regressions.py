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
