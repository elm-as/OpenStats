"""
Constantes, aides et chargement du jeu de donnees pour la generation de code R.
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, r_cols, r_literal

TIDY = "library(tidyverse)"
STATS = "library(stats)"

AIDES_R = r"""if (!exists("RESULTATS")) RESULTATS <- list()

noter <- function(cle, valeur) {
  # Affiche un resultat et le garde dans RESULTATS
  RESULTATS[[cle]] <<- valeur
  utils::str(valeur, give.attr = FALSE, digits.d = 5)
}

groupes_de <- function(df, groupe, valeur, minimum = 2) {
  d <- na.omit(as.data.frame(df)[, c(groupe, valeur)])
  g <- split(as.numeric(d[[2]]), factor(d[[1]], levels = sort(unique(d[[1]]), method = "radix")))
  g[lengths(g) >= minimum]
}

explicatives <- function(d) {
  # Constante, nombres, et indicatrices (premiere modalite = reference)
  d[] <- lapply(d, function(v) if (is.numeric(v)) v else factor(v, levels = sort(unique(v), method = "radix")))
  model.matrix(~ ., d)
}

asymetrie <- function(x) mean((x - mean(x))^3) / mean((x - mean(x))^2)^1.5

levene <- function(g) {
  ecarts <- unlist(lapply(g, function(x) abs(x - median(x))))
  anova(lm(ecarts ~ factor(rep(seq_along(g), lengths(g)))))$`Pr(>F)`[1]
}"""


def colonnes_du_jeu(params: dict[str, Any], nature: str) -> list[str]:
    """Colonnes que l'application prend par defaut (calculees a l'export sur le jeu)."""
    return list((params.get("_jeu") or {}).get(nature) or [])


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


def _types_choisis(lecture: dict[str, Any] | None) -> list[str]:
    """Types changes par l'utilisateur dans l'ecran Donnees, et jeu nettoye dans l'application."""
    lignes = []
    for colonne, nature in ((lecture or {}).get("types") or {}).items():
        conversion = "as.numeric" if str(nature).startswith(("continu", "discret", "num")) else "as.character"
        c = r_literal(str(colonne))
        lignes.append(f"df[[{c}]] <- suppressWarnings({conversion}(df[[{c}]]))")
    if (lecture or {}).get("modifie"):
        lignes.append("warning(\"Ce jeu a ete nettoye dans l'application, ce script lit le fichier d'origine : "
                      "exportez les donnees depuis l'ecran Donnees pour les memes chiffres.\", call. = FALSE)")
    return lignes


def loader(dataset_name: str, lecture: dict[str, Any] | None = None) -> CodeBlock:
    """Chargement selon l'extension reelle du fichier."""
    extension = dataset_name.rsplit(".", 1)[-1].lower() if "." in dataset_name else "csv"
    name = r_literal(dataset_name)
    nombres: list[str] = []
    # Sans information sur la lecture (JSON, Flux sans fichier importé), un CSV ordinaire.
    connu = lecture or {}
    separateur = connu.get("separateur") or ","
    encodage = connu.get("encodage") or "utf-8"
    virgules = connu.get("colonnes_virgule") or []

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
    elif separateur != "," or virgules or not encodage.startswith("utf-8"):
        encodage = _ENCODAGES_R.get(encodage, encodage)
        options = f"delim = {r_literal(separateur)}, locale = readr::locale(encoding = {r_literal(encodage)})"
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
            "# Chargement du jeu de donnees : placez le fichier dans le dossier de ce script",
            f"df <- {call}",
            *nombres,
            *_types_choisis(lecture),
            'cat(sprintf("Dataset : %d lignes, %d colonnes\\n", nrow(df), ncol(df)))',
        ],
    )


def columns_helper(params: dict[str, Any], *keys: str) -> list[str]:
    """Extrait une liste de colonnes depuis les cles fournies."""
    for key in keys:
        value = params.get(key)
        if isinstance(value, list) and value:
            return [str(v) for v in value]
        if isinstance(value, str) and value.strip():
            return [c.strip() for c in value.split(",") if c.strip()]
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
    cols = columns_helper(params, "columns", "_colonnes")
    if cols:
        return f"df[, {r_cols(cols)}, drop = FALSE]"
    return "df %>% select(where(is.numeric))"
