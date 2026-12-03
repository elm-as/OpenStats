"""
Tests d'hypothèse : une phrase de résultat au format APA par test, un tableau
récapitulatif et, pour les comparaisons de groupes, la distribution par groupe.
"""

from __future__ import annotations

import pandas as pd

from app.core.report import figures
from app.core.report.context import ReportContext
from app.core.report.fmt import join_fr, num, pval, stars
from app.core.report.model import Bullets, Figure, Finding, Paragraph, Section, SectionResult, Table

EFFECTS = {
    "d_cohen": "d de Cohen", "cohens_d": "d de Cohen", "eta_squared": "η²", "epsilon_squared": "ε²",
    "cramers_v": "V de Cramér", "r": "r", "rank_biserial": "r rang-bisérial", "omega_squared": "ω²",
}
MAGNITUDE = {"négligeable": "négligeable", "faible": "faible", "petit": "faible", "modéré": "modéré",
             "moyen": "modéré", "grand": "fort", "fort": "fort", "très fort": "très fort"}


def _effect(result: dict) -> tuple[str, str, str]:
    """(nom, valeur, ampleur) de la taille d'effet, si le test en fournit une."""
    effect = result.get("effect_size") or {}
    for key, label in EFFECTS.items():
        if effect.get(key) is not None:
            return label, num(effect[key], 2), MAGNITUDE.get(str(effect.get("interpretation", "")), "")
    return "", "", ""


def _subject(params: dict) -> tuple[str, str]:
    """Variables testées, en clair, et forme courte pour le tableau."""
    kind = params.get("test_type")
    if kind == "compare_means" and params.get("value_col") and params.get("group_col"):
        return f"{params['value_col']} selon {params['group_col']}", f"{params['value_col']} × {params['group_col']}"
    a, b = params.get("col1"), params.get("col2")
    if a and b:
        return f"{a} et {b}", f"{a} × {b}"
    single = params.get("column") or params.get("value_col") or a
    return (single, single) if single else ("", "")


def _sentence(result: dict, params: dict) -> str:
    name = result.get("test") or "Test"
    subject, _ = _subject(params)
    p = result.get("p_value")
    stat = result.get("statistic")
    label, value, magnitude = _effect(result)
    kind = params.get("test_type")
    significant = p is not None and p < 0.05
    if kind == "compare_means":
        verdict = (f"{params.get('value_col')} diffère significativement selon {params.get('group_col')}"
                   if significant else
                   f"aucune différence significative de {params.get('value_col')} selon {params.get('group_col')}")
    elif kind == "independence":
        verdict = (f"{params.get('col1')} et {params.get('col2')} sont liées" if significant
                   else f"pas de liaison significative entre {params.get('col1')} et {params.get('col2')}")
    elif kind == "correlation":
        verdict = (f"{params.get('col1')} et {params.get('col2')} sont corrélées" if significant
                   else f"pas de corrélation significative entre {params.get('col1')} et {params.get('col2')}")
    else:
        verdict = f"{subject} : effet significatif" if significant else f"{subject} : pas d’effet significatif"
    detail = [name]
    if stat is not None:
        detail.append(f"statistique = {num(stat, 2)}")
    detail.append(f"p {('= ' + pval(p)) if not pval(p).startswith('<') else pval(p)}")
    if label:
        detail.append(f"{label} = {value}" + (f", effet {magnitude}" if magnitude else ""))
    # Ne pas capitaliser un nom de variable : seuls les mots courants prennent la majuscule.
    if verdict.startswith(("aucune", "pas ")):
        verdict = verdict[0].upper() + verdict[1:]
    return f"{verdict} ({' ; '.join(detail)})."


def _dedupe(tests: list[dict]) -> list[dict]:
    seen, out = set(), []
    for t in reversed(tests):  # le plus récent l'emporte
        key = (t.get("test"), tuple(sorted((k, str(v)) for k, v in (t.get("parameters") or {}).items())))
        if key not in seen and t.get("p_value") is not None:
            seen.add(key)
            out.append(t)
    return out[::-1]


def tests_section(ctx: ReportContext) -> SectionResult | None:
    tests = _dedupe([t for t in (ctx.bundle.get("tests") or []) if isinstance(t, dict)])
    if not tests:
        return None
    out = SectionResult()
    sentences, rows, figs = [], [], []
    names = sorted({t.get("test") for t in tests if t.get("test")})
    for t in tests:
        params = t.get("parameters") or {}
        sentences.append(_sentence(t, params))
        label, value, magnitude = _effect(t)
        _, short = _subject(params)
        p = t.get("p_value")
        rows.append([t.get("test") or "Test", short or "—", num(t.get("statistic"), 2),
                     f"{pval(p)}{stars(p)}", f"{label} = {value}" if label else "—", magnitude or "—"])
        if (p is not None and p < 0.05 and label and magnitude in ("modéré", "fort", "très fort")):
            out.findings.append(Finding(sentences[-1], 3))
        if params.get("test_type") == "compare_means" and len(figs) < 2:
            fig = _group_figure(ctx, params)
            if fig:
                figs.append(fig)
    lowered = [n[0].lower() + n[1:] if n.startswith(("Test", "Corrélation")) else n for n in names]
    out.method = (f"Les hypothèses sont testées au seuil de 5 % par {join_fr(lowered)}. Chaque résultat est "
                  "accompagné d’une taille d’effet, qui mesure l’ampleur de l’écart et pas seulement sa significativité.")
    if len(tests) >= 5:
        out.limits.append(f"{len(tests)} tests ont été réalisés sans correction pour comparaisons multiples ; "
                          "les p-valeurs proches de 0,05 sont à interpréter avec prudence.")
    blocks = [Bullets(sentences) if len(sentences) > 1 else Paragraph(sentences[0]),
              Table("Synthèse des tests d’hypothèse",
                    ["Test", "Variables", "Statistique", "p", "Taille d’effet", "Ampleur"], rows,
                    note="* p < 0,05 ; ** p < 0,01 ; *** p < 0,001.", left=(0, 1, 5))]
    blocks.extend(figs)
    out.section = Section("Tests d’hypothèse", blocks)
    return out


def _group_figure(ctx: ReportContext, params: dict) -> Figure | None:
    value, group = params.get("value_col"), params.get("group_col")
    if value not in ctx.df.columns or group not in ctx.df.columns:
        return None
    data = ctx.df[[value, group]].dropna()
    if data[group].nunique() > 12 or data.empty:
        return None
    groups = {str(k): pd.to_numeric(v[value], errors="coerce").dropna().values
              for k, v in data.groupby(group, observed=True)}
    return Figure(f"Distribution de {value} selon {group}", figures.group_boxes(groups, value), width=0.85,
                  note="Boîtes : quartiles ; trait : médiane ; moustaches : 1,5 écart interquartile.")
