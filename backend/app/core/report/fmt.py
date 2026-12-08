"""
Mise en forme des nombres à la française, comme dans une publication :
espace fine pour les milliers, virgule décimale, vrai signe moins,
p-valeurs « < 0,001 », précision adaptée à l'ordre de grandeur.
"""

from __future__ import annotations

import math
from datetime import date

NBSP = " "
MINUS = "−"
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
          "août", "septembre", "octobre", "novembre", "décembre"]


def _valid(value) -> bool:
    try:
        return value is not None and math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def num(value, decimals: int | None = None) -> str:
    """Nombre lisible ; décimales choisies selon la grandeur si non précisées."""
    if not _valid(value):
        return "—"
    v = float(value)
    if decimals is None:
        a = abs(v)
        decimals = 0 if a >= 1000 else 1 if a >= 100 else 2 if a >= 0.1 else 3
        if a and a < 0.001:
            return sci(v)
    text = f"{abs(v):,.{decimals}f}".replace(",", NBSP).replace(".", ",")
    if text.strip("0,") == "":
        return text
    return (MINUS if v < 0 else "") + text


def sci(v: float) -> str:
    mantissa, exponent = f"{v:.2e}".split("e")
    return f"{mantissa.replace('.', ',').replace('-', MINUS)} × 10^{int(exponent)}"


def pval(p) -> str:
    """p-valeur au format APA francisé."""
    if not _valid(p):
        return "—"
    p = float(p)
    if p < 0.001:
        return "< 0,001"
    return num(p, 3)


def stars(p) -> str:
    if not _valid(p):
        return ""
    p = float(p)
    return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""


def pct(ratio, decimals: int = 1) -> str:
    return "—" if not _valid(ratio) else f"{num(float(ratio) * 100, decimals)}{NBSP}%"


def interval(low, high, decimals: int | None = None) -> str:
    return f"[{num(low, decimals)} ; {num(high, decimals)}]"


def today() -> str:
    d = date.today()
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def plural(n: int, word: str, plural_word: str | None = None) -> str:
    return f"{num(n, 0)} {word if n == 1 else (plural_word or word + 's')}"


def join_fr(items: list[str]) -> str:
    items = [i for i in items if i]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " et " + items[-1]
