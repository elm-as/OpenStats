"""Un cas d'audit : une analyse, le jeu qu'elle attend et la façon de l'appeler."""

from __future__ import annotations

import time
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from scripts.audit_catalogue.appels import Appel
from scripts.audit_catalogue.environnement import televerser_fichier

VERDICTS = ("OK", "Écart", "Échec", "Injoignable")


@dataclass
class Cas:
    """Une analyse du catalogue. `lancer(contexte, jeu_id)` renvoie un `Appel`."""

    famille: str
    nom: str
    jeu: str
    lancer: Callable[["Contexte", str], Appel]
    isole: str | None = None


@dataclass
class Contexte:
    """État partagé d'une exécution : client de test, jeux téléversés, résultats utiles."""

    client: Any
    chemins: dict[str, tuple[Path, str | None]]
    identifiants: dict[str, str] = field(default_factory=dict)
    memoire: dict[str, Any] = field(default_factory=dict)

    def jeu(self, cle: str, isole: str | None = None) -> str:
        """Identifiant du jeu `cle`, téléversé une fois par groupe d'isolement.

        Les familles qui créent des versions (nettoyage, transformations,
        méthodologie appliquée) reçoivent leur propre copie, car `get_df()`
        lit toujours la dernière version.
        """
        etiquette = f"{cle}:{isole or 'commun'}"
        if etiquette not in self.identifiants:
            chemin, feuille = self.chemins[cle]
            reponse = televerser_fichier(self.client, chemin, etiquette, feuille)
            self.identifiants[etiquette] = reponse["dataset_id"]
            self.memoire[f"profil:{etiquette}"] = reponse.get("profile", {})
        return self.identifiants[etiquette]


def executer_cas(cas: Cas, contexte: Contexte) -> tuple[Appel, float]:
    """Lance un cas ; une erreur de préparation devient un `Appel` en échec."""
    debut = time.perf_counter()
    try:
        jeu_id = contexte.jeu(cas.jeu, cas.isole)
        appel = cas.lancer(contexte, jeu_id)
    except Exception as exc:  # noqa: BLE001  toute exception est un constat d'audit
        appel = Appel(voie="script", cible=cas.nom,
                      erreur=f"{type(exc).__name__}: {exc}\n{traceback.format_exc(limit=4)}"[:1500])
    return appel, time.perf_counter() - debut
