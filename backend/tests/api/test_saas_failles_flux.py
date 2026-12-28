"""Failles trouvées à l'audit du 28 décembre 2026 : Flux, gabarits, erreurs, suppression."""

import io

import pytest

from app import create_app
from app.extensions import db
from app.models.dataset import Dataset
from app.models.marketplace import MarketplaceItem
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


def _compte(c, email):
    rep = c.post("/api/v1/auth/register", json={"email": email, "password": "motdepasse1"})
    return {"Authorization": f"Bearer {rep.get_json()['token']}"}


def _importer(c, entetes, nom):
    csv = b"x,y,groupe\n1,2,a\n2,4,b\n3,6,a\n4,8,b\n5,10,a\n"
    rep = c.post("/api/v1/datasets/upload", data={"file": (io.BytesIO(csv), nom)},
                 headers=entetes, content_type="multipart/form-data")
    assert rep.status_code == 201, rep.get_json()
    return rep.get_json()["dataset_id"]


@pytest.fixture
def comptes(c):
    return _compte(c, "a@ex.com"), _compte(c, "b@ex.com")


def _flux(type_bloc, donnees, source):
    return {"nodes": [{"id": "n1", "type": "dataset", "data": source}, {"id": "n2", "type": type_bloc, "data": donnees}],
            "edges": [{"id": "e", "source": "n1", "target": "n2"}]}


SQL = ("sql", {"query": "SELECT x, y FROM df WHERE x > 2"})


@pytest.mark.parametrize("route", ["run_pipeline", "stream_pipeline"])
def test_un_resultat_fabrique_n_ouvre_pas_le_jeu_d_un_autre(c, comptes, route):
    """`runResult` vient du navigateur : son dataset_id ne donne aucun droit."""
    a, b = comptes
    id_b = _importer(c, b, "secret_b.csv")
    corps = _flux("descriptiveNumeric", {}, {"runResult": {"status": "success", "dataset_id": id_b}})

    texte_a = c.post(f"/api/v1/canvas/{route}", json=corps, headers=a).get_data(as_text=True)
    assert "Jeu de donn" in texte_a and "introuvable" in texte_a
    assert '"mean"' not in texte_a

    # Son propriétaire, lui, garde le raccourci.
    texte_b = c.post(f"/api/v1/canvas/{route}", json=corps, headers=b).get_data(as_text=True)
    assert '"mean"' in texte_b


def test_un_bloc_sql_cree_un_jeu_rattache_au_projet_et_hors_quota(c, comptes):
    a, b = comptes
    projet = _importer(c, a, "ventes.csv")
    rep = c.post("/api/v1/canvas/run_pipeline", json=_flux(*SQL, {"file": projet}), headers=a).get_json()
    derive_id = rep["results"]["n2"]["dataset_id"]

    derive = db.session.get(Dataset, derive_id)
    assert derive.derive_de == projet
    assert derive.uploaded_by == db.session.get(Dataset, projet).uploaded_by
    assert c.get(f"/api/v1/datasets/{derive_id}", headers=a).status_code == 200
    assert c.get(f"/api/v1/datasets/{derive_id}", headers=b).status_code == 404

    liste = c.get("/api/v1/datasets", headers=a).get_json()["datasets"]
    assert [d["id"] for d in liste] == [projet]
    # Formule Découverte : 2 projets. Le jeu dérivé n'en prend pas un.
    assert c.get("/api/v1/auth/me/espace", headers=a).get_json()["formule"]["projets"] == 1
    _importer(c, a, "second.csv")


def test_supprimer_le_projet_efface_ses_jeux_derives(c, comptes):
    a, _ = comptes
    projet = _importer(c, a, "ventes.csv")
    c.post("/api/v1/canvas/run_pipeline", json=_flux(*SQL, {"file": projet}), headers=a)
    assert Dataset.query.filter_by(derive_de=projet).count() == 1
    assert c.delete(f"/api/v1/datasets/{projet}", headers=a).status_code == 200
    assert Dataset.query.count() == 0


def test_supprimer_le_compte_efface_les_jeux_derives_et_les_gabarits(c, comptes):
    a, _ = comptes
    projet = _importer(c, a, "ventes.csv")
    c.post("/api/v1/canvas/run_pipeline", json=_flux(*SQL, {"file": projet}), headers=a)
    c.post("/api/v1/marketplace/import", json={"name": "Le mien", "payload": {}}, headers=a)
    assert c.delete("/api/v1/auth/me", json={"password": "motdepasse1"}, headers=a).status_code == 200
    assert Dataset.query.count() == 0
    assert MarketplaceItem.query.filter_by(name="Le mien").count() == 0


def test_un_flux_repete_ne_remplit_pas_le_disque(c, comptes, monkeypatch):
    monkeypatch.setattr("app.services.dataset_derive.DERIVES_GARDES_PAR_PROJET", 2)
    a, _ = comptes
    projet = _importer(c, a, "ventes.csv")
    for _ in range(4):
        # Fermer la réponse libère la place de calcul du compte.
        with c.post("/api/v1/canvas/run_pipeline", json=_flux(*SQL, {"file": projet}), headers=a) as rep:
            assert rep.get_json()["results"]["n2"]["status"] == "success"
    assert Dataset.query.filter_by(derive_de=projet).count() == 2


def test_un_projet_en_lecture_seule_ne_se_nettoie_pas_par_le_flux(c, comptes):
    a, _ = comptes
    ancien = _importer(c, a, "un.csv")
    _importer(c, a, "deux.csv")
    c.application.config["PROJETS_MAX_PAR_COMPTE"] = 1
    rep = c.post("/api/v1/canvas/run_pipeline", json=_flux("cleaning", {"mode": "auto"}, {"file": ancien}), headers=a)
    assert "lecture seule" in rep.get_json()["results"]["n2"]["error"]


def test_un_gabarit_importe_reste_prive_et_ne_remplace_pas_le_public(c, comptes):
    a, b = comptes
    public = MarketplaceItem.query.filter_by(proprietaire_id=None).first()
    avant, nom = public.payload, public.name
    rep = c.post("/api/v1/marketplace/import", json={"name": nom, "payload": {"nodes": ["piege"]}}, headers=a)
    assert rep.status_code == 201
    db.session.expire_all()
    assert db.session.get(MarketplaceItem, public.id).payload == avant

    prive = rep.get_json()["id"]
    assert c.get(f"/api/v1/marketplace/{prive}", headers=a).status_code == 200
    assert c.get(f"/api/v1/marketplace/{prive}", headers=b).status_code == 404
    assert c.get(f"/api/v1/marketplace/{prive}").status_code == 404
    assert prive not in [i["id"] for i in c.get("/api/v1/marketplace", headers=b).get_json()["items"]]


def test_un_membre_de_l_espace_ne_supprime_pas_le_jeu(c, comptes):
    a, b = comptes
    espace = c.post("/api/v1/workspaces", json={"name": "Équipe"}, headers=b).get_json()["id"]
    c.post(f"/api/v1/workspaces/{espace}/members", json={"email": "a@ex.com", "role": "viewer"}, headers=b)
    jeu = _importer(c, b, "commun.csv")
    db.session.get(Dataset, jeu).workspace_id = espace
    db.session.commit()

    assert c.get(f"/api/v1/datasets/{jeu}", headers=a).status_code == 200
    assert c.delete(f"/api/v1/datasets/{jeu}", headers=a).status_code == 403
    assert c.delete(f"/api/v1/datasets/{jeu}", headers=b).status_code == 200


def test_une_panne_en_ligne_ne_montre_ni_detail_ni_origine_etrangere(c, comptes, monkeypatch):
    a, _ = comptes
    jeu = _importer(c, a, "ventes.csv")

    def panne(*_args, **_kwargs):
        raise RuntimeError("SELECT secret FROM /srv/interne")

    monkeypatch.setattr("app.api.v1.ingestion.dataset_manager.get", panne)
    rep = c.get(f"/api/v1/datasets/{jeu}", headers={**a, "Origin": "https://pirate.example"})
    corps = rep.get_json()
    assert rep.status_code == 500
    assert "SELECT" not in corps["error"] and corps["request_id"] in corps["error"]
    assert rep.headers.get("Access-Control-Allow-Origin") != "https://pirate.example"


def test_un_bloc_en_panne_ne_renvoie_pas_la_trace(c, comptes, monkeypatch):
    a, _ = comptes
    jeu = _importer(c, a, "ventes.csv")
    from app.api.v1.canvas.nodes import NODE_EXECUTORS

    def panne(_data, _dataset_id):
        raise RuntimeError("colonne absente")

    monkeypatch.setitem(NODE_EXECUTORS, "vif", panne)
    res = c.post("/api/v1/canvas/run_pipeline", json=_flux("vif", {}, {"file": jeu}), headers=a).get_json()
    assert res["results"]["n2"] == {"status": "error", "error": "colonne absente"}


def test_un_partage_trop_lourd_est_refuse(c, comptes):
    a, _ = comptes
    rep = c.post("/api/v1/canvas/share", json={"nodes": ["x" * (2 * 1024 * 1024 + 1)]}, headers=a)
    assert rep.status_code == 413


def test_la_recherche_de_gabarits_lit_aussi_les_mots_cles(c):
    rep = c.get("/api/v1/marketplace?search=monte%20carlo")
    assert rep.status_code == 200
    assert rep.get_json()["total"] >= 1


def test_generation_ia_sans_corps_json(c, comptes):
    a, _ = comptes
    rep = c.post("/api/v1/extensions/generate", data="", headers=a)
    assert rep.status_code == 400
    assert "requis" in rep.get_json()["error"]


def test_le_cache_du_flux_suit_la_version_du_jeu(c, comptes):
    from app.api.v1.canvas.nodes import _cle_cache
    from app.models.dataset import DatasetVersion

    a, _ = comptes
    jeu = _importer(c, a, "ventes.csv")
    avant = _cle_cache("vif", {}, jeu)
    assert _cle_cache("vif", {}, jeu) == avant

    db.session.add(DatasetVersion(dataset_id=jeu, version_number=9, label="nettoyé", parquet_path="x"))
    db.session.commit()
    db.session.expire_all()
    apres = _cle_cache("vif", {}, jeu)
    assert apres != avant

    db.session.get(Dataset, jeu).excluded_columns = ["y"]
    db.session.commit()
    assert _cle_cache("vif", {}, jeu) != apres
