"""Familles Préparer, Pipelines et Restituer.

Préparer et Pipelines travaillent sur des copies isolées : un nettoyage ou une
correction appliquée crée une version que toutes les analyses suivantes liraient.
"""

from __future__ import annotations

from scripts.audit_catalogue.appels import appeler_route
from scripts.audit_catalogue.cas import Cas
from scripts.audit_catalogue.raccourcis import route

NETTOYAGE = {"pipeline": [
    {"step": "missing_values", "config": {"strategy": "median"}},
    {"step": "outliers", "config": {"method": "iqr", "treatment": "cap"}},
]}


def cas_preparer() -> list:
    """Transformations, variables calculées, typage, nettoyage."""
    famille, isole = "Préparer", "preparer"
    base = "/datasets/{id}"
    return [
        route(famille, "transforms/catalog", "clients", ("GET", base + "/transforms/catalog", None), isole),
        route(famille, "transforms/recommend", "clients", ("GET", base + "/transforms/recommend", None), isole),
        route(famille, "transforms/preview (log revenu)", "clients",
              ("POST", base + "/transforms/preview", {"column": "revenu_annuel", "transform": "log"}), isole),
        route(famille, "transforms/apply (log revenu, copie)", "clients",
              ("POST", base + "/transforms/apply",
               {"transforms": [{"column": "revenu_annuel", "transform": "log"}], "inplace": False}), isole),
        route(famille, "compute-variable (revenu mensuel)", "clients",
              ("POST", base + "/compute-variable", {"new_column": "revenu_mensuel", "formula": "revenu_annuel / 12"}),
              isole),
        route(famille, "column-type (churn binaire)", "clients",
              ("PUT", base + "/column-type", {"column": "churn", "new_type": "binaire"}), isole),
        route(famille, "excluded-columns (PUT)", "clients",
              ("PUT", base + "/excluded-columns", {"excluded_columns": ["region"]}), isole),
        route(famille, "excluded-columns (GET)", "clients", ("GET", base + "/excluded-columns", None), isole),
        route(famille, "clean (médiane + plafonnement IQR)", "clients", ("POST", base + "/clean", NETTOYAGE), isole),
        route(famille, "versions", "clients", ("GET", base + "/versions", None), isole),
        route(famille, "history", "clients", ("GET", base + "/history", None), isole),
        route(famille, "audit", "clients", ("GET", base + "/audit", None), isole),
    ]


def _cas_canvas_methodologie(famille: str, cle_source: str, jeu: str) -> Cas:
    """Construit le canvas à partir du résultat d'une méthodologie déjà exécutée."""

    def lancer(contexte, jeu_id):
        resultat = (contexte.memoire.get(cle_source) or {}).get("result") or {}
        appel = appeler_route(contexte.client, "POST", f"/datasets/{jeu_id}/methodology/canvas", {"result": resultat})
        contexte.memoire[f"canvas:{cle_source}"] = appel.corps
        return appel

    return Cas(famille, f"methodology/canvas ({jeu})", jeu, lancer, isole="methodo")


def _cas_appliquer_corrections(famille: str, cle_source: str) -> Cas:
    """Réapplique les corrections retenues par la boucle, comme le ferait l'utilisateur."""

    def lancer(contexte, jeu_id):
        resultat = (contexte.memoire.get(cle_source) or {}).get("result") or {}
        appliquees = _corrections_retenues(resultat)
        charge = {"remedies": appliquees, "target": "valeur_client", "save_as_version": True, "label": "audit"}
        return appeler_route(contexte.client, "POST", f"/datasets/{jeu_id}/methodology/apply", charge)

    return Cas(famille, "methodology/apply (corrections retenues)", "clients", lancer, isole="methodo")


def _corrections_retenues(resultat: dict) -> list:
    """Corrections réussies des itérations conservées par la boucle de l'étape 7."""
    for etape in resultat.get("stages", []):
        if etape.get("key") == "correction":
            iterations = (etape.get("data") or {}).get("iterations") or []
            return [a for i in iterations if i.get("kept", True) for a in i.get("applied", []) if a.get("ok")]
    return []


def cas_pipelines() -> list:
    """Analyse méthodique en 11 étapes, auto-pipeline, jobs."""
    famille = "Pipelines"
    base = "/datasets/{id}"
    executer = {"target": "churn", "execute_optional": True}
    etapes_sans_module = {"target": "churn", "custom_steps": [
        {"key": "survie", "operation": "survival",
         "params": {"durationCol": "duree_relation_observee", "eventCol": "churn"}},
        {"key": "causal", "operation": "causal",
         "params": {"outcomeCol": "depense_mensuelle", "treatmentCol": "groupe_pilote", "timeCol": "periode_post"}},
        {"key": "manifold", "operation": "manifold", "params": {}},
    ]}
    return [
        route(famille, "methodology clients", "clients",
              ("POST", base + "/methodology", {"target": "valeur_client"}), "methodo"),
        _cas_canvas_methodologie(famille, "methodology clients", "clients"),
        _cas_appliquer_corrections(famille, "methodology clients"),
        route(famille, "methodology series (prévision)", "series",
              ("POST", base + "/methodology", {"target": "ventes_quotidiennes"}), "methodo"),
        route(famille, "auto-pipeline/detect", "clients", ("GET", base + "/auto-pipeline/detect?target=churn", None),
              "auto"),
        route(famille, "auto-pipeline/recipe", "clients", ("POST", base + "/auto-pipeline/recipe", {"target": "churn"}),
              "auto"),
        route(famille, "auto-pipeline/execute (toutes options)", "clients",
              ("POST", base + "/auto-pipeline/execute", executer), "auto"),
        route(famille, "auto-pipeline/execute (survival, causal, manifold)", "clients",
              ("POST", base + "/auto-pipeline/execute", etapes_sans_module), "auto"),
        route(famille, "auto-pipeline/canvas", "clients", ("GET", base + "/auto-pipeline/canvas?target=churn", None),
              "auto"),
        route(famille, "insights", "clients", ("GET", base + "/insights", None)),
    ]


def _cas_rapport_canvas(famille: str) -> Cas:
    """Rapport d'un canvas à partir des nœuds déjà exécutés (régression, ACP, ANOVA)."""
    sources = {"regression": "nœud regression", "pca": "nœud pca", "testAnova": "nœud testAnova + post-hoc"}

    def lancer(contexte, jeu_id):
        noeuds = {type_noeud: {"status": "success", "type": type_noeud, "result": contexte.memoire.get(cle)}
                  for type_noeud, cle in sources.items() if contexte.memoire.get(cle)}
        charge = {"dataset_id": jeu_id, "nodes": noeuds, "format": "html", "title": "Audit canvas"}
        return appeler_route(contexte.client, "POST", "/canvas/report", charge)

    return Cas(famille, "canvas/report (html)", "clients", lancer)


def cas_restituer() -> list:
    """Rapports et exports, après toutes les analyses du jeu clients."""
    famille = "Restituer"
    base = "/datasets/{id}"
    titre = {"title": "Audit catalogue", "organization": "Audit"}
    cas = [
        route(famille, "report (PDF)", "clients", ("POST", base + "/report", titre)),
        route(famille, "report/preview", "clients", ("POST", base + "/report/preview", titre)),
        _cas_rapport_canvas(famille),
    ]
    for format_rapport in ("pdf", "docx", "html", "pptx"):
        cas.append(route(famille, f"report/professional/{format_rapport}", "clients",
                         ("POST", f"{base}/report/professional/{format_rapport}", titre)))
    for format_export in ("excel", "json", "html"):
        cas.append(route(famille, f"export/{format_export}", "clients", ("POST", f"{base}/export/{format_export}", {})))
    cas.append(_cas_tache(famille))
    return cas


def _cas_tache(famille: str) -> Cas:
    """Tâche asynchrone ; sans Redis elle s'exécute pendant la requête."""

    def lancer(contexte, jeu_id):
        charge = {"dataset_id": jeu_id, "task_type": "analysis", "parameters": {}}
        return appeler_route(contexte.client, "POST", "/jobs/submit", charge)

    return Cas(famille, "jobs/submit (analysis)", "clients", lancer)
