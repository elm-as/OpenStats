"""
Ordre d'integration d'une serie par ADF et KPSS, avec un statut explicite
(conclusif, contradictoire, indetermine) plutot qu'un booleen trompeur.

Utilise par les diagnostics du pipeline methodologique.
"""

from __future__ import annotations

import warnings

import pandas as pd

from app.core.statistical_attempt import DEGENERATE_DATA_ERRORS, describe

MIN_OBS_STATIONARITY = 12


def evaluate_stationarity(series: pd.Series, max_diff: int = 2) -> dict:
    """Ordre d'integration par ADF + KPSS, avec statut explicite en cas d'echec.

    KPSS est appele avec regression='ct' au niveau afin de ne pas confondre une
    serie trend-stationnaire avec une racine unitaire (source classique de
    sur-differenciation).
    """
    from statsmodels.tsa.stattools import adfuller, kpss

    work = series.dropna().astype(float)
    if len(work) < MIN_OBS_STATIONARITY:
        return {"status": "indetermine", "reason": "serie trop courte",
                "stationary": False, "order": None, "adf_p": None, "kpss_p": None}

    level_adf = level_kpss = None
    level_kpss_bounded = False

    for order in range(max_diff + 1):
        if work.nunique() < 3:
            return {"status": "indetermine", "reason": "serie degeneree apres differenciation",
                    "stationary": False, "order": None, "adf_p": level_adf, "kpss_p": level_kpss}
        try:
            adf_p = float(adfuller(work, autolag="AIC")[1])
            # 'ct' au niveau (trend-stationnarite possible), 'c' apres differenciation.
            kpss_p, p_is_bound = _kpss_pvalue(work, "ct" if order == 0 else "c")
        except DEGENERATE_DATA_ERRORS as exc:
            return {"status": "indetermine", "reason": describe(exc, limit=120),
                    "stationary": False, "order": None, "adf_p": level_adf, "kpss_p": level_kpss}

        if order == 0:
            level_adf, level_kpss = round(adf_p, 4), round(kpss_p, 4)
            level_kpss_bounded = p_is_bound

        rejects_unit_root = adf_p < 0.05
        keeps_stationarity = kpss_p > 0.05

        if rejects_unit_root and keeps_stationarity:
            return {"status": "conclusif", "stationary": True, "order": order,
                    "adf_p": level_adf, "kpss_p": level_kpss,
                    "kpss_p_bounded": level_kpss_bounded}
        if rejects_unit_root != keeps_stationarity and order == 0:
            # Les deux tests se contredisent : information utile, pas un verdict.
            return {"status": "contradictoire", "stationary": False, "order": 1,
                    "adf_p": level_adf, "kpss_p": level_kpss,
                    "kpss_p_bounded": level_kpss_bounded,
                    "reason": "ADF et KPSS ne concordent pas au niveau"}

        if order < max_diff:
            work = work.diff().dropna()

    return {"status": "conclusif", "stationary": False, "order": max_diff,
            "adf_p": level_adf, "kpss_p": level_kpss,
            "kpss_p_bounded": level_kpss_bounded}


def _kpss_pvalue(series: pd.Series, regression: str) -> tuple[float, bool]:
    """p-value KPSS, en signalant si elle est bornee par la table de reference.

    statsmodels emet un InterpolationWarning quand la statistique sort de la
    table : la p-value renvoyee est alors une borne, pas une valeur exacte.
    C'est une information a conserver, pas un bruit a masquer.
    """
    from statsmodels.tools.sm_exceptions import InterpolationWarning
    from statsmodels.tsa.stattools import kpss

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", InterpolationWarning)
        p_value = float(kpss(series, regression=regression, nlags="auto")[1])
    bounded = any(issubclass(w.category, InterpolationWarning) for w in caught)
    return p_value, bounded
