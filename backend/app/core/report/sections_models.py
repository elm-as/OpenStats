"""
Modélisation prédictive : protocole de validation, comparaison aux références
naïves, classement des modèles, variables influentes et, quand il existe,
le tableau des coefficients de la régression linéaire.
"""

from __future__ import annotations

from app.core.report import figures
from app.core.report.context import ReportContext
from app.core.report.fmt import interval, join_fr, num, pval, stars
from app.core.report.model import Figure, Finding, Paragraph, Section, SectionResult, Table

SHOWN = 6
REG_COLS = [("rmse", "RMSE"), ("mae", "MAE"), ("mape", "MAPE (%)"), ("r2", "R²")]
CLS_COLS = [("accuracy", "Exactitude"), ("f1_weighted", "F1 pondéré"), ("roc_auc", "AUC")]


def model_target(bundle: dict) -> str | None:
    modeling = bundle.get("modeling") or {}
    if modeling.get("target"):
        return modeling["target"]
    for entry in bundle.get("history") or []:
        params = entry.get("parameters") or {}
        if entry.get("analysis_type") == "modeling" and params.get("target"):
            return params["target"]
    return None


def _split_text(split: dict) -> str:
    train, test = split.get("train_size"), split.get("test_size")
    if not train or not test:
        return ""
    if split.get("strategy") == "time":
        tr, te = split.get("train_time_range") or {}, split.get("test_time_range") or {}
        span = lambda r: f"{str(r.get('start'))[:4]}–{str(r.get('end'))[:4]}" if r.get("start") else ""
        return (f"Les modèles sont estimés sur les {train} premières observations{f' ({span(tr)})' if span(tr) else ''} "
                f"et évalués sur les {test} suivantes{f' ({span(te)})' if span(te) else ''}, sans mélange des périodes.")
    return f"Les modèles sont estimés sur {train} observations tirées au hasard et évalués sur les {test} restantes."


def _row(entry: dict, cols: list[tuple[str, str]]) -> list[str]:
    metrics = entry.get("metrics") or {}
    cells = []
    for key, _ in cols:
        value = metrics.get(key)
        cells.append(num(value, 1 if key == "mape" else 3 if key in ("r2", "accuracy", "f1_weighted", "roc_auc") else None))
    return cells


def models_section(ctx: ReportContext) -> SectionResult | None:
    modeling = ctx.bundle.get("modeling") or {}
    ranking = [r for r in modeling.get("ranking") or [] if isinstance(r, dict)]
    if not ranking:
        return None
    regression = modeling.get("task_type") == "regression"
    cols = REG_COLS if regression else CLS_COLS
    target = model_target(ctx.bundle) or "la variable cible"
    split = modeling.get("data_split") or {}
    features = split.get("features") or modeling.get("feature_names") or []
    best = ranking[0]
    diag = modeling.get("diagnostics") or {}
    baselines = modeling.get("baselines") or []
    out = SectionResult()

    out.method = (f"La variable {target} est {'prédite' if regression else 'classée'} à partir de "
                  f"{join_fr(features[:8]) if features else 'des autres variables'}"
                  f"{' et d’autres variables' if len(features) > 8 else ''}. {_split_text(split)} "
                  f"{len(ranking)} algorithmes sont comparés entre eux et à "
                  f"{'des prévisions naïves' if baselines else 'une référence naïve'} calculées sur la même période de test.").strip()

    intro = []
    reference = min(baselines, key=lambda b: (b.get("metrics") or {}).get("rmse", float("inf"))) if regression and baselines else None
    if regression and reference:
        ref_name = reference["model_name"].split(": ")[-1]
        best_rmse, ref_rmse = best["metrics"].get("rmse"), reference["metrics"].get("rmse")
        if diag.get("beats_baseline") is False:
            intro.append(f"Aucun modèle ne fait mieux que la {ref_name} : l’erreur quadratique moyenne du meilleur "
                         f"({best['model_name']}) est de {num(best_rmse)}, contre {num(ref_rmse)} pour cette référence.")
            out.findings.append(Finding(f"Aucun des {len(ranking)} modèles ne prévoit {target} mieux que la {ref_name} "
                                        f"(RMSE {num(best_rmse)} contre {num(ref_rmse)}).", 1))
        else:
            gain = 1 - best_rmse / ref_rmse if ref_rmse else None
            intro.append(f"{best['model_name']} obtient la plus faible erreur (RMSE = {num(best_rmse)}), "
                         f"soit {num(gain * 100, 0)} % de moins que la {ref_name}.")
            out.findings.append(Finding(f"{best['model_name']} prévoit {target} avec une erreur inférieure de "
                                        f"{num(gain * 100, 0)} % à la {ref_name}.", 1))
    elif not regression:
        acc = best["metrics"].get("accuracy")
        base = (baselines[0].get("metrics") or {}).get("accuracy") if baselines else None
        intro.append(f"{best['model_name']} classe correctement {num((acc or 0) * 100, 1)} % des observations de test"
                     + (f", contre {num(base * 100, 1)} % en prédisant toujours la classe majoritaire." if base is not None else "."))
        out.findings.append(Finding(intro[-1], 1))
    out.limits.extend(diag.get("messages") or [])

    shown = ranking[:SHOWN]
    rows = [[r.get("model_name", r.get("model_key", "")), *_row(r, cols)] for r in shown]
    styles = ["best"] + [""] * (len(shown) - 1)
    for i, b in enumerate(baselines):
        rows.append([b.get("model_name", ""), *_row(b, cols)])
        styles.append("ref sep" if i == 0 else "ref")
    note = "Classement par performance sur la période de test."
    if regression and (split.get("test_size") or 99) < 10:
        note += f" Sur {split.get('test_size')} observations de test, le R² est très instable ; comparez plutôt l’erreur aux références."
    if len(ranking) > SHOWN:
        note += f" Les {len(ranking) - SHOWN} autres modèles figurent en annexe."
    blocks = [Paragraph(" ".join(intro))] if intro else []
    blocks.append(Table(f"Performance hors échantillon des modèles de {target}", ["Modèle", *[c[1] for c in cols]],
                        rows, note=note, row_styles=styles))

    importance = best.get("feature_importance") or []
    if len(importance) >= 2:
        top = importance[:12]
        blocks.append(Figure(f"Importance des variables dans le modèle {best['model_name']}",
                             figures.hbars([f["feature"] for f in top], [f["importance"] for f in top],
                                           xlabel="Importance relative"), width=0.8))

    ols = next((r.get("regression_summary") for r in ranking if r.get("model_key") == "linear_regression"
                and r.get("regression_summary")), None) or modeling.get("regression_summary")
    if ols and ols.get("coefficients"):
        blocks.append(_ols_table(ols, target))
        sig = [c["variable"] for c in ols["coefficients"][1:] if (c.get("p_value") or 1) < 0.05]
        out.findings.append(Finding(
            f"Dans la régression linéaire, {join_fr(sig)} {'est' if len(sig) == 1 else 'sont'} associée{'s' if len(sig) > 1 else ''} "
            f"à {target} au seuil de 5 %." if sig else
            f"Aucune variable n’est associée à {target} au seuil de 5 % dans la régression linéaire.", 3))
    if len(ranking) > SHOWN:
        out.annex.append(Table(f"Classement complet des modèles de {target}", ["Rang", "Modèle", *[c[1] for c in cols]],
                               [[str(i + 1), r.get("model_name", ""), *_row(r, cols)] for i, r in enumerate(ranking)],
                               left=(1,)))
    out.section = Section("Modélisation", blocks)
    return out


def _ols_table(ols: dict, target: str) -> Table:
    rows = []
    for c in ols["coefficients"]:
        name = "Constante" if str(c.get("variable", "")).startswith("Constante") else c.get("variable", "")
        p = c.get("p_value")
        rows.append([name, f"{num(c.get('coefficient'))}{stars(p)}", num(c.get("std_error")), num(c.get("t_statistic"), 2),
                     pval(p), interval(c.get("ci_lower"), c.get("ci_upper"))])
    n, df_m, df_r = ols.get("n_observations"), ols.get("df_model"), ols.get("df_residuals")
    note = (f"Variables centrées-réduites : un coefficient est l’effet d’un écart-type. R² ajusté = {num(ols.get('r2_adjusted'), 3)}"
            + (f" ; F({df_m}, {df_r}) = {num(ols.get('f_statistic'), 2)} ; p = {pval(ols.get('f_pvalue'))}" if ols.get("f_statistic") is not None else "")
            + (f" ; n = {n}" if n else "")
            + (f" ; Durbin-Watson = {num(ols.get('durbin_watson'), 2)}" if ols.get("durbin_watson") is not None else "")
            + ". * p < 0,05 ; ** p < 0,01 ; *** p < 0,001.")
    return Table(f"Régression linéaire (moindres carrés ordinaires) de {target}",
                 ["Variable", "β", "Erreur type", "t", "p", "IC 95 %"], rows, note=note)
