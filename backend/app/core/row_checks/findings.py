"""Forme commune d'un constat de contrôle par ligne ou par modalité."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

import pandas as pd

# Gravités de la charte : critique, attention, méthodo (choix de démarche), info.
LEVELS = ("critique", "attention", "methodo", "info")


@dataclass(frozen=True)
class Finding:
    """Un constat : ce qui est vu, où (colonnes, lignes), et ce que l'on propose."""

    code: str
    level: str
    title: str
    detail: str
    columns: tuple[str, ...] = ()
    rows: tuple[dict[str, Any], ...] = ()
    action: str = ""
    params: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["columns"] = list(self.columns)
        data["rows"] = list(self.rows)
        return data


def row_reference(df: pd.DataFrame, label: Any) -> dict[str, Any]:
    """Repère d'une ligne : son étiquette pandas et son numéro dans le fichier.

    Le numéro de ligne suppose l'en-tête en ligne 1 : c'est celui que montre
    Excel ou un éditeur de texte, donc celui que l'utilisateur retrouve.
    """
    position = df.index.get_loc(label)
    line = int(label) + 2 if isinstance(df.index, pd.RangeIndex) or _integer(label) else int(position) + 2
    return {"index": label if _integer(label) else str(label), "line": line}


def _integer(value: Any) -> bool:
    return isinstance(value, (int,)) or (hasattr(value, "is_integer") and float(value).is_integer())
