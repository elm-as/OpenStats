import numpy as np
import pandas as pd
from typing import Any

from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import grangercausalitytests
from statsmodels.tsa.vector_ar.vecm import coint_johansen

from app.core.timeseries.residual_diagnostics import _sf


# Erreurs numériques propres à une paire (série constante, matrice singulière) :
# la paire est signalée, les autres sont calculées. Toute autre exception remonte.
_PAIR_ERRORS = (ValueError, np.linalg.LinAlgError)


def _select_lag(pair: pd.DataFrame, max_lag: int) -> int:
    """Retard choisi par le BIC d'un VAR bivarié, sur un échantillon commun à tous les retards."""
    orders = VAR(pair.to_numpy()).select_order(max_lag).selected_orders
    return max(1, int(orders["bic"]))


def _granger_pair(pair: pd.DataFrame, max_lag: int) -> tuple[int, float]:
    """Test F de Granger (pair[1] cause pair[0]) au seul retard choisi par le BIC."""
    lag = _select_lag(pair, max_lag)
    gc = grangercausalitytests(pair, maxlag=[lag])
    return lag, float(gc[lag][0]["ssr_ftest"][1])


def _pair_detail(cause: str, effect: str, lag: int, p_value: float) -> dict[str, Any]:
    significant = p_value < 0.05
    verdict = (
        f"{cause} cause-Granger {effect} (lag {lag}, p={_sf(p_value)})"
        if significant
        else f"{cause} ne cause-Granger pas {effect}"
    )
    return {
        "cause": cause,
        "effect": effect,
        "p_value": _sf(p_value),
        "optimal_lag": lag,
        "significant": significant,
        "interpretation": verdict,
    }


def test_granger_causality(
    data: pd.DataFrame,
    max_lag: int = 4,
) -> dict[str, Any]:
    """Teste la causalité de Granger entre toutes les paires de variables.

    Le retard est choisi par critère d'information avant le test, puis le test F
    est lu à ce seul retard : aucune p-value n'est choisie parmi plusieurs.
    """
    cols = data.columns.tolist()
    matrix: dict[str, dict[str, float | None]] = {c: dict.fromkeys(cols) for c in cols}
    details: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    for cause, effect in ((c, e) for c in cols for e in cols if c != e):
        pair = data[[effect, cause]].dropna()
        if len(pair) < max_lag + 5:
            errors.append({"cause": cause, "effect": effect, "error": "Trop peu d'observations"})
            continue
        try:
            lag, p_value = _granger_pair(pair, max_lag)
        except _PAIR_ERRORS as exc:
            errors.append({"cause": cause, "effect": effect, "error": str(exc)})
            continue
        matrix[cause][effect] = _sf(p_value)
        details.append(_pair_detail(cause, effect, lag, p_value))

    return {
        "max_lag": max_lag,
        "lag_selection": "bic",
        "matrix": matrix,
        "columns": cols,
        "details": details,
        "errors": errors,
    }


def test_johansen_cointegration(
    data: pd.DataFrame,
    det_order: int = 0,
    k_ar_diff: int = 1,
    integration_diagnostics: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Test de cointégration de Johansen avec procédure séquentielle canonique."""
    try:
        result = coint_johansen(data.dropna(), det_order=det_order, k_ar_diff=k_ar_diff)

        trace_stats = result.lr1.tolist()
        trace_cvs = result.cvt.tolist()

        max_eig_stats = result.lr2.tolist()
        max_eig_cvs = result.cvm.tolist()

        n_vars = data.shape[1]
        trace_tests = []
        cointegration_rank = 0
        sequential_stop = False

        for i in range(n_vars):
            cv_95 = trace_cvs[i][1]
            stat = trace_stats[i]
            is_significant = stat > cv_95
            trace_tests.append({
                "hypothesis": f"r ≤ {i}",
                "statistic": _sf(stat),
                "critical_value_95": _sf(cv_95),
                "reject": is_significant,
            })
            # Règle séquentielle Johansen (1988) : on n'incrémente le rang
            # que si TOUTES les hypothèses précédentes ont été rejetées
            if not sequential_stop:
                if is_significant:
                    cointegration_rank = i + 1
                else:
                    sequential_stop = True

        max_eig_tests = []
        for i in range(n_vars):
            cv_95 = max_eig_cvs[i][1]
            stat = max_eig_stats[i]
            is_significant = stat > cv_95
            max_eig_tests.append({
                "hypothesis": f"r ≤ {i}",
                "statistic": _sf(stat),
                "critical_value_95": _sf(cv_95),
                "reject": is_significant,
            })

        raw_cointegration_rank = cointegration_rank
        raw_has_cointegration = raw_cointegration_rank > 0

        assumption_valid = True
        assumption_message = (
            "Hypothèse I(1) non vérifiée : interprétation prudente recommandée."
        )
        if integration_diagnostics is not None:
            assumption_valid = bool(integration_diagnostics.get("all_i1", False))
            if assumption_valid:
                assumption_message = (
                    "Toutes les séries semblent I(1) : le test de Johansen et un VECM "
                    "sont interprétables."
                )
            elif integration_diagnostics.get("all_i0", False):
                assumption_message = (
                    "Toutes les séries sont déjà stationnaires I(0) : la cointégration "
                    "n'est pas le bon cadre et un VECM n'est pas justifié."
                )
            elif integration_diagnostics.get("mixed_orders", False):
                order_text = ", ".join(
                    f"{col}=I({order})"
                    for col, order in (integration_diagnostics.get("orders") or {}).items()
                )
                assumption_message = (
                    f"Ordres d'intégration hétérogènes détectés ({order_text}). "
                    "Le signal Johansen reste exploratoire et un VECM n'est pas recommandé."
                )
            else:
                order_text = ", ".join(
                    f"I({order})" for order in (integration_diagnostics.get("unique_orders") or [])
                )
                assumption_message = (
                    f"Les séries ne sont pas toutes I(1) ({order_text or 'ordre non I(1)'}). "
                    "Le test de Johansen n'est pas exploitable comme preuve robuste de cointégration."
                )

        if assumption_valid:
            has_cointegration = raw_has_cointegration
            usable_cointegration_rank = raw_cointegration_rank
            vecm_eligible = raw_has_cointegration
        else:
            has_cointegration = False
            usable_cointegration_rank = 0
            vecm_eligible = False

        if not assumption_valid and raw_has_cointegration:
            interpretation = (
                f"Signal brut de cointégration détecté (rang brut = {raw_cointegration_rank}), "
                "mais hypothèse I(1) non satisfaite → VECM non recommandé"
            )
        elif has_cointegration:
            interpretation = (
                f"{usable_cointegration_rank} relation(s) de cointégration détectée(s) → "
                "VECM recommandé"
            )
        else:
            interpretation = "Pas de cointégration exploitable détectée → VAR stationarisé recommandé"

        return {
            "det_order": det_order,
            "k_ar_diff": k_ar_diff,
            "trace_tests": trace_tests,
            "max_eigenvalue_tests": max_eig_tests,
            "cointegration_rank": usable_cointegration_rank,
            "has_cointegration": has_cointegration,
            "raw_cointegration_rank": raw_cointegration_rank,
            "raw_has_cointegration": raw_has_cointegration,
            "assumption_valid": assumption_valid,
            "assumption_message": assumption_message,
            "vecm_eligible": vecm_eligible,
            "interpretation": interpretation,
        }
    except Exception as e:
        return {"error": str(e)}
