"""CSV français (Excel) : séparateur, virgules décimales, encodage, scripts exportés."""

from __future__ import annotations

import io
import subprocess

import pandas as pd
import pytest

from app.core.code_generation.python_script import generate_python_script
from app.core.code_generation.r_script import generate_r_script
from app.core.ingestion import ingest_file
from app.core.lecture_csv import CSVAdapter

NOTES = ("élève;maths;physique;moyenne\n" + "Zoé;10,9;12,5;11,7\nHélène;8,25;14;11,125\n" * 40)
BOURSES = "élève;bourse\n" + "Zoé;1 250 000\nHélène;75 500\n" * 40


def _lire(texte: str | bytes, encodage: str = "utf-8") -> pd.DataFrame:
    return CSVAdapter().read(io.BytesIO(texte if isinstance(texte, bytes) else texte.encode(encodage)))


@pytest.mark.parametrize("encodage", ["utf-8", "utf-8-sig", "utf-16", "cp1252"])
def test_fichier_excel_francais(encodage):
    df = _lire(NOTES, encodage)
    assert list(df.columns) == ["élève", "maths", "physique", "moyenne"]
    assert df.shape == (80, 4)
    assert df["élève"].iloc[1] == "Hélène"
    assert df["maths"].tolist()[:2] == [10.9, 8.25]
    assert df["physique"].tolist()[:2] == [12.5, 14.0]


def test_uniquement_des_decimales():
    """Il y a plus de virgules que de points-virgules : le séparateur reste « ; »."""
    df = _lire("maths;physique;svt;moyenne\n" + "10,9;12,5;8,25;10,55\n" * 50)
    assert df.shape == (50, 4)
    assert df.iloc[0].tolist() == [10.9, 12.5, 8.25, 10.55]


def test_une_seule_colonne_a_virgule():
    df = _lire("note\n10,9\n12,5\n")
    assert df["note"].tolist() == [10.9, 12.5]


def test_milliers_signes_et_cases_vides():
    df = _lire("a;b\n1 250,50;x\n-3,5;y\n;z\n12\u00a0000;t\n", "cp1252")
    assert df["a"].tolist()[:2] == [1250.5, -3.5]
    assert pd.isna(df["a"].iloc[2]) and df["a"].iloc[3] == 12000


@pytest.mark.parametrize("espace", [" ", "\u00a0", "\u202f"])
def test_montants_avec_milliers_espaces(espace):
    """« 1 250 000 » : un montant en FCFA, sans aucune virgule dans la colonne."""
    df = _lire(f"nom;salaire\nAwa;1{espace}250{espace}000\nKoffi;850{espace}000\nYao;950\nMarie;\n")
    assert df["salaire"].tolist()[:3] == [1250000, 850000, 950]
    assert pd.isna(df["salaire"].iloc[3])
    assert df.attrs["lecture_csv"]["colonnes_virgule"] == ["salaire"]


@pytest.mark.parametrize("nom", ["Téléphone", "tel_parent", "N° client", "Code postal", "matricule", "ID"])
def test_les_numeros_restent_du_texte(nom):
    assert _lire(f"{nom};x\n225 070 809;a\n225 010 203;b\n")[nom].tolist() == ["225 070 809", "225 010 203"]


def test_un_zero_en_tete_reste_du_texte():
    assert _lire("joindre;x\n01 234 567;a\n12 345 678;b\n")["joindre"].tolist() == ["01 234 567", "12 345 678"]


@pytest.mark.parametrize("nom", ["montant", "nombre_enfants", "cout_total", "Prix (FCFA)", "population", "n"])
def test_les_quantites_ne_sont_pas_prises_pour_des_numeros(nom):
    assert _lire(f"{nom};x\n1 250 000;a\n75 500;b\n")[nom].tolist() == [1250000, 75500]


def test_accent_loin_dans_le_fichier():
    """L'encodage se décide sur tout le fichier, pas sur son début."""
    texte = "nom;ville\n" + "Ali;Abidjan\n" * 12000 + "Zoé;Bouaké\n"
    for encodage in ("utf-8", "cp1252"):
        assert _lire(texte, encodage).iloc[-1].tolist() == ["Zoé", "Bouaké"]


def test_fichier_anglais_inchange():
    df = _lire('nom,note,ville\nZoé,10.9,"Abidjan, Cocody"\nAli,12.5,Man\n')
    assert df["note"].tolist() == [10.9, 12.5]
    assert df["ville"].iloc[0] == "Abidjan, Cocody"
    assert df.attrs["lecture_csv"] == {"separateur": ",", "encodage": "utf-8", "colonnes_virgule": []}


def test_milliers_anglais_jamais_pris_pour_des_decimales():
    assert _lire('pays,hab\na,"1,234"\nb,"5,678"\n')["hab"].tolist() == ["1,234", "5,678"]
    # Des décimales à point ailleurs : la virgule de « 1,234 » n'est pas décimale.
    assert _lire("x;hab\n1.5;1,234\n2.5;5,678\n")["hab"].tolist() == ["1,234", "5,678"]


def test_texte_avec_virgules_reste_du_texte():
    df = _lire("id;choix\n1;12,5\n2;abs\n3;a, b\n")
    assert df["choix"].tolist() == ["12,5", "abs", "a, b"]


@pytest.mark.parametrize("sep", [",", "\t", "|"])
def test_autres_separateurs(sep):
    df = _lire(f"a{sep}b{sep}c\n" + f"1{sep}2.5{sep}x;y\n" * 10)
    assert df.shape == (10, 3) and df["b"].iloc[0] == 2.5


@pytest.fixture(params=[NOTES, BOURSES], ids=["virgules", "milliers"])
def fichier(tmp_path, request):
    chemin = tmp_path / "notes.csv"
    chemin.write_bytes(request.param.encode("cp1252"))
    return chemin


def test_le_script_python_relit_les_memes_donnees(fichier, monkeypatch):
    app = ingest_file(str(fichier))
    code = generate_python_script([{"id": "d", "type": "dataset", "data": {}}], [], "notes.csv",
                                  lecture=app.attrs["lecture_csv"]).code
    monkeypatch.chdir(fichier.parent)
    espace: dict = {}
    exec(compile(code, "script.py", "exec"), espace)
    pd.testing.assert_frame_equal(espace["df"], app, check_dtype=False)


def test_le_script_r_relit_les_memes_donnees(fichier):
    from tests.core.test_script_reproductible import _rscript

    rscript = _rscript()
    if not rscript:
        pytest.skip("R n'est pas installé")
    app = ingest_file(str(fichier))
    code = generate_r_script([{"id": "d", "type": "dataset", "data": {}}], [], "notes.csv",
                             lecture=app.attrs["lecture_csv"]).code
    code += '\nreadr::write_csv(df, "sortie.csv")\n'
    (fichier.parent / "script.R").write_text(code, encoding="utf-8")
    sortie = subprocess.run([rscript, "--encoding=UTF-8", "script.R"], cwd=fichier.parent,
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if "there is no package" in sortie.stderr or "aucun package" in sortie.stderr:
        pytest.skip("paquets R absents")
    assert sortie.returncode == 0, sortie.stderr[-2000:]
    relu = pd.read_csv(fichier.parent / "sortie.csv")
    pd.testing.assert_frame_equal(relu, app, check_dtype=False)
