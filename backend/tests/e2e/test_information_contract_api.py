"""Contrat d'information de bout en bout : déclaration, suggestion, entraînement."""

import io

import numpy as np
import pandas as pd

from tests.e2e.conftest import upload_test_dataset


def _csv() -> bytes:
    rng = np.random.default_rng(0)
    n = 300
    churn = rng.integers(0, 2, n)
    df = pd.DataFrame({"revenu": rng.normal(30, 5, n), "anciennete": rng.integers(1, 20, n),
                       "duree_relation_observee": rng.exponential(5, n) + churn, "churn": churn})
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    return buffer.getvalue().encode()


def test_after_event_variable_stays_out_of_the_model(e2e_client, e2e_headers):
    ds = upload_test_dataset(e2e_client, e2e_headers, {"bytes": _csv(), "name": "Contrat"})
    base = f"/api/v1/datasets/{ds['dataset_id']}"

    preview = e2e_client.get(f"{base}/information-contract?target=churn", headers=e2e_headers).get_json()
    assert [e["column"] for e in preview["excluded"]] == ["duree_relation_observee"]

    train = e2e_client.post(f"{base}/model/train", headers=e2e_headers,
                            json={"target_column": "churn", "models": ["logistic_regression"]}).get_json()
    assert "duree_relation_observee" not in train["data_split"]["features"]
    assert train["information_contract"]["excluded"][0]["source"] == "suggeree"

    saved = e2e_client.put(f"{base}/information-contract", headers=e2e_headers,
                           json={"declared": {"duree_relation_observee": "avant", "anciennete": "apres"}}).get_json()
    assert saved["declared"] == {"duree_relation_observee": "avant", "anciennete": "apres"}
    train = e2e_client.post(f"{base}/model/train", headers=e2e_headers,
                            json={"target_column": "churn", "models": ["logistic_regression"]}).get_json()
    assert "duree_relation_observee" in train["data_split"]["features"]
    assert "anciennete" not in train["data_split"]["features"]
