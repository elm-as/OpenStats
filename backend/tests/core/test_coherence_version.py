"""Un seul numéro de version, le même partout où l'utilisateur peut le lire."""

import json
import re
from pathlib import Path

import pytest

from app.version import VERSION

RACINE = Path(__file__).resolve().parents[3]


def _lire(chemin: str) -> str:
    return (RACINE / chemin).read_text(encoding="utf-8")


def test_paquet_de_l_interface():
    assert json.loads(_lire("frontend/package.json"))["version"] == VERSION
    verrou = json.loads(_lire("frontend/package-lock.json"))
    assert verrou["version"] == verrou["packages"][""]["version"] == VERSION


def test_installateur():
    assert f'#define MyAppVersion "{VERSION}"' in _lire("installer.iss")


def test_l_installateur_efface_l_ancien_moteur():
    """Sans cela, les bibliothèques de l'ancienne version restent et bloquent le démarrage."""
    section = _lire("installer.iss").split("[InstallDelete]")[1].split("\n[")[0]
    assert 'Type: filesandordirs; Name: "{app}\\resources\\openstats-backend"' in section


@pytest.mark.parametrize("fichier", ["README.md", "README.fr.md", "DESKTOP_GUIDE.md"])
def test_nom_de_l_installeur_dans_les_guides(fichier):
    noms = set(re.findall(r"OpenStats_Setup_v([\w.-]+?)\.exe", _lire(fichier)))
    assert noms == {VERSION}


@pytest.mark.parametrize("fichier", ["README.md", "README.fr.md"])
def test_badge_du_readme(fichier):
    assert f"v{VERSION.replace('-', '--')}-" in _lire(fichier)
