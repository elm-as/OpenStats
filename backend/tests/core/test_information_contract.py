"""Contrat d'information : une variable connue après l'événement n'entre pas dans le modèle."""

import numpy as np
import pandas as pd

from app.core.information_contract import apply_contract, clean_declarations, suggest_after_event


def _churn(n=400, seed=0):
    rng = np.random.default_rng(seed)
    churn = rng.integers(0, 2, n)
    return pd.DataFrame({
        "revenu": rng.normal(30, 5, n),
        "periode_post": rng.integers(0, 2, n),
        "duree_relation_observee": rng.exponential(5, n),
        "jours_avant_depart": np.where(churn == 1, rng.uniform(0, 1, n), rng.uniform(2, 3, n)),
        "churn": churn,
    })


def test_suggestion_by_name_and_by_too_good_score():
    found = suggest_after_event(_churn(), "churn")
    assert set(found) == {"duree_relation_observee", "jours_avant_depart"}
    assert "AUC" in found["jours_avant_depart"]


def test_user_declaration_wins_over_suggestion():
    df = _churn()
    kept, excluded = apply_contract(df, "churn", {"duree_relation_observee": "avant", "revenu": "apres"})
    names = {e["column"]: e["source"] for e in excluded}
    assert names == {"revenu": "declaree", "jours_avant_depart": "suggeree"}
    assert "duree_relation_observee" in kept and "churn" in kept


def test_target_is_never_excluded_and_bad_declarations_are_dropped():
    df = _churn()
    _, excluded = apply_contract(df, "churn", {"churn": "apres"})
    assert "churn" not in {e["column"] for e in excluded}
    assert clean_declarations(list(df.columns), {"revenu": "apres", "x": "apres", "periode_post": "plus tard"}) == {"revenu": "apres"}
