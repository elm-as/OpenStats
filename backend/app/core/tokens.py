"""Jetons d'accès JWT pour le mode SaaS."""

import hashlib
import hmac
from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app

from app.extensions import db
from app.models.user import User

ALGORITHME = "HS256"


def _empreinte(user: User) -> str:
    """Trace du mot de passe actuel, mise dans le jeton.

    Changer de mot de passe change l'empreinte : tous les jetons déjà émis
    cessent de marcher, y compris un jeton volé. La clé du serveur évite que
    le contenu lisible du jeton renseigne sur le mot de passe.
    """
    cle = current_app.config["SECRET_KEY"].encode()
    message = f"session:{user.id}:{user.password_hash or ''}".encode()
    return hmac.new(cle, message, hashlib.sha256).hexdigest()[:32]


def creer_jeton(user: User) -> str:
    maintenant = datetime.now(timezone.utc)
    duree = timedelta(hours=current_app.config.get("JWT_DUREE_HEURES", 168))
    charge = {
        "sub": user.id, "iat": maintenant, "exp": maintenant + duree,
        "type": "access", "mdp": _empreinte(user),
    }
    return jwt.encode(charge, current_app.config["SECRET_KEY"], algorithm=ALGORITHME)


def utilisateur_du_jeton(jeton: str) -> User | None:
    """Compte actif désigné par le jeton, ou None s'il est invalide, expiré ou
    émis avant le dernier changement de mot de passe."""
    try:
        charge = jwt.decode(jeton, current_app.config["SECRET_KEY"], algorithms=[ALGORITHME])
    except jwt.PyJWTError:
        return None
    sub, empreinte = charge.get("sub"), charge.get("mdp")
    if charge.get("type") != "access" or not isinstance(sub, str) or not isinstance(empreinte, str):
        return None
    user = db.session.get(User, sub)
    if user is None or not user.is_active:
        return None
    if not hmac.compare_digest(empreinte.encode(), _empreinte(user).encode()):
        return None
    return user
