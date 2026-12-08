"""Routes du contrat d'information : variables connues avant ou après l'événement."""

from flask import jsonify, request

from app.api.v1 import api_v1_bp
from app.core.information_contract import resolve_contract
from app.services.dataset_service import dataset_manager


@api_v1_bp.route("/datasets/<dataset_id>/information-contract", methods=["GET"])
def get_information_contract(dataset_id):
    """Déclarations, et pour une cible donnée (?target=) les variables qui seraient écartées."""
    if dataset_manager.get(dataset_id) is None:
        return jsonify({"error": "Dataset introuvable"}), 404
    declared = dataset_manager.get_information_contract(dataset_id)
    target = request.args.get("target")
    excluded = []
    if target:
        df = dataset_manager.get_df(dataset_id)
        if target not in df.columns:
            return jsonify({"error": f"Colonne cible inconnue : {target}"}), 400
        excluded = resolve_contract(df, target, declared)
    return jsonify({"declared": declared, "excluded": excluded})


@api_v1_bp.route("/datasets/<dataset_id>/information-contract", methods=["PUT"])
def set_information_contract(dataset_id):
    """Body : {"declared": {"colonne": "avant" | "apres"}}. Une colonne absente revient à la suggestion."""
    body = request.get_json(silent=True) or {}
    if not isinstance(body.get("declared"), dict):
        return jsonify({"error": "Champ « declared » attendu : {colonne: \"avant\" | \"apres\"}"}), 400
    try:
        return jsonify({"declared": dataset_manager.set_information_contract(dataset_id, body["declared"])})
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
