"""
Extraction du code du moteur dans un script Python autonome.

Un script qui réécrit un calcul finit par donner d'autres chiffres que
l'application : une graine, un nombre de classes ou une règle de choix qui
change d'un côté et pas de l'autre. Ici le script contient les fonctions mêmes
de l'application, avec tout ce dont elles dépendent et rien d'autre.
"""

from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

Repere = tuple[str, str]  # (module, nom)

# Remplacé dans le script par une classe qui rend simplement `df`.
ACCES_DONNEES = "dataset_manager"


def _racine_sources() -> Path:
    """Dossier qui contient `app/` : dans la version installée, une copie des sources."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", ".")) / "sources_moteur"
    return Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class _Module:
    nom: str
    lignes: list[str]
    definitions: dict[str, ast.stmt]
    internes: dict[str, Repere]     # nom importé d'un autre module de l'application
    externes: dict[str, str]        # nom importé d'une bibliothèque -> instruction


def _cible_import(module: str, paquet: bool, noeud: ast.ImportFrom) -> str:
    if not noeud.level:
        return noeud.module or ""
    morceaux = module.split(".")
    base = morceaux[: len(morceaux) - noeud.level + (1 if paquet else 0)]
    return ".".join(base + ([noeud.module] if noeud.module else []))


def _noms_lies(noeud: ast.stmt) -> list[str]:
    if isinstance(noeud, (ast.FunctionDef, ast.ClassDef)):
        return [noeud.name]
    if isinstance(noeud, ast.Assign):
        return [n.id for c in noeud.targets for n in ast.walk(c) if isinstance(n, ast.Name)]
    if isinstance(noeud, ast.AnnAssign) and isinstance(noeud.target, ast.Name):
        return [noeud.target.id]
    if isinstance(noeud, ast.Try):
        # Bibliothèque facultative : try: import x; DISPONIBLE = True / except: DISPONIBLE = False
        importes = [a.asname or a.name.split(".")[0] for n in ast.walk(noeud)
                    if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names]
        affectes = [nom for n in ast.walk(noeud) if isinstance(n, ast.Assign) for nom in _noms_lies(n)]
        return list(dict.fromkeys(importes + affectes))
    return []


@lru_cache(maxsize=None)
def _lire(module: str) -> _Module:
    chemin = _racine_sources() / Path(*module.split("."))
    paquet = chemin.is_dir()
    source = (chemin / "__init__.py" if paquet else chemin.with_suffix(".py")).read_text(encoding="utf-8")
    definitions: dict[str, ast.stmt] = {}
    internes: dict[str, Repere] = {}
    externes: dict[str, str] = {}
    for noeud in ast.parse(source).body:
        if isinstance(noeud, ast.ImportFrom):
            cible = _cible_import(module, paquet, noeud)
            for alias in noeud.names:
                lie = alias.asname or alias.name
                if cible.split(".")[0] == "app":
                    internes[lie] = (cible, alias.name)
                elif cible != "__future__":
                    externes[lie] = ast.unparse(ast.ImportFrom(cible, [alias], 0))
        elif isinstance(noeud, ast.Import):
            for alias in noeud.names:
                externes[alias.asname or alias.name.split(".")[0]] = ast.unparse(ast.Import([alias]))
        else:
            for nom in _noms_lies(noeud):
                definitions[nom] = noeud
    return _Module(module, source.splitlines(), definitions, internes, externes)


def _imports_locaux(module: _Module, noeud: ast.stmt) -> list[tuple[ast.ImportFrom, bool, dict[str, Repere]]]:
    """Imports de l'application faits dans le corps d'une fonction : (import, seul dans son bloc, noms)."""
    trouves = []
    for parent in ast.walk(noeud):
        for champ in ("body", "orelse", "finalbody"):
            bloc = getattr(parent, champ, None)
            if not isinstance(bloc, list):
                continue
            locaux = [i for i in bloc if isinstance(i, ast.ImportFrom)
                      and _cible_import(module.nom, False, i).split(".")[0] == "app"]
            for i in locaux:
                cible = _cible_import(module.nom, False, i)
                trouves.append((i, len(locaux) == len(bloc) and i is locaux[0],
                                {a.asname or a.name: (cible, a.name) for a in i.names}))
    return trouves


@dataclass
class Moteur:
    """Code extrait, prêt à être placé en tête de script."""

    imports: list[str] = field(default_factory=list)
    code: list[str] = field(default_factory=list)
    methodes: set[str] = field(default_factory=set)     # accès aux données utilisés
    _noms: dict[Repere, str] = field(default_factory=dict)
    _module_courant: str = ""

    def ajouter(self, module: str, nom: str) -> str:
        """Embarque une définition et ses dépendances. Rend son nom dans le script."""
        if nom == ACCES_DONNEES:
            return nom
        source = _lire(module)
        if nom in source.internes:
            return self.ajouter(*source.internes[nom])
        repere = (module, nom)
        if repere in self._noms:
            return self._noms[repere]
        noeud = source.definitions.get(nom)
        if noeud is None:
            if nom in source.externes:
                self._importer(source.externes[nom])
                return nom
            raise LookupError(f"{module}.{nom} introuvable dans les sources du moteur")

        pris = set(self._noms.values())
        final, numero = nom, 2
        while final in pris:
            final, numero = f"{nom}_{numero}", numero + 1
        # Une affectation multiple (a, b = ...) définit tous ses noms d'un coup.
        for lie in _noms_lies(noeud):
            self._noms[(module, lie)] = final if lie == nom else lie

        renommages = {nom: final} if final != nom else {}
        locaux = _imports_locaux(source, noeud)
        portee = {**source.internes, **{lie: r for _, _, noms in locaux for lie, r in noms.items()}}
        for reference in self._references(noeud):
            if reference in portee:
                final_ref = self.ajouter(*portee[reference])
            elif reference in source.definitions and reference != nom:
                final_ref = self.ajouter(module, reference)
            elif reference in source.externes:
                self._importer(source.externes[reference])
                continue
            else:
                continue
            if final_ref != reference:
                renommages[reference] = final_ref
        self._ecrire(source, noeud, [(i, seul) for i, seul, _ in locaux], renommages)
        return final

    def _references(self, noeud: ast.stmt) -> list[str]:
        noms: dict[str, None] = {}
        for n in ast.walk(noeud):
            if isinstance(n, ast.Name):
                noms.setdefault(n.id)
            if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                    and n.value.id == ACCES_DONNEES):
                self.methodes.add(n.attr)
        return list(noms)

    def _importer(self, instruction: str) -> None:
        if instruction not in self.imports:
            self.imports.append(instruction)

    def _ecrire(self, source: _Module, noeud: ast.stmt, imports: list[tuple[ast.ImportFrom, bool]],
                renommages: dict[str, str]) -> None:
        debut = min([noeud.lineno, *(d.lineno for d in getattr(noeud, "decorator_list", []))])
        lignes = dict(enumerate(source.lignes[debut - 1:noeud.end_lineno], start=debut))
        for instruction, seul in imports:
            for i in range(instruction.lineno, instruction.end_lineno + 1):
                lignes.pop(i, None)
            if seul:
                lignes[instruction.lineno] = " " * instruction.col_offset + "pass"
        texte = "\n".join(lignes[i] for i in sorted(lignes))
        for ancien, nouveau in renommages.items():
            texte = re.sub(rf"(?<![\w.]){re.escape(ancien)}\b(?!\s*=(?!=))" if ancien.islower()
                           else rf"(?<![\w.]){re.escape(ancien)}\b", nouveau, texte)
        if source.nom != self._module_courant:
            self._module_courant = source.nom
            self.code += ["", f"# {source.nom.replace('.', '/')}.py"]
        if isinstance(noeud, (ast.FunctionDef, ast.ClassDef)):
            self.code += ["", ""]
        self.code += texte.splitlines()
