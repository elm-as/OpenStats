"""Étape de nettoyage issue des contrôles par ligne : retirer les lignes
sentinelles, déclarer manquantes les modalités isolées et, sur demande, les
zéros hors échelle. Chaque correction est nommée dans le journal.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.core.cleaning_base import CleaningStep, protected_columns
from app.core.row_checks import check_rows

# Les zéros hors échelle sont une question de méthode : jamais corrigés d'office.
DEFAULT_ACTIONS = ("sentinel_row", "rare_modality")


class RowChecksStep(CleaningStep):
    """Applique les corrections proposées par les contrôles par ligne."""

    name = "row_checks"

    def apply(self, df: pd.DataFrame, config: dict) -> tuple[pd.DataFrame, dict]:
        wanted = set(config.get("actions") or DEFAULT_ACTIONS)
        protected = set(protected_columns(config))
        findings = [f for f in check_rows(df) if f.code in wanted]
        drop = [ref["index"] for f in findings if f.code == "sentinel_row" for ref in f.rows]
        notes = [f"ligne {ref['line']} retirée (valeurs hors d'échelle)"
                 for f in findings if f.code == "sentinel_row" for ref in f.rows]
        recoded: dict[str, int] = {}
        for finding in findings:
            if finding.code == "sentinel_row":
                continue
            for col in finding.columns:
                if col in protected or col not in df.columns:
                    continue
                values = finding.params.get("values", [])
                mask = df[col].isin(values) | df[col].astype(str).isin([str(v) for v in values])
                recoded[col] = recoded.get(col, 0) + int(mask.sum())
                df[col] = df[col].mask(mask, np.nan)
        df = df.drop(index=drop, errors="ignore").reset_index(drop=True)
        notes += [f"{col} : {n} valeur(s) déclarée(s) manquante(s)" for col, n in recoded.items() if n]
        message = "; ".join(notes) if notes else "aucune ligne sentinelle ni modalité isolée"
        return df, self._log(f"Contrôles par ligne : {message}",
                             {"dropped_rows": len(drop), "recoded": recoded})
