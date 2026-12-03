"""Moteur de rapport : contenu fidèle aux analyses lancées, rendus PDF/Word/HTML."""

import numpy as np
import pandas as pd
import pytest

from app.core.report import build_report
from app.core.report.fmt import num, pval
from app.core.report.render_docx import render_docx
from app.core.report.render_html import render_html
from app.core.report.render_pdf import render_pdf


@pytest.fixture
def df():
    rng = np.random.default_rng(0)
    n = 60
    x = rng.normal(10, 2, n)
    frame = pd.DataFrame({
        "annee": np.arange(1965, 1965 + n),
        "x": x,
        "y": 3 * x + rng.normal(0, 1, n),
        "z": rng.normal(0, 1, n),
        "groupe": rng.choice(["A", "B", "C"], n),
    })
    frame.loc[10, "z"] = 40.0  # valeur aberrante à signaler
    return frame


def _titles(report):
    return [s.title for s in report.sections]


def test_data_only_report_has_no_empty_analysis_sections(df):
    report = build_report(df, "essai.csv")
    assert _titles(report) == ["Données", "Méthode", "Corrélations", "Limites", "Annexe"]
    assert any("z" in e and "1975" in e for e in report.essentials)


def test_sections_follow_available_results(df):
    bundle = {
        "tests": [{"test": "ANOVA à un facteur", "statistic": 12.3, "p_value": 0.0004,
                   "effect_size": {"eta_squared": 0.3, "interpretation": "grand"},
                   "parameters": {"test_type": "compare_means", "value_col": "y", "group_col": "groupe"}}],
        "modeling": {
            "task_type": "regression", "target": "y",
            "ranking": [{"model_key": "linear_regression", "model_name": "Régression linéaire",
                         "metrics": {"rmse": 1.0, "mae": 0.8, "mape": 3.0, "r2": 0.9},
                         "feature_importance": [{"feature": "x", "importance": 0.9}, {"feature": "z", "importance": 0.1}]}],
            "baselines": [{"model_key": "baseline_mean", "model_name": "Référence : moyenne d'entraînement",
                           "baseline": True, "metrics": {"rmse": 6.0, "mae": 5.0, "mape": 20.0, "r2": -0.1}}],
            "diagnostics": {"beats_baseline": True, "quality_flag": "ok", "messages": []},
            "data_split": {"train_size": 48, "test_size": 12, "strategy": "random", "features": ["x", "z"]},
        },
    }
    report = build_report(df, "essai.csv", bundle)
    assert _titles(report) == ["Données", "Méthode", "Corrélations", "Tests d’hypothèse", "Modélisation",
                               "Limites", "Annexe"]
    text = " ".join(report.essentials)
    assert "y diffère significativement selon groupe" in text
    assert "83 %" in text  # gain de la régression sur la référence : 1 - 1/6


def test_all_formats_render(df):
    report = build_report(df, "essai.csv")
    assert render_pdf(report).startswith(b"%PDF")
    assert render_docx(report)[:2] == b"PK"
    html = render_html(report)
    assert html.startswith("<!DOCTYPE html>") and "Tableau 1." in html and "data:image/png;base64," in html


def test_french_number_format():
    assert num(1234567.8) == "1 234 568"
    assert num(-0.4567) == "−0,46"
    assert pval(0.00001) == "< 0,001"
    assert pval(0.0423) == "0,042"


def test_pca_drops_time_index_from_stale_result(df):
    from app.core.factor_pca import run_pca
    stale = run_pca(df, columns=["annee", "x", "y", "z"])  # ancien résultat avec l'index temporel
    report = build_report(df, "essai.csv", {"factor_analysis": {"pca": stale}})
    pca = next(s for s in report.sections if s.title == "Analyse en composantes principales")
    texts = " ".join(b.text for b in pca.blocks if hasattr(b, "text"))
    assert "annee" not in texts
    method = next(s for s in report.sections if s.title == "Méthode")
    assert any("annee, repère et non variable d’analyse, en est exclu" in b.text for b in method.blocks if hasattr(b, "text"))
