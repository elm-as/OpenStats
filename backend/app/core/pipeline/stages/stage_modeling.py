"""
Etape 9 : Modelisation statistique et comparaison des modeles.

Compare les modeles applicables et retient le meilleur candidat.
Le score est systematiquement rapporte a une reference naive (baseline).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from app.core.statistical_attempt import attempt
from app.core.pipeline.stages.stage_base import (
    MAX_SCATTER_POINTS,
    StageResult,
    _chart,
    _safe,
    _temporal_columns,
)
from app.core.pipeline.stages.stage_forecast import stage_forecast
from app.core.pipeline.stages.stage_modeling_frame import _dropped_notes, _model_frame
from app.core.pipeline.stages.stage_protocols import protocol_section
from app.core.protocols import FoldCorrections, time_column
from app.core.protocols.replay import GROUP_KEY

_IRRELEVANT = "ne s'applique pas à ce type de problème"


def stage_modeling(
    df: pd.DataFrame,
    target: str | None,
    problem: str,
    modeling_flags: list[str],
    budget_sec: float = 90.0,
    fold: dict[str, Any] | None = None,
) -> StageResult:
    """Compare les modeles applicables et retient le meilleur.

    `fold` (rejeu structurel, voir protocols.replay) : la modélisation part du
    jeu avant corrections apprises, et chaque correction est apprise dans le pli.
    """
    from app.core.pipeline.models import compare_models, fit_best, recommend

    if not target or target not in df.columns:
        return StageResult(
            key="modeling",
            index=9,
            title="Modélisation",
            status="skipped",
            headline="Aucune cible désignée : pas de modélisation.",
        )

    temporal = _temporal_columns(df)
    is_timeseries = bool(temporal)

    if problem == "forecast":
        return stage_forecast(
            df, target, temporal, max(budget_sec, 240.0), _candidates_table
        )

    source, learned = df, []
    if fold is not None:
        source = fold["base"].copy()
        source[target] = df[target].to_numpy()
        learned = fold["learned"]
    groups = source.pop(GROUP_KEY) if GROUP_KEY in source else None
    features = [c for c in source.columns if c != target and c not in temporal]
    imputed = frozenset(c for r in learned if r["action"] == "impute" for c in r["columns"])
    frame, dropped = _model_frame(source, features, target, problem, imputed)

    reco = recommend(problem, len(frame), len(features), is_timeseries)

    if len(frame) < 30 or not features:
        return StageResult(
            key="modeling",
            index=9,
            title="Modélisation",
            status="skipped",
            headline=(
                "Trop peu d'observations complètes pour entraîner un modèle."
                if features
                else "Aucune variable explicative disponible."
            ),
            tables=[_candidates_table(reco)],
            data={"recommendation": reco},
        )

    X = frame[features]
    y = frame[target]
    if problem != "regression":
        y = pd.Series(pd.Categorical(y).codes, index=y.index)

    comparison = compare_models(
        X, y, problem, is_timeseries=is_timeseries, budget_sec=budget_sec, learned=learned
    )
    if comparison.get("error"):
        return StageResult(
            key="modeling",
            index=9,
            title="Modélisation",
            status="skipped",
            headline=comparison["error"],
            tables=[_candidates_table(reco)],
            data={"recommendation": reco, "comparison": comparison},
        )

    best = comparison.get("best")
    charts: list[dict[str, Any]] = []
    notes: list[str] = []

    if best:
        gain = best["gain_vs_baseline"]
        useful = gain > 0.02
        headline = (
            f"{best['label']} arrive en tête : {comparison['metric']} = "
            f"{best['score']:.3f} (± {best['std']:.3f}), "
            f"{'soit ' if useful else 'seulement '}{gain:+.3f} "
            f"par rapport à la référence {comparison['baseline_label']} "
            f"({comparison['baseline']:.3f})."
        )
        if not useful:
            notes.append(
                "Aucun modèle ne dépasse nettement la référence naïve : les variables "
                "disponibles n'expliquent pas la cible."
            )

        charts.append(
            _chart(
                "model_comparison",
                f"Comparaison des modèles — {comparison['metric']}",
                labels=[r["label"] for r in comparison["results"] if r["status"] == "ok"],
                values=[r["score"] for r in comparison["results"] if r["status"] == "ok"],
                baseline=comparison["baseline"],
                baseline_label=comparison["baseline_label"],
                metric=comparison["metric"],
            )
        )

        X_fit = FoldCorrections(learned).fit_transform(X) if learned else X
        order_name = temporal[0] if temporal and temporal[0] in source else time_column(source, target)
        estimator = fit_best(X_fit, y, best["key"], len(frame), len(features))
        if estimator is not None:
            charts += _model_charts(estimator, X_fit, y, features, problem)
        protocols = protocol_section(best["key"], frame.assign(**{target: y}), {
            "features": features, "target": target, "problem": problem, "learned": learned,
            "metric": comparison["metric"], "scoring": "r2" if problem == "regression" else "balanced_accuracy",
            "groups": groups, "group_name": (fold or {}).get("group_name"),
            "order": source[order_name] if order_name else None, "order_name": order_name})
        notes.append(protocols["verdict"])
    else:
        headline = "Aucun modèle n'a pu être évalué sur ces données."
        protocols = None

    if "robust_se" in modeling_flags:
        notes.append(
            "Hétéroscédasticité détectée : utiliser des erreurs standard robustes "
            "(HC1) pour tout test sur les coefficients."
        )
    notes.append(f"Validation : {comparison['validation']}.")
    if learned:
        notes.append(f"{len(learned)} correction(s) apprise(s) dans chaque pli, jamais sur les lignes de test.")
    notes += _dropped_notes(dropped)

    return StageResult(
        key="modeling",
        index=9,
        title="Modélisation",
        headline=headline,
        tables=[_comparison_table(comparison)] + ([protocols["table"]] if protocols else [])
        + [_candidates_table(reco)],
        charts=charts,
        notes=notes,
        data={
            "recommendation": reco,
            "comparison": comparison,
            "best": best["label"] if best else None,
            "best_key": best["key"] if best else None,
            "score": best["score"] if best else None,
            "baseline": comparison["baseline"],
            "gain_vs_baseline": best["gain_vs_baseline"] if best else None,
            "metric": comparison["metric"],
            "n_features": len(features),
            "n_rows": len(frame),
            "rows_without_target": dropped["without_target"],
            "rows_incomplete": dropped["incomplete"],
            "protocols": {k: v for k, v in (protocols or {}).items() if k != "table"} or None,
            "corrections_in_folds": fold is not None,
            "corrections_unreplayable": [r["action"] for r in (fold or {}).get("unreplayable", [])],
        },
    )


def _comparison_table(comparison: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for entry in comparison["results"]:
        if entry["status"] == "ok":
            rows.append([
                entry["label"],
                entry["family"],
                round(entry["score"], 4),
                round(entry["std"], 4),
                f"{entry['gain_vs_baseline']:+.4f}",
                "évalué",
            ])
        else:
            rows.append([
                entry["label"],
                entry["family"],
                "—",
                "—",
                "—",
                entry.get("reason", entry["status"]),
            ])
    rows.append([
        f"Référence ({comparison['baseline_label']})",
        "reference",
        round(comparison["baseline"], 4),
        "—",
        "0.0000",
        "référence",
    ])
    return {
        "title": f"Comparaison des modèles — {comparison['metric']}",
        "columns": [
            "Modèle",
            "Famille",
            comparison["metric"],
            "Écart-type",
            "Gain vs référence",
            "Statut",
        ],
        "rows": rows,
    }


def _candidates_table(reco: dict[str, Any]) -> dict[str, Any]:
    """Ce qui est applicable, ce qui ne l'est pas, et pourquoi."""
    rows = []
    for entry in reco["candidates"]:
        if entry["reason"] == _IRRELEVANT:
            continue
        rows.append([
            entry["label"],
            entry["family"],
            "oui" if entry["applicable"] else "non",
            "recommandé" if entry["key"] in reco["recommended"] else "",
            entry["reason"] or entry.get("strengths", ""),
        ])
    return {
        "title": "Modèles envisageables sur ce jeu de données",
        "columns": ["Modèle", "Famille", "Applicable", "Recommandé", "Motif"],
        "rows": rows,
    }


def _model_charts(
    estimator: Any,
    X: pd.DataFrame,
    y: pd.Series,
    features: list[str],
    problem: str,
) -> list[dict[str, Any]]:
    """Importance des variables et residus du meilleur modele."""
    charts: list[dict[str, Any]] = []

    importances = getattr(estimator, "feature_importances_", None)
    if importances is None:
        coefficients = getattr(estimator, "coef_", None)
        if coefficients is not None:
            importances = np.abs(np.asarray(coefficients).ravel()[: len(features)])
    if importances is not None and len(importances) == len(features):
        ranked = sorted(zip(features, importances), key=lambda kv: -abs(float(kv[1])))[:15]
        charts.append(
            _chart(
                "importance",
                "Poids des variables dans le meilleur modèle",
                labels=[k for k, _ in ranked],
                values=[round(float(v), 6) for _, v in ranked],
            )
        )

    if problem == "regression":
        prediction = attempt(estimator.predict, X)
        if prediction:
            predicted = np.asarray(prediction.value, dtype=float)
            residuals = np.asarray(y, dtype=float) - predicted
            charts.append(
                _chart(
                    "residuals",
                    "Résidus du meilleur modèle",
                    predicted=[_safe(v) for v in predicted[:MAX_SCATTER_POINTS]],
                    residuals=[_safe(v) for v in residuals[:MAX_SCATTER_POINTS]],
                )
            )

    return charts
