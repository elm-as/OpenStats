"""Le script reproductible d'une analyse automatique retrouve les chiffres de l'application.

On exécute l'analyse Auto sur un fichier annuel (avec des valeurs manquantes),
on génère le script Python avec les résultats, on le lance sur le même fichier,
puis on compare les chiffres clés étape par étape.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from app.core.auto_pipeline import build_recipe, detect_dataset_profile, execute_recipe
from app.core.code_generation.python_script import generate_python_script
from app.core.code_generation.reglages_execution import injecter_reglages
from tests.api.test_parite_scripts import _comme_json, ecarts, noms_inconnus


def _fichier_annuel() -> pd.DataFrame:
    rng = np.random.default_rng(7)
    n = 30
    annee = np.arange(1995, 1995 + n)
    prix = 2000 + np.cumsum(rng.normal(0, 150, n))
    precip = 1250 + rng.normal(0, 120, n)
    temp = 26 + rng.normal(0, 0.4, n)
    prix_prod = 0.4 * prix + rng.normal(0, 60, n)
    production = 1.2e6 + 25000 * np.arange(n) + 120 * prix + rng.normal(0, 60000, n)
    df = pd.DataFrame({
        "annee": annee, "production": production, "prix_cacao": prix,
        "precip_mm": precip, "temp_moyen": temp, "prix_prod": prix_prod,
    })
    df.loc[[6, 17], "production"] = np.nan
    return df


# Étape d'Auto -> nom du résultat dans le script.
ETAPES = {
    "descriptive": "descriptives", "correlation": "correlation", "vif": "vif", "pca": "pca",
    "timeseries_stationarity": "stationnarite", "timeseries_cointegration": "johansen",
    "timeseries": "serie", "timeseries_multivariate": "series_multivariees",
    "count_model": "comptage", "regression_diagnostics": "diagnostics", "panel": "panel",
}


def _fichier_clients() -> pd.DataFrame:
    exemple = Path(__file__).resolve().parents[2] / "app" / "exemples" / "clients_banque.csv"
    return pd.read_csv(exemple).head(500)


@pytest.fixture(scope="module", params=[("annuel", "production"), ("clients", "churn")], ids=lambda p: p[0])
def execution(request, tmp_path_factory):
    nom, cible = request.param
    dossier = tmp_path_factory.mktemp(nom)
    (_fichier_annuel if nom == "annuel" else _fichier_clients)().to_csv(dossier / "donnees.csv", index=False)
    df = pd.read_csv(dossier / "donnees.csv")
    profile = detect_dataset_profile(df, user_hint_target=cible)
    recipe = build_recipe(profile, target=cible, df=df)
    resultats = execute_recipe(df, recipe)["steps"]
    nodes = [{"id": f"node_{i}", "type": s.operation, "data": dict(s.params or {})}
             for i, s in enumerate(recipe.steps)]
    script = generate_python_script(injecter_reglages(nodes, resultats), [], "donnees.csv").code
    assert not noms_inconnus(script)
    espace: dict = {"__name__": "__main__"}
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("MPLBACKEND", "Agg")
        mp.chdir(dossier)
        exec(compile(script, "script_reproductible.py", "exec"), espace)
    par_op = {e.get("operation"): e.get("result") for e in resultats.values() if e.get("status") == "success"}
    return par_op, espace["RESULTATS"]


def test_chaque_etape_d_auto_redonne_le_resultat_complet(execution):
    """Tous les chiffres de chaque étape, pas seulement quelques-uns."""
    app, script = execution
    comparees = [op for op in ETAPES if app.get(op)]
    assert len(comparees) >= 3
    for op in comparees:
        assert not ecarts(_comme_json(app[op]), _comme_json(script[ETAPES[op]])), op
    assert "annee" not in (app.get("timeseries_stationarity") or {}), "la colonne de temps ne doit pas être testée"


def test_modele_identique(execution):
    app, script = execution
    modele = app.get("model")
    if not modele:
        pytest.skip("modélisation absente de la recette")
    attendu = (modele.get("best") or modele["ranking"][0])["metrics"]
    assert not ecarts(_comme_json(attendu), _comme_json(script["modele"]))


# --- Script R : mêmes choix, mêmes tests (ADF, Johansen, Granger) -------------

def _rscript() -> str | None:
    import glob
    import shutil
    trouve = shutil.which("Rscript")
    if trouve:
        return trouve
    candidats = sorted(glob.glob(r"C:\Program Files\R\R-*\bin\Rscript.exe"))
    return candidats[-1] if candidats else None


@pytest.fixture
def execution_r(tmp_path, monkeypatch):
    import json
    import re
    import subprocess
    from app.core.code_generation.r_script import generate_r_script

    rscript = _rscript()
    if not rscript:
        pytest.skip("R n'est pas installé")
    df = _fichier_annuel()
    df.to_csv(tmp_path / "donnees.csv", index=False)
    df = pd.read_csv(tmp_path / "donnees.csv")
    profile = detect_dataset_profile(df, user_hint_target="production")
    recipe = build_recipe(profile, target="production", df=df)
    resultats = execute_recipe(df, recipe)["steps"]
    nodes = [{"id": f"n{i}", "type": s.operation, "data": dict(s.params or {})}
             for i, s in enumerate(recipe.steps)]
    code = generate_r_script(injecter_reglages(nodes, resultats), [], "donnees.csv").code
    paquets = sorted(set(re.findall(r"library\(([\w.]+)\)", code)) | {"jsonlite"})
    manque = subprocess.run(
        [rscript, "-e", f"cat(setdiff(c({', '.join(repr(p) for p in paquets)}), "
                        "rownames(installed.packages())))"],
        capture_output=True, text=True).stdout.strip()
    if manque:
        pytest.skip(f"paquets R absents : {manque}")
    code += '\njsonlite::write_json(RESULTATS, "resultats.json", auto_unbox = TRUE, digits = NA)\n'
    (tmp_path / "script.R").write_text(code, encoding="utf-8")
    sortie = subprocess.run([rscript, "script.R"], cwd=tmp_path, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    assert sortie.returncode == 0, sortie.stderr[-2000:]
    par_op = {e.get("operation"): e.get("result") for e in resultats.values() if e.get("status") == "success"}
    return par_op, json.loads((tmp_path / "resultats.json").read_text(encoding="utf-8"))


def test_script_r_memes_tests_que_l_application(execution_r):
    app, r = execution_r
    for col, res in (app.get("timeseries_stationarity") or {}).items():
        assert r["stationnarite"][col]["adf_p"] == pytest.approx(res["adf"]["p_value"], abs=1e-5), col
        assert r["stationnarite"][col]["specification"] == res["adf"]["specification"], col
        assert r["stationnarite"][col]["kpss_p"] == pytest.approx(res["kpss"]["p_value"], abs=1e-4), col
    coint = app.get("timeseries_cointegration") or {}
    if "trace_tests" in coint:
        assert r["johansen"]["rang"] == coint["cointegration_rank"]
        assert r["johansen"]["trace"] == pytest.approx([t["statistic"] for t in coint["trace_tests"]], abs=1e-3)
    arima = ((app.get("timeseries") or {}).get("models") or {}).get("arima")
    if arima:
        assert r["arima"]["ordre"] == list(arima["order"])
    for d in ((app.get("timeseries_multivariate") or {}).get("granger_causality") or {}).get("details", []):
        assert r["granger"][f"{d['cause']}->{d['effect']}"] == pytest.approx(d["p_value"], abs=1e-5)
