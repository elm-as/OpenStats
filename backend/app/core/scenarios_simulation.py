"""
Simulation Monte Carlo, analyse de sensibilité, tornado charts et stress testing.
"""

from __future__ import annotations

from typing import Any
import numpy as np
import pandas as pd

from app.core.scenarios_base import bounded, numeric_feature_names, predict_outcome, prepare_prediction_frame


def sensitivity_analysis(
    model: Any,
    df: pd.DataFrame,
    feature_names: list[str],
    variable: str,
    task_type: str = "regression",
    n_points: int = 20,
    range_pct: float = 0.5,
) -> dict:
    """
    Analyse de sensibilité : fait varier une variable dans une plage
    et observe l'impact sur la prédiction.
    """
    if variable not in feature_names:
        raise ValueError(f"Variable '{variable}' non trouvée dans les features")

    X_base = prepare_prediction_frame(df, feature_names)
    if variable not in numeric_feature_names(X_base, feature_names):
        raise ValueError(f"Variable '{variable}' qualitative : la sensibilité ne s'applique qu'aux variables numériques")

    col_values = X_base[variable]
    col_mean = float(col_values.mean())
    col_std = float(col_values.std())
    col_min, col_max = float(col_values.min()), float(col_values.max())

    range_width = (col_max - col_min) * range_pct
    low = bounded(col_mean - range_width, col_values)
    high = bounded(col_mean + range_width, col_values)
    test_values = np.linspace(low, high, n_points)

    results = []
    for val in test_values:
        X_test = X_base.copy()
        X_test[variable] = val
        preds = predict_outcome(model, X_test)
        results.append({
            "value": float(val),
            "prediction_mean": float(np.nanmean(preds)),
            "prediction_std": float(np.nanstd(preds)),
        })

    pred_at_mean = float(np.nanmean(predict_outcome(model, X_base)))
    if len(results) >= 2 and pred_at_mean != 0 and col_mean != 0:
        delta_x = results[-1]["value"] - results[0]["value"]
        delta_y = results[-1]["prediction_mean"] - results[0]["prediction_mean"]
        elasticity = (delta_y / pred_at_mean) / (delta_x / col_mean)
    else:
        elasticity = None

    return {
        "variable": variable,
        "base_mean": col_mean,
        "base_std": col_std,
        "range": [float(low), float(high)],
        "points": results,
        "elasticity": elasticity,
        "prediction_at_mean": pred_at_mean,
    }


def tornado_chart_data(
    model: Any,
    df: pd.DataFrame,
    feature_names: list[str],
    task_type: str = "regression",
    sigma: float = 1.0,
) -> dict:
    """
    Données pour tornado chart : pour chaque variable, calcule
    la prédiction à mean-σ*std et mean+σ*std.
    """
    X_base = prepare_prediction_frame(df, feature_names)

    baseline_pred = float(np.nanmean(predict_outcome(model, X_base)))
    bars = []

    for var in feature_names:
        if not pd.api.types.is_numeric_dtype(X_base[var]):
            continue

        col_mean = float(X_base[var].mean())
        col_std = float(X_base[var].std())
        if col_std == 0 or np.isnan(col_std):
            continue

        low_value = bounded(col_mean - sigma * col_std, X_base[var])
        high_value = bounded(col_mean + sigma * col_std, X_base[var])
        X_low = X_base.copy()
        X_low[var] = low_value
        pred_low = float(np.nanmean(predict_outcome(model, X_low)))

        X_high = X_base.copy()
        X_high[var] = high_value
        pred_high = float(np.nanmean(predict_outcome(model, X_high)))

        swing = abs(pred_high - pred_low)
        bars.append({
            "variable": var,
            "low_value": low_value,
            "high_value": high_value,
            "pred_low": pred_low,
            "pred_high": pred_high,
            "swing": swing,
            "direction": "positive" if pred_high > pred_low else "negative",
        })

    bars.sort(key=lambda b: b["swing"], reverse=True)

    return {
        "baseline_prediction": baseline_pred,
        "sigma": sigma,
        "bars": bars,
    }


def partial_dependence_data(
    model: Any,
    df: pd.DataFrame,
    feature_names: list[str],
    features: list[str],
    n_points: int = 30,
) -> dict:
    """Partial Dependence Plots : effet marginal de chaque feature."""
    X = prepare_prediction_frame(df, feature_names)

    pdp_results = {}

    for feat in features:
        if feat not in feature_names or not pd.api.types.is_numeric_dtype(X[feat]):
            continue

        values = np.linspace(float(X[feat].min()), float(X[feat].max()), n_points)
        avg_predictions = []

        for val in values:
            X_modified = X.copy()
            X_modified[feat] = val
            preds = predict_outcome(model, X_modified)
            avg_predictions.append(float(np.nanmean(preds)))

        pdp_results[feat] = {
            "values": [float(v) for v in values],
            "predictions": avg_predictions,
            "feature_mean": float(X[feat].mean()),
            "feature_std": float(X[feat].std()),
        }

    return {"features": pdp_results}


def monte_carlo_simulation(
    model: Any,
    df: pd.DataFrame,
    feature_names: list[str],
    n_simulations: int = 1000,
    noise_type: str = "gaussian",
    noise_scale: float = 1.0,
    task_type: str = "regression",
    seed: int | None = 42,
) -> dict:
    """
    Simulation Monte Carlo : génère N scénarios aléatoires
    en perturbant les données et retourne la distribution des prédictions.
    """
    rng = np.random.default_rng(seed)

    X_base = prepare_prediction_frame(df, feature_names)

    numeric_features = [f for f in feature_names if pd.api.types.is_numeric_dtype(X_base[f])]
    stds = {f: float(X_base[f].std()) for f in numeric_features}

    simulation_means = []
    simulation_medians = []

    for _ in range(n_simulations):
        X_sim = X_base.copy()
        for feat in numeric_features:
            std = stds[feat]
            if std == 0 or np.isnan(std):
                continue
            if noise_type == "gaussian":
                noise = rng.normal(0, std * noise_scale, size=len(X_sim))
            else:
                noise = rng.uniform(-std * noise_scale, std * noise_scale, size=len(X_sim))
            X_sim[feat] = (X_sim[feat] + noise).clip(X_base[feat].min(), X_base[feat].max())

        preds = predict_outcome(model, X_sim)
        simulation_means.append(float(np.nanmean(preds)))
        simulation_medians.append(float(np.nanmedian(preds)))

    means_arr = np.array(simulation_means)
    return {
        "n_simulations": n_simulations,
        "noise_type": noise_type,
        "noise_scale": noise_scale,
        "distribution": {
            "mean": float(np.mean(means_arr)),
            "std": float(np.std(means_arr)),
            "min": float(np.min(means_arr)),
            "max": float(np.max(means_arr)),
            "q05": float(np.percentile(means_arr, 5)),
            "q25": float(np.percentile(means_arr, 25)),
            "median": float(np.median(means_arr)),
            "q75": float(np.percentile(means_arr, 75)),
            "q95": float(np.percentile(means_arr, 95)),
        },
        "histogram": _build_histogram(means_arr),
    }


def stress_test(
    model: Any,
    df: pd.DataFrame,
    feature_names: list[str],
    task_type: str = "regression",
    sigmas: list[float] | None = None,
) -> dict:
    """Stress test : applique des chocs de ±1σ et ±2σ sur chaque variable."""
    if sigmas is None:
        sigmas = [1.0, 2.0]

    X_base = prepare_prediction_frame(df, feature_names)

    baseline_pred = float(np.nanmean(predict_outcome(model, X_base)))
    results = []

    for var in feature_names:
        if not pd.api.types.is_numeric_dtype(X_base[var]):
            continue

        col_std = float(X_base[var].std())
        col_mean = float(X_base[var].mean())
        if col_std == 0 or np.isnan(col_std):
            continue

        var_results = {"variable": var, "mean": col_mean, "std": col_std, "shocks": []}

        for s in sigmas:
            for direction in [-1, 1]:
                X_shock = X_base.copy()
                shock_val = bounded(col_mean + direction * s * col_std, X_base[var])
                X_shock[var] = shock_val
                pred = float(np.nanmean(predict_outcome(model, X_shock)))
                var_results["shocks"].append({
                    "sigma": s * direction,
                    "value": shock_val,
                    "prediction": pred,
                    "impact": pred - baseline_pred,
                    "impact_pct": ((pred - baseline_pred) / abs(baseline_pred) * 100) if baseline_pred != 0 else None,
                })

        results.append(var_results)

    return {
        "baseline_prediction": baseline_pred,
        "sigmas_tested": sigmas,
        "variables": results,
    }


def _build_histogram(values: np.ndarray, n_bins: int = 30) -> dict:
    """Helper : construit un histogramme pour la distribution Monte Carlo."""
    counts, bin_edges = np.histogram(values, bins=n_bins)
    return {
        "counts": [int(c) for c in counts],
        "bin_edges": [float(e) for e in bin_edges],
        "bin_centers": [float((bin_edges[i] + bin_edges[i + 1]) / 2) for i in range(len(counts))],
    }
