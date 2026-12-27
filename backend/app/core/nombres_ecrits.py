"""Nombres écrits comme du texte : « 1 250,50 », « 75 500 FCFA », « 1.250.000 ».

Une colonne n'est convertie que si toutes ses cases se lisent de la même façon.
Dès qu'une écriture a deux sens possibles (« 1,234 »), la colonne reste du texte :
un montant faux passerait inaperçu, une colonne de texte se voit.
"""

from __future__ import annotations

import re
import unicodedata
from typing import NamedTuple

import pandas as pd

# Espace simple, insécable ou fine.
ESPACE = r"[ \u00a0\u202f]"
# Premier morceau chiffré d'une case : ce qui l'entoure est la monnaie.
CHIFFRES = r"[+-]?\d[\d.," + ESPACE[1:] + r"*"

FRANC_CFA = rf"F\.?{ESPACE}?CFA|CFA|XOF|XAF|Francs?(?:{ESPACE}CFA)?|Frs?|F"
EURO = r"€|EUR|Euros?"
CASE = re.compile(
    rf"(?:(?P<avant>{FRANC_CFA}|{EURO}){ESPACE}*)?(?P<nombre>[+-]?\d(?:[\d.,]|{ESPACE}(?=\d))*)"
    rf"(?:{ESPACE}*(?P<apres>{FRANC_CFA}|{EURO}))?", re.IGNORECASE)

# 12 | 12,5 | -0,75 | 1 250,50
ENTIER_ESPACE = rf"[+-]?(?:\d{{1,3}}(?:{ESPACE}\d{{3}})+|\d+)"
NOMBRE_FR = rf"{ENTIER_ESPACE}(?:,\d+)?"
NOMBRE_POINT = rf"{ENTIER_ESPACE}(?:\.\d+)?"
# « 1,234 » peut être un millier anglais ; « 10,9 » ou « 12,50 » ne le peuvent pas.
DECIMALE_SURE = r"^[+-]?(?:0{0}\d+|.*{0}(?:\d{{1,2}}|\d{{4,}}))$"
# « 25.000 » : trois chiffres après un seul signe, millier ou décimale.
AMBIGU = r"[+-]?[1-9]\d{0,2}[.,]\d{3}"
MILLIERS = rf"\d{ESPACE}\d{{3}}"
# « 07 089 112 » : un nombre ne commence pas par zéro, un numéro si.
ZERO_EN_TETE = r"^[+-]?0\d"
# Au-delà de 15 chiffres, un nombre est arrondi : c'est un numéro de compte ou de carte.
TROP_LONG = r"^[+-]?\d{16}"
# Colonnes dont les chiffres sont une étiquette, pas une quantité.
NOM_DE_NUMERO = re.compile(
    r"(?:^|[^a-z])(?:tel|telephone|phone|mobile|portable|whatsapp|contact|fax|code|cp|zip|matricule|numero|num|no|id"
    r"|identifiant|siret|siren|iban|rib|compte|cni|cnps|nif|rccm|ref|reference)(?:[^a-z]|$)")

LIGNES_ESSAI = 200


class Ecriture(NamedTuple):
    """Façon de lire une colonne : signe des milliers (en plus des espaces) et monnaie."""

    milliers: str
    unite: str | None


def est_un_numero(nom: object) -> bool:
    """« Téléphone », « N° client », « code_postal » : des chiffres à ne pas additionner."""
    simple = unicodedata.normalize("NFKD", str(nom).replace("°", "umero")).encode("ascii", "ignore").decode().lower()
    return NOM_DE_NUMERO.search(simple) is not None


def _monnaie(marques: pd.Series, textes: pd.Series) -> str | None:
    """« FCFA » ou « EUR ». Lève ValueError si la colonne mélange deux monnaies."""
    sigles = {str(marque).upper() for marque in marques.dropna().unique()}
    if not sigles:
        return None
    unites = {"EUR" if re.fullmatch(EURO, sigle, re.IGNORECASE) else "FCFA" for sigle in sigles}
    if len(unites) > 1:
        raise ValueError("deux monnaies dans la même colonne")
    # « 38 F » peut être une température ou « 38 femmes » : il faut au moins une centaine.
    if sigles == {"F"} and not textes.str.contains(r"\d{3}").any():
        raise ValueError("« F » seul, sans montant")
    return unites.pop()


def _signe_des_milliers(nombres: pd.Series, francs: bool) -> str | None:
    """« . » pour 1.250.000, « , » pour 1,250,000, None si rien ne le prouve.

    Le franc CFA n'a pas de centimes : « 25.000 FCFA » suffit comme preuve.
    """
    for milliers, decimale in ((".", ","), (",", ".")):
        m, d = re.escape(milliers), re.escape(decimale)
        if not nombres.str.contains(milliers, regex=False).any():
            continue
        if not nombres.str.fullmatch(rf"[+-]?(?:[1-9]\d{{0,2}}(?:{m}\d{{3}})+|\d+)(?:{d}\d+)?").all():
            continue
        if francs or nombres.str.contains(rf"{m}\d{{3}}(?:{m}\d{{3}}|{d}\d)").any():
            return milliers
    return None


def reconnaitre(textes: pd.Series, nom: object, *, francais: bool = False, classeur: bool = False) -> Ecriture | None:
    """Écriture commune à toutes les cases (déjà sans espaces autour), ou None si c'est du texte.

    `francais` : le fichier entier prend la virgule pour décimale.
    `classeur` : le texte vient d'Excel, où « 950 » peut être un nombre rangé comme du texte.
    """
    if not all(CASE.fullmatch(texte) for texte in textes.head(LIGNES_ESSAI)):
        return None
    parties = textes.str.extract(rf"^{CASE.pattern}$", flags=re.IGNORECASE)
    nombres = parties["nombre"]
    if nombres.isna().any() or (parties["avant"].notna() & parties["apres"].notna()).any():
        return None
    try:
        unite = _monnaie(pd.concat([parties["avant"], parties["apres"]]), textes)
    except ValueError:
        return None

    if unite is None and nombres.str.contains(TROP_LONG).any():
        return None
    # Une monnaie suffit à dire que c'est une quantité, quel que soit le nom de la colonne.
    quantite = unite is not None or not (nombres.str.contains(ZERO_EN_TETE).any() or est_un_numero(nom))
    francs = unite == "FCFA"

    if quantite:
        milliers = _signe_des_milliers(nombres, francs)
        if milliers:
            return Ecriture(milliers, unite)
    # « 25.000 FCFA » à côté de « 12.50 FCFA » : impossible de trancher.
    if francs and nombres.str.fullmatch(AMBIGU).any():
        return None

    if nombres.str.fullmatch(NOMBRE_FR).all():
        if nombres.str.contains(",", regex=False).any():
            sure = francais or nombres.str.match(DECIMALE_SURE.format(",")).any()
        else:
            sure = quantite and (unite is not None or classeur or nombres.str.contains(MILLIERS).any())
        return Ecriture("", unite) if sure else None
    if quantite and nombres.str.fullmatch(NOMBRE_POINT).all() and nombres.str.match(DECIMALE_SURE.format(r"\.")).any():
        return Ecriture("", unite)
    return None


def convertir(textes: pd.Series, milliers: str = "") -> pd.Series:
    """« 1 250,50 » devient 1250.5, « 75 500 FCFA » devient 75500."""
    propre = textes.str.extract(f"({CHIFFRES})", expand=False).str.replace(ESPACE, "", regex=True)
    if milliers:
        propre = propre.str.replace(milliers, "", regex=False)
    return propre.str.replace(",", ".", regex=False).astype(float)


def _est_un_nombre(valeur: object) -> bool:
    return isinstance(valeur, (int, float)) and not isinstance(valeur, bool)


def convertir_colonnes(df: pd.DataFrame, *, francais: bool = False, classeur: bool = False) -> dict:
    """Convertit sur place les colonnes de nombres écrits, et dit comment elles ont été lues.

    Le résultat est gardé avec le jeu de données : les scripts Python et R exportés
    relisent ainsi le fichier de la même façon. `milliers` et `unites` ne sont
    présents que s'ils servent.
    """
    colonnes: list[str] = []
    milliers: dict[str, str] = {}
    unites: dict[str, str] = {}
    for i in range(df.shape[1]):
        serie = df.iloc[:, i].reset_index(drop=True)
        if pd.api.types.is_numeric_dtype(serie) or pd.api.types.is_datetime64_any_dtype(serie):
            continue
        presentes = serie.dropna()
        est_texte = presentes.map(lambda v: isinstance(v, str)).astype(bool)
        deja = presentes[~est_texte]
        # Une date, un booléen : la colonne n'est pas une colonne de nombres.
        if not est_texte.any() or not deja.map(_est_un_nombre).all():
            continue
        textes = presentes[est_texte].str.strip()
        # Une case d'Excel qui ne contient qu'une espace est une case vide.
        textes = textes[textes != ""] if classeur else textes
        if textes.empty and deja.empty:
            continue
        ecriture = Ecriture("", None) if textes.empty else reconnaitre(
            textes.drop_duplicates(), df.columns[i], francais=francais, classeur=classeur)
        # R relit toute la colonne en texte : le point de 850.5 y passerait pour un millier.
        if ecriture is None or (ecriture.milliers and (deja.astype(float) % 1 != 0).any()):
            continue

        resultat = pd.Series(float("nan"), index=serie.index, dtype=float)
        resultat.loc[deja.index] = deja.astype(float)
        resultat.loc[textes.index] = convertir(textes, ecriture.milliers)
        if resultat.notna().all() and (resultat % 1 == 0).all():
            resultat = resultat.astype("int64")
        df.isetitem(i, resultat.to_numpy())

        nom = str(df.columns[i])
        colonnes.append(nom)
        if ecriture.milliers:
            milliers[nom] = ecriture.milliers
        if ecriture.unite:
            unites[nom] = ecriture.unite
    lecture: dict = {"colonnes_virgule": colonnes}
    if milliers:
        lecture["milliers"] = milliers
    if unites:
        lecture["unites"] = unites
    return lecture
