"""Contrôles par ligne et par modalité : ligne sentinelle, modalité isolée, zéros hors échelle."""

import numpy as np
import pandas as pd
import pytest

from app.core.cleaning import run_cleaning_pipeline
from app.core.pipeline.diagnostics import diagnose
from app.core.pipeline.remediation import run_correction_loop
from app.core.row_checks import check_rows, row_checks_report


@pytest.fixture
def survey():
    """Enquête de 600 réponses : notes 0..5, une ligne codée 1e8, deux saisies « MMMMM »."""
    rng = np.random.default_rng(0)
    n = 600
    df = pd.DataFrame({
        "Numero": np.arange(1, n + 1),
        "Gender": rng.choice(["Female", "Male"], n),
        "wifi": rng.integers(1, 6, n),
        "service": rng.integers(1, 6, n),
        "confort": rng.integers(1, 6, n),
        "distance": rng.gamma(2.0, 400.0, n).round(),
        "satisfait": rng.choice(["oui", "non"], n),
    })
    df.loc[:40, "wifi"] = 0
    df.loc[100, ["wifi", "service", "confort"]] = 1e8
    df.loc[[200, 300], "Gender"] = "MMMMM"
    return df


def _codes(findings):
    return [f.code for f in findings]


def test_sentinel_row_is_named_with_its_file_line(survey):
    sentinel = [f for f in check_rows(survey) if f.code == "sentinel_row"]
    assert len(sentinel) == 1
    assert sentinel[0].level == "critique"
    assert sentinel[0].rows[0]["line"] == 102
    assert set(sentinel[0].columns) == {"wifi", "service", "confort"}


def test_rare_modality_and_zero_scale_are_reported(survey):
    findings = check_rows(survey)
    modality = next(f for f in findings if f.code == "rare_modality")
    assert modality.columns == ("Gender",) and modality.params["values"] == ["MMMMM"]
    zeros = next(f for f in findings if f.code == "zero_outside_scale")
    assert zeros.columns == ("wifi",) and zeros.level == "methodo"


def test_clean_data_raises_nothing():
    rng = np.random.default_rng(1)
    df = pd.DataFrame({"x": rng.normal(size=500), "y": rng.gamma(2.0, 3.0, 500),
                       "g": rng.choice(["a", "b", "c"], 500), "note": rng.integers(1, 6, 500)})
    assert check_rows(df) == []


def test_long_tail_is_not_a_sentinel():
    rng = np.random.default_rng(2)
    delays = pd.Series(rng.exponential(10.0, 5000)).round()
    delays.iloc[:5] = [900, 1200, 1500, 1600, 1592]
    assert check_rows(pd.DataFrame({"retard": delays})) == []


def test_report_measures_the_influence_of_the_sentinel(survey):
    report = row_checks_report(survey)
    assert report["counts"]["critique"] == 1
    assert report["influence"]["max_shift"] > 0.5


def test_auto_cleaning_drops_sentinel_and_recodes_modality(survey):
    out, logs = run_cleaning_pipeline(survey, [{"step": "row_checks", "config": {}}])
    assert len(out) == len(survey) - 1
    assert "MMMMM" not in set(out["Gender"].dropna())
    assert (out["wifi"] == 0).sum() == 41  # les zéros ne sont recodés que sur demande
    asked, _ = run_cleaning_pipeline(survey, [{"step": "row_checks", "config": {
        "actions": ["sentinel_row", "zero_outside_scale"]}}])
    assert (asked["wifi"] == 0).sum() == 0


def test_correction_loop_drops_the_sentinel_before_any_transformation(survey):
    issues = diagnose(survey, target="satisfait")
    assert issues[0].code == "sentinel_row" and issues[0].blocks_modeling
    report, out = run_correction_loop(survey, target="satisfait")
    first = [a["action"] for a in report["iterations"][0]["applied"]]
    assert set(first) <= {"drop_rows", "recode_missing"}
    assert out["wifi"].max() <= 5


def test_continuous_heavy_tail_is_not_a_sentinel():
    """Dépôts bancaires : les géants sont loin, mais la traîne est continue jusqu'à eux."""
    rng = np.random.default_rng(3)
    deposits = pd.Series(np.exp(rng.normal(12, 3.5, 20000)))
    assert deposits.max() > 100 * deposits.quantile(0.99)
    assert [f for f in check_rows(pd.DataFrame({"depots": deposits})) if f.code == "sentinel_row"] == []


def test_rare_but_legitimate_category_is_never_recoded():
    regions = ["Europe"] * 120 + ["Afrique"] * 106 + ["Micronesia"] * 2 + ["Australasia"] * 2
    df = pd.DataFrame({"region": regions, "x": np.arange(230.0), "y": np.arange(230.0) * 2})
    findings = check_rows(df)
    assert [f.code for f in findings] == ["rare_category"]
    out, _ = run_cleaning_pipeline(df, [{"step": "row_checks", "config": {}}])
    assert (out["region"] == "Micronesia").sum() == 2
