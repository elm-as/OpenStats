"""Jeux de données d'exemple : un clic pour essayer OpenStats sans fichier à soi."""

from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path

from flask import current_app, g, jsonify

from app.api.v1 import api_v1_bp
from app.core.auth import login_required

DOSSIER = Path(__file__).resolve().parents[2] / "exemples"

# Données fictives, fabriquées pour OpenStats.
EXEMPLES = {
    "clients": {
        "fichier": "clients_banque.csv",
        "nom": "Exemple : clients d'une banque",
        "description": "2 400 clients : revenu, satisfaction, départ. Pour comparer, expliquer et prédire.",
    },
    "panel": {
        "fichier": "agences_panel.csv",
        "nom": "Exemple : agences suivies par mois",
        "description": "60 agences sur 48 mois. Pour les données de panel et l'effet d'un lancement.",
    },
    "series": {
        "fichier": "ventes_quotidiennes.csv",
        "nom": "Exemple : ventes quotidiennes",
        "description": "4 ans de ventes, prix et trafic. Pour la stationnarité, la cointégration et la prévision.",
    },
}


@api_v1_bp.route("/exemples", methods=["GET"])
def liste_exemples():
    """Liste publique : on la montre aussi aux visiteurs sans compte."""
    return jsonify([{"cle": k, "nom": v["nom"], "description": v["description"]} for k, v in EXEMPLES.items()])


@api_v1_bp.route("/exemples/<cle>", methods=["POST"])
@login_required
def ouvrir_exemple(cle: str):
    """Copie l'exemple dans les projets du compte, comme un fichier importé."""
    exemple = EXEMPLES.get(cle)
    if exemple is None:
        return jsonify({"error": "Exemple inconnu"}), 404

    from app.api.v1.ingestion import _refus_quota_projets
    refus = _refus_quota_projets()
    if refus:
        return refus

    from app.services.dataset_service import dataset_manager
    from app.services.storage_service import storage

    user_id = g.current_user.id
    cible = os.path.join(str(storage.dossier_televersements(user_id)), f"{uuid.uuid4().hex[:12]}_{exemple['fichier']}")
    try:
        shutil.copyfile(DOSSIER / exemple["fichier"], cible)
        dataset_id = dataset_manager.ingest(cible, name=exemple["nom"], uploaded_by=user_id)
    except Exception as e:  # pragma: no cover - fichier livré avec l'application
        current_app.logger.exception("Exemple %s illisible : %s", cle, e)
        return jsonify({"error": "Exemple indisponible"}), 500
    return jsonify({"dataset_id": dataset_id, "name": exemple["nom"]}), 201
