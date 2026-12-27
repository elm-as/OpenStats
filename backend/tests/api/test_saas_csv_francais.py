"""Un CSV d'Excel en français, de l'import au script exporté."""

import io

from tests.api.test_saas_formules import _compte, _importer, app_saas, c  # noqa: F401

NOTES = ("élève;maths;moyenne\n" + "Zoé;10,9;11,75\nAli;8,25;11,125\n" * 20).encode("cp1252")


def _exporter(c, h, ds, langue="python"):
    return c.post("/api/v1/canvas/export_code", headers=h, json={
        "nodes": [{"id": "d", "type": "dataset", "data": {}}], "edges": [],
        "language": langue, "dataset_name": "notes.csv", "dataset_id": ds})


def test_les_notes_a_virgule_sont_calculees_et_le_script_les_relit(c):
    h, _ = _compte(c)
    ds = _importer(c, h, NOTES, "notes.csv").get_json()["dataset_id"]

    rep = c.post(f"/api/v1/datasets/{ds}/analysis", json={"type": "descriptive"}, headers=h)
    assert rep.status_code == 200
    assert "maths" in rep.get_data(as_text=True) and "9.575" in rep.get_data(as_text=True)

    code = _exporter(c, h, ds).get_json()["code"]
    assert "sep=';', encoding='cp1252'" in code and "{'maths': '', 'moyenne': ''}" in code
    assert "windows-1252" in _exporter(c, h, ds, "r").get_json()["code"]
    assert _exporter(c, h, ds, "notebook").status_code == 200


def test_le_script_d_un_autre_compte_reste_ferme(c):
    h, _ = _compte(c)
    ds = _importer(c, h, NOTES, "notes.csv").get_json()["dataset_id"]
    autre, _ = _compte(c, "b@ex.com")
    assert _exporter(c, autre, ds).status_code == 404
