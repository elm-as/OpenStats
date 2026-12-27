"""Montants écrits comme du texte : monnaie, milliers, cellules de texte dans Excel."""

from __future__ import annotations

import io
import subprocess

import pandas as pd
import pytest

from app.core.code_generation.python_script import generate_python_script
from app.core.code_generation.r_script import generate_r_script
from app.core.ingestion import ingest_file
from app.core.lecture_csv import CSVAdapter
from app.core.nombres_ecrits import convertir_colonnes
from app.core.profiling import profile_dataframe, with_current_units


def _csv(valeurs: list[str], nom: str = "salaire") -> pd.DataFrame:
    texte = f"nom;{nom}\n" + "".join(f"p{i};{v}\n" for i, v in enumerate(valeurs))
    return CSVAdapter().read(io.BytesIO(texte.encode("utf-8")))


def _excel(tmp_path, colonnes: dict, **options):
    chemin = tmp_path / "enquete.xlsx"
    pd.DataFrame(colonnes).to_excel(chemin, index=False, **options)
    return chemin


@pytest.mark.parametrize("valeurs, attendu", [
    (["1 250 000 FCFA", "75 500 FCFA", "950 FCFA"], [1250000, 75500, 950]),
    (["1\u202f250\u202f000\u00a0F CFA", "75 500 F.CFA", "950 cfa"], [1250000, 75500, 950]),
    (["25 000 F", "7 500F"], [25000, 7500]),
    (["XOF 25 000", "FCFA 7 500"], [25000, 7500]),
    (["1.250.000 FCFA", "75.500 FCFA", "950 FCFA"], [1250000, 75500, 950]),
    (["25.000 FCFA", "7.500 FCFA"], [25000, 7500]),
    (["25,000 FCFA", "7,500 FCFA"], [25000, 7500]),
    (["1 250,50 FCFA", "12,5 FCFA"], [1250.5, 12.5]),
    (["75 500 FCFA", "80 000", "-1 000 FCFA"], [75500, 80000, -1000]),
    (["12,50 €", "1 250 €"], [12.5, 1250]),
    (["12.50 €", "8.99 €"], [12.5, 8.99]),
    (["12,50 euros", "8 EUR"], [12.5, 8]),
    (["1.250.000", "75.500"], [1250000, 75500]),
    (["1,250,000", "75,500"], [1250000, 75500]),
    (["1.250,50", "12,30"], [1250.5, 12.3]),
])
def test_montants_reconnus(valeurs, attendu):
    assert _csv(valeurs)["salaire"].tolist() == attendu


@pytest.mark.parametrize("valeurs", [
    ["12,50 €", "7 500 FCFA"],             # deux monnaies : additionner n'a pas de sens
    ["25.000 FCFA", "12.50 FCFA"],         # millier ou décimale ?
    ["25,000 FCFA", "1 250 FCFA"],
    ["38 F", "25 F"],                      # degrés, femmes
    ["7 500 FCFA", "non payé"],
    ["7 500 FCFA/mois", "8 000 FCFA/mois"],
    ["5 000 - 10 000 FCFA", "10 000 - 25 000 FCFA"],
    ["12 kg", "14 kg"],
    ["FCFA", "FCFA"],
])
def test_dans_le_doute_la_colonne_reste_du_texte(valeurs):
    df = _csv(valeurs)
    assert df["salaire"].tolist() == valeurs
    assert df.attrs["lecture_csv"]["colonnes_virgule"] == []


def test_une_monnaie_prime_sur_le_nom_de_la_colonne():
    assert _csv(["1 250 FCFA", "75 500 FCFA"], "compte")["compte"].tolist() == [1250, 75500]


def test_la_monnaie_lue_devient_l_unite_de_la_colonne():
    df = _csv(["1 250 FCFA", "75 500 FCFA"])
    profil = with_current_units(profile_dataframe(df), df.attrs["lecture_csv"]["unites"])
    assert {e["nom_brut"]: e["unite_mesure"] for e in profil["dictionary"]} == {"nom": None, "salaire": "FCFA"}


def test_excel_nombres_ranges_comme_du_texte(tmp_path):
    df = ingest_file(str(_excel(tmp_path, {
        "prime": ["1 250 000", 75500, "950 FCFA", None],
        "age": ["25", "31", "40", "52"],
        "taux": ["12,5", 3.25, " ", "8,75"],
        "note": [12, " ", 15.5, 9],
    })))
    assert df["prime"].tolist()[:3] == [1250000, 75500, 950] and pd.isna(df["prime"].iloc[3])
    assert df["age"].tolist() == [25, 31, 40, 52] and pd.api.types.is_integer_dtype(df["age"])
    assert df["taux"].tolist()[:2] == [12.5, 3.25] and pd.isna(df["taux"].iloc[2])
    assert df["note"].tolist()[2:] == [15.5, 9]


def test_excel_les_numeros_et_les_textes_restent(tmp_path):
    colonnes = {
        "telephone": ["225 070 809", "225 010 203"],
        "joindre": ["01 234 567", "12 345 678"],
        "matricule": ["1 204", "1 205"],
        "carte": ["1234567890123456", " "],
        "habitants": ["1,234", "5,678"],
        "avis": ["12", "ne sait pas"],
        "actif": [True, "1 250"],
    }
    df = ingest_file(str(_excel(tmp_path, colonnes)))
    assert all(pd.api.types.is_object_dtype(df[nom]) for nom in colonnes)
    assert df["telephone"].tolist() == colonnes["telephone"]


def test_excel_sans_texte_a_convertir_reste_inchange(tmp_path):
    chemin = _excel(tmp_path, {"jour": pd.to_datetime(["2026-01-05", "2026-02-07"]), "n": [1, 2], "x": ["a", "b"]})
    df = ingest_file(str(chemin))
    pd.testing.assert_frame_equal(df, pd.read_excel(chemin))
    assert "lecture_csv" not in df.attrs


def test_point_des_milliers_refuse_si_excel_contient_des_decimales():
    df = pd.DataFrame({"prix": ["1.250.000", 850.5]})
    assert convertir_colonnes(df, classeur=True) == {"colonnes_virgule": []}


@pytest.fixture(params=["csv", "xlsx", "feuille"])
def fichier(tmp_path, request):
    """Même tableau en CSV, dans Excel, et sur la deuxième feuille d'un classeur."""
    colonnes = {
        "élève": ["Zoé", "Yao", "Awa"] * 20,
        "bourse": ["1 250 000 FCFA", "75 500 FCFA", "950 FCFA"] * 20,
        "loyer": ["25.000 F CFA", "150.000 F CFA", "90.000 F CFA"] * 20,
        "ventes": ["1,250,000", "75,500", "300"] * 20,
        "moyenne": ["12,5", "8,25", "14"] * 20,
    }
    if request.param == "csv":
        chemin = tmp_path / "enquete.csv"
        pd.DataFrame(colonnes).to_csv(chemin, sep=";", index=False, encoding="cp1252")
        return chemin, ingest_file(str(chemin))
    colonnes["prime"] = ["1 250 000", 100000, None] * 20
    if request.param == "xlsx":
        chemin = _excel(tmp_path, colonnes)
        return chemin, ingest_file(str(chemin))
    chemin = tmp_path / "enquete.xlsx"
    with pd.ExcelWriter(chemin) as classeur:
        pd.DataFrame({"note": ["à lire"]}).to_excel(classeur, sheet_name="Aide", index=False)
        pd.DataFrame(colonnes).to_excel(classeur, sheet_name="Réponses", index=False)
    return chemin, ingest_file(str(chemin), sheet_name="Réponses")


NOEUDS = [{"id": "d", "type": "dataset", "data": {}}]


def test_le_script_python_relit_les_memes_montants(fichier, monkeypatch):
    chemin, app = fichier
    assert app["loyer"].tolist()[:3] == [25000, 150000, 90000]
    code = generate_python_script(NOEUDS, [], chemin.name, lecture=app.attrs["lecture_csv"]).code
    monkeypatch.chdir(chemin.parent)
    espace: dict = {}
    exec(compile(code, "script.py", "exec"), espace)
    pd.testing.assert_frame_equal(espace["df"], app, check_dtype=False)


def test_le_script_r_relit_les_memes_montants(fichier):
    from tests.core.test_script_reproductible import _rscript

    rscript = _rscript()
    if not rscript:
        pytest.skip("R n'est pas installé")
    chemin, app = fichier
    code = generate_r_script(NOEUDS, [], chemin.name, lecture=app.attrs["lecture_csv"]).code
    code += '\nreadr::write_csv(df, "sortie.csv")\n'
    (chemin.parent / "script.R").write_text(code, encoding="utf-8")
    sortie = subprocess.run([rscript, "--encoding=UTF-8", "script.R"], cwd=chemin.parent,
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if "there is no package" in sortie.stderr or "aucun package" in sortie.stderr:
        pytest.skip("paquets R absents")
    assert sortie.returncode == 0, sortie.stderr[-2000:]
    pd.testing.assert_frame_equal(pd.read_csv(chemin.parent / "sortie.csv"), app, check_dtype=False)
