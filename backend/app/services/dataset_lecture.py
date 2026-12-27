"""
Lecture du fichier d'origine d'un jeu de données : profil, nombres reconnus, feuille Excel.
"""

from __future__ import annotations

import os

import pandas as pd

from app.core.ingestion import ingest_file, list_excel_sheets
from app.core.profiling import profile_dataframe
from app.extensions import db
from app.models.dataset import Dataset, DatasetVersion
from app.services.dataset_cache import invalidate_df_cache
from app.services.storage_service import storage


class DatasetLectureMixin:
    """Profil à l'import, façon dont le fichier a été lu, changement de feuille."""

    @staticmethod
    def _noter_lecture(profile: dict, df: pd.DataFrame, file_path: str, sheet_name: str | None) -> dict:
        """Ajoute au profil la façon dont le fichier a été lu et ses feuilles."""
        if df.attrs.get("lecture_csv"):
            profile["lecture_csv"] = df.attrs["lecture_csv"]
        excel_sheets = list_excel_sheets(file_path)
        if excel_sheets:
            profile["excel_sheets"] = excel_sheets
            profile["selected_sheet"] = sheet_name or excel_sheets[0]
        return profile

    def lecture_csv(self, dataset_id: str | None) -> dict | None:
        """Façon dont le fichier d'origine (CSV ou Excel) a été lu : séparateur, nombres, feuille."""
        ds = db.session.get(Dataset, dataset_id) if dataset_id else None
        brute = ds.versions[0].profile_snapshot if ds and ds.versions else None
        return brute.get("lecture_csv") if isinstance(brute, dict) else None

    def switch_excel_sheet(self, dataset_id: str, sheet_name: str, uploaded_by: str = None) -> dict:
        """Change la feuille active d'un dataset Excel et ré-ingère ses données."""
        ds = db.session.get(Dataset, dataset_id)
        if not ds:
            raise KeyError(f"Dataset non trouvé : {dataset_id}")
        if uploaded_by and ds.uploaded_by and ds.uploaded_by != uploaded_by:
            raise PermissionError("Accès non autorisé à ce dataset")

        upload_dir = str(storage.dossier_televersements(ds.uploaded_by))
        filepath = os.path.join(upload_dir, ds.original_filename)
        if not os.path.exists(filepath):
            filepath = os.path.join("data", "uploads", ds.original_filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Fichier d'origine non trouvé : {ds.original_filename}")

        df = ingest_file(filepath, sheet_name=sheet_name)
        profile = self._noter_lecture(profile_dataframe(df), df, filepath, sheet_name)

        ds.rows = df.shape[0]
        ds.columns = df.shape[1]
        ds.profile = profile

        parquet_path = storage.save_dataframe(df, ds.id, version=1)
        v1 = DatasetVersion.query.filter_by(dataset_id=ds.id, version_number=1).first()
        if v1:
            v1.rows = df.shape[0]
            v1.columns = df.shape[1]
            v1.profile_snapshot = profile
            v1.parquet_path = parquet_path

        parquet_path_clean = storage.save_dataframe(df, ds.id, version=2)
        v2 = DatasetVersion.query.filter_by(dataset_id=ds.id, version_number=2).first()
        if v2:
            v2.rows = df.shape[0]
            v2.columns = df.shape[1]
            v2.profile_snapshot = profile
            v2.parquet_path = parquet_path_clean

        invalidate_df_cache(ds.id, 1)
        invalidate_df_cache(ds.id, 2)
        db.session.commit()
        return {"success": True, "dataset_id": ds.id, "active_sheet": sheet_name, "rows": ds.rows, "columns": ds.columns}
