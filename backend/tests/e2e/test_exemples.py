"""Les jeux d'exemple se listent sans compte et s'ouvrent dans les projets du compte."""

from __future__ import annotations


def test_liste_et_ouverture(e2e_client, e2e_headers):
    rep = e2e_client.get("/api/v1/exemples", headers=e2e_headers)
    liste = rep.get_json()
    assert isinstance(liste, list), (rep.status_code, liste)
    assert {e["cle"] for e in liste} == {"clients", "panel", "series"}

    for cle in ("clients", "panel", "series"):
        res = e2e_client.post(f"/api/v1/exemples/{cle}", headers=e2e_headers)
        assert res.status_code == 201, res.get_json()
        ds = res.get_json()["dataset_id"]
        apercu = e2e_client.get(f"/api/v1/datasets/{ds}/preview", headers=e2e_headers)
        assert apercu.status_code == 200

    assert e2e_client.post("/api/v1/exemples/inconnu", headers=e2e_headers).status_code == 404
