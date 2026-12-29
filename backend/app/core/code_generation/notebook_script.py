"""
Generation de notebook Jupyter, sur la meme base que le script Python.

Le notebook n'est pas une troisieme implementation : il reutilise les blocs de
`python_nodes` et l'ordre topologique de `emitter`. Chaque cellule porte ses
propres imports, ce qui la rend executable independamment.
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import node_identity, topological_order
from app.core.code_generation.python_nodes import emit, loader
from app.core.code_generation.branches import suivre_branches
from app.core.code_generation.socle_script import embarquer

NBFORMAT = 4
NBFORMAT_MINOR = 5


def _markdown(lines: list[str]) -> dict[str, Any]:
    return {"cell_type": "markdown", "metadata": {}, "source": lines}


def _code(lines: list[str]) -> dict[str, Any]:
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": lines}


def _as_source(lines: list[str]) -> list[str]:
    """Format Jupyter : chaque ligne conserve son retour, sauf la derniere."""
    if not lines:
        return []
    return [line + "\n" for line in lines[:-1]] + [lines[-1]]


def generate_notebook(nodes: list[dict[str, Any]],
                      edges: list[dict[str, Any]] | None = None,
                      dataset_name: str = "dataset.csv",
                      lecture: dict[str, Any] | None = None) -> dict[str, Any]:
    """Notebook Jupyter v4 reproduisant le canvas."""
    ordered = topological_order(nodes, edges)
    cells: list[dict[str, Any]] = [
        _markdown(_as_source([
            "# Pipeline d'analyse OpenStats",
            "",
            f"**Source** : `{dataset_name}`",
            "",
            "Genere depuis le canvas d'analyse. Les cellules suivent l'ordre du graphe.",
        ]))
    ]

    load_block = loader(dataset_name, lecture)

    unsupported: list[str] = []
    blocs = []
    ordre: list[tuple[str, str]] = []

    for node in ordered:
        node_type, params, label = node_identity(node)
        if node_type in ("dataset", "unknown") and not blocs:
            continue

        block = emit(node_type, params, dataset_name)
        if not block.supported:
            unsupported.append(node_type)
        if block.body:
            blocs.append((label, node.get("rationale") or block.note, block))
            ordre.append((str(node.get("id") or f"etape{len(blocs)}"), node_type))

    imports_moteur, code_moteur = embarquer([load_block, *(b for _, _, b in blocs)], (lecture or {}).get("exclues") or [])
    depart, branches = suivre_branches(ordre, edges)
    load_block.body += depart
    if code_moteur:
        # `from __future__` doit ouvrir sa cellule.
        debut = sorted({"import pandas as pd", *imports_moteur}, key=lambda i: not i.startswith("from __future__"))
        cells.append(_code(_as_source([*debut, "", *code_moteur])))

    cells.append(_code(_as_source(
        sorted(set(load_block.imports)) + [""] + load_block.body + ["", "df.head()"]
    )))
    for step, ((label, rationale, block), (avant, apres)) in enumerate(zip(blocs, branches), 1):
        heading = [f"## Etape {step} : {label}"]
        if rationale:
            heading += ["", f"_{rationale}_"]
        cells.append(_markdown(_as_source(heading)))
        source = (sorted(set(block.imports)) + [""] if block.imports else []) + avant + block.body + apres
        cells.append(_code(_as_source(source)))

    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "pygments_lexer": "ipython3"},
            "openstats": {"unsupported_nodes": sorted(set(unsupported))},
        },
        "nbformat": NBFORMAT,
        "nbformat_minor": NBFORMAT_MINOR,
    }
