"""
Étape de nettoyage qui retire les colonnes inexploitables.
"""

from __future__ import annotations

import pandas as pd

from app.core.cleaning_base import CleaningStep, protected_columns

# Une seule valeur sur presque toutes les lignes : la colonne n'apprend rien.
PART_QUASI_CONSTANTE = 0.95


class ColumnFilterStep(CleaningStep):
    """Retire les colonnes trop vides ou quasi constantes."""

    name = "columns"

    def apply(self, df: pd.DataFrame, config: dict) -> tuple[pd.DataFrame, dict]:
        """config: {"max_missing": 0.5 | absent, "near_constant": bool}"""
        libres = [c for c in df.columns if c not in protected_columns(config)]
        retirees: dict[str, str] = {}
        maximum = config.get("max_missing")
        if maximum is not None:
            retirees.update({c: "trop de valeurs manquantes" for c in libres if df[c].isna().mean() > maximum})
        if config.get("near_constant"):
            for c in libres:
                parts = df[c].value_counts(normalize=True)
                if c not in retirees and (parts.empty or parts.iloc[0] >= PART_QUASI_CONSTANTE):
                    retirees[c] = "quasi constante"
        details = [f"{c}: {raison}" for c, raison in retirees.items()]
        return df.drop(columns=list(retirees)), self._log(
            f"{len(retirees)} colonne(s) retirée(s)", {"dropped": list(retirees), "details": details})
