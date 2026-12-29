"""Petites fonctions placées en tête du script : accès aux données, affichage, résultats."""

from __future__ import annotations

import re

from app.core.code_generation.emitter import CodeBlock, py_literal
from app.core.code_generation.moteur_embarque import Moteur

AFFICHAGE = '''\
RESULTATS = {}


def noter(cle, valeur):
    """Garde chaque résultat : RESULTATS['correlation'], RESULTATS['correlation_2']..."""
    libre, n = cle, 2
    while libre in RESULTATS:
        libre, n = f'{cle}_{n}', n + 1
    RESULTATS[libre] = valeur


def resultat_du_bloc(sortie):
    """Partie utile de la sortie d'un bloc, ou l'erreur que l'application afficherait."""
    if sortie.get('status') == 'error':
        print('ERREUR :', sortie.get('error') or sortie.get('message'))
        return {}
    if sortie.get('message'):
        print(sortie['message'])
    return sortie['result'] if sortie.get('result') is not None else sortie


def afficher(valeur, titre='', marge=0):
    """Affiche un résultat : tableaux pour les listes, une ligne par chiffre."""
    espace = '  ' * marge
    if isinstance(valeur, dict):
        if titre:
            print(f'{espace}{titre} :')
        if valeur and all(isinstance(v, dict) and not any(isinstance(x, (dict, list)) for x in v.values())
                          for v in valeur.values()):
            print(pd.DataFrame(valeur).T.to_string())
            return
        for cle, contenu in valeur.items():
            afficher(contenu, str(cle), marge + bool(titre))
    elif isinstance(valeur, (list, tuple)) and valeur and all(isinstance(v, dict) for v in valeur):
        if titre:
            print(f'{espace}{titre} :')
        if any(isinstance(x, (dict, list)) for v in valeur for x in v.values()):
            for i, element in enumerate(valeur[:30], 1):
                afficher(element, f'{titre or "element"} {i}', marge + 1)
        else:
            print(pd.DataFrame(valeur[:60]).to_string(index=False))
    elif isinstance(valeur, (list, tuple)) and len(valeur) > 40:
        print(f'{espace}{titre} : {len(valeur)} valeurs, dans RESULTATS')
    else:
        print(f'{espace}{titre} : {valeur}')
'''

# Méthode de l'accès aux données -> (fonctions du moteur, code). Dans
# l'application elles lisent la base ; ici elles travaillent sur `df`.
_METHODES: dict[str, tuple[list[tuple[str, str]], str]] = {
    "get": ([], "def get(dataset_id=None):\n    return JEU"),
    "clean": ([("app.core.cleaning", "run_cleaning_pipeline")],
              "def clean(dataset_id, pipeline):\n    global df\n    avant = df\n"
              "    df, journal = @run_cleaning_pipeline@(df.copy(), pipeline)\n"
              "    taille = lambda t: {'rows': t.shape[0], 'columns': t.shape[1]}\n    return {'shape_before': taille(avant), 'shape_after': taille(df), 'logs': journal}"),
    "ingerer_derive": ([], "def ingerer_derive(nouveau, dataset_id=None, nom=''):\n    global df\n    df = nouveau\n    return 'jeu'"),
    "run_test": ([("app.core.hypothesis_testing", "run_hypothesis_test")],
                 "def run_test(dataset_id, reglages):\n    return @run_hypothesis_test@(dataset_manager.get_df(), **reglages)"),
    "run_timeseries": ([("app.core.timeseries.univariate", "run_timeseries_analysis")],
                       "def run_timeseries(dataset_id, **reglages):\n    return @run_timeseries_analysis@(df.copy(), **reglages)"),
    "run_multivariate_timeseries": (
        [("app.core.timeseries.pipeline", "run_multivariate_timeseries_analysis")],
        "def run_multivariate_timeseries(dataset_id, **reglages):\n"
        "    return @run_multivariate_timeseries_analysis@(df.copy(), **reglages)"),
    "model_for_simulation": (
        [], "def model_for_simulation(dataset_id, cible=None):\n"
            "    return MODELES.get(cible, {}) if cible else (list(MODELES.values()) or [{}])[-1]"),
    "analyze": ([("app.core.analysis", "compute_descriptive_stats"),
                 ("app.core.analysis", "compute_correlation_matrix"), ("app.core.analysis", "compute_vif")],
                "def analyze(dataset_id):\n    jeu = dataset_manager.get_df()\n"
                "    return {'descriptive_stats': @compute_descriptive_stats@(jeu),\n"
                "            'correlations': {m: @compute_correlation_matrix@(jeu, m) for m in ('pearson', 'spearman')},\n"
                "            'vif': @compute_vif@(jeu)}"),
}


def _nommer(code: str, noms: dict[str, str]) -> str:
    """Remplace `@nom@` par le nom de la fonction dans le script."""
    return re.sub(r"@(\w+)@", lambda m: noms.get(m.group(1), m.group(0)), code)


def embarquer(blocs: list[CodeBlock], exclues: list[str]) -> tuple[list[str], list[str]]:
    """Résout les appels au moteur. Rend (imports, code) et complète le corps de chaque bloc."""
    moteur = Moteur()
    for bloc in blocs:
        if bloc.moteur:
            noms = {nom: moteur.ajouter(module, nom) for module, nom in bloc.moteur}
            bloc.body = [_nommer(ligne, noms) for ligne in bloc.body]
    acces: list[str] = []
    for methode in sorted(moteur.methodes - {"get_df"}):
        dependances, code = _METHODES[methode]
        noms = {nom: moteur.ajouter(module, nom) for module, nom in dependances}
        acces += ["", "    @staticmethod", *("    " + ligne for ligne in _nommer(code, noms).splitlines())]
    if not moteur.code:
        return [], AFFICHAGE.splitlines() if any("noter(" in "\n".join(b.body) for b in blocs) else []

    code = [
        "# " + "=" * 74,
        "# MOTEUR : les fonctions de l'application, reprises telles quelles.",
        "# Rien à modifier ici : les étapes de l'analyse et leurs réglages sont plus bas.",
        "# " + "=" * 74,
        *moteur.code, "", "",
        "JEU = {'id': 'jeu'}",
        "MODELES = {}   # modèles entraînés par ce script, par variable cible",
        f"COLONNES_EXCLUES = {py_literal(list(exclues))}",
        "", "",
        "class dataset_manager:",
        '    """Dans l\'application, cet objet lit le jeu enregistré. Ici, le jeu est `df`."""',
        "", "    @staticmethod",
        "    def get_df(dataset_id=None, cleaned=True, respect_exclusions=True):",
        "        retirees = [c for c in COLONNES_EXCLUES if c in df.columns] if respect_exclusions else []",
        "        return df.drop(columns=retirees)",
        *acces, "", "", *AFFICHAGE.splitlines(),
    ]
    filtres = ["import warnings", "warnings.filterwarnings('ignore', category=UserWarning)",
               "warnings.filterwarnings('ignore', category=FutureWarning)"]
    return ["from __future__ import annotations", *moteur.imports, *filtres], code
