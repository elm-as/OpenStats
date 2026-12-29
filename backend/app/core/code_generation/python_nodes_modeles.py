"""
Modèles supervisés : le script reconstruit le modèle retenu par l'application.

Il ne refait pas la compétition entre algorithmes. Il reprend le gagnant, ses
réglages et le même découpage, puis recalcule ses scores sur le jeu de test.
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, py_literal

PANDAS = "import pandas as pd"
_PREPARATION = "app.core.modeling_preparation"
_MESURES = "app.core.modeling_metrics"


def _plafond(app: dict[str, Any]) -> int:
    """Taille d'entraînement au-delà de laquelle l'application tire un échantillon."""
    cle = app.get("model_key")
    if cle in ("svr", "svm"):
        return 2500
    if cle == "knn":
        return 5000
    if cle in ("random_forest", "gradient_boosting", "adaboost", "xgboost", "lightgbm") and app.get("competitive"):
        return 20000
    return 10000 if cle == "polynomial_regression" else 50000


def _echantillon(app: dict[str, Any], classification: bool) -> list[str]:
    plafond = _plafond(app)
    if app.get("train_size", 0) <= plafond:
        return []
    tirage = [f"_idx = np.random.RandomState(42).choice(len(X), {plafond}, replace=False)"]
    if classification:
        tirage = [f"_idx, _ = train_test_split(np.arange(len(X)), train_size={plafond}, stratify=y, random_state=42)"]
    return [f"# Au-delà de {plafond} lignes, l'application entraîne ce modèle sur un échantillon", *tirage,
            "X, y = X.iloc[_idx], y.iloc[_idx]"]


def _etapes_modele(app: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Lignes qui construisent `modele`, et leurs imports."""
    if app.get("model_key") == "polynomial_regression":
        degre = int((app.get("params") or {}).get("degree") or 2)
        return ["modele = Pipeline([('preprocessor', @_build_preprocessor@(X, needs_scaling=True)),",
                f"                   ('poly', PolynomialFeatures(degree={degre}, include_bias=False)),",
                "                   ('reg', Ridge(alpha=1.0))])"], [
            "from sklearn.linear_model import Ridge", "from sklearn.preprocessing import PolynomialFeatures"]
    reglages = ", ".join(f"{k}={v!r}" for k, v in sorted((app.get("params") or {}).items()))
    return [
        f"estimateur = {app['classe']}()",
        "if 'random_state' in estimateur.get_params():",
        "    estimateur.set_params(random_state=42)",
        *([f"estimateur.set_params({reglages})"] if reglages else []),
        f"modele = Pipeline([('preprocessor', @_build_preprocessor@(X, {bool(app.get('needs_scaling'))})), ('model', estimateur)])",
    ], [f"from {app['module']} import {app['classe']}"]


def emit_modele_retenu(app: dict[str, Any]) -> CodeBlock:
    """Rejoue le modèle gagnant de l'application."""
    classification = app["task_type"] == "classification"
    cible = py_literal(app["target"])
    temps = app.get("temporal_column")
    decoupage = f"split_strategy='time', temporal_col={py_literal(temps)}" if temps else "split_strategy='random'"
    exclues = list(app.get("exclues") or [])
    source = f"df.drop(columns={py_literal(exclues)}, errors='ignore')" if exclues else "df"
    construction, imports = _etapes_modele(app)
    corps = [
        f"# Modèle retenu par l'application : {app.get('model_name') or app.get('classe')}",
        *(["# Variables connues après l'événement prédit : écartées, comme dans l'application"] if exclues else []),
        f"donnees = @prepare_data@({source}, {cible}, test_size={app.get('test_size', 0.2)!r}, "
        f"{decoupage}, task_type={app['task_type']!r})",
        "X, y = donnees['X_train'], donnees['y_train']",
        *_echantillon(app, classification),
    ]
    if classification:
        corps += ["codes = LabelEncoder()", "y = pd.Series(codes.fit_transform(y), index=y.index)"]
    corps += [*construction, "modele.fit(X, y)"]
    mesures = "_classification_metrics" if classification else "_regression_metrics"
    if classification:
        corps += ["prediction = codes.inverse_transform(modele.predict(donnees['X_test']))",
                  "resultat = @_classification_metrics@(donnees['y_test'], prediction, modele, donnees['X_test'])"]
    else:
        corps += ["prediction = modele.predict(donnees['X_test'])",
                  "resultat = @_regression_metrics@(donnees['y_test'], prediction)"]
    corps += [
        "print(f\"Jeu de test : {len(donnees['y_test'])} lignes\")",
        "afficher(resultat); noter('modele', resultat)",
        "importances = @_get_feature_importance@(modele, donnees['feature_names'])",
        "print('Variables les plus utiles :'); print(pd.DataFrame(importances).head(15).to_string(index=False))",
        "noter('importances', importances)",
        f"MODELES[{cible}] = {{'best_model': modele, 'task_type': {app['task_type']!r}, 'target': {cible},",
        "    'data_split': {'features': donnees['feature_names']},",
        f"    'ranking': [{{'model_name': {py_literal(app.get('model_name'))}, 'metrics': resultat}}]}}",
    ]
    return CodeBlock(
        imports=[PANDAS, "import numpy as np", "from sklearn.pipeline import Pipeline",
                 *(["from sklearn.preprocessing import LabelEncoder", "from sklearn.model_selection import train_test_split"]
                   if classification else []), *imports],
        moteur=[(_PREPARATION, "prepare_data"), (_PREPARATION, "_build_preprocessor"),
                (_MESURES, mesures), (_MESURES, "_get_feature_importance")],
        body=corps,
    )


def emit_importances() -> CodeBlock:
    """Étape « explicabilité » d'Auto : l'importance des variables du modèle retenu."""
    return CodeBlock(
        imports=[PANDAS],
        body=["if 'importances' in RESULTATS:",
              "    print(pd.DataFrame(RESULTATS['importances']).to_string(index=False))",
              "else:",
              "    print(\"Aucun modèle avant cette étape : relancez l'analyse puis exportez le script.\")"],
        moteur=[(_MESURES, "_get_feature_importance")],
    )
