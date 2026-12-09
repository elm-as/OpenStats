"""
Etapes 10 et 11 : Validation des contrôles méthodologiques et synthèse d'interprétation.
"""

from __future__ import annotations

from app.core.pipeline.stages.stage_base import StageResult

# Au-delà, un score est plus souvent le signe d'une fuite (variable connue
# après l'événement, étiquette dérivée) que d'un phénomène très prévisible.
SUSPICIOUS_SCORE = 0.95


def stage_validation(modeling: StageResult, correction: StageResult) -> StageResult:
    """Contrôle la validité statistique hors-échantillon et les problèmes résiduels."""
    score = modeling.data.get("score")
    in_folds = bool(modeling.data.get("corrections_in_folds"))
    remaining = correction.data.get("final", {}).get("count", 0)
    blocking = correction.data.get("final", {}).get("blocking", 0)

    checks = [
        [
            "Score validé hors échantillon",
            "oui" if score is not None else "non",
            ("Validation croisée : chaque score est mesuré sur des lignes non vues. "
             + ("Les corrections (imputation, transformations) sont apprises dans chaque pli, "
                "sans jamais voir les lignes de test."
                if in_folds else
                "Les corrections du jeu ont été choisies sur toutes les lignes, "
                "ce qui peut rendre le score légèrement optimiste.")),
        ],
        [
            "Fuite d'information",
            "non vérifiée",
            ("OpenStats ne sait pas encore quelles variables sont connues après "
             "l'événement : à vérifier avant toute décision."),
        ],
        [
            "Problèmes statistiques résiduels",
            str(remaining),
            "Chaque problème restant fragilise l'interprétation des coefficients.",
        ],
        [
            "Problèmes bloquants",
            str(blocking),
            "Un bloquant invalide les tests d'hypothèse du modèle.",
        ],
        [
            "Corrections réversibles",
            "oui",
            "Le jeu de données d'origine est conservé : chaque transformation peut être annulée.",
        ],
    ]

    suspicious = score is not None and score >= SUSPICIOUS_SCORE
    if suspicious:
        checks.append([
            "Score anormalement élevé",
            f"{score:.3f}",
            ("Un score aussi haut signale souvent une variable connue après "
             "l'événement ou dérivée de la cible."),
        ])

    healthy = blocking == 0 and score is not None and not suspicious
    return StageResult(
        key="validation",
        index=10,
        title="Validation",
        headline=(
            "Modèle exploitable : aucun problème bloquant ne subsiste."
            if healthy
            else "Résultats à interpréter avec prudence."
        ),
        tables=[
            {
                "title": "Contrôles",
                "columns": ["Contrôle", "Valeur", "Pourquoi c'est important"],
                "rows": checks,
            }
        ],
        data={"healthy": healthy},
    )


def stage_interpretation(stages: dict[str, StageResult], target: str | None) -> StageResult:
    """Synthèse des enseignements tirés de l'ensemble de la méthodologie."""
    correction = stages.get("correction")
    modeling = stages.get("modeling")
    points: list[str] = []

    if correction:
        initial = correction.data.get("initial", {}).get("severity_total", 0)
        final = correction.data.get("final", {}).get("severity_total", 0)
        removed = correction.data.get("columns_removed", [])
        if initial > final:
            points.append(
                f"La qualité du jeu de données a été améliorée : gravité cumulée "
                f"{initial:.2f} → {final:.2f}."
            )
        if removed:
            points.append(
                f"Variables retirées car redondantes ou inexploitables : {', '.join(removed)}."
            )
        for issue in correction.data.get("remaining_issues", [])[:3]:
            points.append(f"Point de vigilance : {issue['title']}.")

    if modeling and modeling.data.get("score") is not None:
        score = modeling.data["score"]
        points.append(_predictive_power(score, target, modeling.data["best"]))

    if not points:
        points.append(
            "Aucun élément saillant : le jeu de données ne présente ni problème "
            "majeur ni signal prédictif marqué."
        )

    return StageResult(
        key="interpretation",
        index=11,
        title="Interprétation",
        headline="Synthèse des enseignements.",
        tables=[{"title": "Enseignements", "columns": ["Constat"], "rows": [[p] for p in points]}],
        data={"points": points},
    )


def _predictive_power(score: float, target: str | None, best: str) -> str:
    """Qualifie le score, sans présenter un score suspect comme une réussite."""
    if score >= SUSPICIOUS_SCORE:
        return (f"Score de {score:.3f} sur « {target} » ({best}) : trop élevé pour être pris "
                "tel quel, vérifier qu'aucune variable n'est connue après l'événement.")
    quality = "élevé" if score > 0.7 else "modéré" if score > 0.4 else "faible"
    return f"Le pouvoir prédictif sur « {target} » est {quality} ({best}, score = {score:.3f})."
