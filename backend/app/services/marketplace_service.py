"""
Service Marketplace — catalogue local de templates et extensions.
"""

from __future__ import annotations

from app.extensions import db
from app.models.marketplace import MarketplaceItem

_BUILTIN_TEMPLATES = [
    {
        "name": "Premier aperçu des données",
        "ancien_nom": "Analyse Descriptive Rapide",
        "description": "Chiffres clés, liens entre variables et graphiques, sans rien régler.",
        "category": "template",
        "item_type": "descriptive",
        "icon": "bar-chart-3",
        "featured": True,
        "tags": ["descriptives", "corrélations", "visualisation", "débutant"],
        "payload": {
            "nodes": [
                {"id": "src", "type": "dataset", "position": {"x": 100, "y": 200}, "data": {"importMode": "existing", "file": ""}},
                {"id": "desc", "type": "descriptiveNumeric", "position": {"x": 400, "y": 100}, "data": {}},
                {"id": "cat", "type": "descriptiveCategorical", "position": {"x": 400, "y": 250}, "data": {}},
                {"id": "corr", "type": "correlation", "position": {"x": 700, "y": 100}, "data": {}},
                {"id": "vif", "type": "vif", "position": {"x": 700, "y": 280}, "data": {}},
                {"id": "vis", "type": "visualization", "position": {"x": 1000, "y": 200}, "data": {"chartType": "correlationHeatmap"}},
            ],
            "edges": [
                {"source": "src", "target": "desc"},
                {"source": "src", "target": "cat"},
                {"source": "desc", "target": "corr"},
                {"source": "desc", "target": "vif"},
                {"source": "corr", "target": "vis"},
            ],
        },
    },
    {
        "name": "Prédire une catégorie",
        "ancien_nom": "Pipeline de Classification",
        "description": "Nettoyage, comparaison de plusieurs modèles, puis les variables qui pèsent le plus.",
        "category": "template",
        "item_type": "classification",
        "icon": "brain-circuit",
        "featured": True,
        "tags": ["classification", "machine learning", "SHAP", "avancé"],
        "payload": {
            "nodes": [
                {"id": "src", "type": "dataset", "position": {"x": 100, "y": 200}, "data": {"importMode": "existing", "file": ""}},
                {"id": "clean", "type": "cleaning", "position": {"x": 400, "y": 200}, "data": {}},
                {"id": "classify", "type": "classification", "position": {"x": 700, "y": 200}, "data": {}},
                {"id": "vis", "type": "visualization", "position": {"x": 1000, "y": 200}, "data": {"chartType": "confusionMatrix"}},
            ],
            "edges": [
                {"source": "src", "target": "clean"},
                {"source": "clean", "target": "classify"},
                {"source": "classify", "target": "vis"},
            ],
        },
    },
    {
        "name": "Prévoir une série",
        "ancien_nom": "Prévision de Séries Temporelles",
        "description": "Tendance, saisons, puis prévision d'une valeur dans le temps (ARIMA).",
        "category": "template",
        "item_type": "timeseries",
        "icon": "trending-up",
        "featured": True,
        "tags": ["séries temporelles", "prévision", "ARIMA", "intermédiaire"],
        "payload": {
            "nodes": [
                {"id": "src", "type": "dataset", "position": {"x": 100, "y": 200}, "data": {"importMode": "existing", "file": ""}},
                {"id": "stationarity", "type": "testStationarity", "position": {"x": 400, "y": 100}, "data": {}},
                {"id": "ts", "type": "timeseries", "position": {"x": 700, "y": 200}, "data": {"forecastSteps": 10}},
                {"id": "vis", "type": "visualization", "position": {"x": 1000, "y": 200}, "data": {"chartType": "tsForecast"}},
            ],
            "edges": [
                {"source": "src", "target": "stationarity"},
                {"source": "src", "target": "ts"},
                {"source": "ts", "target": "vis"},
            ],
        },
    },
    {
        "name": "Résumer beaucoup de variables (ACP)",
        "ancien_nom": "Analyse Factorielle (PCA)",
        "description": "Deux ou trois axes pour voir ce qui rapproche ou oppose vos individus.",
        "category": "template",
        "item_type": "pca",
        "icon": "layers",
        "featured": False,
        "tags": ["PCA", "factorielle", "réduction dimension", "intermédiaire"],
        "payload": {
            "nodes": [
                {"id": "src", "type": "dataset", "position": {"x": 100, "y": 200}, "data": {"importMode": "existing", "file": ""}},
                {"id": "pca", "type": "pca", "position": {"x": 400, "y": 200}, "data": {"nComponents": 5}},
                {"id": "vis1", "type": "visualization", "position": {"x": 700, "y": 100}, "data": {"chartType": "screePlot"}},
                {"id": "vis2", "type": "visualization", "position": {"x": 700, "y": 300}, "data": {"chartType": "pcaBiplot"}},
            ],
            "edges": [
                {"source": "src", "target": "pca"},
                {"source": "pca", "target": "vis1"},
                {"source": "pca", "target": "vis2"},
            ],
        },
    },
    {
        "name": "Nettoyer un fichier",
        "ancien_nom": "Nettoyage et Préparation Automatique",
        "description": "Types des variables, valeurs manquantes et doublons, avant toute analyse.",
        "category": "template",
        "item_type": "cleaning",
        "icon": "brush",
        "featured": False,
        "tags": ["nettoyage", "préparation", "débutant"],
        "payload": {
            "nodes": [
                {"id": "src", "type": "dataset", "position": {"x": 100, "y": 200}, "data": {"importMode": "existing", "file": ""}},
                {"id": "typing", "type": "typing", "position": {"x": 400, "y": 200}, "data": {}},
                {"id": "clean", "type": "cleaning", "position": {"x": 700, "y": 200}, "data": {}},
                {"id": "output", "type": "output", "position": {"x": 1000, "y": 200}, "data": {}},
            ],
            "edges": [
                {"source": "src", "target": "typing"},
                {"source": "typing", "target": "clean"},
                {"source": "clean", "target": "output"},
            ],
        },
    },
    {
        "name": "Tester des scénarios (Monte Carlo)",
        "ancien_nom": "Simulation Monte Carlo",
        "description": "Faire varier les données d'un modèle pour voir si sa prédiction tient.",
        "category": "template",
        "item_type": "simulation",
        "icon": "dices",
        "featured": False,
        "tags": ["simulation", "monte carlo", "sensibilité", "avancé"],
        "payload": {
            "nodes": [
                {"id": "src", "type": "dataset", "position": {"x": 100, "y": 200}, "data": {"importMode": "existing", "file": ""}},
                {"id": "regression", "type": "regression", "position": {"x": 400, "y": 200}, "data": {}},
                {"id": "sim", "type": "simulation", "position": {"x": 700, "y": 200}, "data": {"nSimulations": 1000}},
                {"id": "vis", "type": "visualization", "position": {"x": 1000, "y": 200}, "data": {"chartType": "monteCarloDistribution"}},
            ],
            "edges": [
                {"source": "src", "target": "regression"},
                {"source": "regression", "target": "sim"},
                {"source": "sim", "target": "vis"},
            ],
        },
    },
]


def seed_marketplace():
    """Insère les gabarits intégrés si la table est vide, sinon met à jour leur nom et leur texte."""
    vide = MarketplaceItem.query.count() == 0
    for gabarit in _BUILTIN_TEMPLATES:
        champs = {cle: valeur for cle, valeur in gabarit.items() if cle != "ancien_nom"}
        if vide:
            db.session.add(MarketplaceItem(**champs))
            continue
        # Une base déjà remplie garde les anciens noms : on ne renomme que ceux-là.
        existant = MarketplaceItem.query.filter_by(name=gabarit["ancien_nom"]).first()
        if existant:
            existant.name = champs["name"]
            existant.description = champs["description"]
    db.session.commit()


def list_items(category: str = None, item_type: str = None, featured: bool = None,
               page: int = 1, per_page: int = 20, search: str = None) -> dict:
    """Liste les items de la marketplace avec filtres et pagination."""
    query = MarketplaceItem.query.order_by(MarketplaceItem.featured.desc(), MarketplaceItem.downloads.desc())
    if category:
        query = query.filter_by(category=category)
    if item_type:
        query = query.filter_by(item_type=item_type)
    if featured is not None:
        query = query.filter_by(featured=featured)
    if search:
        query = query.filter(
            (MarketplaceItem.name.ilike(f"%{search}%")) |
            (MarketplaceItem.description.ilike(f"%{search}%")) |
            (MarketplaceItem.tags.contains([search]))
        )
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return {
        "items": [it.to_dict(include_payload=(it.category == 'template')) for it in items],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": max(1, (total + per_page - 1) // per_page),
    }


def get_item(item_id: str) -> dict | None:
    """Récupère un item avec son payload."""
    item = db.session.get(MarketplaceItem, item_id)
    return item.to_dict() if item else None


def export_item(item_id: str) -> dict | None:
    """Exporte un item au format JSON transférable."""
    item = db.session.get(MarketplaceItem, item_id)
    if item is None:
        return None
    item.downloads += 1
    db.session.commit()
    return item.to_dict()


def import_item(data: dict) -> dict:
    """Importe un item depuis un JSON."""
    existing = MarketplaceItem.query.filter_by(name=data["name"]).first()
    if existing:
        existing.description = data.get("description", existing.description)
        existing.payload = data["payload"]
        existing.version = data.get("version", existing.version)
        existing.tags = data.get("tags", existing.tags or [])
        db.session.commit()
        return existing.to_dict()
    item = MarketplaceItem(
        name=data["name"],
        description=data.get("description", ""),
        category=data.get("category", "template"),
        item_type=data.get("item_type", "other"),
        author=data.get("author", "Importé"),
        version=data.get("version", "1.0.0"),
        icon=data.get("icon", "package"),
        tags=data.get("tags", []),
        payload=data["payload"],
    )
    db.session.add(item)
    db.session.commit()
    return item.to_dict()
