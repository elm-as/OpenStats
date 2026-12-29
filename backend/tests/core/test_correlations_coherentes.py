"""Une corrélation a un seul chiffre, quel que soit l'écran qui la calcule."""

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from app.core.analysis import compute_correlation_matrix
from app.core.auto_pipeline import build_recipe, detect_dataset_profile, execute_recipe
from app.core.pipeline.stages.stage_diagnostics import stage_bivariate


@pytest.fixture
def fichier_sale():
    """Valeurs manquantes et doublons : le nettoyage d'Auto se déclenche."""
    rng = np.random.default_rng(3)
    age = rng.normal(40, 10, 400)
    df = pd.DataFrame({
        "age": age,
        "revenu": age * 60 + rng.normal(0, 700, 400),
        "depense": rng.gamma(2, 50, 400),
        "actif": rng.integers(0, 2, 400),
    })
    for col in ("age", "revenu"):
        df.loc[rng.choice(400, 60, replace=False), col] = np.nan
    return pd.concat([df, df.iloc[:20]], ignore_index=True)


def test_standard_donne_les_memes_correlations_que_les_autres_ecrans(fichier_sale):
    attendu = compute_correlation_matrix(fichier_sale)["matrix"]
    recette = build_recipe(detect_dataset_profile(fichier_sale, user_hint_target="depense"), target="depense", df=fichier_sale)
    nettoyage = next(s for s in recette.steps if s.operation == "clean")
    assert "impute_missing" in nettoyage.params["actions"], "le cas doit déclencher l'imputation"
    recette.steps = [s for s in recette.steps if s.operation in ("clean", "correlation")]
    etapes = execute_recipe(fichier_sale, recette)["steps"].values()
    obtenu = next(e["result"] for e in etapes if e["operation"] == "correlation")
    assert obtenu["matrix"] == attendu


def test_rigoureux_garde_les_variables_binaires_et_les_memes_chiffres(fichier_sale):
    attendu = compute_correlation_matrix(fichier_sale)
    carte = stage_bivariate(fichier_sale, None).charts[0]
    assert carte["labels"] == attendu["columns"]
    assert "actif" in carte["labels"]
    i, j = carte["labels"].index("age"), carte["labels"].index("revenu")
    assert carte["matrix"][i][j] == attendu["matrix"]["revenu"]["age"]


def test_la_p_value_porte_sur_les_lignes_de_la_paire(fichier_sale):
    paire = fichier_sale[["age", "revenu"]].dropna()
    attendu = stats.pearsonr(paire["age"], paire["revenu"])
    trouve = next(p for p in compute_correlation_matrix(fichier_sale)["significant_pairs"]
                  if {p["var1"], p["var2"]} == {"age", "revenu"})
    assert trouve["coefficient"] == pytest.approx(attendu.statistic, abs=1e-4)
    assert trouve["p_value"] == pytest.approx(attendu.pvalue, abs=1e-6)
