"""
Analyse en composantes principales : valeurs propres, éboulis, cercle des
corrélations et variables qui structurent chaque axe retenu.
"""

from __future__ import annotations

from app.core.report import figures
from app.core.report.context import ReportContext
from app.core.report.fmt import join_fr, num, pct
from app.core.report.model import Figure, Finding, Paragraph, Section, SectionResult, Table


def _without_markers(ctx: ReportContext, pca: dict) -> tuple[dict, list[str]]:
    """Recalcule une ACP enregistrée qui contient un repère (temps, identifiant).

    Un index temporel dans une ACP fabrique un axe « le temps passe » : un
    résultat ancien calculé avant ce filtrage ne doit pas entrer tel quel
    dans un rapport.
    """
    markers = {c for c in [ctx.time_col, *ctx.identifiers] if c}
    present = [v for v in (pca.get("loadings") or {}) if v in markers]
    if not present:
        return pca, []
    from app.core.factor_pca import run_pca
    kept = [v for v in pca["loadings"] if v not in markers and v in ctx.df.columns]
    try:
        return run_pca(ctx.df, columns=kept), present
    except ValueError:
        return {}, present


def pca_section(ctx: ReportContext) -> SectionResult | None:
    pca, dropped = _without_markers(ctx, (ctx.bundle.get("factor_analysis") or {}).get("pca") or {})
    eig = pca.get("eigenvalues") or []
    ratios = pca.get("explained_variance_ratio") or []
    labels = pca.get("component_labels") or [f"CP{i + 1}" for i in range(len(eig))]
    loadings = pca.get("loadings") or {}
    if len(eig) < 2 or not ratios:
        return None
    cumulative = pca.get("cumulative_variance") or []
    kept = max(2, sum(1 for e in eig if e >= 1))
    out = SectionResult(method=(
        f"Une analyse en composantes principales normée porte sur {pca.get('n_variables', len(loadings))} variables "
        f"et {pca.get('n_observations', '?')} observations ; les axes de valeur propre supérieure à 1 sont retenus (critère de Kaiser)."
        + (f" {join_fr(dropped)}, repère{'s' if len(dropped) > 1 else ''} et non "
           f"variable{'s' if len(dropped) > 1 else ''} d’analyse, en {'sont exclus' if len(dropped) > 1 else 'est exclu'}."
           if dropped else "")))

    def axis_vars(axis: str) -> str:
        ranked = sorted(loadings.items(), key=lambda kv: -abs(kv[1].get(axis, 0)))[:3]
        return join_fr([f"{name} ({num(v.get(axis, 0), 2)})" for name, v in ranked])

    plane = ratios[0] + ratios[1]
    text = (f"Les deux premiers axes résument {pct(plane)} de la variance. Le premier ({pct(ratios[0])}) est porté par "
            f"{axis_vars(labels[0])} ; le second ({pct(ratios[1])}) par {axis_vars(labels[1])}.")
    out.findings.append(Finding(f"Deux axes résument {pct(plane)} de la variance ; le premier oppose ou réunit "
                                f"{axis_vars(labels[0])}.", 4))
    if plane < 0.5:
        out.limits.append("Le premier plan factoriel résume moins de la moitié de la variance : "
                          "sa lecture laisse de côté une part importante de l’information.")
    rows = [[labels[i], num(eig[i], 2), pct(ratios[i]), pct(cumulative[i]) if i < len(cumulative) else "—"]
            for i in range(len(eig))]
    blocks = [Paragraph(text),
              Table("Valeurs propres et variance expliquée", ["Axe", "Valeur propre", "Variance", "Cumul"], rows,
                    row_styles=["best" if i < kept else "" for i in range(len(eig))],
                    note=f"En gras, les {kept} axes retenus."),
              Figure("Éboulis des valeurs propres", figures.scree(ratios, labels), width=0.7)]
    if loadings:
        blocks.append(Figure(f"Cercle des corrélations, plan {labels[0]} × {labels[1]}",
                             figures.correlation_circle(loadings, (labels[0], labels[1]), (ratios[0], ratios[1])),
                             width=0.55, note="Une flèche proche du cercle est bien représentée sur ce plan."))
        axes = labels[:kept]
        blocks.append(Table("Corrélations des variables avec les axes retenus", ["Variable", *axes],
                            [[name, *[num(v.get(a, 0), 2) for a in axes]] for name, v in loadings.items()],
                            note="Les corrélations supérieures à 0,5 en valeur absolue définissent l’axe."))
    out.section = Section("Analyse en composantes principales", blocks)
    return out
