"""Graphiques ajoutés au rapport : stockage par jeu de données, PNG uniquement."""

import base64
import io

import matplotlib
import pytest

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from app.config import Config  # noqa: E402
from app.services import report_service  # noqa: E402


@pytest.fixture
def png_b64():
    fig, ax = plt.subplots(figsize=(2, 1))
    ax.plot([1, 2, 3])
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def test_add_list_remove(tmp_path, monkeypatch, png_b64):
    monkeypatch.setattr(Config, "REPORTS_DIR", str(tmp_path))
    item = report_service.add_figure("ds1", "Prix moyen par année", png_b64)
    listed = report_service.list_figures("ds1")
    assert [f["caption"] for f in listed] == ["Prix moyen par année"]
    assert report_service.list_figures("autre") == []
    assert report_service.remove_figure("ds1", item["id"])
    assert report_service.list_figures("ds1") == []


def test_rejects_non_png(tmp_path, monkeypatch):
    monkeypatch.setattr(Config, "REPORTS_DIR", str(tmp_path))
    with pytest.raises(ValueError):
        report_service.add_figure("ds1", "x", base64.b64encode(b"<svg/>").decode())


def test_keeps_latest(tmp_path, monkeypatch, png_b64):
    monkeypatch.setattr(Config, "REPORTS_DIR", str(tmp_path))
    monkeypatch.setattr(report_service, "MAX_FIGURES", 2)
    for i in range(3):
        report_service.add_figure("ds1", f"g{i}", png_b64)
    assert [f["caption"] for f in report_service.list_figures("ds1")] == ["g1", "g2"]
