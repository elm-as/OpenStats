"""Ordre d'integration (ADF + KPSS) utilise par les diagnostics du pipeline."""

import numpy as np
import pandas as pd

from app.core.stationarity_order import evaluate_stationarity


def test_white_noise_is_stationary():
    rng = np.random.default_rng(1)
    verdict = evaluate_stationarity(pd.Series(rng.normal(size=200)))
    assert verdict["stationary"] is True and verdict["order"] == 0


def test_random_walk_needs_one_difference():
    rng = np.random.default_rng(2)
    verdict = evaluate_stationarity(pd.Series(rng.normal(size=300).cumsum()))
    assert verdict["order"] >= 1 and verdict["stationary"] in (True, False)
    assert verdict["status"] in ("conclusif", "contradictoire")


def test_short_series_is_undetermined():
    verdict = evaluate_stationarity(pd.Series([1.0, 2.0, 3.0]))
    assert verdict["status"] == "indetermine" and verdict["order"] is None
