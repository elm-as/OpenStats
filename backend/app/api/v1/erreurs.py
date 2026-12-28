"""Réponse unique aux échecs imprévus des routes de l'API."""

from __future__ import annotations

from flask import current_app, g, jsonify


def reponse_echec(exc: Exception, contexte: str = ""):
    """Réponse JSON pour une exception attrapée par une route.

    - `ValueError` : une règle de l'analyse n'est pas remplie (trop peu de lignes,
      colonne inadaptée). Le message s'adresse à l'utilisateur : 400.
    - Le reste est une panne : 500, avec la trace dans les journaux. En ligne, le
      texte de l'erreur n'est pas renvoyé, car il peut montrer des chemins ou du
      SQL ; la référence permet de retrouver la trace.
    """
    prefixe = f"{contexte} : " if contexte else ""
    if isinstance(exc, ValueError):
        current_app.logger.warning("Demande refusée : %s", exc, exc_info=exc)
        return jsonify({"error": f"{prefixe}{exc}"}), 400

    reference = getattr(g, "request_id", None)
    current_app.logger.error("Échec de la requête %s", reference, exc_info=exc)
    return jsonify({"error": message_de_panne(exc, prefixe), "request_id": reference}), 500


def message_de_panne(exc: Exception, prefixe: str = "") -> str:
    """Texte montré pour une panne : détaillé sur le bureau, neutre en ligne."""
    if not current_app.config.get("SAAS_MODE", False):
        return f"{prefixe}{exc}" if str(exc) else f"{prefixe}{type(exc).__name__}"
    reference = getattr(g, "request_id", None)
    panne = f"une erreur interne est survenue. Réessayez ; si elle revient, donnez la référence {reference}."
    return f"{prefixe}{panne}" if prefixe else panne[0].upper() + panne[1:]
