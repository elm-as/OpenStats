"""Reconnaissance des identifiants : une seule règle pour tout le projet.

Un identifiant numérote les lignes sans rien mesurer. Laissé parmi les
variables, il entre dans les modèles, les corrélations et l'ACP, et peut même
« prédire » la cible quand les lignes sont triées.

Avant ce module, cinq règles cohabitaient (profil d'import, méthodologie,
modélisation, corrélations, diagnostics) et aucune ne reconnaissait un
numéro de ligne lu comme décimal depuis Excel.

La règle :
- un nom d'identifiant (id, uuid, numero, matricule...) et au moins 80 % de
  valeurs distinctes ;
- ou, sur au moins 200 lignes, un texte distinct sur 95 % des lignes ;
- ou, sur au moins 200 lignes, des entiers distincts sur 95 % des lignes qui
  forment une suite dense (un numéro), et non des montants épars.

Une mesure décimale (revenu, distance) n'est jamais un identifiant, même si
toutes ses valeurs diffèrent.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from app.core.temporal_typing import is_temporal_series

MIN_ROWS = 20
# Sans nom d'identifiant, il faut assez de lignes : sur 30 élèves, des notes
# entières toutes différentes sont une mesure, pas un numéro.
MIN_ROWS_UNNAMED = 200
NAMED_UNIQUENESS = 0.80
UNNAMED_UNIQUENESS = 0.95
# Part de la plage [min, max] occupée par des valeurs distinctes : un numéro
# de ligne la remplit, des revenus arrondis à l'euro en couvrent quelques %.
MIN_DENSITY = 0.5

_NAME_TOKENS = {"id", "ids", "uuid", "guid", "identifiant", "identifier", "numero",
                "num", "matricule", "ref", "reference", "key", "cle", "index"}
_CAMEL_ID = re.compile(r"[a-z0-9](ID|Id)$")


def _name_tokens(name: str) -> set[str]:
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    return {t for t in re.split(r"[^a-z0-9]+", spaced.lower()) if t}


def has_identifier_name(name: str) -> bool:
    """Le nom désigne-t-il un identifiant ? Par mot entier : « humidite » n'en est pas un."""
    return bool(_name_tokens(name) & _NAME_TOKENS) or bool(_CAMEL_ID.search(name))


def _integer_like(values: pd.Series) -> bool:
    if pd.api.types.is_integer_dtype(values):
        return True
    if not pd.api.types.is_float_dtype(values):
        return False
    finite = values[np.isfinite(values)]
    return bool(len(finite)) and bool(np.all(np.mod(finite, 1) == 0))


def _is_dense_sequence(values: pd.Series) -> bool:
    span = float(values.max()) - float(values.min()) + 1
    return span > 0 and values.nunique() / span >= MIN_DENSITY


def is_identifier_series(series: pd.Series, col_name: str = "") -> bool:
    """Vrai si la colonne numérote les lignes au lieu de mesurer quelque chose."""
    if pd.api.types.is_datetime64_any_dtype(series) or pd.api.types.is_bool_dtype(series):
        return False
    values = series.dropna()
    if len(values) < MIN_ROWS:
        return False

    name = col_name or str(getattr(series, "name", "") or "")
    if is_temporal_series(series, col_name=name):
        return False
    uniqueness = values.nunique() / len(values)
    numeric = pd.api.types.is_numeric_dtype(values)
    if numeric and not _integer_like(values):
        return False
    if has_identifier_name(name):
        return uniqueness >= NAMED_UNIQUENESS
    if len(values) < MIN_ROWS_UNNAMED or uniqueness < UNNAMED_UNIQUENESS:
        return False
    return _is_dense_sequence(values) if numeric else True


def identifier_columns(df: pd.DataFrame) -> list[str]:
    """Colonnes identifiants d'un tableau, dans l'ordre des colonnes."""
    return [c for c in df.columns if is_identifier_series(df[c], col_name=str(c))]
