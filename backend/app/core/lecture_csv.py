"""Lecture des fichiers CSV, y compris ceux qu'Excel enregistre en français :
points-virgules, virgules décimales et encodage Windows (cp1252).

Ce qui a été reconnu est gardé dans `df.attrs["lecture_csv"]` : les scripts
Python et R exportés relisent ainsi le fichier de la même façon.
"""

from __future__ import annotations

import codecs
import csv
import io
from collections import Counter
from pathlib import Path

import pandas as pd

# À égalité, la virgule passe en dernier : c'est aussi le signe décimal français.
SEPARATEURS = (";", "\t", "|", ",")
LIGNES_TEST = 200

# 12 | 12,5 | -0,75 | 1 250,50 (espace simple, insécable ou fine)
NOMBRE_FR = r"[+-]?(?:\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:,\d+)?"
# « 1,234 » peut être un millier anglais ; « 10,9 » ou « 12,50 » ne le peuvent pas.
DECIMALE_SURE = r"^[+-]?(?:0,\d+|.*,(?:\d{1,2}|\d{4,}))$"


def detecter_encodage(contenu: bytes) -> str:
    """UTF-8 si tout le fichier est de l'UTF-8 valide, sinon l'encodage de Windows."""
    if contenu.startswith(codecs.BOM_UTF8):
        return "utf-8-sig"
    if contenu.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return "utf-16"
    for encodage in ("utf-8", "cp1252"):
        try:
            contenu.decode(encodage)
            return encodage
        except UnicodeDecodeError:
            continue
    return "latin-1"


def detecter_separateur(texte: str) -> str:
    """Le séparateur qui découpe le plus de lignes en un même nombre de colonnes."""
    lignes = [ligne for ligne in texte.splitlines()[:LIGNES_TEST] if ligne.strip()]
    if not lignes:
        return ","
    meilleur, meilleure_part = ",", 0.0
    for separateur in SEPARATEURS:
        tailles = Counter(len(champs) for champs in csv.reader(lignes, delimiter=separateur) if len(champs) > 1)
        part = max(tailles.values(), default=0) / len(lignes)
        if part > meilleure_part:
            meilleur, meilleure_part = separateur, part
    if meilleur == "," and "," not in lignes[0] and pd.Series(lignes[1:]).str.fullmatch(NOMBRE_FR).all():
        return ";"  # une seule colonne de nombres à virgule, sans séparateur
    return meilleur


def convertir_virgules(serie: pd.Series) -> pd.Series:
    """« 1 250,50 » devient 1250.5."""
    propre = serie.str.replace(r"[ \u00a0\u202f]", "", regex=True).str.replace(",", ".", regex=False)
    return propre.astype(float)


def colonnes_a_virgule(df: pd.DataFrame, separateur: str) -> list[int]:
    """Positions des colonnes de texte qui ne contiennent que des nombres à virgule décimale."""
    decimales_a_point = any(
        pd.api.types.is_float_dtype(df.iloc[:, i]) and (df.iloc[:, i].dropna() % 1 != 0).any()
        for i in range(df.shape[1])
    )
    # Fichier à points-virgules sans décimale à point : un fichier français.
    francais = separateur == ";" and not decimales_a_point
    trouvees = []
    for i in range(df.shape[1]):
        if pd.api.types.is_numeric_dtype(df.iloc[:, i]):
            continue
        valeurs = df.iloc[:, i].dropna()
        if valeurs.empty or not valeurs.map(lambda v: isinstance(v, str)).all():
            continue
        valeurs = valeurs.str.strip()
        if not valeurs.str.contains(",", regex=False).any() or not valeurs.str.fullmatch(NOMBRE_FR).all():
            continue
        if francais or valeurs.str.match(DECIMALE_SURE).any():
            trouvees.append(i)
    return trouvees


class CSVAdapter:
    """Adaptateur CSV : encodage, séparateur et signe décimal sont détectés."""

    def read(self, source: str | io.BytesIO, **kwargs) -> pd.DataFrame:
        if isinstance(source, (str, Path)):
            contenu = Path(source).read_bytes()
        else:
            source.seek(0)
            contenu = source.read()

        encodage = kwargs.pop("encoding", None) or detecter_encodage(contenu)
        separateur = kwargs.pop("delimiter", None) or detecter_separateur(
            contenu[:200_000].decode(encodage, errors="replace"))
        kwargs.pop("sheet_name", None)

        options = {"on_bad_lines": "warn", "engine": "python", **kwargs}
        df = pd.read_csv(io.BytesIO(contenu), encoding=encodage, sep=separateur, **options)

        positions = colonnes_a_virgule(df, separateur)
        for i in positions:
            df.isetitem(i, convertir_virgules(df.iloc[:, i]))
        df.attrs["lecture_csv"] = {
            "separateur": separateur,
            "encodage": encodage,
            "colonnes_virgule": [str(df.columns[i]) for i in positions],
        }
        return df
