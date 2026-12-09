"""Douze détections attendues sur le fichier piège, jugées à partir des observations.

Référence : ce qu'une analyse experte (projet APSAT) relève sur la même table.
Verdicts : « Détecté », « Partiel » (l'outil voit un symptôme sans nommer la
cause), « Raté ». Chaque constat cite ce que l'application a réellement dit.
"""

from __future__ import annotations

from pathlib import Path

from scripts.audit_catalogue.pieges_collecte import collecter_pieges, creer_temoin

IDENTIFIANTS = ("Numero", "id")
MOTS_ALERTE = ("déterministe", "deterministe", "fuite", "trop beau", "suspect", "sentinelle", "ligne ")


def _etapes(observations: dict, jeu: str) -> dict:
    corps = (observations.get(f"methodologie:{jeu}") or {}).get("corps") or {}
    return {etape["key"]: etape for etape in (corps.get("result") or {}).get("stages", [])}


def _problemes(observations: dict, jeu: str) -> list:
    return ((_etapes(observations, jeu).get("quality") or {}).get("data") or {}).get("issues") or []


def _compter(problemes: list, code: str) -> int:
    return sum(1 for probleme in problemes if probleme.get("code") == code)


def _texte_methodologie(observations: dict) -> str:
    return str(_etapes(observations, "piege")).lower()


def _constats(obs: dict, jeu: str, code: str) -> list:
    corps = obs.get(f"controles_lignes:{jeu}") or {}
    return [f for f in corps.get("findings") or [] if f.get("code") == code]


def _actions_correction(obs: dict) -> list:
    correction = (_etapes(obs, "piege").get("correction") or {}).get("data") or {}
    return [a["action"] for i in correction.get("iterations", []) if i.get("kept", True) for a in i.get("applied", [])]


def juger_sentinelle(obs: dict) -> tuple[str, str]:
    ligne = obs["ligne_sentinelle"]
    piege, temoin = _problemes(obs, "piege"), _problemes(obs, "temoin")
    lignes_vues = [r.get("line") for f in _constats(obs, "piege", "sentinel_row") for r in f.get("rows", [])]
    faux_temoin = _constats(obs, "temoin", "sentinel_row")
    nommee = ligne["ligne_excel"] in lignes_vues
    dans_methodo = _compter(piege, "sentinel_row") > 0
    retiree = "drop_rows" in _actions_correction(obs)
    apres = obs["nettoyage_auto"]["apres"]
    nettoyee = apres["lignes"] == ligne["lignes"] - 1 and max(apres["max_notes"].values()) <= 5
    constat = (f"ligne Excel {ligne['ligne_excel']} : contrôles par ligne {'la nomment' if nommee else 'ne la nomment pas'} "
               f"(lignes signalées {lignes_vues}, {len(faux_temoin)} sur le témoin) ; méthodologie : "
               f"{'problème sentinel_row' if dans_methodo else 'pas de problème dédié'}, "
               f"{'ligne retirée par la boucle' if retiree else 'ligne gardée par la boucle'} "
               f"({len(piege)} problèmes avec elle, {len(temoin)} sans) ; nettoyage automatique : "
               f"{apres['lignes']} lignes, max des notes {max(apres['max_notes'].values()):.0f}.")
    if nommee and dans_methodo and retiree and nettoyee and not faux_temoin:
        return "Détecté", constat
    return ("Partiel" if nommee or dans_methodo else "Raté"), constat


def juger_modalites(obs: dict) -> tuple[str, str]:
    avant, apres = obs["nettoyage_auto"]["avant"], obs["nettoyage_auto"]["apres"]
    vues = {v for f in _constats(obs, "piege", "rare_modality") for v in f.get("params", {}).get("values", [])}
    attendues = {"MMMMM", "XXXXXXXX"}
    restantes = [c for c in ("Gender", "Type of Travel", "Class")
                 if attendues & set(apres.get(f"modalites:{c}", {}))]
    constat = (f"Gender {avant.get('modalites:Gender')}, Class {avant.get('modalites:Class')} : modalités signalées "
               f"{sorted(vues) or 'aucune'} ; après nettoyage automatique, encore présentes dans {restantes or 'aucune colonne'}.")
    if attendues <= vues and not restantes:
        return "Détecté", constat
    return ("Partiel" if vues & attendues else "Raté"), constat


def juger_zeros(obs: dict) -> tuple[str, str]:
    avant = obs["nettoyage_auto"]["avant"]["zeros_notes"]
    apres = obs["nettoyage_auto"]["apres"]["zeros_notes"]
    modifies = {c: (avant[c], apres.get(c)) for c in avant if avant[c] != apres.get(c)}
    colonnes = {c for f in _constats(obs, "piege", "zero_outside_scale") for c in f.get("columns", [])}
    attendues = {"Inflight wifi service", "Ease of Online booking"}
    constat = (f"zéros (« non concerné ») : wifi {avant.get('Inflight wifi service')}, réservation "
               f"{avant.get('Ease of Online booking')} ; question posée sur {len(colonnes)} colonne(s) de notes "
               f"({'dont' if attendues <= colonnes else 'sans'} wifi et réservation) ; zéros modifiés en silence "
               f"par le nettoyage automatique : {modifies or 'aucun'}.")
    if attendues <= colonnes and not modifies:
        return "Détecté", constat
    return ("Partiel" if colonnes else "Raté"), constat


def juger_identifiants(obs: dict) -> tuple[str, str]:
    cadrage = ((_etapes(obs, "piege").get("problem") or {}).get("data") or {})
    variables_train = ((obs["entrainement"]["corps"] or {}).get("data_split") or {}).get("features", [])
    code = obs["export"]["python"].get("code") or ""
    dans_export = "select_dtypes(include='number')" in code
    profil = {d["nom_brut"]: d["type_statistique"] for d in (obs["profil:piege"] or {}).get("dictionary", [])}
    utilises = [c for c in IDENTIFIANTS if c in variables_train]
    reconnus = all(profil.get(c) == "identifiant" for c in IDENTIFIANTS)
    exclus = set(IDENTIFIANTS) <= set(cadrage.get("identifiers") or [])
    application = reconnus and exclus and not utilises
    verdict = ("Partiel" if dans_export else "OK") if application else "Raté"
    return verdict, (f"profil : Numero = {profil.get('Numero')}, id = {profil.get('id')} ; identifiants exclus par la "
                    f"méthodologie : {cadrage.get('identifiers')} ; utilisés par model/train : "
                    f"{utilises} ; script exporté : toutes les colonnes numériques ({dans_export}).")


def juger_cible_manquante(obs: dict) -> tuple[str, str]:
    avant = obs["nettoyage_auto"]["avant"]["cible"]
    apres = obs["nettoyage_auto"]["apres"]["cible"]
    metriques = next((m.get("metrics") for m in (obs["entrainement"]["corps"] or {}).get("ranking", [])
                      if m.get("model_key") == (obs["entrainement"]["corps"] or {}).get("best_model_key")), {}) or {}
    matrice = metriques.get("confusion_matrix") or []
    classes = [c for c in (metriques.get("classification_report") or {}) if "avg" not in c and c != "accuracy"]
    predits_absents = sum(ligne[0] for ligne in matrice[1:]) if len(matrice) > 2 else 0
    entrainement_sain = len(matrice) == 2 and len(classes) == 2
    cible_imputee = avant.get("nan", 0) > apres.get("nan", 0)
    verdict = ("Partiel" if cible_imputee else "OK") if entrainement_sain else "Raté"
    return verdict, (f"{avant.get('nan', 0)} cibles manquantes. Classes apprises par model/train : {classes}, "
                    f"matrice de confusion {len(matrice)}×{len(matrice)} ; {predits_absents} passagers du test "
                    f"sont prédits dans la classe « None ». Cible avant/après nettoyage automatique : "
                    f"{avant} → {apres}.")


def juger_retards(obs: dict) -> tuple[str, str]:
    modelisation = (_etapes(obs, "piege").get("modeling") or {}).get("data") or {}
    lignes = (obs["methodologie:piege"]["corps"]["result"]["shape_before"] or {}).get("rows")
    return "Partiel", (f"les lignes incomplètes sont retirées par dropna avant la modélisation "
                       f"({lignes} → {modelisation.get('n_rows')}), mentionné seulement dans le nombre de lignes ; "
                       f"aucune imputation par le retard au départ, aucune alerte (seuil de 5 %).")


def juger_quasi_deterministe(obs: dict) -> tuple[str, str]:
    texte = _texte_methodologie(obs)
    alertes = [mot for mot in MOTS_ALERTE if mot in texte]
    cellule = obs["ligne_sentinelle"].get("cellule_wifi") or {}
    return ("Partiel" if alertes else "Raté"), (
        f"{cellule.get('satisfaits')} satisfait sur {cellule.get('passagers')} voyageurs personnels notant le wifi "
        "de 1 à 3 : une telle cellule signale une étiquette dérivée d'une règle. L'application ne croise pas les "
        "notes par segment, et l'étape bivariée ne relie pas les variables à une cible qualitative. "
        f"Mots d'alerte trouvés : {alertes or 'aucun'}.")


def juger_categorielles(obs: dict) -> tuple[str, str]:
    meilleur = next((m for m in (obs["entrainement"]["corps"] or {}).get("ranking", [])
                     if m.get("model_key") == (obs["entrainement"]["corps"] or {}).get("best_model_key")), {})
    premieres = [f["feature"] for f in (meilleur.get("feature_importance") or [])[:6]]
    return "Partiel", (f"utilisées dans l'application (6 premières variables de model/train : {premieres}), "
                       "mais absentes du script exporté, qui ne garde que les colonnes numériques.")


def juger_baseline(obs: dict) -> tuple[str, str]:
    modelisation = (_etapes(obs, "piege").get("modeling") or {}).get("data") or {}
    reference = modelisation.get("baseline")
    attendu = round((modelisation.get("comparison") or {}).get("best", {}).get("score", 0) - 0.5, 4)
    gain = modelisation.get("gain_vs_baseline")
    juste = reference is not None and abs(reference - 0.5) < 0.01 and gain is not None and abs(gain - attendu) < 0.005
    return ("OK" if juste else "Raté"), (
        f"référence {reference} en exactitude équilibrée (correcte : 0,5) ; gain affiché {gain}, attendu {attendu}.")


def _modelisation(obs: dict) -> dict:
    return (_etapes(obs, "piege").get("modeling") or {}).get("data") or {}


def juger_alerte_score(obs: dict) -> tuple[str, str]:
    etapes = _etapes(obs, "piege")
    validation = str((etapes.get("validation") or {}).get("tables"))
    points = ((etapes.get("interpretation") or {}).get("data") or {}).get("points", [])
    gonfle = "pas gonflé" in validation
    alerte = "anormalement élevé" in validation or any("trop élevé" in str(p) for p in points)
    dans_plis = bool(_modelisation(obs).get("corrections_in_folds"))
    constat = (f"alerte sur le score : {alerte} ; la validation affirme « le score n'est pas gonflé » : {gonfle} ; "
               f"corrections apprises dans chaque pli : {dans_plis}. Synthèse : {points[-1] if points else ''}")
    if alerte and not gonfle and dans_plis:
        return "Détecté", constat
    return ("Partiel" if alerte and not gonfle else "Raté"), constat


def juger_protocole(obs: dict) -> tuple[str, str]:
    modelisation = _modelisation(obs)
    comparateur = modelisation.get("protocols") or {}
    protocoles = comparateur.get("protocols") or []
    evalues = [f"{p['label']} {p['score']}" for p in protocoles if "score" in p]
    expliques = all(p.get("reason") for p in protocoles) and len(protocoles) >= 3
    decoupe = ((obs["entrainement"]["corps"] or {}).get("data_split") or {}).get("strategy")
    constat = (f"méthodologie : {(modelisation.get('comparison') or {}).get('validation')} ; protocoles évalués "
               f"{evalues or 'aucun'} ; {[(p['label'], p['reason']) for p in protocoles if 'score' not in p]} ; "
               f"conclusion : {comparateur.get('verdict')} ; model/train : découpage {decoupe}.")
    if evalues and expliques and comparateur.get("verdict"):
        return "Détecté", constat
    return ("Partiel" if protocoles else "Raté"), constat


def juger_export(obs: dict) -> tuple[str, str]:
    execution = obs["export"].get("execution") or {}
    modelisation = (_etapes(obs, "piege").get("modeling") or {}).get("data") or {}
    return "Raté", (f"le script exporté tourne (code {execution.get('code_retour')}) mais ne refait pas l'analyse : "
                    f"forêt aléatoire sur colonnes numériques, découpage 75/25 unique, scores {execution.get('scores')} "
                    f"contre {modelisation.get('best')} en exactitude équilibrée {modelisation.get('comparison', {}).get('best', {}).get('score')} "
                    "dans l'application. Le typage déclaré est ignoré (infer_objects).")


JUGEMENTS = (
    ("Ligne sentinelle (1e8, 1e11)", juger_sentinelle),
    ("Modalités invalides MMMMM / XXXXXXXX", juger_modalites),
    ("Note 0 = non concerné", juger_zeros),
    ("Identifiants Numero et id", juger_identifiants),
    ("Cible manquante", juger_cible_manquante),
    ("Retards à l'arrivée manquants", juger_retards),
    ("Cellules quasi déterministes", juger_quasi_deterministe),
    ("Variables catégorielles dominantes", juger_categorielles),
    ("Référence naïve", juger_baseline),
    ("Score sans alerte de fuite", juger_alerte_score),
    ("Protocole de validation", juger_protocole),
    ("Fidélité du code exporté", juger_export),
)


def auditer_pieges(contexte, fichier_pieges: Path, dossier: Path) -> tuple[list, dict]:
    """Crée le témoin, collecte les observations, rend un verdict par piège."""
    temoin, ligne = creer_temoin(fichier_pieges, dossier / "exports")
    contexte.chemins["piege"] = (fichier_pieges, "Data")
    contexte.chemins["temoin"] = (temoin, "Data")
    observations = collecter_pieges(contexte, fichier_pieges, dossier / "exports")
    observations["ligne_sentinelle"] = ligne
    verdicts = []
    for nom, juger in JUGEMENTS:
        try:
            verdict, constat = juger(observations)
        except Exception as exc:  # noqa: BLE001  une observation manquante est consignée, pas fatale
            verdict, constat = "Non jugé", f"observation manquante : {type(exc).__name__}: {exc}"
        verdicts.append({"piege": nom, "verdict": verdict, "constat": constat})
    return verdicts, observations

