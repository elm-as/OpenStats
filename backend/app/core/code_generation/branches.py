"""
Branches du Flux dans un script linéaire.

Dans l'application, une corrélation branchée avant le nettoyage lit les données
d'origine, même si le nettoyage tourne d'abord. Un script lit `df` de haut en
bas : on garde donc une copie des données à chaque bifurcation, et on la reprend
quand un bloc part d'une autre branche.
"""

from __future__ import annotations

from typing import Any

# Blocs dont la sortie est un jeu modifié.
MODIFIENT = {"typing", "cleaning", "clean", "transform", "transform_recommend", "stationarization_transform",
             "computeVariable", "sql", "python", "extension"}
# Étapes d'Auto qui décrivent les valeurs observées (cf. auto_pipeline.executor).
SUR_VALEURS_OBSERVEES = {"descriptive", "correlation", "vif"}
ORIGINE = "origine"


def _etats_requis(ordre: list[tuple[str, str]], edges: list[dict[str, Any]] | None) -> list[str]:
    """Pour chaque bloc, le bloc qui a produit les données qu'il lit."""
    produit: dict[str, str] = {}
    requis = []
    courant = ORIGINE
    for identifiant, nature in ordre:
        if edges:
            parents = [str(e.get("source")) for e in edges if str(e.get("target")) == identifiant]
            etat = next((produit[p] for p in parents if p in produit), ORIGINE)
        else:
            etat = ORIGINE if nature in SUR_VALEURS_OBSERVEES else courant
        requis.append(etat)
        produit[identifiant] = identifiant if nature in MODIFIENT else etat
        courant = produit[identifiant] if nature in MODIFIENT else courant
    return requis


def suivre_branches(ordre: list[tuple[str, str]], edges: list[dict[str, Any]] | None,
                    langage: str = "python") -> tuple[list[str], list[tuple[list[str], list[str]]]]:
    """Lignes à ajouter : (après le chargement, [(avant, après) de chaque bloc])."""
    requis = _etats_requis(ordre, edges)
    reprises: set[str] = set()
    courant = ORIGINE
    for (identifiant, nature), etat in zip(ordre, requis):
        if etat != courant:
            reprises.add(etat)
        courant = identifiant if nature in MODIFIENT else etat

    def garder(etat: str) -> str:
        cle = repr(etat)
        return f"jeux[{cle}] = df.copy()" if langage == "python" else f"jeux[[{cle}]] <- df"

    def reprendre(etat: str) -> str:
        cle = repr(etat)
        return (f"df = jeux[{cle}].copy()  # données de cette branche" if langage == "python"
                else f"df <- jeux[[{cle}]]  # données de cette branche")

    depart = []
    if reprises:
        depart = ["# Copies des données, une par branche",
                  "jeux = {}" if langage == "python" else "jeux <- list()"]
        if ORIGINE in reprises:
            depart.append(garder(ORIGINE))
    lignes = []
    courant = ORIGINE
    for (identifiant, nature), etat in zip(ordre, requis):
        avant = [reprendre(etat)] if etat != courant else []
        courant = identifiant if nature in MODIFIENT else etat
        apres = [garder(identifiant)] if nature in MODIFIENT and identifiant in reprises else []
        lignes.append((avant, apres))
    return depart, lignes
