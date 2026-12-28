"""
Service de gestion des datasets (Ingestion, Stockage, Cache, Métadonnées).
Compose DatasetComputationMixin, DatasetTimeseriesMixin et DatasetVersionsMixin (< 350 lignes).
"""

from __future__ import annotations

import logging
import os
import pandas as pd
from typing import Any

from app.extensions import db
from app.models.dataset import Dataset, DatasetVersion
from app.services.storage_service import storage
from app.core.ingestion import ingest_file
from app.core.profiling import profile_dataframe, with_current_units
from app.services.dataset_computation import DatasetComputationMixin
from app.services.dataset_derive import DatasetDeriveMixin
from app.services.dataset_lecture import DatasetLectureMixin
from app.services.dataset_timeseries import DatasetTimeseriesMixin
from app.services.dataset_versions import DatasetVersionsMixin
from app.services.dataset_typing import DatasetTypingMixin
from app.services.dataset_cache import attach_session_results, cached_read_parquet, invalidate_df_cache

logger = logging.getLogger(__name__)

# Alias pour compatibilité
_cached_read_parquet = cached_read_parquet
_invalidate_df_cache = invalidate_df_cache


class DatasetManager(
    DatasetComputationMixin,
    DatasetDeriveMixin,
    DatasetLectureMixin,
    DatasetTimeseriesMixin,
    DatasetVersionsMixin,
    DatasetTypingMixin,
):
    """Orchestrateur central des datasets : ingestion, stockage, versions et calculs."""

    def __init__(self):
        self._session_cache: dict[str, dict] = {}

    def _get_cache(self, dataset_id: str) -> dict:
        """Récupère le cache de session pour un dataset."""
        if dataset_id not in self._session_cache:
            self._session_cache[dataset_id] = {}
        return self._session_cache[dataset_id]

    def session_results(self, dataset_id: str) -> dict:
        """Résultats d'analyse de la session : le seul endroit où ils vivent.

        La fiche rendue par get() est relue en base à chaque appel : une route
        qui y écrivait un résultat le perdait, une route qui l'y cherchait ne le
        trouvait jamais (plages du modèle, enseignements).
        """
        return self._get_cache(dataset_id)

    def _invalidate_session_cache(self, dataset_id: str) -> None:
        self._session_cache.pop(dataset_id, None)

    # ── Ingestion ──────────────────────────────────────────────

    def ingest(
        self,
        file_path: str,
        name: str = None,
        uploaded_by: str = None,
        workspace_id: str = None,
        derive_de: str = None,
        **kwargs: Any,
    ) -> str:
        """Ingère un fichier de données brut, crée le Dataset et ses versions raw + cleaned."""
        df = ingest_file(file_path, **kwargs)
        profile = self._noter_lecture(profile_dataframe(df), df, file_path, kwargs.get("sheet_name"))

        original_filename = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        dataset_name = name or os.path.splitext(original_filename)[0]

        ds = Dataset(
            name=dataset_name,
            original_filename=original_filename,
            file_size=file_size,
            rows=df.shape[0],
            columns=df.shape[1],
            profile=profile,
            uploaded_by=uploaded_by,
            workspace_id=workspace_id,
            derive_de=derive_de,
        )
        db.session.add(ds)
        db.session.flush()

        parquet_path = storage.save_dataframe(df, ds.id, version=1)
        v1 = DatasetVersion(
            dataset_id=ds.id,
            version_number=1,
            label="raw",
            description="Données brutes importées",
            parquet_path=parquet_path,
            rows=df.shape[0],
            columns=df.shape[1],
            profile_snapshot=profile,
        )
        db.session.add(v1)

        parquet_path_clean = storage.save_dataframe(df, ds.id, version=2)
        v2 = DatasetVersion(
            dataset_id=ds.id,
            version_number=2,
            label="cleaned",
            description="Copie de travail (identique à raw)",
            parquet_path=parquet_path_clean,
            rows=df.shape[0],
            columns=df.shape[1],
            profile_snapshot=profile,
        )
        db.session.add(v2)

        self._audit(ds.id, "upload", {"filename": original_filename, "rows": df.shape[0], "columns": df.shape[1]})
        db.session.commit()
        return ds.id

    # ── Accès aux données ──────────────────────────────────────

    def get(self, dataset_id: str) -> dict | None:
        """Retourne les métadonnées d'un dataset avec son profil courant."""
        ds = db.session.get(Dataset, dataset_id)
        if ds is None:
            return None
        data = ds.to_dict()
        data["profile"] = with_current_units(ds.profile, (self.lecture_csv(dataset_id) or {}).get("unites"))
        data["excluded_columns"] = ds.excluded_columns or []
        data["type_overrides"] = ds.type_overrides or {}
        prof = ds.profile or {}
        data["excel_sheets"] = prof.get("excel_sheets") if isinstance(prof, dict) else None
        data["active_sheet"] = prof.get("selected_sheet") if isinstance(prof, dict) else None

        active_columns = (data.get("shape") or {}).get("columns", 0)
        if ds.excluded_columns:
            active_columns = max(0, active_columns - len(ds.excluded_columns))
        data["active_columns"] = active_columns
        attach_session_results(data, self._get_cache(dataset_id))
        return data

    def get_dataset_model(self, dataset_id: str) -> Dataset | None:
        """Retourne l'entité SQLAlchemy brute d'un dataset."""
        return db.session.get(Dataset, dataset_id)

    def get_parquet_path(self, dataset_id: str, version: int | None = None) -> str | None:
        """Retourne le chemin absolu vers le fichier Parquet pour l'analyse via DuckDB."""
        ds = db.session.get(Dataset, dataset_id)
        if ds is None:
            return None
        resolved_version = version if version is not None else max(
            (v.version_number for v in ds.versions), default=2
        )
        path = storage._version_path(dataset_id, resolved_version)
        if not path.exists():
            return None
        return str(path.absolute())

    def get_df(self, dataset_id: str, version: int | None = None, cleaned: bool = True,
               respect_exclusions: bool = True) -> pd.DataFrame | None:
        """Charge le DataFrame depuis DuckDB / Parquet avec gestion de version et exclusions."""
        ds = db.session.get(Dataset, dataset_id)
        if ds is None:
            return None

        if version is not None:
            v = version
        elif cleaned:
            v = max((v.version_number for v in ds.versions), default=2)
        else:
            v = 1

        try:
            df = cached_read_parquet(dataset_id, v)
        except Exception:
            try:
                df = storage.load_dataframe(dataset_id, version=v)
            except Exception:
                return None

        if df is None:
            return None

        df = df.copy()
        if ds and ds.type_overrides:
            from app.core.statistical_types import apply_type_overrides_to_dataframe
            df, _ = apply_type_overrides_to_dataframe(df, ds.type_overrides)

        if ds and respect_exclusions and ds.excluded_columns:
            cols_to_drop = [c for c in ds.excluded_columns if c in df.columns]
            if cols_to_drop:
                df = df.drop(columns=cols_to_drop)

        return df



    def list_datasets(self, page: int = 1, per_page: int = 20, user_id: str = None, workspace_id: str = None) -> dict:
        """Liste paginée des datasets filtrés par utilisateur et/ou workspace."""
        from flask import current_app, g
        from app.core.isolation import projets_visibles
        query = projets_visibles()
        if user_id:
            query = query.filter_by(uploaded_by=user_id)
        elif not current_app.config.get("AUTH_ENABLED", False):
            uid = getattr(getattr(g, "current_user", None), "id", None)
            if uid:
                query = query.filter_by(uploaded_by=uid)
        if workspace_id:
            query = query.filter_by(workspace_id=workspace_id)
        query = query.order_by(Dataset.created_at.desc())
        page, per_page = max(1, page), max(1, min(per_page, 500))
        total = query.count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()
        return {
            "datasets": [ds.to_dict() for ds in items],
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": max(1, (total + per_page - 1) // per_page),
        }

    def delete_dataset(self, dataset_id: str) -> dict:
        """Supprime un dataset, ses jeux dérivés, ses versions, résultats et fichiers.

        Le droit de supprimer se vérifie dans la route (`peut_supprimer_dataset`).
        """
        ds = db.session.get(Dataset, dataset_id)
        if ds is None:
            raise ValueError(f"Dataset {dataset_id} introuvable")

        dataset_name = ds.name
        self._supprimer_derives(dataset_id)
        self._effacer(ds)
        return {
            "message": "Dataset supprimé",
            "dataset_id": dataset_id,
            "name": dataset_name,
        }

    def _effacer(self, ds: Dataset) -> None:
        """Efface les fichiers, les caches et la fiche d'un jeu."""
        storage.delete_dataset(ds.id)
        invalidate_df_cache(ds.id)
        self._session_cache.pop(ds.id, None)
        db.session.delete(ds)
        db.session.commit()

    def copy_dataset(self, dataset_id: str, new_name: str = None, user_id: str = None) -> str:
        """Clone un dataset existant."""
        source = db.session.get(Dataset, dataset_id)
        if source is None:
            raise ValueError(f"Dataset {dataset_id} introuvable")

        name = new_name or f"{source.name} (copie)"
        new_ds = Dataset(
            name=name,
            original_filename=source.original_filename,
            file_size=source.file_size,
            rows=source.rows,
            columns=source.columns,
            uploaded_by=user_id or source.uploaded_by,
            workspace_id=source.workspace_id,
            profile=source.profile,
            excluded_columns=source.excluded_columns,
            type_overrides=source.type_overrides,
            information_contract=source.information_contract,
            flux=source.flux,
        )
        db.session.add(new_ds)
        db.session.flush()

        for v in source.versions:
            df = storage.load_dataframe(dataset_id, v.version_number)
            parquet_path = storage.save_dataframe(df, new_ds.id, version=v.version_number)
            new_v = DatasetVersion(
                dataset_id=new_ds.id,
                version_number=v.version_number,
                label=v.label,
                description=v.description,
                parquet_path=parquet_path,
                rows=v.rows,
                columns=v.columns,
                operations_log=v.operations_log,
                profile_snapshot=v.profile_snapshot,
            )
            db.session.add(new_v)

        db.session.commit()
        return new_ds.id


# Singleton global
dataset_manager = DatasetManager()
