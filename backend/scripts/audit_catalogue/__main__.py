"""Audit du catalogue complet d'OpenStats.

    cd backend
    python -m scripts.audit_catalogue --fichier-pieges <enquete.xlsx> [--familles decrire,temps] [--sans-pieges]

Exécute chaque analyse sur le jeu prévu pour elle (corpus `data/demo/`),
compare aux valeurs vraies, puis soumet un fichier piège à l'application.
Rien n'est écrit dans la base ni dans les dossiers de données réels.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
import warnings
from datetime import date
from pathlib import Path

from scripts.audit_catalogue.environnement import creer_application, preparer_environnement
from scripts.audit_catalogue.verites import CAS_VERITE as _CAS_VERITE
from scripts.audit_catalogue.verites import CONTROLES

RACINE = Path(__file__).resolve().parents[3]
CORPUS = RACINE / "data" / "demo"
SORTIE = RACINE / "docs" / "audits"


def _lire_arguments() -> argparse.Namespace:
    analyseur = argparse.ArgumentParser(description="Audit du catalogue complet d'OpenStats")
    analyseur.add_argument("--fichier-pieges", type=Path, help="classeur de l'enquête de satisfaction (feuille Data)")
    analyseur.add_argument("--familles", default="", help="familles séparées par des virgules (toutes par défaut)")
    analyseur.add_argument("--sans-pieges", action="store_true", help="ne pas soumettre le fichier piège")
    analyseur.add_argument("--sortie", type=Path, default=SORTIE)
    return analyseur.parse_args()


def _juger(cas, appel, controles: dict) -> tuple[str, str, str]:
    """Verdict, type de contrôle et constat d'un cas exécuté."""
    if appel.statut == 404 or "introuvable" in appel.erreur.lower() or "No module named" in appel.erreur:
        return "Injoignable", "exécution", appel.erreur
    if not appel.reussi:
        return "Échec", "exécution", appel.erreur
    controle = controles.get(cas.nom)
    if controle is None:
        return "OK", "exécution", ""
    try:
        verdict, constat = controle(appel.corps)
    except Exception as exc:  # noqa: BLE001  un corps inattendu est un écart, pas un arrêt de l'audit
        verdict, constat = "Écart", f"réponse inattendue pour le contrôle : {type(exc).__name__}: {exc}"
    return verdict, "valeur vraie" if cas.nom in _CAS_VERITE else "cohérence", constat


def executer_catalogue(contexte, familles: list[str]) -> list[dict]:
    """Exécute tous les cas, dans l'ordre, et renvoie une ligne de résultat par cas."""
    from scripts.audit_catalogue.cas import executer_cas
    from scripts.audit_catalogue.catalogue import construire_catalogue

    lignes = []
    for cas in construire_catalogue(familles or None):
        appel, duree = executer_cas(cas, contexte)
        verdict, controle, constat = _juger(cas, appel, CONTROLES)
        lignes.append({"famille": cas.famille, "nom": cas.nom, "voie": appel.voie, "cible": appel.cible,
                       "jeu": cas.jeu, "statut": appel.statut, "duree": round(duree, 2), "verdict": verdict,
                       "controle": controle, "constat": constat, "erreur": appel.erreur})
        print(f"{verdict:12} {duree:7.1f}s  {cas.famille:26} {cas.nom}", flush=True)
    return lignes


def _commit() -> tuple[str, str]:
    def lire(*args):
        return subprocess.run(["git", *args], capture_output=True, text=True, cwd=RACINE).stdout.strip()

    return lire("rev-parse", "--abbrev-ref", "HEAD"), lire("rev-parse", "--short", "HEAD")


def main() -> int:
    """Point d'entrée : prépare l'environnement isolé, exécute, écrit les résultats."""
    warnings.filterwarnings("ignore")
    arguments = _lire_arguments()
    dossier = preparer_environnement()
    application = creer_application()
    from scripts.audit_catalogue.cas import Contexte
    from scripts.audit_catalogue.pieges import auditer_pieges
    from scripts.audit_catalogue.rapport import ecrire_json, ecrire_matrice

    chemins = {cle: (CORPUS / f"openstats_{cle}.csv", None) for cle in ("clients", "series", "panel")}
    if not all(chemin.exists() for chemin, _ in chemins.values()):
        # Le corpus n'est pas versionné : on le régénère (générateurs déterministes).
        from scripts.demo_dataset.__main__ import main as generer_corpus
        generer_corpus(["demo_dataset", str(CORPUS)])
    contexte = Contexte(application.test_client(), chemins)
    debut = time.perf_counter()
    familles = [f.strip() for f in arguments.familles.split(",") if f.strip()]
    with application.app_context():
        lignes = executer_catalogue(contexte, familles)
        pieges, observations = [], {}
        if arguments.fichier_pieges and not arguments.sans_pieges:
            pieges, observations = auditer_pieges(contexte, arguments.fichier_pieges.resolve(), dossier)
    branche, commit = _commit()
    entete = {"date": date.today().isoformat(), "branche": branche, "commit": commit,
              "duree_totale": time.perf_counter() - debut}
    base = arguments.sortie / f"audit-catalogue-{date.today():%Y-%m}"
    ecrire_json(base.with_suffix(".json"), {"entete": entete, "cas": lignes, "pieges": pieges})
    ecrire_json(dossier / "observations_pieges.json", observations)
    ecrire_matrice(base.parent / f"{base.name}-annexe.md", lignes, pieges, entete)
    print(f"\n{len(lignes)} cas, {len(pieges)} pièges. Résultats : {base}.json et {base.name}-annexe.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
