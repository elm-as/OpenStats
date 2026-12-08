"""Export du canvas en Python, R et notebook, puis exécution du script Python exporté.

Le script exporté est la promesse « reproductible » de l'application : on le
lance tel quel, dans un dossier où seul le fichier de données est présent, et
on compare ce qu'il calcule à ce que l'application a affiché.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from scripts.audit_catalogue.appels import Appel, appeler_route

DELAI_EXECUTION = 900


def exporter_canvas(client, graphe: dict, langage: str, nom_fichier: str) -> Appel:
    """Demande l'export du graphe (nodes, edges) dans `langage` : python, r ou notebook."""
    charge = {"nodes": graphe.get("nodes", []), "edges": graphe.get("edges", []),
              "language": langage, "dataset_name": nom_fichier}
    appel = appeler_route(client, "POST", "/canvas/export_code", charge)
    appel.cible = f"export_code {langage}"
    return appel


def executer_script(code: str, fichier_donnees: Path, dossier: Path) -> dict:
    """Écrit le script à côté d'une copie des données et l'exécute (backend graphique inactif)."""
    if dossier.exists():
        shutil.rmtree(dossier)
    dossier.mkdir(parents=True)
    shutil.copy(fichier_donnees, dossier / fichier_donnees.name)
    script = dossier / "script_analyse.py"
    script.write_text(code, encoding="utf-8")
    environnement = {**os.environ, "MPLBACKEND": "Agg", "PYTHONIOENCODING": "utf-8"}
    try:
        execution = subprocess.run([sys.executable, script.name], cwd=dossier, capture_output=True, text=True,
                                   encoding="utf-8", errors="replace", timeout=DELAI_EXECUTION, env=environnement)
        sortie, erreur, code_retour = execution.stdout, execution.stderr, execution.returncode
    except subprocess.TimeoutExpired:
        sortie, erreur, code_retour = "", f"délai de {DELAI_EXECUTION} s dépassé", -1
    (dossier / "sortie.txt").write_text(sortie + "\n--- stderr ---\n" + erreur, encoding="utf-8")
    return {"code_retour": code_retour, "sortie": sortie[-4000:], "erreur": _derniere_erreur(erreur),
            "scores": lire_scores(sortie)}


def _derniere_erreur(texte: str) -> str:
    lignes = [ligne for ligne in texte.strip().splitlines() if ligne.strip() and "Warning" not in ligne]
    return "\n".join(lignes[-6:])


def lire_scores(sortie: str) -> dict:
    """Relève AUC, exactitude et R² dans la sortie texte du script."""
    scores = {}
    motifs = {
        "auc": r"AUC[^0-9\-]*([0-9]*\.[0-9]+)",
        "accuracy": r"accuracy\s+([0-9]*\.[0-9]+)",
        "r2": r"R(?:²|2)[^0-9\-]*(-?[0-9]*\.[0-9]+)",
    }
    for nom, motif in motifs.items():
        trouve = re.findall(motif, sortie, flags=re.IGNORECASE)
        if trouve:
            scores[nom] = float(trouve[-1])
    return scores


def variables_du_modele(code: str) -> str:
    """Ligne du script qui fixe les variables explicatives du modèle exporté."""
    for ligne in code.splitlines():
        if "select_dtypes" in ligne or re.search(r"\bX\s*=", ligne):
            return ligne.strip()
    return ""
