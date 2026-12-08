"""Unités déduites du nom de colonne : seulement après un séparateur."""

import pytest

from app.core.profiling import detect_unit_from_column_name, with_current_units


@pytest.mark.parametrize("name", ["revenu_annuel", "nb_produits_detenus", "heures_conseil_annuel", "Prix"])
def test_word_endings_are_not_units(name):
    assert detect_unit_from_column_name(name) is None


@pytest.mark.parametrize("name, unit", [("distance_agence_km", "km"), ("poids (kg)", "kg"), ("prix_FCFA", "FCFA")])
def test_separated_suffixes_are_units(name, unit):
    assert detect_unit_from_column_name(name)["unit"] == unit


def test_stored_profiles_get_current_units():
    stored = {"dictionary": [{"nom_brut": "revenu_annuel", "unite_mesure": "l"}]}
    assert with_current_units(stored)["dictionary"][0]["unite_mesure"] is None
    assert stored["dictionary"][0]["unite_mesure"] == "l"
