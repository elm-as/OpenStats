"""
Exécuteurs pour les nœuds d'Analyse Avancée :
- Survival Analysis (Kaplan-Meier & Cox Proportional Hazards)
- Causal Inference (Difference-in-Differences & 2SLS Instrumental Variables)
- Manifold Projection & Density (t-SNE & DBSCAN)
- Time Series Volatility (GARCH)
"""

from __future__ import annotations

import logging
from typing import Any
import numpy as np

from app.services.dataset_service import dataset_manager

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════
# 1. Analyse de Survie (Kaplan-Meier & Cox)
# ═══════════════════════════════════════════════════════════════════

def execute_survival(node_data: dict[str, Any], dataset_id: int) -> dict[str, Any]:
    """Calcule l'estimation Kaplan-Meier, test Log-Rank et Régression de Cox."""
    df = dataset_manager.get_df(dataset_id)
    if df is None or df.empty:
        return {"status": "error", "message": "Dataset introuvable ou vide"}

    from app.core.survival_analysis import run_survival_analysis

    return run_survival_analysis(
        df=df,
        duration_col=node_data.get("durationCol"),
        event_col=node_data.get("eventCol"),
        group_col=node_data.get("groupCol"),
        covariates=node_data.get("covariates"),
    )


# ═══════════════════════════════════════════════════════════════════
# 2. Inférence Causale (DiD, 2SLS & PSM)
# ═══════════════════════════════════════════════════════════════════

def execute_causal(node_data: dict[str, Any], dataset_id: int) -> dict[str, Any]:
    """Exécute l'estimation Diff-in-Diff (DiD), 2SLS ou Propensity Score Matching (PSM)."""
    df = dataset_manager.get_df(dataset_id)
    if df is None or df.empty:
        return {"status": "error", "message": "Dataset introuvable ou vide"}

    from app.core.causal_regression import CausalColumns, run_causal_estimate

    columns = CausalColumns(
        outcome=node_data.get("outcomeCol"),
        treatment=node_data.get("treatmentCol"),
        time=node_data.get("timeCol"),
        instrument=node_data.get("instrumentCol"),
    )
    options = {"covariates": node_data.get("covariates"), "caliper": node_data.get("caliper")}
    return run_causal_estimate(df, node_data.get("method", "did"), columns, options)


# ═══════════════════════════════════════════════════════════════════
# 3. Projection Manifold & Density (t-SNE & DBSCAN)
# ═══════════════════════════════════════════════════════════════════

def execute_manifold(node_data: dict[str, Any], dataset_id: int) -> dict[str, Any]:
    """Exécute la réduction t-SNE 2D et le clustering par densité DBSCAN."""
    df = dataset_manager.get_df(dataset_id)
    if df is None or df.empty:
        return {"status": "error", "message": "Dataset introuvable ou vide"}

    from app.core.manifold_projection import run_manifold_projection

    return run_manifold_projection(df)


# ═══════════════════════════════════════════════════════════════════
# 4. Volatilité Temporelle (GARCH)
# ═══════════════════════════════════════════════════════════════════

def execute_garch(node_data: dict[str, Any], dataset_id: int) -> dict[str, Any]:
    """Estime la volatilité temporelle conditionnelle GARCH(1,1)."""
    df = dataset_manager.get_df(dataset_id)
    if df is None or df.empty:
        return {"status": "error", "message": "Dataset introuvable ou vide"}

    value_col = node_data.get("valueCol")
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not value_col and num_cols:
        value_col = num_cols[0]

    if not value_col or value_col not in df.columns:
        return {"status": "error", "message": f"Variable numérique '{value_col}' introuvable"}

    from app.core.volatility import estimer_garch, rendements

    serie = df[value_col].dropna().values
    rets = rendements(serie)

    if len(rets) < 30:
        return {"status": "error",
                "message": "Au moins 30 rendements sont requis pour estimer un GARCH(1,1)"}

    ajustement = estimer_garch(rets)
    volatilite = ajustement["volatilite_conditionnelle"]
    persistance = ajustement["alpha"] + ajustement["beta"]

    return {
        "status": "success",
        "message": (f"GARCH(1,1) sur '{value_col}' — {ajustement['methode']}, "
                    f"persistance {persistance:.3f}"),
        "variable": value_col,
        "n_returns": len(rets),
        "estimation_method": ajustement["methode"],
        "is_estimated": ajustement["estime"],
        "log_likelihood": (round(ajustement["log_vraisemblance"], 2)
                           if ajustement["log_vraisemblance"] is not None else None),
        "unconditional_volatility": round(float(np.sqrt(ajustement["variance_inconditionnelle"])), 6),
        "mean_conditional_volatility": round(float(np.mean(volatilite)), 6),
        "garch_parameters": {
            "omega (alpha0)": round(float(ajustement["omega"]), 8),
            "alpha1 (arch)": round(float(ajustement["alpha"]), 4),
            "beta1 (garch)": round(float(ajustement["beta"]), 4),
            "persistence": round(float(persistance), 4),
        },
        "p_values": ajustement.get("p_values"),
        "volatility_series": [round(float(v), 6) for v in volatilite[:200]],
    }
