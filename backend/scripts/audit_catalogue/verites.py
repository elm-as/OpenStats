"""Table unique des contrôles : nom du cas → fonction (corps) → (verdict, constat).

`CAS_VERITE` liste les cas comparés à une valeur vraie du corpus ; les autres
contrôles vérifient une règle de cohérence (sortie exploitable, pas d'erreur
masquée, hypothèse respectée).
"""

from __future__ import annotations

from scripts.audit_catalogue.verites_exploration import CONTROLES_EXPLORATION
from scripts.audit_catalogue.verites_modelisation import CONTROLES_MODELISATION
from scripts.audit_catalogue.verites_temps import CONTROLES_TEMPS

CONTROLES = {**CONTROLES_EXPLORATION, **CONTROLES_MODELISATION, **CONTROLES_TEMPS}

CAS_VERITE = {
    "nœud testNormality (score_credit, revenu)",
    "nœud testAnova + post-hoc",
    "test independence (segment × canal)",
    "test independence (region × genre, indépendants)",
    "stationarity (temperature, piège ADF)",
    "equivalenceTest (TOST)",
    "ca (segment × canal)",
    "nœud outliers (IsolationForest)",
    "model/train classification (churn)",
    "model/train régression (valeur_client)",
    "causal did (clients)",
    "causal did (panel)",
    "causal iv (2SLS)",
    "panel (REST)",
    "panel (avancée)",
    "survival (KM + log-rank + Cox)",
    "nœud chowTest (2023-03-01)",
    "nœud garch (cours_actif)",
    "nœud granger (trafic, ventes)",
    "nœud multivariateTimeseries (VAR)",
    "multivariate var",
    "nœud cointegration (prix)",
    "multivariate vecm",
}
