"""
Sections calculées directement sur les données : description du fichier,
statistiques descriptives, valeurs atypiques à vérifier et corrélations.
Elles existent dans tout rapport, même sans analyse lancée.
"""

from __future__ import annotations

import pandas as pd
from scipy import stats

from app.core.report import figures
from app.core.report.context import ReportContext
from app.core.report.fmt import join_fr, num, pct, plural, pval, stars
from app.core.report.model import Figure, Finding, Paragraph, Section, SectionResult, Table

ROBUST_Z = 6.0


def _outliers(ctx: ReportContext) -> dict[str, list[tuple]]:
    """Valeurs très éloignées de la médiane (écart absolu médian), au plus 3 par variable."""
    found: dict[str, list[tuple]] = {}
    for col in ctx.numeric:
        s = pd.to_numeric(ctx.df[col], errors="coerce").dropna()
        if len(s) < 10:
            continue
        med = s.median()
        mad = (s - med).abs().median() * 1.4826
        if not mad:
            continue
        z = (s - med).abs() / mad
        extreme = z[z > ROBUST_Z]
        if 0 < len(extreme) <= 3:
            found[col] = [(idx, s[idx], med) for idx in extreme.sort_values(ascending=False).index]
    return found


MONTHS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
          "septembre", "octobre", "novembre", "décembre")


def period_of(ctx: ReportContext) -> str:
    if not ctx.time_col:
        return ""
    t = ctx.df[ctx.time_col].dropna()
    if t.empty:
        return ""
    try:
        lo, hi = t.min(), t.max()
        if not hasattr(lo, "year"):
            return f"{lo} à {hi}"
        if lo.year != hi.year:
            return f"{lo.year} à {hi.year}"
        if lo.month == hi.month:
            return f"{MONTHS[lo.month - 1]} {lo.year}"
        return f"{MONTHS[lo.month - 1]} à {MONTHS[hi.month - 1]} {lo.year}"
    except Exception:
        return ""


def data_section(ctx: ReportContext) -> SectionResult:
    df, out = ctx.df, SectionResult()
    roles = []
    if ctx.numeric:
        roles.append(plural(len(ctx.numeric), "variable numérique", "variables numériques"))
    if ctx.categorical:
        roles.append(plural(len(ctx.categorical), "variable catégorielle", "variables catégorielles"))
    if ctx.time_col:
        roles.append(f"une variable temporelle ({ctx.time_col})")
    period = period_of(ctx)
    text = (f"Le fichier compte {plural(ctx.n, 'observation')} et {plural(df.shape[1], 'variable')} : "
            f"{join_fr(roles)}.")
    if period:
        text += f" Période couverte : {period}."

    missing = df.isna().sum()
    missing = missing[missing > 0].sort_values(ascending=False)
    if missing.empty:
        text += " Aucune valeur n’est manquante."
    else:
        parts = [f"{col} ({num(int(v), 0)})" for col, v in missing.head(5).items()]
        text += f" Des valeurs manquent pour {join_fr(parts)}."
        share = missing.sum() / df.size
        out.findings.append(Finding(f"{pct(share)} des cellules sont vides, principalement {missing.index[0]}.", 6))

    outliers = _outliers(ctx)
    if outliers:
        cases = [f"{col} = {num(rows[0][1])} ({ctx.time_label(rows[0][0])}, médiane {num(rows[0][2])})"
                 for col, rows in outliers.items()]
        many = len(cases) > 1
        text += (f" {'Des valeurs sont' if many else 'Une valeur est'} très éloignée{'s' if many else ''} du reste de la "
                 f"distribution : {join_fr(cases)} ; {'elles sont' if many else 'elle est'} à vérifier dans la source.")
        short = [f"{col} ({ctx.time_label(rows[0][0])})" for col, rows in outliers.items()]
        out.findings.append(Finding(f"{'Valeurs atypiques' if many else 'Valeur atypique'} à vérifier : {join_fr(short)}.", 2))
        out.limits.append(f"{'Les valeurs atypiques' if many else 'La valeur atypique'} de {join_fr(short)} "
                          f"pèse{'nt' if many else ''} sur les moyennes, les écarts-types et les modèles "
                          f"tant qu’{'elles ne sont' if many else 'elle n’est'} pas vérifiée{'s' if many else ''}.")
    if ctx.n < 50:
        out.limits.append(f"Avec {plural(ctx.n, 'observation')}, les tests ont peu de puissance : "
                          "une absence d’effet significatif ne prouve pas l’absence d’effet.")

    blocks = [Paragraph(text)]
    if ctx.numeric:
        blocks.append(_descriptive_table(ctx, outliers))
    if ctx.categorical:
        blocks.append(_categorical_table(ctx))
    if ctx.numeric and ctx.n >= 10:
        blocks.append(Figure("Distribution des variables numériques", figures.histograms(df, ctx.numeric),
                             note="Le trait vertical marque la médiane."))
    out.section = Section("Données", blocks)
    return out


def _descriptive_table(ctx: ReportContext, outliers: dict) -> Table:
    rows, flagged = [], False
    for col in ctx.numeric:
        s = pd.to_numeric(ctx.df[col], errors="coerce").dropna()
        mark = {v for _, v, _ in outliers.get(col, [])}
        cells = [num(s.min()) + (" †" if s.min() in mark else ""), num(s.median()),
                 num(s.max()) + (" †" if s.max() in mark else "")]
        flagged |= bool(mark)
        rows.append([col, num(len(s), 0), num(s.mean()), num(s.std()), cells[0], cells[1], cells[2],
                     num(s.skew(), 2) if len(s) > 2 else "—"])
    note = "Asymétrie : coefficient de Fisher ; au-delà de ±1, la distribution est nettement asymétrique."
    if flagged:
        note += " † Valeur atypique, à vérifier."
    return Table("Statistiques descriptives des variables numériques",
                 ["Variable", "n", "Moyenne", "Écart-type", "Min.", "Médiane", "Max.", "Asymétrie"],
                 rows, note=note)


def _categorical_table(ctx: ReportContext) -> Table:
    rows = []
    for col in ctx.categorical[:15]:
        counts = ctx.df[col].value_counts(dropna=True)
        if counts.empty:
            continue
        rows.append([col, num(int(counts.sum()), 0), num(len(counts), 0), str(counts.index[0])[:28],
                     pct(counts.iloc[0] / counts.sum())])
    return Table("Variables catégorielles", ["Variable", "n", "Modalités", "Modalité la plus fréquente", "Part"],
                 rows, left=(0, 3))


def correlation_section(ctx: ReportContext) -> SectionResult | None:
    cols = [c for c in ctx.numeric if pd.to_numeric(ctx.df[c], errors="coerce").nunique() > 2]
    if len(cols) < 3:
        return None
    data = ctx.df[cols].apply(pd.to_numeric, errors="coerce")
    matrix = data.corr(method="pearson")
    pairs = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            both = data[[a, b]].dropna()
            if len(both) < 5:
                continue
            r, p = stats.pearsonr(both[a], both[b])
            pairs.append((abs(r), a, b, r, p, len(both)))
    pairs.sort(reverse=True)
    strong = [p for p in pairs if p[0] >= 0.3][:10]
    out = SectionResult(method="Les liaisons entre variables numériques sont mesurées par le coefficient de "
                               "corrélation de Pearson, testé contre l’hypothèse d’absence de liaison.")
    blocks = [Figure("Corrélations de Pearson entre variables numériques",
                     figures.correlation_heatmap(matrix.round(2)), width=0.8 if len(cols) <= 9 else 0.95,
                     note="" if len(cols) <= 9 else "Rouge : liaison positive ; bleu : négative. Les paires fortes sont détaillées ci-dessous.")]
    if strong:
        _, a, b, r, p, n = strong[0]
        blocks.insert(0, Paragraph(
            f"La liaison la plus forte relie {a} et {b} (r = {num(r, 2)}, p {_p_text(p)}, n = {num(n, 0)}). "
            f"{plural(len([s for s in pairs if s[4] < 0.05]), 'paire est significative', 'paires sont significatives')} "
            f"au seuil de 5 % sur {len(pairs)} testées."))
        blocks.append(Table("Paires de variables les plus corrélées", ["Variable 1", "Variable 2", "r", "p", "n"],
                            [[a, b, f"{num(r, 2)}{stars(p)}", pval(p), num(n, 0)] for _, a, b, r, p, n in strong],
                            note="* p < 0,05 ; ** p < 0,01 ; *** p < 0,001. Une corrélation ne dit rien du sens de la causalité.",
                            left=(0, 1)))
        out.findings.append(Finding(f"{a} et {b} sont les plus liées (r = {num(r, 2)}).", 4))
        if len(pairs) >= 10:
            chance = max(1, round(len(pairs) * 0.05))
            out.limits.append(f"Sur {len(pairs)} paires testées, environ {chance} "
                              f"pourrai{'en' if chance > 1 else ''}t paraître significative{'s' if chance > 1 else ''} "
                              "par hasard au seuil de 5 %.")
    else:
        blocks.insert(0, Paragraph("Aucune paire de variables numériques n’atteint une corrélation de 0,3 en valeur absolue."))
    out.section = Section("Corrélations", blocks)
    return out


def _p_text(p: float) -> str:
    text = pval(p)
    return text if text.startswith("<") else f"= {text}"


