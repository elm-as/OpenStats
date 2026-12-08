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


def juger_sentinelle(obs: dict) -> tuple[str, str]:
    ligne = obs["ligne_sentinelle"]
    piege, temoin = _problemes(obs, "piege"), _problemes(obs, "temoin")
    correction = (_etapes(obs, "piege").get("correction") or {}).get("data") or {}
    actions = [a["action"] for i in correction.get("iterations", []) for a in i.get("applied", [])]
    apres = obs["nettoyage_auto"]["apres"]["max_notes"]
    constat = (f"ligne Excel {ligne['ligne_excel']} (1e8 sur 14 notes et 2 retards, 1e11 km). Avec elle : "
               f"{len(piege)} problèmes ({_compter(piege, 'collinearity')} colinéarités bloquantes, "
               f"{_compter(piege, 'skewed')} asymétries) ; sans elle : {len(temoin)} problèmes "
               f"({_compter(temoin, 'collinearity')} colinéarité). Aucun message ne désigne la ligne. "
               f"La boucle applique {actions.count('log1p')} log1p sur des notes 0-5 et masque le symptôme ; "
               f"le nettoyage automatique plafonne la ligne (max des notes {max(apres.values()):.0f}) sans le dire. "
               f"La route des corrélations tire 30 000 lignes au hasard et ne voit pas la ligne.")
    return "Partiel", constat


def juger_modalites(obs: dict) -> tuple[str, str]:
    avant = obs["nettoyage_auto"]["avant"]
    apres = obs["nettoyage_auto"]["apres"]
    return "Raté", (f"Gender {avant.get('modalites:Gender')}, Class {avant.get('modalites:Class')} : les modalités "
                    f"MMMMM et XXXXXXXX (1 ligne chacune) passent sans alerte dans le profil, la méthodologie et "
                    f"le nettoyage automatique (encore présentes après : {apres.get('modalites:Gender')}).")


def juger_zeros(obs: dict) -> tuple[str, str]:
    avant = obs["nettoyage_auto"]["avant"]["zeros_notes"]
    apres = obs["nettoyage_auto"]["apres"]["zeros_notes"]
    modifies = {c: (avant[c], apres.get(c)) for c in avant if avant[c] != apres.get(c)}
    return "Raté", (f"zéros (« non concerné ») traités comme des notes : wifi {avant.get('Inflight wifi service')}, "
                    f"réservation {avant.get('Ease of Online booking')}. Le nettoyage automatique en relève certains "
                    f"au 1er centile sans le signaler : {modifies}.")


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


def juger_alerte_score(obs: dict) -> tuple[str, str]:
    etapes = _etapes(obs, "piege")
    validation = str((etapes.get("validation") or {}).get("tables"))
    points = ((etapes.get("interpretation") or {}).get("data") or {}).get("points", [])
    gonfle = "pas gonflé" in validation
    alerte = "anormalement élevé" in validation or any("trop élevé" in str(p) for p in points)
    # Les transformations restent apprises sur toutes les lignes avant la validation croisée (lot B3).
    verdict = "Partiel" if alerte and not gonfle else "Raté"
    return verdict, (f"alerte sur le score : {alerte} ; la validation affirme « le score n'est pas gonflé » : {gonfle} ; "
                     "transformations encore calculées sur toutes les lignes avant la validation croisée. "
                     f"Synthèse : {points[-1] if points else ''}")


def juger_protocole(obs: dict) -> tuple[str, str]:
    modelisation = (_etapes(obs, "piege").get("modeling") or {}).get("data") or {}
    validation = (modelisation.get("comparison") or {}).get("validation")
    decoupe = ((obs["entrainement"]["corps"] or {}).get("data_split") or {}).get("strategy")
    return "Raté", (f"méthodologie : {validation} ; model/train : découpage {decoupe}. "
                    "Aucun protocole groupé ni temporel proposé, aucune comparaison entre protocoles.")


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

