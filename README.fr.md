<div align="center">

# OpenStats

**Plateforme d'analyse statistique, d'économétrie et de Machine Learning 100 % locale.**  
*Aucun cloud imposé. Moteur DuckDB. Graphiques prêts pour publication. Export Python, R & Jupyter.*

[![English](https://img.shields.io/badge/Lang-English-1e293b?style=for-the-badge)](README.md)
[![Français](https://img.shields.io/badge/Lang-Fran%C3%A7ais-0f172a?style=for-the-badge)](README.fr.md)
[![Release](https://img.shields.io/badge/Version-v1.0.0--rc.5-0891b2?style=for-the-badge&logo=github&logoColor=white)](https://github.com/elm-as/OpenStats/releases/tag/v1.0.0-rc.5)
[![Windows Desktop](https://img.shields.io/badge/T%C3%A9l%C3%A9charger-Windows_.exe-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/elm-as/OpenStats/releases/latest)
[![Licence AGPLv3](https://img.shields.io/badge/Licence-AGPLv3-10b981?style=for-the-badge)](#licence)

[**Télécharger l'installeur Windows (`OpenStats_Setup_v1.0.0-rc.5.exe`)**](https://github.com/elm-as/OpenStats/releases/latest) · [**Guide Utilisateur**](docs/USER_GUIDE.md) · [**Architecture Technique**](docs/TECHNICAL_ARCHITECTURE.md)

<br/>

<img src="docs/images/donnees.png" alt="Module Données d'OpenStats : tableur, liste des variables et choix du jeu de données" width="96%" />

</div>

---

## Pourquoi choisir OpenStats ?

Là où la plupart des outils imposent de choisir entre simplicité visuelle (SPSS, Jamovi) et profondeur analytique (Python, R), **OpenStats réunit les deux en local sur votre machine, sans compte ni télémétrie.**

- **Méthodologie itérative autocorrectrice (11 étapes)** : Diagnostique asymétrie, valeurs extrêmes et manquantes, teste les remèdes, **annule automatiquement toute correction sans gain réel**, et compare 15 modèles ML + 6 prévisionnistes à une **référence naïve**.
- **Rapports d'analyse rédigés** : Le rapport suit les analyses réellement lancées : méthode, résultats chiffrés, tableaux et figures numérotés, limites et annexe de reproductibilité, avec vos propres graphiques. Export **PDF**, **Word** ou **HTML**.
- **Graphiques de niveau publication (Clair & Sombre)** : Palette accessible Okabe-Ito, Forest Plots (`coefplot` β ± IC 95 %), courbes de survie Kaplan-Meier, Love Plots, grilles IRF/FEVD et exports HD PNG (`3×`) / SVG / CSV.
- **Du Visuel au Code Reproductible** : Assemblez vos flux SQL DuckDB, nettoyages et modèles sur le Canvas Nodal, puis exportez en un clic vers **Python (`.py`)**, **R (`.R`)**, **Jupyter (`.ipynb`)**, **PDF**, **DOCX** ou **PPTX**.
- **Application Desktop Windows Autonome** : Un seul installeur (`OpenStats_Setup_v1.0.0-rc.5.exe`) embarquant Python, DuckDB, Scikit-Learn, XGBoost, LightGBM, Statsmodels et SHAP sans prérequis système.

---

## Aperçu de l'interface

OpenStats tient en cinq modules, toujours accessibles depuis la barre de gauche (Alt+1 à Alt+5) : **Données**, **Analyser**, **Auto**, **Flux** et **Rapport**. Chaque écran montre une tâche à la fois, le détail s'ouvre à la demande.

<table>
  <tr>
    <td width="50%">
      <img src="docs/images/analyser.png" alt="Module Analyser : catalogue des méthodes en huit familles" />
      <p align="center"><b>Analyser</b> : les méthodes rangées en huit familles (décrire, relier, comparer, modéliser, réduire, temps, simuler, scripts), avec recherche et choix des colonnes prises en compte.</p>
    </td>
    <td width="50%">
      <img src="docs/images/auto.png" alt="Module Auto : choisir une cible, OpenStats construit le pipeline" />
      <p align="center"><b>Auto</b> : on choisit ce qu'on cherche à expliquer et la profondeur (Express, Standard, Rigoureux), OpenStats enchaîne profilage, tests et modèles comparés.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/images/flux.png" alt="Module Flux : éditeur visuel de pipeline" />
      <p align="center"><b>Flux</b> : éditeur de pipeline par glisser-déposer, avec gabarits, puis export en Python, R ou Notebook.</p>
    </td>
    <td width="50%">
      <img src="docs/images/rapport.png" alt="Module Rapport : aperçu du document et export" />
      <p align="center"><b>Rapport</b> : rapport rédigé qui suit les analyses lancées, avec aperçu en direct et export PDF, Word ou HTML.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/images/graphique.png" alt="Créateur de graphiques : douze types, axes choisis dans vos colonnes" />
      <p align="center"><b>Graphiques</b> : douze types construits à partir de vos colonnes, à joindre au rapport ou à exporter en PNG, SVG ou CSV.</p>
    </td>
    <td width="50%">
      <img src="docs/images/graphique-sombre.png" alt="Le même créateur de graphiques en thème sombre" />
      <p align="center"><b>Thème sombre</b> : chaque écran existe en clair et en sombre, avec Ctrl+Shift+T pour basculer.</p>
    </td>
  </tr>
</table>

<div align="center">
  <img src="docs/images/telephone.png" alt="OpenStats sur téléphone : données, analyses et rapport" width="80%" />
  <p><b>Sur téléphone aussi</b> : la navigation passe sous le pouce et les tableaux défilent dans leur cadre. Vérifié de 320 à 2560 px de large.</p>
</div>

---

## Couverture analytique

| Domaine | Fonctionnalités |
|---|---|
| **Données & SQL** | CSV, Excel multi-feuilles, JSON/JSONL, Parquet (validation *magic bytes*), **SQL DuckDB** intégré, versionnement des jeux de données |
| **Tests & Puissance** | Shapiro-Wilk, Student/Welch, Mann-Whitney, ANOVA, Kruskal-Wallis, Tukey HSD, Games-Howell, Khi-2, Fisher, **équivalence TOST**, **puissance & MDE** |
| **Économétrie & Causalité** | OLS robuste (HC1/HC3), VIF & diagnostics résiduels, régression quantile, Poisson / Binomiale Nég., **Panel FE/RE + Hausman**, **Kaplan-Meier & Cox**, **PSM + Love Plot, DiD, 2SLS** |
| **Séries Temporelles** | ADF/KPSS, décomposition saisonnière, **ARIMA, SARIMA, Prophet, Holt-Winters**, **VAR, VECM, ARDL, BVAR, Johansen, Granger, IRF & FEVD** |
| **Factoriel & ML** | ACP, AFC, ACM (biplots, cercles de corrélation), 15 modèles supervisés, K-Means/DBSCAN, **explicabilité SHAP**, Monte Carlo & Bootstrap |
| **Exports & Rapports** | Scripts autonomes **Python (`.py`)**, **R (`.R`)**, **Jupyter (`.ipynb`)**, rapports **PDF (ReportLab)**, **Word (DOCX)**, **PowerPoint (PPTX)**, **Excel** |

---

## Démarrage rapide

### Option 1 : Installeur Windows autonome (Recommandé)

Téléchargez et lancez **`OpenStats_Setup_v1.0.0-rc.5.exe`** depuis [**GitHub Releases**](https://github.com/elm-as/OpenStats/releases/latest). Aucun prérequis Python ou Node.js requis.

### Option 2 : Lancer depuis les sources

```bash
git clone https://github.com/elm-as/OpenStats.git && cd OpenStats

# Terminal 1 : Backend analytique Python (Python 3.10+)
cd backend && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt && python run.py

# Terminal 2 : Frontend React + Vite (Node 18+)
cd frontend && npm install && npm run dev
```

<details>
<summary><b>Compiler l'installeur Desktop et lancer les suites de tests</b></summary>

```bash
# Compilation complète PyInstaller + Electron + Inno Setup -> frontend/release/OpenStats_Setup_v1.0.0-rc.5.exe
python scripts/build_installer.py --rebuild-backend

# Validation qualité & tests
cd backend && python -m pytest tests -p no:qt -q
cd frontend && npx tsc -b && npx vitest run
# Contrôles dans le navigateur (backend et interface lancés) : 17 tailles d'écran, graphiques, Flux, panne du serveur
cd frontend && npx playwright test e2e/tailles-ecran.spec.ts
python scripts/check_line_counts.py   # Audit strict ElmasCore <= 350 lignes/fichier
```

</details>

---

## Garanties statistiques & portée

OpenStats documente explicitement ce qui est vérifié par tests automatisés et ses limites d'utilisation (détails complets dans [`ARCHITECTURE.md`](ARCHITECTURE.md)) :

| Garantie / Limite | Statut |
|---|---|
| **Annulation des corrections sans gain** | Vérifiée : toute remédiation inefficace ou dégradante est annulée automatiquement |
| **Protection de la variable cible** | Garde-fou strict à la sélection et lors de l'application des remèdes |
| **Comparaison à une référence naïve** | Aucun score ML ou prévisionniste n'est présenté sans sa baseline |
| **Zéro erreur avalée** | 61 tests AST interdisent `except Exception` silencieux (`statistical_attempt.py`) |
| **Périmètre d'exécution local** | Le code Python tourne dans un processus séparé, avec une liste de modules autorisés et 30 s au plus. Il est refusé dans la version en ligne, qui a plusieurs comptes |
| **Parité du code exporté** | Le script Python embarque le code même du moteur : chaque bloc d'analyse est lancé dans l'application et dans son script, puis comparé chiffre par chiffre. R est écrit à la main et comparé sur 22 cas ; les blocs que R ne peut pas égaler (Isolation Forest, t-SNE, GARCH, DBSCAN, simulation) le disent dans le script |

---

<details>
<summary><b>Documentation & Charte d'ingénierie ElmasCore</b></summary>

- [**Guide Utilisateur (`docs/USER_GUIDE.md`)**](docs/USER_GUIDE.md) : Manuel complet des workspaces et méthodes statistiques
- [**Architecture Technique (`docs/TECHNICAL_ARCHITECTURE.md`)**](docs/TECHNICAL_ARCHITECTURE.md) : IPC, jetons de session, DuckDB zero-copy, chaîne PyInstaller/Inno Setup
- [**Guide Desktop (`DESKTOP_GUIDE.md`)**](DESKTOP_GUIDE.md) : Compilation de l'installeur Windows
- [**Moteurs d'analyse (`ARCHITECTURE.md`)**](ARCHITECTURE.md) & [**Charte (`ELMAS.md`)**](ELMAS.md) : Découpage par domaine et plafond strict à 350 lignes

</details>

## Licence

Distribué sous licence **AGPLv3** : *local-first*, open-source, sans compte obligatoire ni envoi de vos données vers le cloud.

<div align="center">
  <sub><b>ELMAS CORE LABORATORY</b> : <i>« From Data to Systems »</i></sub>
</div>
