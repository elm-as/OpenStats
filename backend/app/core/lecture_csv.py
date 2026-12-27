"""Lecture des fichiers CSV, y compris ceux qu'Excel enregistre en français :
points-virgules, virgules décimales, milliers espacés et encodage Windows (cp1252).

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

from app.core.nombres_ecrits import NOMBRE_FR, convertir_colonnes

# À égalité, la virgule passe en dernier : c'est aussi le signe décimal français.
SEPARATEURS = (";", "\t", "|", ",")
LIGNES_TEST = 200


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


def est_francais(df: pd.DataFrame, separateur: str) -> bool:
    """Fichier à points-virgules sans aucune décimale à point : la virgule y est décimale."""
    return separateur == ";" and not any(
        pd.api.types.is_float_dtype(df.iloc[:, i]) and (df.iloc[:, i].dropna() % 1 != 0).any()
        for i in range(df.shape[1])
    )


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

        nombres = convertir_colonnes(df, francais=est_francais(df, separateur))
        df.attrs["lecture_csv"] = {"separateur": separateur, "encodage": encodage, **nombres}
        return df
