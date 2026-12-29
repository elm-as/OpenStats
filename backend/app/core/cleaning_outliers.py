"""
Étape de nettoyage pour la détection et le traitement des valeurs aberrantes.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from app.core.cleaning_base import CleaningStep, protected_columns

# En dessous, une variable est discrète (binaire, échelle de notes) : pas d'aberrant.
MIN_DISTINCT_VALUES = 10


class OutlierStep(CleaningStep):
    """Détection et traitement des valeurs aberrantes."""

    name = "outliers"

    def apply(self, df: pd.DataFrame, config: dict) -> tuple[pd.DataFrame, dict]:
        """
        config: {
            "method": "iqr" | "percentile" (1 % - 99 %) | "zscore" | "isolation_forest",
            "treatment": "remove" | "cap" | "log" | "flag",
            "threshold": 1.5 (pour IQR) ou 3.0 (pour Z-score),
            "columns": ["col1", "col2"] | null (toutes numériques)
        }
        """
        method = config.get("method", "iqr")
        treatment = config.get("treatment", "cap")
        threshold = config.get("threshold", 1.5 if method == "iqr" else 3.0)
        columns = self._eligible_columns(df, config)

        per_column: list[dict] = []
        for col in columns:
            mask = self._detect(df[col], method, threshold)
            n_outliers = int(mask.sum())
            if n_outliers == 0:
                continue
            df = self._treat(df, col, mask, treatment, config)
            per_column.append({"column": col, "n": n_outliers})

        total = sum(c["n"] for c in per_column)
        details = [f"{c['column']}: {c['n']} valeur(s) traitée(s) ({treatment})" for c in per_column]
        return df, self._log(
            f"{total} outliers détectés ({method}) dans {len(per_column)} colonne(s), traitement: {treatment}",
            {"method": method, "treatment": treatment, "total_outliers": total,
             "columns": per_column, "details": details},
        )

    @staticmethod
    def _eligible_columns(df: pd.DataFrame, config: dict) -> list[str]:
        """Colonnes numériques continues, hors colonnes protégées.

        Sur une variable à peu de valeurs (binaire, note de 0 à 5), une valeur
        rare n'est pas aberrante : la plafonner détruit de l'information.
        """
        protected = protected_columns(config)
        candidates = config.get("columns") or df.select_dtypes(include=[np.number]).columns.tolist()
        return [
            c for c in candidates
            if c in df.columns and c not in protected
            and pd.api.types.is_numeric_dtype(df[c])
            and df[c].nunique(dropna=True) >= MIN_DISTINCT_VALUES
        ]

    def _detect(self, series: pd.Series, method: str, threshold: float) -> pd.Series:
        if method == "iqr":
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            return (series < q1 - threshold * iqr) | (series > q3 + threshold * iqr)
        elif method == "percentile":
            return (series < series.quantile(0.01)) | (series > series.quantile(0.99))
        elif method == "zscore":
            mean = series.mean()
            std = series.std()
            if std == 0:
                return pd.Series(False, index=series.index)
            z = (series - mean).abs() / std
            return z > threshold
        elif method == "isolation_forest":
            from sklearn.ensemble import IsolationForest

            valid = series.dropna()
            if len(valid) < 10:
                return pd.Series(False, index=series.index)
            iso = IsolationForest(contamination=0.05, random_state=42)
            preds = iso.fit_predict(valid.values.reshape(-1, 1))
            mask = pd.Series(False, index=series.index)
            mask.loc[valid.index] = preds == -1
            return mask
        return pd.Series(False, index=series.index)

    def _treat(self, df: pd.DataFrame, col: str, mask: pd.Series, treatment: str, config: dict) -> pd.DataFrame:
        if treatment == "remove":
            df = df[~mask].reset_index(drop=True)
        elif treatment == "cap":
            # Seules les valeurs aberrantes sont ramenées à la valeur normale la
            # plus proche ; écrêter toute la colonne modifierait aussi des
            # valeurs saines (des notes 0 relevées au 1er centile).
            normal = df.loc[~mask, col]
            if normal.notna().any():
                capped = df.loc[mask, col].clip(normal.min(), normal.max())
                df.loc[mask, col] = capped
        elif treatment == "log":
            min_val = df[col].min()
            if min_val <= 0:
                df[col] = np.log1p(df[col] - min_val + 1)
            else:
                df[col] = np.log1p(df[col])
        elif treatment == "flag":
            df[f"{col}_is_outlier"] = mask.astype(int)
        return df
