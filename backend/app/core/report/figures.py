"""
Figures du rapport, dessinées avec matplotlib dans le style de la maison :
encre noire, un seul accent vermillon, grille fine, pas de cadre superflu.
Chaque fonction renvoie un PNG (bytes) prêt à insérer en PDF, Word ou HTML.
"""

from __future__ import annotations

import io
import math
from typing import Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

INK = "#14161a"
MUTED = "#5d6470"
GRID = "#e3e5e9"
ACCENT = "#b8321f"
ACCENT_SOFT = "#f6e3df"
SERIES = [INK, ACCENT, "#2f6690", "#8c6d1f", "#5b8c5a", "#7a4e8c"]
WIDTH = 6.6  # pouces : largeur utile d'une page A4 à 2,2 cm de marge

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "axes.titlesize": 9,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "legend.frameon": False,
    "figure.dpi": 100,
    "savefig.dpi": 200,
    "axes.formatter.use_locale": False,
})


def _fr_axis(ax, axis: str = "y") -> None:
    """Graduations à la française (virgule, milliers espacés, M pour millions)."""
    def fmt(v, _pos):
        a = abs(v)
        if a >= 1e6:
            return f"{v / 1e6:.1f} M".replace(".", ",")
        if a >= 1e4:
            return f"{v:,.0f}".replace(",", " ")
        return f"{v:g}".replace(".", ",").replace("-", "−")
    target = ax.yaxis if axis == "y" else ax.xaxis
    target.set_major_formatter(matplotlib.ticker.FuncFormatter(fmt))


def _png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return buf.getvalue()


def histograms(df: pd.DataFrame, columns: Sequence[str]) -> bytes:
    """Petits multiples : une distribution par variable numérique."""
    cols = list(columns)[:12]
    ncols = 3 if len(cols) > 4 else max(1, min(len(cols), 2))
    nrows = math.ceil(len(cols) / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(WIDTH, 1.75 * nrows + 0.2), squeeze=False)
    for ax, col in zip(axes.flat, cols):
        values = pd.to_numeric(df[col], errors="coerce").dropna()
        bins = min(30, max(6, int(np.sqrt(len(values)))))
        ax.hist(values, bins=bins, color=INK, alpha=0.85, edgecolor="white", linewidth=0.4)
        ax.axvline(values.median(), color=ACCENT, linewidth=1)
        ax.set_title(col, loc="left", fontsize=8.5)
        ax.grid(axis="x", visible=False)
        ax.tick_params(labelsize=7)
        _fr_axis(ax, "x")
    for ax in list(axes.flat)[len(cols):]:
        ax.set_visible(False)
    fig.tight_layout(h_pad=1.2)
    return _png(fig)


def correlation_heatmap(matrix: pd.DataFrame) -> bytes:
    """Matrice de corrélation, échelle divergente, valeurs inscrites."""
    n = len(matrix)
    size = min(WIDTH * 0.95, 1.4 + 0.42 * n)
    fig, ax = plt.subplots(figsize=(size, size * 0.86))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("os", ["#2f6690", "#ffffff", ACCENT]).with_extremes(bad="#f1f2f4")
    values = matrix.values.astype(float).copy()
    np.fill_diagonal(values, np.nan)
    ax.imshow(values, cmap=cmap, vmin=-1, vmax=1)
    ax.set_xticks(range(n), matrix.columns, rotation=45, ha="right")
    ax.set_yticks(range(n), matrix.index)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for i in range(n):
        for j in range(n):
            v = matrix.values[i, j]
            if i != j and np.isfinite(v) and n <= 9:
                ax.text(j, i, f"{v:.2f}".replace(".", ","), ha="center", va="center",
                        fontsize=7 if n > 8 else 8, color="white" if abs(v) > 0.6 else INK)
    fig.tight_layout()
    return _png(fig)


def hbars(labels: Sequence[str], values: Sequence[float], xlabel: str = "",
          highlight: int | None = 0, signed: bool = False) -> bytes:
    """Barres horizontales triées (importance, contributions, coefficients)."""
    labels, values = list(labels)[::-1], list(values)[::-1]
    fig, ax = plt.subplots(figsize=(WIDTH * 0.8, 0.28 * len(labels) + 0.6))
    colors = [MUTED] * len(values)
    if highlight is not None and values:
        colors[len(values) - 1 - highlight] = ACCENT
    if signed:
        colors = [ACCENT if v > 0 else "#2f6690" for v in values]
        ax.axvline(0, color=INK, linewidth=0.8)
    ax.barh(labels, values, color=colors, height=0.62)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel(xlabel)
    _fr_axis(ax, "x")
    fig.tight_layout()
    return _png(fig)


def series(history: dict, *, title_y: str = "", forecast: dict | None = None,
           split_at=None, reference: tuple | None = None, extra: dict | None = None) -> bytes:
    """Série observée, prévision avec intervalle, coupure apprentissage/test, référence naïve."""
    fig, ax = plt.subplots(figsize=(WIDTH, 2.6))
    x = pd.to_datetime(history["dates"], errors="coerce") if history.get("dates_are_dates", True) else history["dates"]
    y = np.asarray(history["values"], dtype=float)
    if split_at is not None:
        ax.axvspan(split_at, x.max() if hasattr(x, "max") else max(x), color=ACCENT_SOFT, zorder=0, lw=0)
        ax.text(split_at, 1.0, " Test", transform=ax.get_xaxis_transform(), color=ACCENT, va="top", fontsize=8)
    ax.plot(x, y, color=INK, linewidth=1.1 if len(y) > 200 else 1.4, label="Observé",
            marker="o" if len(y) <= 60 else None, markersize=2.6)
    for i, (name, values) in enumerate((extra or {}).items()):
        ax.plot(x, values, color=SERIES[(i + 2) % len(SERIES)], linewidth=1, label=name)
    if forecast and forecast.get("values"):
        fx = pd.to_datetime(forecast["dates"], errors="coerce")
        ax.plot(fx, forecast["values"], color=ACCENT, linewidth=1.4, label="Prévision")
        if forecast.get("lower_ci") and forecast.get("upper_ci"):
            ax.fill_between(fx, forecast["lower_ci"], forecast["upper_ci"], color=ACCENT, alpha=0.15, lw=0,
                            label="IC 95 %")
    if reference is not None:
        rx0, rx1, rv, label = reference
        ax.hlines(rv, rx0, rx1, colors=MUTED, linestyles="--", linewidth=1.2, label=label)
    ax.set_ylabel(title_y)
    _fr_axis(ax)
    ax.legend(loc="upper left", fontsize=7.5, ncol=4)
    fig.tight_layout()
    return _png(fig)


def scree(ratios: Sequence[float], labels: Sequence[str]) -> bytes:
    """Éboulis des valeurs propres : variance expliquée et cumul."""
    fig, ax = plt.subplots(figsize=(WIDTH * 0.75, 2.3))
    pct = np.asarray(ratios, dtype=float) * 100
    ax.bar(labels, pct, color=[ACCENT] + [MUTED] * (len(pct) - 1), width=0.6)
    ax.plot(labels, np.cumsum(pct), color=INK, marker="o", markersize=3, linewidth=1)
    ax.set_ylabel("% de variance")
    ax.set_ylim(0, 105)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    return _png(fig)


def correlation_circle(loadings: dict, axes_labels: tuple[str, str], ratios: tuple[float, float]) -> bytes:
    """Cercle des corrélations sur le premier plan factoriel."""
    fig, ax = plt.subplots(figsize=(3.9, 3.9))
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, color=MUTED, linewidth=0.8))
    ax.axhline(0, color=GRID, linewidth=0.8)
    ax.axvline(0, color=GRID, linewidth=0.8)
    placed: list[tuple[float, float]] = []
    for name, coords in sorted(loadings.items(), key=lambda kv: -abs(kv[1].get(axes_labels[0], 0))):
        x, y = coords.get(axes_labels[0], 0), coords.get(axes_labels[1], 0)
        ax.annotate("", xy=(x, y), xytext=(0, 0), arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 0.9})
        lx, ly = x * 1.1, y * 1.1
        # Écarte verticalement une étiquette qui en chevaucherait une autre.
        while any(abs(lx - px) < 0.42 and abs(ly - py) < 0.09 for px, py in placed):
            ly += 0.09 if y >= 0 else -0.09
        placed.append((lx, ly))
        ax.text(lx, ly, name, fontsize=7.5, ha="right" if x < -0.2 else "left" if x > 0.2 else "center",
                va="center", color=INK)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.15, 1.15)
    ax.set_aspect("equal")
    ax.grid(False)
    ax.set_xlabel(f"{axes_labels[0]} ({ratios[0] * 100:.1f} %)".replace(".", ","))
    ax.set_ylabel(f"{axes_labels[1]} ({ratios[1] * 100:.1f} %)".replace(".", ","))
    fig.tight_layout()
    return _png(fig)


def group_boxes(groups: dict[str, Sequence[float]], ylabel: str) -> bytes:
    """Distribution d'une variable par groupe (boîtes à moustaches)."""
    names = list(groups)[:12]
    fig, ax = plt.subplots(figsize=(WIDTH * 0.8, 2.4))
    ax.boxplot([np.asarray(groups[n], dtype=float) for n in names], tick_labels=names, widths=0.5,
               patch_artist=True, showfliers=False,
               boxprops={"facecolor": "white", "color": INK}, medianprops={"color": ACCENT, "linewidth": 1.4},
               whiskerprops={"color": MUTED}, capprops={"color": MUTED})
    ax.set_ylabel(ylabel)
    ax.grid(axis="x", visible=False)
    _fr_axis(ax)
    if len(names) > 5:
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    return _png(fig)
