"""Application OpenStats isolée pour l'audit du catalogue.

Toutes les écritures (base SQLite, versions parquet, rapports, uploads) vont
dans un dossier jetable : la base réelle `backend/data/openstats.db` et les
jeux de l'utilisateur ne sont jamais touchés. Les clés d'API des LLM sont
vidées pour qu'aucune donnée ne quitte la machine pendant l'audit.
"""

from __future__ import annotations

import io
import os
import shutil
from pathlib import Path

DOSSIER_AUDIT = Path(__file__).resolve().parent
DOSSIER_EXECUTION = Path(os.getenv("AUDIT_EXECUTION") or DOSSIER_AUDIT / ".execution")
CLIENT_AUDIT = "audit001"


def preparer_environnement(reinitialiser: bool = True) -> Path:
    """Fixe les variables d'environnement avant tout import de `app`.

    `load_dotenv` ne remplace pas une variable déjà définie : les valeurs
    posées ici l'emportent sur `backend/.env`.
    """
    if reinitialiser and DOSSIER_EXECUTION.exists():
        shutil.rmtree(DOSSIER_EXECUTION)
    for sous_dossier in ("data", "reports", "uploads", "exports"):
        (DOSSIER_EXECUTION / sous_dossier).mkdir(parents=True, exist_ok=True)
    base = (DOSSIER_EXECUTION / "audit.db").as_posix()
    valeurs = {
        "DATA_DIR": str(DOSSIER_EXECUTION / "data"),
        "REPORTS_DIR": str(DOSSIER_EXECUTION / "reports"),
        "UPLOAD_FOLDER": str(DOSSIER_EXECUTION / "uploads"),
        "DATABASE_URL": f"sqlite:///{base}",
        "OPENSTATS_PRELOAD": "0",
        "LOCAL_DEV_MODE": "true",
        "SECRET_KEY": "audit-catalogue-cle-factice-32-caracteres",
        "GROQ_API_KEY": "",
        "DEEPSEEK_API_KEY": "",
        "OPENAI_API_KEY": "",
        "LOG_LEVEL": "ERROR",
    }
    os.environ.update(valeurs)
    os.environ.pop("OPENSTATS_SESSION_TOKEN", None)
    return DOSSIER_EXECUTION


def creer_application():
    """Crée l'application Flask et les tables dans la base jetable."""
    from app import create_app
    from app.extensions import db

    application = create_app()
    with application.app_context():
        db.create_all()
    return application


def televerser_fichier(client, chemin: Path, nom: str, feuille: str | None = None) -> dict:
    """Téléverse un fichier par la route publique et renvoie la réponse JSON."""
    formulaire = {"file": (io.BytesIO(chemin.read_bytes()), chemin.name), "name": nom}
    if feuille:
        formulaire["sheet_name"] = feuille
    reponse = client.post(
        "/api/v1/datasets/upload",
        data=formulaire,
        headers={"X-Client-Id": CLIENT_AUDIT},
        content_type="multipart/form-data",
    )
    if reponse.status_code != 201:
        raise RuntimeError(f"Téléversement refusé ({reponse.status_code}) : {reponse.get_data(as_text=True)[:300]}")
    return reponse.get_json()
