"""
Profilage des données : inférence de types, statistiques de base,
détection d'unités et génération du dictionnaire de données.
"""

from __future__ import annotations

import re
import numpy as np
import pandas as pd
from typing import Any

from app.core.identifier_typing import is_identifier_series
from app.core.temporal_typing import (DATE_FORMATS, has_temporal_name,
                                      is_temporal_series, normalize_date_text,
                                      try_parse_dates)

__all__ = ["DATE_FORMATS", "has_temporal_name", "is_temporal_series",
           "normalize_date_text", "try_parse_dates"]


# ── Expressions régulières pour la détection d'unités ──────────────────────

# L'unité doit suivre un séparateur (« _km », « (kg) », « taux pct ») : sans lui,
# « revenu_annuel » devenait des litres et « nb_produits_detenus » des secondes.
_UNIT_SUFFIX = r"(?:^|[_\s(])\s*{}\s*\)?$"

UNIT_PATTERNS = [
    (_UNIT_SUFFIX.format(r"°[CF]"), "temperature"),
    (_UNIT_SUFFIX.format(r"(USD|EUR|GBP|CHF|CAD|JPY|FCFA|XOF)"), "currency"),
    (_UNIT_SUFFIX.format(r"(kg|g|mg|lb|oz)"), "mass"),
    (_UNIT_SUFFIX.format(r"(km|m|cm|mm|mi|ft|in)"), "length"),
    (_UNIT_SUFFIX.format(r"(ms|s|min|h|hr)"), "duration"),
    (_UNIT_SUFFIX.format(r"(pct|%)"), "percentage"),
    (_UNIT_SUFFIX.format(r"(L|mL|gal)"), "volume"),
    (_UNIT_SUFFIX.format(r"(W|kW|MW|HP)"), "power"),
    (_UNIT_SUFFIX.format(r"(Pa|hPa|bar|psi|atm)"), "pressure"),
]

REGEX_TYPE_PATTERNS = {
    "email": r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$",
    "phone": r"^[\+]?[\d\s\-().]{7,20}$",
    "uuid": r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$",
    "postal_code_fr": r"^\d{5}$",
    "ip_address": r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$",
    "url": r"^https?://",
    "iso_date": r"^\d{4}-\d{2}-\d{2}",
    "gps_coord": r"^-?\d{1,3}\.\d{4,}$",
}


def detect_unit_from_column_name(col_name: str) -> dict | None:
    """Détecte l'unité de mesure depuis le nom de la colonne."""
    for pattern, domain in UNIT_PATTERNS:
        match = re.search(pattern, col_name, re.IGNORECASE)
        if match:
            unit_str = match.group(0).strip("_() ")
            return {"unit": unit_str, "domain": domain}
    return None


def with_current_units(profile: dict | None, unites_lues: dict[str, str] | None = None) -> dict | None:
    """Profil stocké dont les unités sont relues avec la règle actuelle.

    L'unité vient du nom de la colonne, sinon de `unites_lues` : la monnaie écrite
    dans les cases du fichier (« 75 500 FCFA »).
    """
    if not isinstance(profile, dict) or not profile.get("dictionary"):
        return profile
    dictionary = []
    for entry in profile["dictionary"]:
        nom = str(entry.get("nom_brut", ""))
        unit = detect_unit_from_column_name(nom)
        dictionary.append({**entry, "unite_mesure": unit["unit"] if unit else (unites_lues or {}).get(nom)})
    return {**profile, "dictionary": dictionary}


def infer_statistical_type(series: pd.Series, col_name: str = "") -> str:
    """
    Infère le type statistique d'une colonne :
    Continu, Discret, Catégoriel Nominal, Catégoriel Ordinal, Binaire, Temporel
    """
    clean_s = series.dropna()
    if clean_s.empty:
        return "inconnu"

    # Une seule autorite sur la question temporelle (cf. temporal_typing).
    if is_temporal_series(series, col_name):
        return "temporel"

    if is_identifier_series(series, col_name=col_name):
        return "identifiant"

    # Binaire
    unique_vals = clean_s.unique()
    if len(unique_vals) <= 2:
        return "binaire"

    # Numérique
    if pd.api.types.is_numeric_dtype(series):
        # Détection d'année calendaire (ex: 'annee', 'year' avec entiers dans [1000, 3000])
        n_unique = clean_s.nunique()
        ratio = n_unique / len(clean_s) if len(clean_s) > 0 else 0
        if pd.api.types.is_integer_dtype(series) and n_unique <= 20:
            return "discret"
        if ratio < 0.05 and n_unique <= 30:
            return "discret"
        return "continu"

    # Catégoriel
    return "catégoriel_nominal"


def detect_regex_type(series: pd.Series) -> str | None:
    """Détecte un type sémantique par regex sur un échantillon."""
    sample = series.dropna().astype(str).head(50)
    if sample.empty:
        return None
    for type_name, pattern in REGEX_TYPE_PATTERNS.items():
        matches = sample.str.match(pattern).sum()
        if matches / len(sample) >= 0.8:
            return type_name
    return None


def compute_column_stats(series: pd.Series) -> dict[str, Any]:
    """Calcule les statistiques de profilage pour une colonne."""
    stats = {
        "count": int(len(series)),
        "null_count": int(series.isna().sum()),
        "null_rate": round(float(series.isna().mean()), 4),
        "cardinality": int(series.nunique()),
    }

    if pd.api.types.is_numeric_dtype(series):
        desc = series.describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95])
        stats["min"] = _safe_float(desc.get("min"))
        stats["max"] = _safe_float(desc.get("max"))
        stats["mean"] = _safe_float(desc.get("mean"))
        stats["std"] = _safe_float(desc.get("std"))
        stats["median"] = _safe_float(desc.get("50%"))
        stats["p5"] = _safe_float(desc.get("5%"))
        stats["p25"] = _safe_float(desc.get("25%"))
        stats["p75"] = _safe_float(desc.get("75%"))
        stats["p95"] = _safe_float(desc.get("95%"))
        stats["skewness"] = _safe_float(series.skew())
        stats["kurtosis"] = _safe_float(series.kurtosis())
    elif pd.api.types.is_datetime64_any_dtype(series):
        valid = series.dropna()
        if not valid.empty:
            stats["min"] = str(valid.min())
            stats["max"] = str(valid.max())
    else:
        top_values = series.value_counts().head(10)
        stats["top_values"] = {str(k): int(v) for k, v in top_values.items()}

    return stats


def generate_data_dictionary(df: pd.DataFrame) -> list[dict]:
    """
    Génère le dictionnaire de données complet pour un DataFrame.
    Correspond au tableau de la Phase 1.4 de la spécification.
    """
    dictionary = []
    for col in df.columns:
        col_str = str(col)
        series = df[col]
        stat_type = infer_statistical_type(series, col_str)
        regex_type = detect_regex_type(series)
        unit_info = detect_unit_from_column_name(col_str)
        col_stats = compute_column_stats(series)

        # Détection du format de date si temporel
        date_format = None
        if stat_type == "temporel" and not pd.api.types.is_datetime64_any_dtype(series):
            _, date_format = try_parse_dates(series)

        entry = {
            "nom_brut": col_str,
            "nom_lisible": _humanize_column_name(col_str),
            "type_statistique": stat_type,
            "type_regex": regex_type,
            "unite_mesure": unit_info["unit"] if unit_info else None,
            "domaine_unite": unit_info["domain"] if unit_info else None,
            "date_format": date_format,
            "taux_nullite": col_stats["null_rate"],
            "cardinalite": col_stats["cardinality"],
            "stats": col_stats,
        }
        dictionary.append(entry)

    return dictionary


def profile_dataframe(df: pd.DataFrame) -> dict:
    """Profilage complet du DataFrame : structure + dictionnaire."""
    return {
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "memory_usage_mb": round(float(df.memory_usage(deep=True).sum() / 1024 / 1024), 2),
        "dtypes": {str(col): str(dtype) for col, dtype in df.dtypes.items()},
        "dictionary": generate_data_dictionary(df),
    }


def _humanize_column_name(name: Any) -> str:
    """Convertit un nom technique en libellé lisible."""
    name_str = str(name)
    name_str = re.sub(r"[_(].*[)_]$", "", name_str)
    name_str = name_str.replace("_", " ").replace("-", " ")
    name_str = re.sub(r"([a-z])([A-Z])", r"\1 \2", name_str)
    return name_str.strip().title()


def _safe_float(val) -> float | None:
    if val is None or pd.isna(val):
        return None
    try:
        fval = float(val)
        if np.isnan(fval) or np.isinf(fval):
            return None
        return round(fval, 6)
    except (ValueError, TypeError):
        return None
