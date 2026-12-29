"""Le script Python téléchargé redonne les chiffres du bloc, un par un.

Chaque bloc est exécuté dans l'application, son script est exporté puis lancé
sur le fichier d'origine, et les deux résultats sont comparés en entier.
"""

from __future__ import annotations

import ast
import builtins
import io
import json
import math
from pathlib import Path

import pandas as pd
import pytest

from app.api.v1.canvas.nodes import NODE_EXECUTORS
from app.api.v1.canvas.nodes._shared import _sanitize
from app.core.code_generation.python_nodes_moteur import EXECUTEURS

EXEMPLES = Path(__file__).resolve().parents[2] / "app" / "exemples"
FICHIERS = {"clients": ("clients_banque.csv", 700), "panel": ("agences_panel.csv", 2000),
            "series": ("ventes_quotidiennes.csv", 240)}
ENTETES = {"X-Client-Id": "parite02"}
# Durées et identifiants : propres à chaque exécution.
VARIABLES = {"elapsed_sec", "duration_ms", "dataset_id", "id", "computed_at"}

C, P, T = "clients", "panel", "series"
CAUSAL = {"outcomeCol": "valeur_client", "treatmentCol": "groupe_pilote", "timeCol": "periode_post",
          "instrumentCol": "distance_agence_km", "covariates": "age,revenu_annuel"}
CAS = [
    (C, "cleaning", {}), (C, "transform", {"mode": "manual", "actions": "log,standardize", "columns": "revenu_annuel,age"}),
    (C, "transform", {}), (C, "computeVariable", {"newColumn": "double", "formula": "revenu_annuel*2"}),
    (C, "descriptiveNumeric", {}), (C, "descriptiveCategorical", {}), (C, "bootstrap", {"column": "age"}),
    (C, "outliers", {}), (C, "correlation", {}), (C, "correlation", {"method": "spearman"}), (C, "vif", {}),
    (C, "testCompareMeans", {"groupCol": "churn", "valueCol": "revenu_annuel"}), (C, "testCompareMeans", {}),
    (C, "testCorrelation", {"col1": "age", "col2": "revenu_annuel"}),
    (C, "testIndependence", {"col1": "segment", "col2": "region"}),
    (T, "testStationarity", {"col": "ventes_quotidiennes"}), (C, "testNormality", {}),
    (C, "testAnova", {"groupCol": "segment", "valueCol": "revenu_annuel"}),
    (C, "pca", {}), (C, "pca", {"nComponents": "3"}), (C, "ca", {"rowCol": "segment", "colCol": "region"}), (C, "mca", {}),
    (C, "clustering", {}), (C, "clustering", {"method": "dbscan"}), (C, "clustering", {"method": "gmm"}),
    (C, "hierarchicalClustering", {}), (C, "countModel", {"targetCol": "nb_produits_detenus"}),
    (C, "regressionDiagnostics", {"targetCol": "revenu_annuel"}), (C, "powerAnalysis", {}),
    (C, "quantileRegression", {"targetCol": "revenu_annuel"}),
    (C, "equivalenceTest", {"groupCol": "churn", "valueCol": "revenu_annuel"}), (P, "panel", {}),
    (C, "explainability", {"targetCol": "churn"}),
    (C, "survival", {"durationCol": "duree_relation_observee", "eventCol": "churn", "groupCol": "segment", "covariates": "age"}),
    *[(C, "causal", {**CAUSAL, "method": m}) for m in ("did", "psm", "iv2sls")],
    (C, "manifold", {}), (T, "garch", {"valueCol": "cours_actif"}),
    (T, "timeseries", {"dateCol": "date", "valueCol": "ventes_quotidiennes"}),
    (T, "multivariateTimeseries", {"dateCol": "date", "valueCols": "ventes_quotidiennes,trafic_web"}),
    (T, "granger", {"valueCols": "ventes_quotidiennes,trafic_web"}),
    (T, "cointegration", {"valueCols": "indice_prix_matiere,indice_prix_concurrent"}),
    (T, "tsDecomposition", {"dateCol": "date", "valueCol": "ventes_quotidiennes"}),
    (T, "chowTest", {"targetCol": "ventes_quotidiennes", "dateCol": "date", "featureCols": "trafic_web"}),
    (C, "visualization", {"chartType": "bar", "xCol": "segment", "yCol": "revenu_annuel"}), (C, "insights", {}),
]


@pytest.fixture
def jeu(client, tmp_path, monkeypatch):
    """Importe un extrait d'exemple et le garde sur disque, comme le fichier de l'utilisateur."""
    monkeypatch.setenv("MPLBACKEND", "Agg")
    monkeypatch.chdir(tmp_path)

    def importer(cle: str) -> tuple[str, str]:
        nom, lignes = FICHIERS[cle]
        pd.read_csv(EXEMPLES / nom, dtype=str).head(lignes).to_csv(nom, index=False)
        rep = client.post("/api/v1/datasets/upload", headers=ENTETES, content_type="multipart/form-data",
                          data={"file": (io.BytesIO(Path(nom).read_bytes()), nom)})
        assert rep.status_code in (200, 201), rep.get_json()
        return rep.get_json()["dataset_id"], nom
    return importer


def _graphe(jeu_id: str, *blocs: tuple[str, dict]) -> dict:
    noeuds = [{"id": "s", "type": "dataset", "data": {"file": jeu_id}}]
    aretes = []
    for i, (nature, reglages) in enumerate(blocs):
        aretes.append({"id": f"e{i}", "source": noeuds[-1]["id"], "target": f"n{i}"})
        noeuds.append({"id": f"n{i}", "type": nature, "data": reglages})
    return {"nodes": noeuds, "edges": aretes}


def _lancer(client, jeu_id: str, nom: str, *blocs: tuple[str, dict]) -> tuple[dict, dict]:
    """Résultats de l'application, et espace de noms du script exécuté."""
    return _executer(client, jeu_id, nom, _graphe(jeu_id, *blocs))


def _executer(client, jeu_id: str, nom: str, graphe: dict) -> tuple[dict, dict]:
    resultats = client.post("/api/v1/canvas/run_pipeline", headers=ENTETES, json=graphe).get_json()["results"]
    export = client.post("/api/v1/canvas/export_code", headers=ENTETES, json={
        **graphe, "dataset_name": "Mon étude renommée", "dataset_id": jeu_id, "language": "python", "results": resultats}).get_json()
    assert not export["unsupported_nodes"]
    assert nom in export["code"], "le script lit le fichier importé, pas le nom affiché"
    assert "import app" not in export["code"] and "from app" not in export["code"], "le script doit être autonome"
    assert not noms_inconnus(export["code"])
    espace: dict = {"__name__": "__main__"}
    exec(compile(export["code"], "script_analyse.py", "exec"), espace)
    return resultats, espace


def noms_inconnus(code: str) -> set[str]:
    """Noms lus dans le script mais définis nulle part : une dépendance oubliée."""
    arbre = ast.parse(code)
    lus = {n.id for n in ast.walk(arbre) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    definis = {n.id for n in ast.walk(arbre) if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load)}
    for n in ast.walk(arbre):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            definis.add(n.name)
        elif isinstance(n, ast.arg):
            definis.add(n.arg)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            definis |= {a.asname or a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ExceptHandler) and n.name:
            definis.add(n.name)
    return lus - definis - set(dir(builtins)) - {"__file__"}


def ecarts(attendu, obtenu, chemin="") -> list[str]:
    """Différences entre deux résultats, chiffre par chiffre."""
    if isinstance(attendu, dict) and isinstance(obtenu, dict):
        return [e for k, v in attendu.items() if k not in VARIABLES
                for e in ecarts(v, obtenu.get(k, "ABSENT"), f"{chemin}.{k}")]
    if isinstance(attendu, list) and isinstance(obtenu, list):
        if len(attendu) != len(obtenu):
            return [f"{chemin} : {len(attendu)} éléments contre {len(obtenu)}"]
        return [e for i, (a, b) in enumerate(zip(attendu, obtenu)) for e in ecarts(a, b, f"{chemin}[{i}]")]
    if isinstance(attendu, (int, float)) and isinstance(obtenu, (int, float)):
        return [] if math.isclose(attendu, obtenu, rel_tol=1e-6, abs_tol=1e-6) else [f"{chemin} : {attendu} contre {obtenu}"]
    return [] if attendu == obtenu else [f"{chemin} : {str(attendu)[:60]} contre {str(obtenu)[:60]}"]


def _comme_json(valeur):
    return json.loads(json.dumps(_sanitize(valeur), default=str))


def test_la_table_des_blocs_suit_l_application():
    for nature, (module, fonction) in EXECUTEURS.items():
        assert (NODE_EXECUTORS[nature].__module__, NODE_EXECUTORS[nature].__name__) == (module, fonction), nature


@pytest.mark.parametrize("cle, nature, reglages", CAS, ids=[f"{n}-{i}" for i, (_, n, _) in enumerate(CAS)])
def test_le_script_redonne_les_chiffres_du_bloc(client, jeu, cle, nature, reglages):
    jeu_id, nom = jeu(cle)
    resultats, espace = _lancer(client, jeu_id, nom, (nature, reglages))
    bloc = resultats["n0"]
    assert bloc["status"] == "success", bloc.get("error") or bloc.get("message")
    attendu = bloc["result"] if bloc.get("result") is not None else {
        k: v for k, v in bloc.items() if k not in ("status", "message", "label", "type")}
    obtenu = list(espace["RESULTATS"].values())[-1]
    assert not ecarts(_comme_json(attendu), _comme_json(obtenu))


@pytest.mark.parametrize("nature, cible", [("regression", "revenu_annuel"), ("classification", "churn"), ("classification", "segment")])
def test_le_script_reconstruit_le_modele_retenu(client, jeu, nature, cible):
    jeu_id, nom = jeu(C)
    resultats, espace = _lancer(client, jeu_id, nom, (nature, {"targetCol": cible}),
                                ("simulation", {"simulationType": "tornado", "targetCol": cible}))
    gagnant = resultats["n0"]["result"]["ranking"][0]
    assert not ecarts(_comme_json(gagnant["metrics"]), _comme_json(espace["RESULTATS"]["modele"]))
    simulation = {k: v for k, v in resultats["n1"]["result"].items() if k != "simulated_model"}
    assert not ecarts(_comme_json(simulation), _comme_json(espace["RESULTATS"]["simulation"]))


def test_une_branche_avant_le_nettoyage_garde_les_donnees_d_origine(client, jeu):
    jeu_id, nom = jeu(C)
    graphe = _graphe(jeu_id, ("cleaning", {}), ("correlation", {}))
    graphe["nodes"].append({"id": "brut", "type": "correlation", "data": {}})
    graphe["edges"].append({"id": "eb", "source": "s", "target": "brut"})
    resultats, espace = _executer(client, jeu_id, nom, graphe)
    obtenus = [v for k, v in espace["RESULTATS"].items() if k.startswith("correlation")]
    attendus = [resultats["n1"]["result"], resultats["brut"]["result"]]
    assert ecarts(_comme_json(attendus[0]), _comme_json(attendus[1])), "les deux branches doivent différer"
    for attendu in attendus:
        assert any(not ecarts(_comme_json(attendu), _comme_json(o)) for o in obtenus)


@pytest.mark.parametrize("action, effet", [
    ("drop_high_missing", "vide"), ("drop_near_constant", "constante"), ("iqr_clipping", None), ("winsorize_1_99", None)])
def test_chaque_option_du_nettoyage_fait_ce_qu_elle_annonce(action, effet):
    from app.api.v1.canvas.nodes.preparation import _build_cleaning_pipeline_from_actions
    from app.core.cleaning import run_cleaning_pipeline
    df = pd.DataFrame({"vide": [None] * 70 + [float(i) for i in range(30)], "constante": [1] * 99 + [2],
                       "x": [float(i % 40) for i in range(99)] + [9999.0]})
    propre, _ = run_cleaning_pipeline(df, _build_cleaning_pipeline_from_actions([action]))
    assert set(df.columns) - set(propre.columns) == ({effet} if effet else set())
    assert bool(propre["x"].max() < 100) == (effet is None)
