"""
Références naïves et lecture honnête d'un classement de modèles.

Un classement n'a de sens que comparé à ce qu'on obtient sans modèle :
la moyenne d'entraînement, et pour un découpage chronologique la dernière
valeur connue (persistance). Ce module calcule ces références sur le même
jeu de test que les modèles et explique, en clair, pourquoi un classement
peut être mauvais (petit test, extrapolation, aucun gain sur la référence).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from app.core.modeling_metrics import _regression_metrics

SMALL_TEST = 10


def regression_baselines(data: dict) -> list[dict[str, Any]]:
    """Prédictions naïves évaluées sur le jeu de test, avec les mêmes métriques."""
    y_train, y_test = data["y_train"], data["y_test"]
    if len(y_test) == 0 or len(y_train) == 0:
        return []
    refs = [("mean", "Référence : moyenne d'entraînement", float(y_train.mean()))]
    if data.get("split_info", {}).get("strategy") == "time":
        refs.insert(0, ("last_value", "Référence : dernière valeur connue", float(y_train.iloc[-1])))
    out = []
    for key, label, value in refs:
        prediction = np.full(len(y_test), value)
        out.append({"model_key": f"baseline_{key}", "model_name": label,
                    "baseline": True, "metrics": _regression_metrics(y_test, prediction)})
    return out


def classification_baselines(data: dict) -> list[dict[str, Any]]:
    """Classe majoritaire de l'entraînement, évaluée sur le test."""
    y_train, y_test = data["y_train"], data["y_test"]
    if len(y_test) == 0 or len(y_train) == 0:
        return []
    majority = pd.Series(y_train).mode().iloc[0]
    accuracy = float((pd.Series(y_test).to_numpy() == majority).mean())
    return [{"model_key": "baseline_majority", "model_name": "Référence : classe majoritaire",
             "baseline": True, "metrics": {"accuracy": round(accuracy, 6)}}]


def _fr(value: float) -> str:
    return f"{value:.2f}".replace(".", ",").replace("-", "−")


def _cv_contradiction(ranking: list[dict]) -> str | None:
    """Le gagnant du test est-il nettement battu en validation croisée ? Choix alors fragile."""
    scored = [r for r in ranking if (r.get("cv_scores") or {}).get("mean") is not None]
    if len(scored) < 3 or scored[0] is not ranking[0]:
        return None
    by_cv = max(scored, key=lambda r: r["cv_scores"]["mean"])
    winner_cv = ranking[0]["cv_scores"]["mean"]
    median_cv = float(np.median([r["cv_scores"]["mean"] for r in scored]))
    if by_cv is ranking[0] or winner_cv >= median_cv:
        return None
    return (
        f"{ranking[0]['model_name']} gagne sur le test mais se classe mal en validation croisée "
        f"(score de validation croisée {_fr(winner_cv)}) : choix fragile, {by_cv['model_name']} est plus stable "
        f"({_fr(by_cv['cv_scores']['mean'])})."
    )


def regression_diagnostics(data: dict, ranking: list[dict], baselines: list[dict]) -> dict[str, Any]:
    """Qualité du classement : gain sur la référence et causes probables d'échec."""
    y_train, y_test = data["y_train"], data["y_test"]
    best = ranking[0] if ranking else None
    best_r2 = best["metrics"].get("r2") if best else None
    messages: list[str] = []

    reference = min(baselines, key=lambda b: b["metrics"]["rmse"]) if baselines else None
    beats = None
    if best and reference:
        ref_rmse = reference["metrics"]["rmse"]
        for row in ranking:
            row["beats_baseline"] = row["metrics"]["rmse"] < ref_rmse
        beats = any(r["beats_baseline"] for r in ranking)
        if not beats:
            messages.append(
                f"Aucun modèle ne fait mieux que la {reference['model_name'].split(': ')[1]} "
                f"(RMSE {ref_rmse:,.0f}) : les variables explicatives n'apportent pas de prévision utile ici."
                .replace(",", " ")
            )

    is_time = data.get("split_info", {}).get("strategy") == "time"
    if is_time and len(y_test) and len(y_train):
        lo, hi = float(y_train.min()), float(y_train.max())
        outside = float(((y_test < lo) | (y_test > hi)).mean())
        if outside >= 0.5:
            messages.append(
                "La période de test sort de la plage observée à l'entraînement : "
                "les arbres, forêts et boosting ne savent pas extrapoler une tendance."
            )
    if 0 < len(y_test) < SMALL_TEST:
        messages.append(
            f"Seulement {len(y_test)} observations de test : le R² est très instable, "
            "comparez plutôt le RMSE à la référence."
        )

    contradiction = _cv_contradiction(ranking) if beats is not False else None
    if contradiction:
        messages.append(contradiction)

    critical = (beats is False) or (best_r2 is not None and best_r2 < 0)
    diagnostics: dict[str, Any] = {
        "best_r2": best_r2,
        "quality_flag": "critical" if critical else "ok",
        "beats_baseline": beats,
        "test_size": int(len(y_test)),
        "messages": messages,
    }
    if messages:
        diagnostics["message"] = " ".join(messages)
    return diagnostics


# Une AUC sous ce seuil ne sépare guère mieux les classes que le hasard.
MIN_USEFUL_AUC = 0.55


def classification_diagnostics(data: dict, ranking: list[dict], baselines: list[dict]) -> dict[str, Any]:
    """Le meilleur classifieur fait-il mieux que la classe majoritaire, et sur quel critère ?

    L'exactitude seule trompe quand une classe domine : la classe majoritaire
    l'atteint sans rien apprendre. Le gain se juge donc aussi sur l'AUC, que
    la référence ne dépasse jamais (0,5).
    """
    y_test = data["y_test"]
    best = ranking[0] if ranking else None
    reference = baselines[0]["metrics"]["accuracy"] if baselines else None
    messages: list[str] = []
    beats = None
    if best and reference is not None:
        for row in ranking:
            auc = row["metrics"].get("auc_roc")
            row["beats_baseline"] = (auc is not None and auc >= MIN_USEFUL_AUC) or row["metrics"]["accuracy"] > reference
        beats = any(r["beats_baseline"] for r in ranking)
        if not beats:
            messages.append(f"Aucun modèle ne fait mieux que la classe majoritaire (exactitude {_fr(reference)}) "
                            "ni ne sépare les classes (AUC sous 0,55) : les variables n'apportent pas d'information utile.")
        elif best["metrics"]["accuracy"] <= reference:
            messages.append(f"L'exactitude ({_fr(best['metrics']['accuracy'])}) ne dépasse pas celle de la classe "
                            f"majoritaire ({_fr(reference)}) : la classe dominante écrase ce critère ; juger sur l'AUC.")
    if 0 < len(y_test) < SMALL_TEST:
        messages.append(f"Seulement {len(y_test)} observations de test : les scores sont très instables.")
    contradiction = _cv_contradiction(ranking) if beats is not False else None
    if contradiction:
        messages.append(contradiction)
    diagnostics: dict[str, Any] = {
        "quality_flag": "critical" if beats is False else "ok",
        "beats_baseline": beats,
        "test_size": int(len(y_test)),
        "messages": messages,
    }
    if messages:
        diagnostics["message"] = " ".join(messages)
    return diagnostics
