"""Fabriques de cas : une ligne par analyse dans les catalogues."""

from __future__ import annotations

from scripts.audit_catalogue.appels import appeler_route, executer_avancee, executer_noeud
from scripts.audit_catalogue.cas import Cas


def route(famille: str, nom: str, jeu: str, requete: tuple, isole: str | None = None) -> Cas:
    """Cas REST. `requete` = (méthode, chemin avec {id}, charge JSON ou None)."""
    methode, chemin, charge = requete

    def lancer(contexte, jeu_id):
        appel = appeler_route(contexte.client, methode, chemin.format(id=jeu_id), charge)
        contexte.memoire[nom] = appel.corps
        return appel

    return Cas(famille, nom, jeu, lancer, isole)


def noeud(famille: str, nom: str, jeu: str, definition: tuple, isole: str | None = None) -> Cas:
    """Cas canvas. `definition` = (type de nœud, paramètres camelCase)."""
    type_noeud, donnees = definition

    def lancer(contexte, jeu_id):
        appel = executer_noeud(contexte.client, jeu_id, type_noeud, donnees)
        contexte.memoire[nom] = appel.corps
        return appel

    return Cas(famille, nom, jeu, lancer, isole)


def avancee(famille: str, nom: str, jeu: str, definition: tuple) -> Cas:
    """Cas de la route /analysis/advanced. `definition` = (clé, paramètres)."""
    cle, parametres = definition

    def lancer(contexte, jeu_id):
        appel = executer_avancee(contexte.client, jeu_id, cle, parametres)
        contexte.memoire[nom] = appel.corps
        return appel

    return Cas(famille, nom, jeu, lancer)
