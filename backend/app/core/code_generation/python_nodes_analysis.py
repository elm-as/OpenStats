"""
Modeles de reference, quand le bloc n'a pas ete execute dans l'application.

Le script ne connait alors ni le modele retenu ni ses reglages : il le dit.
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, py_cols, py_literal
from app.core.code_generation.python_nodes_prep import columns_helper, target_helper

PANDAS = "import pandas as pd"
SM = "import statsmodels.api as sm"
NOTE = "bloc pas encore exécuté : le script utilise un modèle de référence, pas celui que l'application choisira"
AVERTISSEMENT = "print(\"ATTENTION : exécutez ce bloc dans l'application avant d'exporter, pour obtenir le même modèle.\")"


def emit_regression(params: dict[str, Any]) -> CodeBlock:
    target = target_helper(params)
    if not target:
        return CodeBlock(
            body=["# Regression : aucune variable cible configuree."],
            note="cible manquante",
        )
    features = columns_helper(params, "features", "columns")
    selection = (
        f"df[{py_cols(features)}]"
        if features
        else f"df.select_dtypes(include='number').drop(columns=[{py_literal(target)}], errors='ignore')"
    )
    return CodeBlock(
        imports=[
            PANDAS,
            SM,
            "from sklearn.model_selection import cross_val_score",
            "from sklearn.ensemble import RandomForestRegressor",
        ],
        body=[
            f"# Regression sur {target}",
            AVERTISSEMENT,
            f"_frame = pd.concat([{selection}, df[[{py_literal(target)}]]], axis=1).dropna()",
            f"_y = _frame[{py_literal(target)}]",
            f"_X = _frame.drop(columns=[{py_literal(target)}])",
            "_ols = sm.OLS(_y, sm.add_constant(_X)).fit()",
            "print(_ols.summary())",
            "_rf = RandomForestRegressor(n_estimators=200, random_state=0)",
            (
                "print('R2 validation croisee :',"
                " cross_val_score(_rf, _X, _y, cv=5, scoring='r2').mean().round(4))"
            ),
        ],
        note=NOTE,
    )


def emit_classification(params: dict[str, Any]) -> CodeBlock:
    target = target_helper(params)
    if not target:
        return CodeBlock(
            body=["# Classification : aucune variable cible configuree."],
            note="cible manquante",
        )
    features = columns_helper(params, "features", "columns")
    selection = (
        f"df[{py_cols(features)}]"
        if features
        else f"df.select_dtypes(include='number').drop(columns=[{py_literal(target)}], errors='ignore')"
    )
    return CodeBlock(
        imports=[
            PANDAS,
            "from sklearn.ensemble import RandomForestClassifier",
            "from sklearn.model_selection import train_test_split",
            "from sklearn.metrics import classification_report, roc_auc_score",
        ],
        body=[
            f"# Classification de {target}",
            AVERTISSEMENT,
            f"_frame = pd.concat([{selection}, df[[{py_literal(target)}]]], axis=1).dropna()",
            f"_y = _frame[{py_literal(target)}].astype('category').cat.codes",
            f"_X = _frame.drop(columns=[{py_literal(target)}])",
            (
                "_Xtr, _Xte, _ytr, _yte = train_test_split(_X, _y, test_size=0.25,"
                " random_state=0, stratify=_y)"
            ),
            "_clf = RandomForestClassifier(n_estimators=200, random_state=0).fit(_Xtr, _ytr)",
            "print(classification_report(_yte, _clf.predict(_Xte)))",
            "if _y.nunique() == 2:",
            (
                "    print('AUC :',"
                " round(roc_auc_score(_yte, _clf.predict_proba(_Xte)[:, 1]), 4))"
            ),
        ],
        note=NOTE,
    )
