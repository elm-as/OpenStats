"""Import des fichiers SPSS (.sav) et Stata (.dta)."""

from __future__ import annotations

import pandas as pd
import pytest

pyreadstat = pytest.importorskip("pyreadstat")

from app.core.ingestion import ingest_file, validate_file_magic

EXT = {"csv", "sav", "zsav", "dta"}


def _df():
    return pd.DataFrame({"age": [25.0, 31.0, 47.0], "sexe": [1.0, 2.0, 1.0], "revenu": [120.5, 98.0, 210.0]})


def test_sav_garde_les_etiquettes(tmp_path):
    chemin = tmp_path / "enquete.sav"
    pyreadstat.write_sav(
        _df(), str(chemin),
        column_labels=["Âge en années", "Sexe", "Revenu mensuel"],
        variable_value_labels={"sexe": {1.0: "Homme", 2.0: "Femme"}},
    )
    assert validate_file_magic(str(chemin), EXT)
    df = ingest_file(str(chemin))
    assert list(df["sexe"]) == ["Homme", "Femme", "Homme"]
    assert df["revenu"].tolist() == [120.5, 98.0, 210.0]
    assert df.attrs["etiquettes"]["age"] == "Âge en années"


def test_dta(tmp_path):
    chemin = tmp_path / "menages.dta"
    pyreadstat.write_dta(_df(), str(chemin), variable_value_labels={"sexe": {1: "Homme", 2: "Femme"}})
    assert validate_file_magic(str(chemin), EXT)
    df = ingest_file(str(chemin))
    assert list(df["sexe"]) == ["Homme", "Femme", "Homme"]
    assert len(df) == 3


def test_faux_sav_refuse(tmp_path):
    chemin = tmp_path / "faux.sav"
    chemin.write_text("age,sexe\n1,2\n")
    assert not validate_file_magic(str(chemin), EXT)
