"""Une courbe dans le temps se trace en entier ; la limite « top N » reste aux catégories."""

import numpy as np
import pandas as pd

from app.api.v1.analysis.chart_data_builder import build_chart_data


def _df():
    years = np.arange(1995, 2025)
    return pd.DataFrame({"annee": years, "production": np.linspace(1.0, 2.0, len(years)),
                         "pays": [f"P{i}" for i in range(len(years))]})


def test_line_over_years_keeps_every_period():
    out = build_chart_data(_df(), "line", x_col="annee", y_cols=["production"], time_granularity="auto")
    assert len(out["data"]) == 30
    assert out["data"][-1]["x"].startswith("2024")


def test_bar_categories_still_capped():
    out = build_chart_data(_df(), "bar", x_col="pays", y_cols=["production"])
    assert len(out["data"]) == 20
