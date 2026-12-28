"""
Jeux dérivés : résultats intermédiaires des blocs du Flux (SQL, transformation,
variable calculée, script Python).

Ce ne sont pas des projets : ils n'apparaissent pas dans la liste et ne comptent
pas dans la limite de la formule. Ils appartiennent au même compte que le projet
d'origine et disparaissent avec lui.
"""

from __future__ import annotations

import os
import tempfile

import pandas as pd

from app.extensions import db
from app.models.dataset import Dataset

# Chaque exécution d'un Flux en crée : au-delà, les plus anciens sont effacés.
DERIVES_GARDES_PAR_PROJET = 20


class DatasetDeriveMixin:
    """Création et ménage des jeux dérivés."""

    def ingerer_derive(self, df: pd.DataFrame, source_id: str, nom: str) -> str:
        """Enregistre `df` comme jeu dérivé de `source_id` et retourne son identifiant.

        Un dérivé de dérivé se rattache au projet d'origine, pour qu'un seul
        effacement suffise.
        """
        source = db.session.get(Dataset, source_id)
        if source is None:
            raise ValueError(f"Dataset {source_id} introuvable")
        projet_id = source.derive_de or source.id

        fd, chemin = tempfile.mkstemp(suffix=".parquet")
        os.close(fd)
        try:
            df.to_parquet(chemin)
            derive_id = self.ingest(
                chemin, name=nom, uploaded_by=source.uploaded_by,
                workspace_id=source.workspace_id, derive_de=projet_id,
            )
        finally:
            if os.path.exists(chemin):
                os.unlink(chemin)
        self._supprimer_derives(projet_id, garder=DERIVES_GARDES_PAR_PROJET)
        return derive_id

    def _supprimer_derives(self, projet_id: str, garder: int = 0) -> None:
        derives = (Dataset.query.filter_by(derive_de=projet_id)
                   .order_by(Dataset.created_at.desc()).offset(garder).all())
        for derive in derives:
            self._effacer(derive)
