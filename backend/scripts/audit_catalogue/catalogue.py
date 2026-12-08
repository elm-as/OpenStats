"""Catalogue complet, dans l'ordre d'exécution.

Restituer vient en dernier : les rapports lisent les résultats déjà produits
sur le jeu clients. Simuler suit Modéliser, dont il réutilise le modèle.
"""

from __future__ import annotations

from scripts.audit_catalogue.catalogue_exploration import cas_comparer, cas_decrire, cas_puissance, cas_reduire
from scripts.audit_catalogue.catalogue_flux import cas_pipelines, cas_preparer, cas_restituer
from scripts.audit_catalogue.catalogue_modelisation import cas_econometrie, cas_modeliser, cas_simuler
from scripts.audit_catalogue.catalogue_temps import cas_temps

FAMILLES = {
    "decrire": cas_decrire,
    "comparer": cas_comparer,
    "puissance": cas_puissance,
    "modeliser": cas_modeliser,
    "simuler": cas_simuler,
    "reduire": cas_reduire,
    "econometrie": cas_econometrie,
    "temps": cas_temps,
    "preparer": cas_preparer,
    "pipelines": cas_pipelines,
    "restituer": cas_restituer,
}


def construire_catalogue(familles: list[str] | None = None) -> list:
    """Liste des cas des familles demandées (toutes par défaut), dans l'ordre d'exécution."""
    choix = familles or list(FAMILLES)
    inconnues = sorted(set(choix) - set(FAMILLES))
    if inconnues:
        raise ValueError(f"Familles inconnues : {inconnues}. Disponibles : {list(FAMILLES)}")
    return [cas for cle in FAMILLES if cle in choix for cas in FAMILLES[cle]()]
