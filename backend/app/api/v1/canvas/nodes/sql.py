"""
Nœud SQL : Exécution de requêtes via DuckDB.
"""

from app.services.dataset_service import dataset_manager

def execute_sql(data, dataset_id):
    query = data.get("query", "")
    if not query:
        return {"status": "skipped", "message": "Aucune requête SQL fournie"}

    df = dataset_manager.get_df(dataset_id, respect_exclusions=False)
    if df is None:
        return {"status": "error", "error": "Dataset introuvable"}

    try:
        import duckdb
        # Connexion isolée en mémoire avec interdiction stricte d'accès externe (fichiers locaux, réseau)
        con = duckdb.connect(database=":memory:", config={"enable_external_access": "false"})
        con.register("df", df)
        new_df = con.execute(query).df()
        # Nouveau jeu : la requête a changé les colonnes.
        new_dataset_id = dataset_manager.ingerer_derive(new_df, dataset_id, "SQL_Result")

        return {
            "status": "success",
            "message": f"Requête exécutée avec succès. {len(new_df)} lignes.",
            "dataset_id": new_dataset_id,
            "result": {
                "rows": len(new_df),
                "columns": len(new_df.columns),
                "query": query
            }
        }
    except Exception as e:
        return {"status": "error", "error": f"Erreur SQL : {str(e)}"}
