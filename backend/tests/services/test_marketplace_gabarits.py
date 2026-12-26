"""Gabarits intégrés : noms lisibles, y compris dans une base déjà remplie."""

from app.extensions import db
from app.models.marketplace import MarketplaceItem
from app.services.marketplace_service import _BUILTIN_TEMPLATES, seed_marketplace


def _noms() -> set[str]:
    return {item.name for item in MarketplaceItem.query.all()}


def test_les_anciens_noms_sont_remplaces_sans_doublon(app):
    with app.app_context():
        MarketplaceItem.query.delete()
        seed_marketplace()
        attendus = {gabarit["name"] for gabarit in _BUILTIN_TEMPLATES}
        assert _noms() == attendus

        # Base d'avant le changement de noms, avec un gabarit ajouté par quelqu'un.
        premier = _BUILTIN_TEMPLATES[0]
        MarketplaceItem.query.filter_by(name=premier["name"]).one().name = premier["ancien_nom"]
        db.session.add(MarketplaceItem(name="Le mien", item_type="other", category="template", payload={}))
        db.session.commit()

        seed_marketplace()
        assert _noms() == attendus | {"Le mien"}
