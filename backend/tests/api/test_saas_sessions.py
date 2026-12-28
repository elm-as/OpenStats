"""Changer de mot de passe ferme les sessions ouvertes ailleurs."""

from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app import create_app
from app.extensions import db
from app.models.user import User
from tests.api.test_saas_auth import SaasConfig, _inscrire

URL_MDP = "/api/v1/auth/me/mot-de-passe"


@pytest.fixture
def c():
    app = create_app(SaasConfig)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def _entete(jeton):
    return {"Authorization": f"Bearer {jeton}"}


def _statut(c, jeton):
    return c.get("/api/v1/auth/me", headers=_entete(jeton)).status_code


def _connexion(c, email, mdp):
    return c.post("/api/v1/auth/login", json={"email": email, "password": mdp}).get_json()["token"]


def test_changer_de_mot_de_passe_deconnecte_les_autres_appareils(c):
    ici = _inscrire(c).get_json()["token"]
    ailleurs = _connexion(c, "a@ex.com", "motdepasse1")
    voisin = _inscrire(c, "b@ex.com").get_json()["token"]

    rep = c.put(URL_MDP, json={"actuel": "motdepasse1", "nouveau": "motdepasse2"}, headers=_entete(ici))

    assert rep.status_code == 200
    assert _statut(c, ailleurs) == 401
    assert _statut(c, ici) == 401
    assert c.get("/api/v1/datasets", headers=_entete(ailleurs)).status_code == 401
    assert _statut(c, rep.get_json()["token"]) == 200
    assert _statut(c, voisin) == 200
    assert _statut(c, _connexion(c, "a@ex.com", "motdepasse2")) == 200


def test_un_changement_refuse_ne_deconnecte_personne(c):
    jeton = _inscrire(c).get_json()["token"]
    for corps in ({"actuel": "mauvais!!", "nouveau": "motdepasse2"}, {"actuel": "motdepasse1", "nouveau": "court"}):
        assert c.put(URL_MDP, json=corps, headers=_entete(jeton)).status_code in (400, 403)
    assert _statut(c, jeton) == 200


def test_creer_un_premier_mot_de_passe_ferme_aussi_les_sessions(c):
    from app.core.tokens import creer_jeton

    _inscrire(c)
    user = db.session.query(User).filter_by(email="a@ex.com").one()
    user.password_hash = None  # compte ouvert par code e-mail
    db.session.commit()
    ici, ailleurs = creer_jeton(user), creer_jeton(user)

    rep = c.put(URL_MDP, json={"nouveau": "motdepasse2"}, headers=_entete(ici))

    assert _statut(c, ailleurs) == 401
    assert _statut(c, rep.get_json()["token"]) == 200


@pytest.mark.parametrize("ajout", [{}, {"mdp": None}, {"mdp": "é"}, {"mdp": "0" * 32}])
def test_un_jeton_sans_la_bonne_empreinte_est_refuse(c, ajout):
    """Les jetons émis avant cette règle n'ont pas d'empreinte : reconnexion demandée."""
    user_id = _inscrire(c).get_json()["user"]["id"]
    charge = {"sub": user_id, "type": "access", "exp": datetime.now(timezone.utc) + timedelta(hours=1), **ajout}
    jeton = jwt.encode(charge, c.application.config["SECRET_KEY"], algorithm="HS256")
    assert _statut(c, jeton) == 401
