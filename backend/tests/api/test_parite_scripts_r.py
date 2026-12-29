"""Le script R téléchargé redonne les chiffres de l'application.

Tous les blocs d'un jeu sont réunis dans un seul script : R ne démarre que
trois fois. Les différences connues (hasard, bibliothèques propres à Python)
sont annoncées par le script lui-même et ne sont pas comparées ici.
"""

from __future__ import annotations

import json
import re
import subprocess

import pytest

from tests.api.test_parite_scripts import C, CAUSAL, ENTETES, P, T, jeu  # noqa: F401
from tests.core.test_script_reproductible import _rscript

# (bloc, réglages, clé dans RESULTATS, nombre minimal de chiffres comparés)
CAS = {
    C: [
        ("descriptiveNumeric", {}, "descriptives", 40), ("correlation", {}, "correlation", 50), ("vif", {}, "vif", 5),
        ("testCompareMeans", {"groupCol": "churn", "valueCol": "revenu_annuel"}, "testCompareMeans", 3),
        ("testCorrelation", {"col1": "age", "col2": "revenu_annuel"}, "testCorrelation", 2),
        ("testIndependence", {"col1": "segment", "col2": "region"}, "testIndependence", 5),
        ("testNormality", {}, "testNormality", 10),
        ("testAnova", {"groupCol": "segment", "valueCol": "revenu_annuel"}, "testAnova", 5),
        ("powerAnalysis", {}, "powerAnalysis", 6),
        ("equivalenceTest", {"groupCol": "churn", "valueCol": "revenu_annuel"}, "equivalenceTest", 6),
        ("countModel", {"targetCol": "nb_produits_detenus"}, "countModel", 15),
        ("regressionDiagnostics", {"targetCol": "revenu_annuel"}, "regressionDiagnostics", 7),
        ("quantileRegression", {"targetCol": "revenu_annuel"}, "quantileRegression", 20),
        ("pca", {}, "pca", 5), ("ca", {"rowCol": "segment", "colCol": "region"}, "ca", 4), ("mca", {}, "mca", 5),
        ("hierarchicalClustering", {}, "hierarchicalClustering", 1),
        ("survival", {"durationCol": "duree_relation_observee", "eventCol": "churn", "groupCol": "groupe_pilote",
                      "covariates": "age"}, "survival", 6),
        ("causal", {**CAUSAL, "method": "did"}, "causal", 5),
    ],
    P: [("panel", {}, "panel", 12)],
    T: [
        ("tsDecomposition", {"dateCol": "date", "valueCol": "ventes_quotidiennes"}, "tsDecomposition", 3),
        ("chowTest", {"targetCol": "ventes_quotidiennes", "dateCol": "date", "featureCols": "trafic_web"}, "chowTest", 2),
    ],
}


def comparer(r, app, chemin="") -> tuple[int, list[str]]:
    """(chiffres comparés, écarts) entre un résultat R et celui de l'application."""
    if isinstance(r, dict) and isinstance(app, dict):
        paires = [(r[k], app[k], f"{chemin}.{k}") for k in r if k in app]
    elif isinstance(r, list) and isinstance(app, list):
        cle = next((k for k in ("variable", "column") if app and isinstance(app[0], dict) and k in app[0]), None)
        if cle:
            par_nom = {_sans_ponctuation(e[cle]): e for e in app}
            paires = [(e, par_nom[_sans_ponctuation(e[cle])], f"{chemin}.{e[cle]}") for e in r
                      if _sans_ponctuation(e[cle]) in par_nom]
        else:
            paires = [(a, b, f"{chemin}[{i}]") for i, (a, b) in enumerate(zip(r, app))]
    elif isinstance(r, (int, float)) and isinstance(app, (int, float)):
        # L'application arrondit ses résultats, de 2 à 6 décimales selon le bloc.
        return 1, [] if abs(r - app) <= max(5e-3 * abs(app), 6e-4) else [f"{chemin} : R {r} contre {app}"]
    else:
        return 0, []
    total, tous = 0, []
    for a, b, ou in paires:
        n, e = comparer(a, b, ou)
        total, tous = total + n, tous + e
    return total, tous


def _sans_ponctuation(nom) -> str:
    """`segment_Premium` (pandas) et `segmentPremium` (R) désignent la même indicatrice."""
    return re.sub(r"\W|_", "", str(nom)).lower()


def test_le_script_r_rejoue_un_modele_sur_un_decoupage_annonce(client, jeu, tmp_path):  # noqa: F811
    rscript = _rscript()
    if not rscript:
        pytest.skip("R n'est pas installé")
    from app.core.code_generation.r_script import generate_r_script
    _, nom = jeu(C)
    app = {"target": "churn", "task_type": "classification", "features": ["age", "segment", "revenu_annuel"],
           "train_size": 500, "classe": "LogisticRegression", "model_name": "Régression logistique", "params": {}}
    regression = {**app, "target": "revenu_annuel", "task_type": "regression", "features": ["age", "segment"], "classe": "Ridge"}
    script = generate_r_script([{"id": "a", "type": "classification", "data": {"_app": app}},
                                {"id": "b", "type": "regression", "data": {"_app": regression}}], [], nom)
    assert len(script.notes) == 2
    (tmp_path / "m.R").write_text(script.code, encoding="utf-8")
    sortie = subprocess.run([rscript, "m.R"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if "there is no package called" in sortie.stderr:
        pytest.skip(sortie.stderr[-200:])
    assert sortie.returncode == 0, sortie.stderr[-2000:]
    assert "exactitude" in sortie.stdout and "R2" in sortie.stdout


@pytest.mark.parametrize("cle", list(CAS))
def test_le_script_r_redonne_les_chiffres(client, jeu, tmp_path, cle):  # noqa: F811
    rscript = _rscript()
    if not rscript:
        pytest.skip("R n'est pas installé")
    jeu_id, nom = jeu(cle)
    noeuds = [{"id": "s", "type": "dataset", "data": {"file": jeu_id}}]
    noeuds += [{"id": f"n{i}", "type": t, "data": d} for i, (t, d, _, _) in enumerate(CAS[cle])]
    graphe = {"nodes": noeuds, "edges": [{"id": f"e{i}", "source": "s", "target": f"n{i}"} for i in range(len(CAS[cle]))]}
    resultats = client.post("/api/v1/canvas/run_pipeline", headers=ENTETES, json=graphe).get_json()["results"]
    export = client.post("/api/v1/canvas/export_code", headers=ENTETES, json={
        **graphe, "dataset_name": "Mon étude renommée", "dataset_id": jeu_id, "language": "r", "results": resultats}).get_json()
    assert not export["unsupported_nodes"]
    code = export["code"] + '\njsonlite::write_json(RESULTATS, "r.json", auto_unbox = TRUE, digits = NA)\n'
    (tmp_path / "script.R").write_text(code, encoding="utf-8")
    sortie = subprocess.run([rscript, "script.R"], cwd=tmp_path, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if "there is no package called" in sortie.stderr:
        pytest.skip(sortie.stderr[-200:])
    assert sortie.returncode == 0, sortie.stderr[-2500:]
    obtenus = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))
    problemes = []
    for i, (nature, _, cle_r, minimum) in enumerate(CAS[cle]):
        attendu = resultats[f"n{i}"].get("result") or resultats[f"n{i}"]
        n, e = comparer(obtenus[cle_r], attendu)
        problemes += [f"{nature}{x}" for x in e[:4]]
        if n < minimum:
            problemes.append(f"{nature} : {n} chiffres comparés seulement, {minimum} attendus")
    assert not problemes, "\n".join(problemes)
