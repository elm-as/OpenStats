"""
Routes API pour le pipeline de nettoyage.
"""

from flask import request, jsonify
from app.api.v1 import api_v1_bp
from app.api.v1.erreurs import reponse_echec
from app.services.dataset_service import dataset_manager
from app.schemas import CleaningPipelineSchema, validate_payload
from app.core.row_checks import row_checks_report


@api_v1_bp.route("/datasets/<dataset_id>/clean", methods=["POST"])
def clean_dataset(dataset_id):
    """
    Applique le pipeline de nettoyage.
    Body JSON :
    {
        "pipeline": [
            {"step": "deduplication", "config": {}},
            {"step": "missing_values", "config": {"default_strategy": "median"}},
            {"step": "outliers", "config": {"method": "iqr", "treatment": "cap"}},
            {"step": "normalization", "config": {"method": "standard"}},
            {"step": "encoding", "config": {"default_method": "onehot"}}
        ]
    }
    """
    data, err = validate_payload(CleaningPipelineSchema, request.get_json())
    if err:
        return jsonify(err), 400

    try:
        result = dataset_manager.clean(dataset_id, data["pipeline"])
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return reponse_echec(e)


@api_v1_bp.route("/datasets/<dataset_id>/clean/auto", methods=["POST"])
def auto_clean_dataset(dataset_id):
    """Pipeline de nettoyage automatique avec configuration par défaut."""
    ds = dataset_manager.get(dataset_id)
    if ds is None:
        return jsonify({"error": "Dataset introuvable"}), 404

    # 3 x IQR : le mode automatique ne vise que les valeurs extrêmes. A 1,5,
    # il réécrivait jusqu'à 14 % d'une variable à longue traîne (retards).
    # Les lignes sentinelles passent avant tout : plafonnées, elles resteraient fausses sans le dire.
    body = request.get_json(silent=True) or {}
    # Les zéros hors échelle ne sont recodés que si l'utilisateur l'a demandé.
    row_actions = ["sentinel_row", "rare_modality"] + (["zero_outside_scale"] if body.get("zeros_missing") else [])
    auto_pipeline = [
        {"step": "row_checks", "config": {"actions": row_actions}},
        {"step": "deduplication", "config": {}},
        {"step": "missing_values", "config": {"default_strategy": "median"}},
        {"step": "outliers", "config": {"method": "iqr", "treatment": "cap", "threshold": 3.0}},
    ]
    target = body.get("target")
    protected = [target] if target else []

    try:
        result = dataset_manager.clean(dataset_id, auto_pipeline, protected=protected)
        return jsonify(result)
    except Exception as e:
        return reponse_echec(e)


@api_v1_bp.route("/datasets/<dataset_id>/row-checks", methods=["GET"])
def dataset_row_checks(dataset_id):
    """Contrôles par ligne et par modalité sur la version courante du jeu."""
    if dataset_manager.get(dataset_id) is None:
        return jsonify({"error": "Dataset introuvable"}), 404
    df = dataset_manager.get_df(dataset_id)
    return jsonify(row_checks_report(df))
