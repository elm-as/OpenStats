# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules, collect_all, collect_dynamic_libs, collect_data_files
import importlib.util
import os
import sys
from pathlib import Path

# Résolution portable du répertoire backend quel que soit le répertoire courant (CWD)
SPECDIR = Path(SPECPATH).resolve() if 'SPECPATH' in globals() else Path(__file__).resolve().parent

# Assurer la présence du dossier backend dans sys.path pour les imports de compilation
if str(SPECDIR) not in sys.path:
    sys.path.insert(0, str(SPECDIR))

datas = []
binaries = []
hiddenimports = ['engineio.async_drivers.threading']
hiddenimports += collect_submodules('app')
# Fichiers de l'application qui ne sont pas du Python (jeux d'exemple) : PyInstaller
# ne suit que les imports, sans cette ligne ils manquent dans la version installée.
datas += collect_data_files('app')
# Sources du moteur : le script exporté contient le code même des calculs, et la
# version installée n'embarque sinon que des modules compilés.
for _racine in ('app/core', 'app/api/v1/canvas/nodes', 'app/api/v1/analysis', 'app/services'):
    for _source in (SPECDIR / _racine).rglob('*.py'):
        datas.append((str(_source), str(Path('sources_moteur') / _source.parent.relative_to(SPECDIR))))
tmp_ret = collect_all('duckdb')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

# Les moteurs d'analyse importent ces bibliotheques a l'interieur des fonctions,
# pour ne pas ralentir le demarrage. PyInstaller analyse les imports statiques :
# sans cette declaration, elles seraient absentes du binaire et les modeles
# correspondants echoueraient silencieusement chez l'utilisateur final.
# La liste derive du registre unique (app/core/bibliotheques_optionnelles.py) :
# recopier les noms ici les ferait diverger au premier ajout de dependance.
_registre = str(SPECDIR / 'app' / 'core' / 'bibliotheques_optionnelles.py')
_spec = importlib.util.spec_from_file_location('bibliotheques_optionnelles', _registre)
_module = importlib.util.module_from_spec(_spec)
# L'enregistrement prealable est indispensable : le decorateur @dataclass
# resout son module via sys.modules pendant l'execution du fichier.
sys.modules['bibliotheques_optionnelles'] = _module
_spec.loader.exec_module(_module)

for _optional in _module.MODULES:
    try:
        # Exclure les suites de test (ex: xgboost.testing echoue sans hypothesis)
        _submods = collect_submodules(_optional, on_error='ignore', filter=lambda name: 'testing' not in name and 'tests' not in name)
        _datas = collect_data_files(_optional)
        _binaries = collect_dynamic_libs(_optional)
        datas += _datas
        binaries += _binaries
        hiddenimports += _submods
    except Exception as _err:
        print(f"[Avertissement] Echec collecte {_optional}: {_err}", file=sys.stderr)

# Le logiciel Desktop fonctionne en mode local et autonome sans DRM ni secret de licence.

hiddenimports += [
    'sklearn.ensemble', 'sklearn.linear_model', 'sklearn.svm', 'sklearn.neighbors',
    'sklearn.feature_selection', 'sklearn.model_selection', 'sklearn.decomposition',
    'statsmodels.tsa.arima.model', 'statsmodels.tsa.holtwinters',
    'statsmodels.tsa.stattools', 'statsmodels.stats.diagnostic',
    'statsmodels.stats.multitest', 'statsmodels.stats.outliers_influence',
    # Modules d'inference ajoutes en 1.3.0 : puissance, post-hoc, diagnostics,
    # regression quantile, modeles de comptage.
    'statsmodels.stats.power', 'statsmodels.stats.multicomp',
    'statsmodels.stats.stattools', 'statsmodels.regression.quantile_regression',
    'statsmodels.genmod.families', 'statsmodels.discrete.discrete_model',
    'statsmodels.tsa.seasonal', 'arch.univariate', 'shap',
]


a = Analysis(
    [str(SPECDIR / 'run_desktop.py')],
    pathex=[str(SPECDIR)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'torch', 'tensorflow', 'PySide6', 'PyQt5', 'django', 'skimage', 'pygame', 'nltk',
        'jupyter', 'notebook', 'nbconvert', 'sympy', 'PIL.SpiderImagePlugin',
        'transformers', 'spacy', 'thinc', 'bitsandbytes', 'yt_dlp', 'cv2',
        'IPython', 'pytest',
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='openstats-backend',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='openstats-backend',
)
