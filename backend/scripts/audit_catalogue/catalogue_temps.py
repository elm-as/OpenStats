"""Famille Temps : séries univariées et multivariées sur `openstats_series.csv`."""

from __future__ import annotations

from scripts.audit_catalogue.raccourcis import noeud, route

PRIX = ["indice_prix_matiere", "indice_prix_concurrent", "cout_logistique"]
SYSTEME_VAR = ["trafic_web", "stock_disponible", "nb_reclamations"]


def cas_temps() -> list:
    """ARIMA, SARIMA, Holt-Winters, Prophet, décomposition, ruptures, GARCH, VAR et suite."""
    famille = "Temps"
    univariee = "/datasets/{id}/timeseries"
    multivariee = "/datasets/{id}/timeseries/multivariate"
    cas = [
        route(famille, "timeseries REST (4 modèles, ventes)", "series",
              ("POST", univariee, {"date_col": "date", "value_col": "ventes_quotidiennes",
                                   "models": ["arima", "sarima", "holt_winters", "prophet"], "forecast_steps": 28})),
        noeud(famille, "nœud timeseries SARIMA saison 7", "series",
              ("timeseries", {"dateCol": "date", "valueCol": "ventes_quotidiennes", "model": "sarima",
                              "seasonalPeriod": 7, "forecastSteps": 28, "backtest": True})),
        noeud(famille, "nœud tsDecomposition (période 7)", "series",
              ("tsDecomposition", {"dateCol": "date", "valueCol": "ventes_quotidiennes", "period": 7})),
        noeud(famille, "nœud chowTest (2023-03-01)", "series",
              ("chowTest", {"targetCol": "ventes_quotidiennes", "dateCol": "date", "breakPoint": "2023-03-01",
                            "featureCols": "trafic_web"})),
        noeud(famille, "nœud garch (cours_actif)", "series", ("garch", {"valueCol": "cours_actif"})),
        noeud(famille, "nœud granger (trafic, ventes)", "series",
              ("granger", {"valueCols": "trafic_web,ventes_quotidiennes", "maxLag": 4})),
        noeud(famille, "nœud cointegration (prix)", "series", ("cointegration", {"valueCols": ",".join(PRIX)})),
        noeud(famille, "nœud multivariateTimeseries (VAR)", "series",
              ("multivariateTimeseries", {"dateCol": "date", "valueCols": ",".join(SYSTEME_VAR), "forcedModel": "var"})),
    ]
    for modele in ("var", "vecm", "ardl", "bvar", "pairwise_var", "varmax"):
        colonnes = PRIX if modele == "vecm" else SYSTEME_VAR
        charge = {"date_col": "date", "value_cols": colonnes, "forced_model": modele, "forecast_steps": 14,
                  "target_col": colonnes[-1]}
        cas.append(route(famille, f"multivariate {modele}", "series", ("POST", multivariee, charge)))
    return cas
