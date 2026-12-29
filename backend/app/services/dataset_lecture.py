"""
Lecture du fichier d'origine d'un jeu de données : profil, nombres reconnus, feuille Excel.
"""

from __future__ import annotations

import os

import pandas as pd
from werkzeug.utils import secure_filename

from app.core.ingestion import ingest_file, list_excel_sheets
from app.core.profiling import profile_dataframe
from app.extensions import db
from app.models.dataset import Dataset, DatasetVersion
from app.services.dataset_cache import invalidate_df_cache
from app.services.storage_service import storage


def _fichier_importe(nom_affiche: str, nom_stocke: str) -> str:
    """Nom du fichier sur le disque de l'utilisateur, que le script exporté doit ouvrir.

    Le nom affiché peut avoir été changé, ou ne pas avoir d'extension. Il ne sert que s'il
    désigne bien le fichier importé : il garde alors ses accents et ses espaces.
    """
    from app.core.report.assemble import source_name

    stocke = source_name({"original_filename": nom_stocke})
    for candidat in (nom_affiche, f"{nom_affiche}{os.path.splitext(stocke)[1]}"):
        if secure_filename(candidat) == stocke:
            return candidat
    return stocke


def _colonnes_par_nature(df) -> dict[str, list[str]]:
    """Colonnes que les blocs prennent par défaut : le script R les reçoit déjà choisies."""
    from app.api.v1.canvas.nodes.timeseries import _find_date_col
    from app.core.analysis_scope import variables_analysables
    from app.core.count_models import est_comptage
    from app.core.identifier_typing import identifier_columns

    distinctes = df.nunique()
    numeriques = df.select_dtypes(include=["number"]).columns.tolist()
    textes = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
    date = _find_date_col(df)
    colonnes = {
        "numeriques": [c for c in numeriques if c != date],
        "analysables": variables_analysables(df, minimum=1).columns.tolist(),
        "categorielles": textes or [c for c in df.columns if distinctes[c] <= 10],
        "qualitatives": [c for c in df.columns if c not in numeriques or distinctes[c] <= 10],
        "peu_de_valeurs": [c for c in df.columns if distinctes[c] <= 10],
        "modalites": [c for c in textes if distinctes[c] <= 10],
        "binaires": [c for c in df.columns if distinctes[c] == 2],
        "comptages": [c for c in df.columns if est_comptage(df[c], str(c))],
        "identifiants": identifier_columns(df),
        "dates": [date] if date else [],
    }
    return {nature: [str(c) for c in noms] for nature, noms in colonnes.items()}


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

    def _a_ete_modifie(self, dataset_id: str) -> bool:
        """Vrai si la dernière version enregistrée diffère du fichier importé."""
        origine = self.get_df(dataset_id, version=1, respect_exclusions=False)
        actuel = self.get_df(dataset_id, respect_exclusions=False)
        return origine is not None and actuel is not None and not origine.equals(actuel)

    def contexte_script(self, dataset_id: str | None) -> dict:
        """Ce que le script exporté doit savoir du jeu : lecture du fichier et colonnes écartées."""
        ds = db.session.get(Dataset, dataset_id) if dataset_id else None
        exclues = list((ds.excluded_columns if ds else None) or [])
        types = {c.get("nom_brut"): c.get("type_statistique") for c in ((ds.profile if ds else None) or {}).get("dictionary") or []
                 if c.get("nom_brut") not in exclues}
        df = self.get_df(dataset_id) if ds else None
        return {
            "fichier": _fichier_importe(ds.name, ds.original_filename) if ds else None,
            "jeu": _colonnes_par_nature(df) if df is not None else {},
            **(self.lecture_csv(dataset_id) or {}),
            "exclues": exclues,
            "types": dict((ds.type_overrides if ds else None) or {}),
            "modifie": bool(ds) and self._a_ete_modifie(dataset_id),
            "colonnes": {
                "descriptiveNumeric": [c for c, t in types.items() if t in ("continu", "discret", "numerique")],
                "descriptiveCategorical": [c for c, t in types.items() if t in ("catégoriel_nominal", "binaire")],
            },
        }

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
