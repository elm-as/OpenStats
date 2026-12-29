<div align="center">

# OpenStats

**Local-first statistical analysis, econometrics, and machine learning studio.**  
*Zero cloud lock-in. DuckDB speed. Publication-grade plots. Python, R & Jupyter export.*

[![English](https://img.shields.io/badge/Lang-English-0f172a?style=for-the-badge)](README.md)
[![Français](https://img.shields.io/badge/Lang-Fran%C3%A7ais-1e293b?style=for-the-badge)](README.fr.md)
[![Release](https://img.shields.io/badge/Release-v1.0.0--rc.4-0891b2?style=for-the-badge&logo=github&logoColor=white)](https://github.com/elm-as/OpenStats/releases/tag/v1.0.0-rc.4)
[![Windows Desktop](https://img.shields.io/badge/Download-Windows_.exe-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/elm-as/OpenStats/releases/latest)
[![License AGPLv3](https://img.shields.io/badge/License-AGPLv3-10b981?style=for-the-badge)](#license)

[**Download Windows Installer (`OpenStats_Setup_v1.0.0-rc.4.exe`)**](https://github.com/elm-as/OpenStats/releases/latest) · [**User Guide (FR)**](docs/USER_GUIDE.md) · [**Technical Architecture (FR)**](docs/TECHNICAL_ARCHITECTURE.md)

<br/>

<img src="docs/images/donnees.png" alt="OpenStats Data module: spreadsheet, variable list and dataset switcher" width="96%" />

</div>

---

## Why OpenStats?

Most tools force a trade-off between point-and-click simplicity (SPSS, Jamovi) and analytical depth (Python, R). **OpenStats gives you both on your own hardware, with zero telemetry and zero account required.**

- **Self-Correcting 11-Step Methodology**: Diagnoses skewness, outliers and missingness, tests remediations, **automatically rolls back fixes that worsen quality**, and benchmarks 15 ML + 6 forecasting models against a **naïve baseline**.
- **Written Analysis Reports**: The report follows the analyses you actually ran: method, numeric results, numbered tables and figures, limitations and a reproducibility annex, plus your own charts. Export to **PDF**, **Word** or **HTML**.
- **Publication-Grade Visuals (Dark & Light)**: Okabe-Ito colorblind-safe palette, Forest Plots (`coefplot` β ± 95% CI), Kaplan-Meier survival curves, Love Plots, VAR/IRF grids, and 3× HD PNG / SVG / CSV export.
- **Visual Canvas -> Real Code**: Wire DuckDB SQL, cleaning, econometric models, and Python scripts visually, then export topologically ordered **`.py`**, **`.R`**, **`.ipynb`**, **PDF**, **DOCX**, or **PPTX**.
- **Standalone Windows Desktop App**: Ships as a single Electron + PyInstaller installer (`OpenStats_Setup_v1.0.0-rc.4.exe`) with Python, DuckDB, Scikit-Learn, XGBoost, LightGBM, Statsmodels, and SHAP bundled inside.

---

## Interface Tour

OpenStats is organised in five modules, always reachable from the left bar (Alt+1 to Alt+5): **Data**, **Analyze**, **Auto**, **Flow** and **Report**. Each screen shows one task at a time; details open on demand.

<table>
  <tr>
    <td width="50%">
      <img src="docs/images/analyser.png" alt="Analyze module: method catalogue in eight families" />
      <p align="center"><b>Analyze</b>: methods grouped in eight families (describe, relate, compare, model, reduce, time, simulate, scripts), with search and the columns in scope.</p>
    </td>
    <td width="50%">
      <img src="docs/images/auto.png" alt="Auto module: choose a target, OpenStats builds the pipeline" />
      <p align="center"><b>Auto</b>: pick what to explain, choose a depth (Express, Standard, Rigorous) and OpenStats chains profiling, tests and compared models.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/images/flux.png" alt="Flow module: visual pipeline editor" />
      <p align="center"><b>Flow</b>: drag-and-drop pipeline editor with templates, then export to Python, R or Notebook.</p>
    </td>
    <td width="50%">
      <img src="docs/images/rapport.png" alt="Report module: live document preview and export" />
      <p align="center"><b>Report</b>: written report that follows the analyses you ran, with a live preview and PDF, Word or HTML export.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/images/graphique.png" alt="Chart builder: twelve chart types, axes picked from your columns" />
      <p align="center"><b>Charts</b>: twelve chart types built from your columns, then added to the report or exported as PNG, SVG or CSV.</p>
    </td>
    <td width="50%">
      <img src="docs/images/graphique-sombre.png" alt="The same chart builder in dark theme" />
      <p align="center"><b>Dark theme</b>: every screen exists in light and dark, switch with Ctrl+Shift+T.</p>
    </td>
  </tr>
</table>

<div align="center">
  <img src="docs/images/telephone.png" alt="OpenStats on a phone: data, analyses and report" width="80%" />
  <p><b>On a phone too</b>: navigation moves under the thumb and tables scroll inside their frame. Checked from 320 to 2560 px wide.</p>
</div>

---

## What's Included

| Domain | Capabilities |
|---|---|
| **Data & SQL** | CSV, multi-sheet Excel, JSON/JSONL, Parquet (magic-byte validated), embedded **DuckDB SQL**, dataset versioning & rollback |
| **Hypothesis & Power** | Shapiro-Wilk, Student/Welch t, Mann-Whitney, ANOVA, Kruskal-Wallis, Tukey HSD, Games-Howell, Chi², Fisher, **TOST equivalence**, **MDE & sample-size power** |
| **Econometrics & Causality** | Robust OLS (HC1/HC3), VIF & residual diagnostics, Quantile regression, Poisson / NegBin, **Panel FE/RE + Hausman**, **Kaplan-Meier & Cox PH**, **PSM + Love Plot, Diff-in-Diff, 2SLS** |
| **Time Series** | ADF/KPSS stationarity, seasonal decomposition, **ARIMA, SARIMA, Prophet, Holt-Winters**, **VAR, VECM, ARDL, BVAR, Johansen, Granger, IRF & FEVD** |
| **Factor Analysis & ML** | PCA, CA, MCA (biplots, correlation circles, scree), 15 supervised ML classifiers/regressors, K-Means/DBSCAN, **SHAP explainability**, Monte Carlo & Bootstrap |
| **Export & Reporting** | Autonomous **Python (`.py`)**, **R (`.R`)**, **Jupyter (`.ipynb`)**, **PDF (ReportLab)**, **Word (DOCX)**, **PowerPoint (PPTX)**, **Excel** |

---

## Quick Start

### Option 1: Windows Desktop Installer (Recommended)

Download and run **`OpenStats_Setup_v1.0.0-rc.4.exe`** from [**GitHub Releases**](https://github.com/elm-as/OpenStats/releases/latest). No Python or Node.js installation required.

### Option 2: Run from Source

```bash
git clone https://github.com/elm-as/OpenStats.git && cd OpenStats

# Terminal 1: Python Analytics Backend (Python 3.10+)
cd backend && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt && python run.py

# Terminal 2: React + Vite Frontend (Node 18+)
cd frontend && npm install && npm run dev
```

<details>
<summary><b>Build Desktop Installer & Run Verification Suites</b></summary>

```bash
# Build PyInstaller backend + Electron + Inno Setup installer -> frontend/release/OpenStats_Setup_v1.0.0-rc.4.exe
python scripts/build_installer.py --rebuild-backend

# Run quality & test suites
cd backend && python -m pytest tests -p no:qt -q
cd frontend && npx tsc -b && npx vitest run
# Browser checks (backend and frontend running): 17 screen sizes, charts, Flow, server outage
cd frontend && npx playwright test e2e/tailles-ecran.spec.ts
python scripts/check_line_counts.py   # ElmasCore strict <= 350 lines/file check
```

</details>

---

## Statistical Guarantees & Scope

OpenStats explicitly documents both what is test-verified and what its boundaries are (full details in [`ARCHITECTURE.md`](ARCHITECTURE.md)):

| Guarantee / Boundary | Status |
|---|---|
| **Rollback on zero-gain fixes** | Verified in pipeline loop: harmful or ineffective remedies are reverted automatically |
| **Protected target variable** | Target column cannot be dropped during remediation or selection |
| **Baseline comparison** | Every ML & forecasting score is benchmarked against a naïve reference |
| **No swallowed errors** | 61 AST tests forbid bare `except Exception` in statistical engines (`statistical_attempt.py`) |
| **Local execution boundary** | Custom Python runs in a separate process with a module allowlist and a 30 s limit. It is refused on the online version, which has several accounts |
| **Generated code parity** | Exported Python embeds the app's own engine code: every analysis block is run in the app and in its script, then compared figure by figure. R is handwritten and compared on 22 cases; blocks R cannot match (Isolation Forest, t-SNE, GARCH, DBSCAN, simulation) say so in the script |

---

<details>
<summary><b>Documentation & Engineering Standards (ElmasCore)</b></summary>

- [**User Guide (`docs/USER_GUIDE.md`)**](docs/USER_GUIDE.md): Complete workspace & statistical methods manual (FR)
- [**Technical Architecture (`docs/TECHNICAL_ARCHITECTURE.md`)**](docs/TECHNICAL_ARCHITECTURE.md): IPC, session tokens, DuckDB zero-copy, PyInstaller/Inno Setup pipeline (FR)
- [**Desktop Build Guide (`DESKTOP_GUIDE.md`)**](DESKTOP_GUIDE.md): Windows packaging instructions (FR)
- [**Analysis Engines Design (`ARCHITECTURE.md`)**](ARCHITECTURE.md) & [**Engineering Charter (`ELMAS.md`)**](ELMAS.md): Strict domain layering & 350-line file ceiling

</details>

## License

Released under **AGPLv3**: local-first, open-source, no paywall, no forced cloud uploads.

<div align="center">
  <sub><b>ELMAS CORE LABORATORY</b>: <i>"From Data to Systems"</i></sub>
</div>
