"""
Constantes, aides et chargement du jeu de donnees pour la generation de code R.
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, r_cols, r_literal

TIDY = "library(tidyverse)"
STATS = "library(stats)"


_ENCODAGES_R = {"utf-8": "UTF-8", "utf-8-sig": "UTF-8", "utf-16": "UTF-16",
                "cp1252": "windows-1252", "latin-1": "latin1"}


def _nombres_ecrits(lecture: dict[str, Any] | None) -> list[str]:
    """Relit les colonnes de nombres ecrits comme du texte, comme l'application l'a fait."""
    colonnes = (lecture or {}).get("colonnes_virgule")
    if not colonnes:
        return []
    milliers = lecture.get("milliers", {})
    lignes = [
        "# Nombres ecrits comme du texte (1 250,50 ou 75 500 FCFA)",
        "en_nombre <- function(x, milliers = '') {",
        "  if (is.numeric(x)) return(x)",
        "  chiffres <- stringr::str_extract(x, '[+-]?[0-9][0-9., \\u00a0\\u202f]*')",
        "  chiffres <- gsub('[ \\u00a0\\u202f]', '', chiffres)",
        "  if (nzchar(milliers)) chiffres <- gsub(milliers, '', chiffres, fixed = TRUE)",
        "  as.numeric(gsub(',', '.', chiffres, fixed = TRUE))",
        "}",
    ]
    # Un appel par signe des milliers : aucun, le point, la virgule.
    for signe in ("", ".", ","):
        noms = [nom for nom in colonnes if milliers.get(nom, "") == signe]
        if noms:
            lignes.append(f"df <- df %>% mutate(across(all_of({r_cols(noms)}), ~ en_nombre(.x, {r_literal(signe)})))")
    return lignes


def loader(dataset_name: str, lecture: dict[str, Any] | None = None) -> CodeBlock:
    """Chargement selon l'extension reelle du fichier."""
    extension = dataset_name.rsplit(".", 1)[-1].lower() if "." in dataset_name else "csv"
    name = r_literal(dataset_name)
    nombres: list[str] = []

    if extension in ("xlsx", "xls"):
        options = f", sheet = {r_literal(lecture['feuille'])}" if lecture and lecture.get("feuille") else ""
        nombres = _nombres_ecrits(lecture)
        if nombres:
            # Par defaut, readxl choisit le type sur les 1000 premieres lignes.
            options += ", guess_max = 1048576"
        call, package = f"readxl::read_excel({name}{options})", "library(readxl)"
    elif extension == "parquet":
        call, package = f"arrow::read_parquet({name})", "library(arrow)"
    elif extension == "json":
        call, package = f"jsonlite::fromJSON({name}) %>% as_tibble()", "library(jsonlite)"
    elif extension == "tsv":
        call, package = f"readr::read_tsv({name})", "library(readr)"
    elif lecture and (lecture["separateur"] != "," or lecture["colonnes_virgule"]
                      or not lecture["encodage"].startswith("utf-8")):
        virgules = lecture["colonnes_virgule"]
        encodage = _ENCODAGES_R.get(lecture["encodage"], lecture["encodage"])
        options = f"delim = {r_literal(lecture['separateur'])}, locale = readr::locale(encoding = {r_literal(encodage)})"
        if virgules:
            # Lues comme du texte : readr prendrait « 10,9 » pour 109.
            options += f", col_types = setNames(rep(list('c'), {len(virgules)}), {r_cols(virgules)})"
            nombres = _nombres_ecrits(lecture)
        call, package = f"readr::read_delim({name}, {options})", "library(readr)"
    else:
        call, package = f"readr::read_csv({name})", "library(readr)"

    return CodeBlock(
        imports=[TIDY, package],
        body=[
            "# Les paquets charges apres le tidyverse (MASS, randomForest...) masquent",
            "# certaines fonctions de dplyr : on les retablit.",
            "select <- dplyr::select; filter <- dplyr::filter; combine <- dplyr::combine",
            "",
            "# Chargement du jeu de donnees",
            f"df <- {call}",
            *nombres,
            'cat(sprintf("Dataset : %d lignes, %d colonnes\\n", nrow(df), ncol(df)))',
        ],
    )


def columns_helper(params: dict[str, Any], *keys: str) -> list[str]:
    """Extrait une liste de colonnes depuis les cles fournies."""
    for key in keys:
        value = params.get(key)
        if isinstance(value, list) and value:
            return [str(v) for v in value]
        if isinstance(value, str) and value:
            return [value]
    return []


def target_helper(params: dict[str, Any]) -> str | None:
    """Extrait le nom de la variable cible."""
    for key in ("targetCol", "target_col", "target", "value_col", "valueCol"):
        value = params.get(key)
        if isinstance(value, str) and value:
            return value
    return None


def numeric_subset_helper(params: dict[str, Any]) -> str:
    """Expression R pour selectionner les colonnes numeriques."""
    cols = columns_helper(params, "columns")
    if cols:
        return f"df[, {r_cols(cols)}, drop = FALSE]"
    return "df %>% select(where(is.numeric))"
