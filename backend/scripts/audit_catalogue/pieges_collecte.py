"""Collecte, sur le fichier piège et son témoin, de tout ce que l'application en dit.

Le fichier piège est l'enquête de satisfaction aérienne (référence : projet
APSAT). Le témoin est la même table sans la seule ligne sentinelle : comparer
les deux isole l'effet de cette ligne sur chaque sortie de l'application.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.audit_catalogue.appels import appeler_route
from scripts.audit_catalogue.export_code import executer_script, exporter_canvas

CIBLE = "satisfaction"
NOTE_WIFI = "Inflight wifi service"
SEUIL_SENTINELLE = 1e6


def creer_temoin(fichier_pieges: Path, dossier: Path) -> tuple[Path, dict]:
    """Écrit la table sans la ligne sentinelle et décrit cette ligne."""
    table = pd.read_excel(fichier_pieges, sheet_name=0)
    sentinelle = table[NOTE_WIFI] >= SEUIL_SENTINELLE
    ligne = table.loc[sentinelle].iloc[0]
    description = {
        "ligne_excel": int(ligne.name) + 2,
        "Numero": int(ligne["Numero"]),
        "id": int(ligne["id"]),
        "valeurs": {cle: (str(valeur) if not isinstance(valeur, (int, float)) else float(valeur))
                    for cle, valeur in ligne.items()},
        "lignes": int(len(table)),
        "cellule_wifi": _cellule_wifi(table.loc[~sentinelle]),
    }
    temoin = dossier / "temoin_sans_sentinelle.xlsx"
    table.loc[~sentinelle].to_excel(temoin, index=False, sheet_name="Data")
    return temoin, description


def _cellule_wifi(table: pd.DataFrame) -> dict:
    """Part de satisfaits chez les voyageurs personnels notant le wifi de 1 à 3 (référence APSAT)."""
    cellule = table[(table["Type of Travel"] == "Personal Travel") & table[NOTE_WIFI].between(1, 3)]
    satisfaits = int((cellule[CIBLE] == "satisfied").sum())
    return {"passagers": int(len(cellule)), "satisfaits": satisfaits}


def _get_df(jeu_id: str) -> pd.DataFrame:
    from app.services.dataset_service import dataset_manager

    return dataset_manager.get_df(jeu_id)


def _resume_table(table: pd.DataFrame) -> dict:
    """Ce qu'est devenue la table après une opération : sentinelle, cible, zéros, identifiants."""
    notes = [c for c in table.columns if c not in ("Numero", "id", "Age", "Flight Distance")
             and pd.api.types.is_numeric_dtype(table[c]) and "Delay" not in c]
    resume = {
        "lignes": int(len(table)),
        "colonnes": list(map(str, table.columns)),
        "max_notes": {c: float(table[c].max()) for c in notes},
        "zeros_notes": {c: int((table[c] == 0).sum()) for c in notes},
        "cible": {str(k): int(v) for k, v in table[CIBLE].value_counts(dropna=False).items()} if CIBLE in table else {},
    }
    for colonne in ("Gender", "Type of Travel", "Class", "Customer Type"):
        if colonne in table:
            resume[f"modalites:{colonne}"] = {str(k): int(v) for k, v in table[colonne].value_counts(dropna=False).items()}
    return resume


def collecter_pieges(contexte, fichier_pieges: Path, dossier: Path) -> dict:
    """Lance toutes les opérations utiles sur le piège et le témoin ; renvoie les observations."""
    client = contexte.client
    observations: dict = {}
    for jeu in ("piege", "temoin"):
        jeu_id = contexte.jeu(jeu)
        observations[f"profil:{jeu}"] = contexte.memoire.get(f"profil:{jeu}:commun")
        observations[f"diagnostics:{jeu}"] = appeler_route(client, "GET", f"/datasets/{jeu_id}/diagnostics").corps
        observations[f"controles_lignes:{jeu}"] = appeler_route(client, "GET", f"/datasets/{jeu_id}/row-checks").corps
        observations[f"correlations:{jeu}"] = appeler_route(
            client, "GET", f"/datasets/{jeu_id}/analysis/correlations?method=pearson").corps
        methodo = appeler_route(client, "POST", f"/datasets/{contexte.jeu(jeu, 'methodo')}/methodology",
                                {"target": CIBLE})
        observations[f"methodologie:{jeu}"] = {"statut": methodo.statut, "erreur": methodo.erreur,
                                               "duree": round(methodo.duree, 1), "corps": methodo.corps}

    auto_id = contexte.jeu("piege", "auto")
    nettoyage = appeler_route(client, "POST", f"/datasets/{auto_id}/clean/auto", {})
    observations["nettoyage_auto"] = {"statut": nettoyage.statut, "erreur": nettoyage.erreur, "corps": nettoyage.corps,
                                      "avant": _resume_table(pd.read_excel(fichier_pieges, sheet_name=0)),
                                      "apres": _resume_table(_get_df(auto_id))}

    train_id = contexte.jeu("piege", "train")
    entrainement = appeler_route(client, "POST", f"/datasets/{train_id}/model/train",
                                 {"target_column": CIBLE, "split_strategy": "auto"})
    observations["entrainement"] = {"statut": entrainement.statut, "erreur": entrainement.erreur,
                                    "duree": round(entrainement.duree, 1), "corps": entrainement.corps}

    methodo_piege = observations["methodologie:piege"]["corps"] or {}
    observations["export"] = _exporter_et_executer(contexte, fichier_pieges, dossier, methodo_piege.get("result") or {})
    return observations


def _exporter_et_executer(contexte, fichier_pieges: Path, dossier: Path, resultat: dict) -> dict:
    """Canvas issu de la méthodologie du piège, exporté en 3 langages ; le .py est exécuté."""
    client = contexte.client
    methodo_id = contexte.jeu("piege", "methodo")
    canvas = appeler_route(client, "POST", f"/datasets/{methodo_id}/methodology/canvas", {"result": resultat})
    graphe = canvas.corps if isinstance(canvas.corps, dict) else {}
    sortie = {"canvas": {"statut": canvas.statut, "erreur": canvas.erreur,
                         "noeuds": [(n.get("type"), n.get("data")) for n in graphe.get("nodes", [])]}}
    for langage in ("python", "r", "notebook"):
        appel = exporter_canvas(client, graphe, langage, fichier_pieges.name)
        corps = appel.corps if isinstance(appel.corps, dict) else {}
        sortie[langage] = {"statut": appel.statut, "erreur": appel.erreur,
                           "non_traduits": corps.get("unsupported_nodes"), "notes": corps.get("notes"),
                           "code": corps.get("code") if langage != "notebook" else None}
    code = sortie["python"].get("code")
    if code:
        sortie["execution"] = executer_script(code, fichier_pieges, dossier / "export_python")
    return sortie
