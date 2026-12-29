"""Le script exporté ouvre le fichier importé, quel que soit le nom affiché dans l'application."""

import pytest

from app.services.dataset_lecture import _fichier_importe


@pytest.mark.parametrize("affiche, stocke, attendu", [
    ("Enquête 2024 (v2).xlsx", "0123456789ab_Enquete_2024_v2.xlsx", "Enquête 2024 (v2).xlsx"),
    ("Enquête 2024", "0123456789ab_Enquete_2024.csv", "Enquête 2024.csv"),
    ("Mon étude", "0123456789ab_clients.xlsx", "clients.xlsx"),
    ("Exemple : ventes quotidiennes", "0123456789ab_ventes_quotidiennes.csv", "ventes_quotidiennes.csv"),
])
def test_le_script_ouvre_le_fichier_importe(affiche, stocke, attendu):
    assert _fichier_importe(affiche, stocke) == attendu
