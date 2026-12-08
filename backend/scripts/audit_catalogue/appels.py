"""Trois voies d'appel des analyses : routes REST, nœuds canvas, analyses avancées.

Chaque appel renvoie un `Appel` : statut HTTP, durée, corps JSON et erreur
éventuelle. Une exception levée par l'application est capturée et consignée,
jamais perdue : c'est elle que l'audit doit montrer.
"""

from __future__ import annotations

import time
import traceback
from dataclasses import dataclass, field
from typing import Any

from scripts.audit_catalogue.environnement import CLIENT_AUDIT

PREFIXE = "/api/v1"


@dataclass
class Appel:
    """Trace d'un appel : ce qui a été demandé et ce que l'application a répondu."""

    voie: str
    cible: str
    statut: int = 0
    duree: float = 0.0
    corps: Any = None
    erreur: str = ""
    parametres: dict = field(default_factory=dict)

    @property
    def reussi(self) -> bool:
        """Vrai si la réponse est 2xx et qu'aucune erreur applicative n'est signalée."""
        return 200 <= self.statut < 300 and not self.erreur


def _erreur_du_corps(corps: Any) -> str:
    if not isinstance(corps, dict):
        return ""
    if corps.get("success") is False or "error" in corps and len(corps) <= 3:
        return str(corps.get("error") or corps.get("message") or "success=false")[:500]
    return ""


def appeler_route(client, methode: str, chemin: str, charge: dict | None = None) -> Appel:
    """Appelle une route REST ; `chemin` est relatif à /api/v1."""
    appel = Appel(voie="rest", cible=f"{methode} {chemin}", parametres=charge or {})
    debut = time.perf_counter()
    try:
        envoi = getattr(client, methode.lower())
        options = {"headers": {"X-Client-Id": CLIENT_AUDIT}}
        if charge is not None:
            options["json"] = charge
        reponse = envoi(PREFIXE + chemin, **options)
        appel.statut = reponse.status_code
        appel.corps = reponse.get_json(silent=True)
        if appel.corps is None:
            appel.corps = {"_octets": len(reponse.data), "_type": reponse.content_type}
        appel.erreur = _erreur_du_corps(appel.corps) if appel.statut < 300 else str(appel.corps)[:500]
    except Exception as exc:  # noqa: BLE001  l'audit doit consigner toute exception
        appel.erreur = f"{type(exc).__name__}: {exc}\n{traceback.format_exc(limit=4)}"[:1500]
    appel.duree = time.perf_counter() - debut
    return appel


def executer_noeud(client, jeu_id: str, type_noeud: str, donnees: dict | None = None) -> Appel:
    """Exécute un nœud canvas relié à un nœud `dataset`, seul chemin pour ~15 analyses."""
    graphe = {
        "nodes": [
            {"id": "source", "type": "dataset", "data": {"dataset_id": jeu_id}},
            {"id": "analyse", "type": type_noeud, "data": donnees or {}},
        ],
        "edges": [{"source": "source", "target": "analyse"}],
    }
    appel = appeler_route(client, "POST", "/canvas/run_pipeline", graphe)
    appel.voie, appel.cible, appel.parametres = "canvas", type_noeud, donnees or {}
    resultats = (appel.corps or {}).get("results", {}) if isinstance(appel.corps, dict) else {}
    noeud = resultats.get("analyse")
    if noeud is None:
        appel.erreur = appel.erreur or "nœud non exécuté"
        return appel
    appel.corps = noeud.get("result", noeud)
    if noeud.get("status") not in ("success", "completed", "ok"):
        appel.erreur = str(noeud.get("error") or noeud.get("message") or noeud.get("status"))[:800]
    return appel


def executer_avancee(client, jeu_id: str, cle: str, parametres: dict) -> Appel:
    """Analyse avancée (survie, causal, panel, quantile, puissance, TOST) par la route dédiée."""
    appel = appeler_route(
        client, "POST", f"/datasets/{jeu_id}/analysis/advanced",
        {"analysis_key": cle, "params": parametres},
    )
    appel.voie, appel.cible = "avancee", cle
    return appel
