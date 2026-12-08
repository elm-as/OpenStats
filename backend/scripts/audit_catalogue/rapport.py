"""Écriture des résultats : JSON brut complet et matrice de couverture en Markdown.

La matrice est générée ; l'analyse (défauts classés, causes, palier 3) est
rédigée à la main dans le rapport principal à partir de ces deux fichiers.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from scripts.audit_catalogue.cas import VERDICTS


RACINE_DEPOT = Path(__file__).resolve().parents[3]
# Racine du dépôt quels que soient la casse et l'échappement des séparateurs (traces imbriquées).
MOTIF_RACINE = re.compile(r"(?:\\+|/)".join(re.escape(partie) for partie in RACINE_DEPOT.parts[1:])
                          .join([re.escape(RACINE_DEPOT.drive) + r"(?:\\+|/)", ""]), re.IGNORECASE)


def anonymiser(texte: str) -> str:
    """Remplace la racine locale du dépôt par <depot>."""
    return MOTIF_RACINE.sub("<depot>", texte)


def ecrire_json(chemin: Path, contenu: dict) -> None:
    """JSON lisible ; les chemins absolus de la machine sont ramenés à la racine du dépôt."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(anonymiser(json.dumps(contenu, ensure_ascii=False, indent=1, default=str)), encoding="utf-8")


def _cellule(texte: str, longueur: int = 220) -> str:
    propre = anonymiser(" ".join(str(texte or "").split()).replace("|", "/"))
    return propre if len(propre) <= longueur else propre[: longueur - 1] + "…"


def _synthese(lignes: list[dict]) -> list[str]:
    par_famille: dict[str, Counter] = defaultdict(Counter)
    for ligne in lignes:
        par_famille[ligne["famille"]][ligne["verdict"]] += 1
    tableau = ["| Famille | Cas | " + " | ".join(VERDICTS) + " |", "|---|---:|" + "---:|" * len(VERDICTS)]
    total = Counter()
    for famille, compte in par_famille.items():
        total.update(compte)
        tableau.append(f"| {famille} | {sum(compte.values())} | " + " | ".join(str(compte[v]) for v in VERDICTS) + " |")
    tableau.append(f"| **Total** | **{sum(total.values())}** | "
                   + " | ".join(f"**{total[v]}**" for v in VERDICTS) + " |")
    return tableau


def _matrice(lignes: list[dict]) -> list[str]:
    tableau = ["| Famille | Analyse | Voie | Jeu | Verdict | Contrôle | Constat | Durée (s) |",
               "|---|---|---|---|---|---|---|---:|"]
    for ligne in lignes:
        constat = ligne["constat"] or ligne["erreur"]
        tableau.append(f"| {ligne['famille']} | {_cellule(ligne['nom'], 70)} | {ligne['voie']} | {ligne['jeu']} | "
                       f"{ligne['verdict']} | {ligne['controle']} | {_cellule(constat)} | {ligne['duree']:.1f} |")
    return tableau


def _pieges(verdicts: list[dict]) -> list[str]:
    tableau = ["| # | Piège | Verdict | Ce que fait l'application |", "|---:|---|---|---|"]
    for rang, piege in enumerate(verdicts, start=1):
        tableau.append(f"| {rang} | {piege['piege']} | {piege['verdict']} | {_cellule(piege['constat'], 600)} |")
    return tableau


def ecrire_matrice(chemin: Path, lignes: list[dict], pieges: list[dict], entete: dict) -> None:
    """Annexe Markdown : synthèse par famille, matrice complète, verdicts sur le fichier piège."""
    texte = [
        "# Annexe : matrice de couverture du catalogue OpenStats",
        "",
        f"Généré par `python -m scripts.audit_catalogue` le {entete['date']}, branche `{entete['branche']}`, "
        f"commit `{entete['commit']}`. Durée totale : {entete['duree_totale']:.0f} s.",
        "",
        "Verdicts : **OK** l'analyse s'exécute et le contrôle passe ; **Écart** elle s'exécute mais le résultat "
        "est faux ou incohérent ; **Échec** erreur ou exception ; **Injoignable** route qui ne peut pas aboutir "
        "(cache vide, module absent). La colonne Contrôle indique ce qui a été vérifié : une valeur vraie du "
        "corpus, une règle de cohérence, ou la seule exécution.",
        "",
        "## Synthèse par famille",
        "",
        *_synthese(lignes),
        "",
        "## Fichier piège (enquête de satisfaction aérienne)",
        "",
        *_pieges(pieges),
        "",
        "## Matrice complète",
        "",
        *_matrice(lignes),
        "",
    ]
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(texte), encoding="utf-8")
