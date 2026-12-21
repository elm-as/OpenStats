"""Un fichier SPSS s'importe par la route d'envoi, avec ses étiquettes."""

from __future__ import annotations

import pandas as pd
import pytest

pyreadstat = pytest.importorskip("pyreadstat")

from tests.e2e.conftest import upload_test_dataset


def test_envoi_sav(e2e_client, e2e_headers, tmp_path):
    chemin = tmp_path / "enquete.sav"
    df = pd.DataFrame({"age": [25.0, 31.0, 47.0, 52.0], "sexe": [1.0, 2.0, 1.0, 2.0]})
    pyreadstat.write_sav(df, str(chemin), variable_value_labels={"sexe": {1.0: "Homme", 2.0: "Femme"}})
    ds = upload_test_dataset(e2e_client, e2e_headers, {"bytes": chemin.read_bytes(), "filename": "enquete.sav"})
    assert ds.get("dataset_id"), ds
    apercu = e2e_client.get(f"/api/v1/datasets/{ds['dataset_id']}/preview", headers=e2e_headers).get_json()
    assert {ligne["sexe"] for ligne in apercu["data"]} == {"Homme", "Femme"}
