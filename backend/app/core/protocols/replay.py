"""Base de modélisation sans fuite : seules les corrections structurelles sont
rejouées sur le jeu d'origine ; les autres seront apprises dans chaque pli.
"""

from __future__ import annotations

from dataclasses import fields
from typing import Any

import pandas as pd

from app.core.protocols.fold_corrections import kept_remedies, split_remedies

GROUP_KEY = "__groupe_validation__"


def fold_base(before: pd.DataFrame, correction_data: dict[str, Any], context: dict[str, Any]) -> dict[str, Any] | None:
    """Jeu avant corrections apprises, aligné ligne à ligne sur le jeu corrigé.

    context : target, groups (Series alignée sur `before` ou None), group_name, corrected_rows.
    Renvoie None si le rejeu ne retrouve pas les mêmes lignes (le score reste alors
    calculé comme avant, et la validation le dit).
    """
    from app.core.pipeline.diagnostics_models import Remedy
    from app.core.pipeline.remediation import apply_remedy

    structural, learned, unreplayable = split_remedies(kept_remedies(correction_data))
    base = before.copy()
    if context.get("groups") is not None:
        base[GROUP_KEY] = context["groups"].to_numpy()
    names = {f.name for f in fields(Remedy)}
    for applied in structural:
        remedy = Remedy(**{k: v for k, v in applied.items() if k in names})
        remedy.columns = tuple(remedy.columns)
        base, _ = apply_remedy(base, remedy, protected=context["target"])
    if len(base) != context["corrected_rows"]:
        return None
    return {"base": base.reset_index(drop=True), "learned": learned, "unreplayable": unreplayable,
            "group_name": context.get("group_name")}
