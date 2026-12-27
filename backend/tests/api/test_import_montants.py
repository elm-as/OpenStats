"""Un classeur de montants en FCFA, de l'envoi du fichier au script exporté."""

from __future__ import annotations

import io

import pandas as pd
import pytest

from app import create_app
from app.extensions import db
from tests.conftest import TestConfig


class SaasConfig(TestConfig):
    SAAS_MODE = True
    CORS_ORIGINS = "https://app.example"


@pytest.fixture
def c():
    app = create_app(SaasConfig)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def _classeur() -> io.BytesIO:
    tampon = io.BytesIO()
    with pd.ExcelWriter(tampon, engine="openpyxl") as sortie:
        pd.DataFrame({"ville": ["Man", "Daloa"] * 10, "loyer": ["75 500 FCFA", "120 000 FCFA"] * 10}).to_excel(
            sortie, sheet_name="Loyers", index=False)
        pd.DataFrame({"nom": ["Awa", "Yao"] * 10, "salaire": ["1.250.000 F CFA", "850.000 F CFA"] * 10}).to_excel(
            sortie, sheet_name="Salaires", index=False)
    tampon.seek(0)
    return tampon


def _colonne(profil: dict, nom: str) -> dict:
    return next(e for e in profil["dictionary"] if e["nom_brut"] == nom)


def test_du_fichier_au_script(c):
    compte = c.post("/api/v1/auth/register", json={"email": "a@ex.com", "password": "motdepasse1"}).get_json()
    entetes = {"Authorization": f"Bearer {compte['token']}"}
    envoi = c.post("/api/v1/datasets/upload", data={"file": (_classeur(), "enquete.xlsx")},
                   headers=entetes, content_type="multipart/form-data")
    assert envoi.status_code == 201
    corps = envoi.get_json()
    loyer = _colonne(corps["profile"], "loyer")
    assert loyer["unite_mesure"] == "FCFA"

    def script() -> str:
        rep = c.post("/api/v1/canvas/export_code", headers=entetes, json={
            "nodes": [{"id": "d", "type": "dataset", "data": {}}], "edges": [],
            "language": "python", "dataset_name": "enquete.xlsx", "dataset_id": corps["dataset_id"]})
        assert rep.status_code == 200
        return rep.get_json()["code"]

    assert "'loyer': ''" in script() and "sheet_name" not in script()

    # L'autre feuille : l'unité et le script suivent.
    rep = c.post(f"/api/v1/datasets/{corps['dataset_id']}/sheet", json={"sheet_name": "Salaires"}, headers=entetes)
    assert rep.status_code == 200
    profil = c.get(f"/api/v1/datasets/{corps['dataset_id']}", headers=entetes).get_json()["profile"]
    assert _colonne(profil, "salaire")["unite_mesure"] == "FCFA"
    assert "sheet_name='Salaires'" in script() and "'salaire': '.'" in script()
