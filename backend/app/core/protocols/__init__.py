"""Comparateur de protocoles de validation (module B3 de la feuille de route).

Le même modèle est évalué selon plusieurs découpages : aléatoire, par groupe,
chronologique. L'écart entre eux mesure ce que la validation aléatoire
promet de trop, et dit quel score annoncer.
"""

from __future__ import annotations

import warnings
from typing import Any, Callable

import numpy as np
import pandas as pd

from app.core.protocols.fold_corrections import FoldCorrections, kept_remedies, split_remedies, with_fold_corrections
from app.core.protocols.structure import group_column, time_column, time_order

OPTIMISM = 0.02


def _splits(name: str, X: pd.DataFrame, y: pd.Series, ctx: dict[str, Any]):
    from sklearn.model_selection import GroupKFold, KFold, StratifiedKFold, TimeSeriesSplit

    if name == "aleatoire":
        splitter = (KFold(5, shuffle=True, random_state=0) if ctx["problem"] == "regression"
                    else StratifiedKFold(5, shuffle=True, random_state=0))
        return list(splitter.split(X, y))
    if name == "groupe":
        groups = ctx["groups"].loc[X.index]
        return list(GroupKFold(min(5, groups.nunique())).split(X, y, groups))
    order = np.argsort(ctx["order"].loc[X.index].to_numpy(), kind="stable")
    return [(order[train], order[test]) for train, test in TimeSeriesSplit(5).split(order)]


def _score(build: Callable, X: pd.DataFrame, y: pd.Series, splits, scoring: str) -> tuple[float, float]:
    from sklearn.model_selection import cross_val_score

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        scores = cross_val_score(build(), X, y.to_numpy(), cv=splits, scoring=scoring, n_jobs=1)
    return float(np.mean(scores)), float(np.std(scores))


def compare_protocols(build: Callable, X: pd.DataFrame, y: pd.Series, ctx: dict[str, Any]) -> dict[str, Any]:
    """Évalue `build()` selon chaque protocole applicable et conclut.

    ctx : problem, scoring, metric, groups (Series ou None), group_name, order (Series ou None), order_name.
    """
    protocols = [{"key": "aleatoire", "label": "Aléatoire", "applicable": True,
                  "reason": "lignes supposées indépendantes"}]
    protocols.append({"key": "groupe", "label": "Par groupe", "applicable": ctx.get("groups") is not None,
                      "reason": (f"aucune ligne du même {ctx['group_name']} à la fois en entraînement et en test"
                                 if ctx.get("groups") is not None else
                                 "aucune colonne de groupe aux valeurs répétées (client, agence…)")})
    protocols.append({"key": "temporel", "label": "Chronologique", "applicable": ctx.get("order") is not None,
                      "reason": (f"apprendre sur le passé de {ctx['order_name']}, tester sur la suite"
                                 if ctx.get("order") is not None else "aucune colonne de date ou de période")})
    for protocol in protocols:
        if not protocol["applicable"]:
            continue
        try:
            mean, std = _score(build, X, y, _splits(protocol["key"], X, y, ctx), ctx["scoring"])
            protocol.update(score=round(mean, 4), std=round(std, 4))
        except ValueError as exc:
            protocol.update(applicable=False, reason=f"impossible ici : {exc}")
    return {"metric": ctx["metric"], "protocols": protocols, "verdict": _verdict(protocols, ctx["metric"])}


def _fr(value: float) -> str:
    return f"{value:.3f}".replace(".", ",")


def _verdict(protocols: list[dict[str, Any]], metric: str) -> str:
    scored = [p for p in protocols if "score" in p]
    random_score = next((p for p in scored if p["key"] == "aleatoire"), None)
    structured = [p for p in scored if p["key"] != "aleatoire"]
    if random_score is None:
        return "Aucun protocole n'a pu être évalué."
    if not structured:
        return ("Pas de groupe répété ni d'ordre du temps détecté : la validation aléatoire convient. "
                "Si les lignes viennent de mêmes clients ou de dates successives, le déclarer pour la comparer.")
    worst = min(structured, key=lambda p: p["score"])
    gap = random_score["score"] - worst["score"]
    if gap > max(OPTIMISM, random_score["std"]):
        return (f"La validation aléatoire est optimiste : {metric} {_fr(random_score['score'])} contre "
                f"{_fr(worst['score'])} en découpage {worst['label'].lower()}. Annoncer ce dernier, "
                "plus proche de l'usage réel.")
    return (f"Les protocoles concordent ({metric} {_fr(random_score['score'])} en aléatoire, "
            f"{_fr(worst['score'])} en découpage {worst['label'].lower()}) : le score n'est pas lié au découpage.")


__all__ = ["FoldCorrections", "compare_protocols", "group_column", "kept_remedies", "split_remedies",
           "time_column", "time_order", "with_fold_corrections"]
