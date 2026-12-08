"""
Contexte partagé par les sections : le tableau de données et le rôle de
chaque variable (temporelle, numérique, catégorielle), décidé une seule fois
à partir du dictionnaire du profil, sinon des types pandas.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

NUMERIC_TYPES = {"continu", "discret", "numérique", "numerique", "ratio", "pourcentage"}
CATEGORICAL_TYPES = {"binaire", "catégoriel_nominal", "catégoriel_ordinal", "categoriel", "catégoriel"}


@dataclass
class ReportContext:
    df: pd.DataFrame
    name: str
    bundle: dict[str, Any] = field(default_factory=dict)
    time_col: str | None = None
    numeric: list[str] = field(default_factory=list)
    categorical: list[str] = field(default_factory=list)
    identifiers: list[str] = field(default_factory=list)

    @property
    def n(self) -> int:
        return int(len(self.df))

    def time_label(self, index) -> str:
        """Repère lisible d'une ligne : la valeur de la variable temporelle si elle existe."""
        if self.time_col and self.time_col in self.df.columns:
            value = self.df.loc[index, self.time_col]
            if hasattr(value, "year") and getattr(value, "month", 1) == 1 and getattr(value, "day", 1) == 1:
                return str(value.year)
            return str(value)[:10]
        return f"ligne {int(index) + 2}"


def build_context(df: pd.DataFrame, name: str, bundle: dict | None = None,
                  profile: dict | None = None) -> ReportContext:
    """Classe les colonnes selon leur rôle statistique."""
    from app.core.auto_pipeline.heuristics import _is_id_like, _is_temporal

    kinds = {e.get("nom_brut"): (e.get("type_statistique") or "").lower()
             for e in (profile or {}).get("dictionary", []) if isinstance(e, dict)}
    ctx = ReportContext(df=df, name=name, bundle=bundle or {})
    for col in df.columns:
        kind = kinds.get(col, "")
        series = df[col]
        guessed_time = not kind and not ctx.time_col and _safe_temporal(_is_temporal, series, str(col))
        if "tempor" in kind or pd.api.types.is_datetime64_any_dtype(series) or guessed_time:
            ctx.time_col = ctx.time_col or col
        elif kind in NUMERIC_TYPES or (not kind and pd.api.types.is_numeric_dtype(series)):
            if _is_id_like(series, col_name=str(col)) and "id" in str(col).lower():
                ctx.identifiers.append(col)
            else:
                ctx.numeric.append(col)
        elif kind in CATEGORICAL_TYPES or series.nunique(dropna=True) <= 50:
            ctx.categorical.append(col)
        else:
            ctx.identifiers.append(col)
    if ctx.time_col:
        parsed = pd.to_datetime(df[ctx.time_col].astype(str), errors="coerce", format="mixed")
        if parsed.notna().mean() > 0.8 and not pd.api.types.is_numeric_dtype(df[ctx.time_col]):
            ctx.df = df.assign(**{ctx.time_col: parsed})
    return ctx


def _safe_temporal(check, series: pd.Series, name: str) -> bool:
    try:
        return bool(check(series, name=name))
    except Exception:
        return False
