"""Comparateur de protocoles et corrections apprises dans chaque pli."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from app.core.protocols import FoldCorrections, compare_protocols, group_column, time_column


def test_fold_corrections_reproduce_training_and_clip_beyond():
    rng = np.random.default_rng(0)
    X = pd.DataFrame({"a": rng.exponential(10, 800), "b": rng.normal(5, 2, 800)})
    X.loc[:30, "b"] = np.nan
    steps = [{"action": "impute", "columns": ["b"], "params": {"strategy": "median"}},
             {"action": "winsorize", "columns": ["a"], "params": {}},
             {"action": "standardize", "columns": ["b"]}]
    fitted = FoldCorrections(steps).fit(X)
    train = fitted.transform(X)
    assert train["b"].isna().sum() == 0
    assert abs(train["b"].mean()) < 1e-9
    beyond = fitted.transform(pd.DataFrame({"a": [1e6], "b": [np.nan]}))
    assert beyond["a"].iloc[0] == train["a"].max()


def test_imputation_learns_only_from_the_training_rows():
    train = pd.DataFrame({"x": [1.0, 2.0, 3.0, np.nan]})
    test = pd.DataFrame({"x": [np.nan]})
    fitted = FoldCorrections([{"action": "impute", "columns": ["x"], "params": {}}]).fit(train)
    assert fitted.transform(test)["x"].iloc[0] == 2.0


def _panel(seed=0):
    """40 agences suivies sur 24 mois : un effet agence fort, que l'aléatoire apprend par cœur."""
    rng = np.random.default_rng(seed)
    rows = [(a, m) for a in range(40) for m in range(24)]
    df = pd.DataFrame(rows, columns=["agence_id", "mois"])
    effect = rng.normal(0, 3, 40)
    df["x"] = rng.normal(size=len(df))
    df["profil_agence"] = effect[df["agence_id"]] + rng.normal(0, 0.1, len(df))
    df["y"] = df["x"] + effect[df["agence_id"]] + rng.normal(0, 1, len(df))
    return df


def test_group_and_time_columns_are_found():
    df = _panel()
    df["region"] = df["agence_id"] % 4
    df["date"] = pd.date_range("2020-01-01", periods=24, freq="MS").strftime("%Y-%m-%d").tolist() * 40
    assert group_column(df, "y") == "agence_id"
    assert time_column(df, "y") == "date"


def test_grouped_protocol_reveals_optimism():
    df = _panel()
    X, y = df[["x", "agence_id"]], df["y"]
    from sklearn.ensemble import RandomForestRegressor
    result = compare_protocols(lambda: RandomForestRegressor(50, random_state=0), X, y, {
        "problem": "regression", "scoring": "r2", "metric": "R²",
        "groups": df["agence_id"], "group_name": "agence_id", "order": None, "order_name": None})
    scores = {p["key"]: p.get("score") for p in result["protocols"]}
    assert scores["aleatoire"] > scores["groupe"] + 0.1
    assert result["verdict"].startswith("La validation aléatoire est optimiste")


def test_without_structure_random_is_kept_and_said():
    rng = np.random.default_rng(1)
    X = pd.DataFrame({"x": rng.normal(size=300)})
    y = 2 * X["x"] + rng.normal(size=300)
    result = compare_protocols(LinearRegression, X, y, {
        "problem": "regression", "scoring": "r2", "metric": "R²",
        "groups": None, "group_name": None, "order": None, "order_name": None})
    assert [p["applicable"] for p in result["protocols"]] == [True, False, False]
    assert "la validation aléatoire convient" in result["verdict"]


def test_classification_diagnostics_judge_on_auc_when_a_class_dominates():
    from app.core.modeling_baselines import classification_diagnostics

    data = {"y_test": pd.Series([0] * 90 + [1] * 10), "y_train": pd.Series([0] * 360 + [1] * 40)}
    baselines = [{"metrics": {"accuracy": 0.9}}]
    useful = [{"model_name": "Forêt", "metrics": {"accuracy": 0.88, "auc_roc": 0.81}}]
    blind = [{"model_name": "Forêt", "metrics": {"accuracy": 0.9, "auc_roc": 0.5}}]
    ok = classification_diagnostics(data, useful, baselines)
    assert ok["quality_flag"] == "ok" and "juger sur l'AUC" in ok["message"]
    assert classification_diagnostics(data, blind, baselines)["quality_flag"] == "critical"
