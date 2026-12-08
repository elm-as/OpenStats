"""
Estimateurs causaux par régression : différence de différences (DiD) et
doubles moindres carrés (2SLS).

L'appariement sur score de propension vit dans `causal_inference.py`.
Ce module ne dépend que de pandas et statsmodels : le canvas, la route
d'analyse avancée et l'auto-pipeline l'appellent tous de la même façon.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.sandbox.regression.gmm import IV2SLS


@dataclass(frozen=True)
class CausalColumns:
    """Colonnes d'une estimation causale. Une colonne absente est choisie par défaut."""

    outcome: str | None = None
    treatment: str | None = None
    time: str | None = None
    instrument: str | None = None


def _error(message: str) -> dict[str, Any]:
    return {"status": "error", "message": message}


def _binary_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if df[c].dropna().nunique() == 2]


def _numeric_columns(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(include=[np.number]).columns.tolist()


def _first(candidates: list[str], excluded: tuple[str | None, ...]) -> str | None:
    return next((c for c in candidates if c not in excluded), None)


def resolve_columns(df: pd.DataFrame, columns: CausalColumns) -> CausalColumns:
    """Complète les colonnes manquantes : résultat numérique, traitement et période binaires."""
    outcome = columns.outcome or _first(_numeric_columns(df), ())
    treatment = columns.treatment or _first(_binary_columns(df), ())
    time = columns.time or _first(_binary_columns(df), (treatment,))
    instrument = columns.instrument or _first(_numeric_columns(df), (outcome, treatment))
    return CausalColumns(outcome=outcome, treatment=treatment, time=time, instrument=instrument)


def run_difference_in_differences(df: pd.DataFrame, columns: CausalColumns) -> dict[str, Any]:
    """ATT par régression y = a + b·traité + c·après + d·(traité × après)."""
    if not columns.time or columns.time not in df.columns:
        return _error("Seconde variable binaire (période/temps) requise pour la DiD")

    outcome, treatment, time = columns.outcome, columns.treatment, columns.time
    sub = df[[outcome, treatment, time]].dropna().copy()
    sub["interaction"] = sub[treatment] * sub[time]
    design = sm.add_constant(sub[[treatment, time, "interaction"]])
    model = sm.OLS(sub[outcome], design).fit()

    att = float(model.params.get("interaction", 0.0))
    p_val = float(model.pvalues.get("interaction", 1.0))
    se = float(model.bse.get("interaction", 0.0))
    return {
        "status": "success",
        "message": f"Estimateur DiD (ATT = {att:.4f}, p = {p_val:.4f})",
        "method": "Difference-in-Differences (DiD)",
        "outcome_column": outcome,
        "treatment_column": treatment,
        "time_column": time,
        "att_estimate": round(att, 4),
        "std_error": round(se, 4),
        "p_value": round(p_val, 4),
        "is_significant": bool(p_val < 0.05),
        "r_squared": round(float(model.rsquared), 4),
        "n_observations": int(len(sub)),
    }


def _first_stage(sub: pd.DataFrame, columns: CausalColumns) -> Any:
    """Première étape : un instrument faible rend la 2SLS moins fiable que les MCO."""
    exog = sm.add_constant(sub[[columns.instrument]], has_constant="add")
    return sm.OLS(sub[columns.treatment], exog).fit()


def run_two_stage_least_squares(df: pd.DataFrame, columns: CausalColumns) -> dict[str, Any]:
    """Effet instrumenté du traitement, comparé aux MCO non instrumentées."""
    if not columns.instrument or columns.instrument not in df.columns:
        return _error("Variable instrumentale requise pour la 2SLS")

    outcome, treatment, instrument = columns.outcome, columns.treatment, columns.instrument
    sub = df[[outcome, treatment, instrument]].dropna().copy()
    if len(sub) < 10:
        return _error("Trop peu d'observations completes pour la 2SLS")

    # La constante est indispensable : sans elle, 2SLS estime un rapport de
    # moments non centrés et le coefficient n'a pas d'interprétation.
    exog = sm.add_constant(sub[[treatment]], has_constant="add")
    instruments = sm.add_constant(sub[[instrument]], has_constant="add")
    iv_fit = IV2SLS(sub[outcome], exog, instruments).fit()
    coef = float(iv_fit.params[treatment])
    p_val = float(iv_fit.pvalues[treatment])

    first = _first_stage(sub, columns)
    f_first = float(first.fvalue) if first.fvalue is not None else None
    coef_ols = float(sm.OLS(sub[outcome], exog).fit().params[treatment])
    return {
        "status": "success",
        "message": (f"Régression 2SLS (Coef = {coef:.4f}, p = {p_val:.4f}), "
                    f"MCO non instrumentées : {coef_ols:.4f}"),
        "method": "Two-Stage Least Squares (2SLS)",
        "outcome_column": outcome,
        "treatment_column": treatment,
        "instrument_column": instrument,
        "coefficient": round(coef, 4),
        "p_value": round(p_val, 4),
        "is_significant": bool(p_val < 0.05),
        "ols_coefficient": round(coef_ols, 4),
        "endogeneity_gap": round(coef_ols - coef, 4),
        "first_stage_f": round(f_first, 2) if f_first is not None else None,
        "weak_instrument": bool(f_first is not None and f_first < 10),
        "first_stage_r2": round(float(first.rsquared), 4),
        "n_observations": int(len(sub)),
    }


def _covariate_list(raw: Any) -> list[str] | None:
    if isinstance(raw, str):
        return [c.strip() for c in raw.split(",") if c.strip()]
    return raw or None


def _run_psm(df: pd.DataFrame, columns: CausalColumns, options: dict[str, Any]) -> dict[str, Any]:
    from app.core.causal_inference import run_propensity_score_matching

    return run_propensity_score_matching(
        df=df,
        treatment_col=columns.treatment,
        outcome_col=columns.outcome,
        covariates=_covariate_list(options.get("covariates")),
        caliper=float(options.get("caliper") or 0.2),
    )


def run_causal_estimate(
    df: pd.DataFrame,
    method: str,
    columns: CausalColumns,
    options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Point d'entrée unique : `did`, `psm`, ou 2SLS pour toute autre méthode."""
    resolved = resolve_columns(df, columns)
    if resolved.outcome not in df.columns or resolved.treatment not in df.columns:
        return _error("Colonnes résultat et traitement requises")
    if method == "psm":
        return _run_psm(df, resolved, options or {})
    if method == "did":
        return run_difference_in_differences(df, resolved)
    return run_two_stage_least_squares(df, resolved)
