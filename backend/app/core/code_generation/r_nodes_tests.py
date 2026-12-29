"""
Tests statistiques en R, avec les mêmes règles de choix que l'application.

Les résultats portent les mêmes noms que dans l'application, ce qui permet de
les comparer un par un (tests/api/test_parite_scripts_r.py).
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, r_cols, r_literal
from app.core.code_generation.r_nodes_base import AIDES_R, TIDY, colonnes_du_jeu, columns_helper

IMPORTS = [TIDY, AIDES_R]


def _r(cle: str, corps: list[str], imports: list[str] | None = None, note: str = "") -> CodeBlock:
    return CodeBlock(imports=IMPORTS + (imports or []), body=[*corps, f"noter({r_literal(cle)}, resultat)"], note=note)


def _absente(quoi: str) -> CodeBlock:
    return CodeBlock(body=[f"# {quoi} : colonnes non configurées."], note="colonnes manquantes")


def _groupe_valeur(params: dict[str, Any], repli: str) -> tuple[str | None, str | None]:
    """Colonnes choisies, sinon celles que l'application prend par défaut."""
    groupe = params.get("groupCol") or params.get("group_col") or next(iter(colonnes_du_jeu(params, repli)), None)
    source = "analysables" if repli == "binaires" else "numeriques"
    valeur = params.get("valueCol") or params.get("value_col") or next(
        (c for c in colonnes_du_jeu(params, source) if c != groupe), None)
    return groupe, valeur


def emit_compare_means(params: dict[str, Any]) -> CodeBlock:
    groupe, valeur = _groupe_valeur(params, "categorielles")
    if not (groupe and valeur):
        return _absente("Comparaison de moyennes")
    return _r("testCompareMeans", [
        f"g <- groupes_de(df, {r_literal(groupe)}, {r_literal(valeur)})",
        "# Normalité : asymétrie à partir de 50 valeurs, Shapiro-Wilk en dessous",
        "normal <- all(sapply(g, function(x) if (length(x) >= 50) abs(asymetrie(x)) < 2 else shapiro.test(x)$p.value > 0.05))",
        "egales <- levene(g) > 0.05",
        "long <- data.frame(y = unlist(g), f = factor(rep(seq_along(g), lengths(g))))",
        "k <- length(g); n <- lengths(g)",
        "if (k == 2 && normal) {",
        "  t <- t.test(g[[1]], g[[2]], var.equal = egales)",
        "  commun <- sqrt(sum((n - 1) * sapply(g, var)) / (sum(n) - 2))",
        "  resultat <- list(test = if (egales) 'Test t de Student' else 'Test t de Welch', statistic = unname(t$statistic),",
        "                   p_value = t$p.value, effect_size = list(d_cohen = (mean(g[[1]]) - mean(g[[2]])) / commun))",
        "} else if (k == 2) {",
        "  w <- wilcox.test(g[[1]], g[[2]], exact = min(n) <= 8 && !anyDuplicated(long$y))",
        "  resultat <- list(test = 'Test U de Mann-Whitney', statistic = unname(w$statistic), p_value = w$p.value,",
        "                   effect_size = list(r = 1 - 2 * unname(w$statistic) / prod(n)))",
        "} else if (normal) {",
        "  a <- oneway.test(y ~ f, data = long, var.equal = egales)",
        "  inter <- sum(n * (sapply(g, mean) - mean(long$y))^2)",
        "  resultat <- list(test = if (egales) 'ANOVA' else 'ANOVA de Welch', statistic = unname(a$statistic),",
        "                   p_value = a$p.value, effect_size = list(eta_squared = inter / sum((long$y - mean(long$y))^2)))",
        "} else {",
        "  h <- kruskal.test(g)",
        "  resultat <- list(test = 'Test de Kruskal-Wallis', statistic = unname(h$statistic), p_value = h$p.value,",
        "                   effect_size = list(eta_squared_h = (unname(h$statistic) - k + 1) / (sum(n) - k)))",
        "}",
    ])


def emit_anova(params: dict[str, Any]) -> CodeBlock:
    groupe, valeur = _groupe_valeur(params, "peu_de_valeurs")
    if not (groupe and valeur):
        return _absente("ANOVA")
    return _r("testAnova", [
        f"g <- groupes_de(df, {r_literal(groupe)}, {r_literal(valeur)}, minimum = 1)",
        "a <- oneway.test(y ~ f, data = data.frame(y = unlist(g), f = factor(rep(seq_along(g), lengths(g)))), var.equal = TRUE)",
        "h <- kruskal.test(g)",
        "resultat <- list(anova_f = unname(a$statistic), anova_p = a$p.value, kruskal_h = unname(h$statistic),",
        "                 kruskal_p = h$p.value, n_groups = length(g))",
        "if (a$p.value < 0.05 && length(g) > 2) {",
        "  # Quelles paires diffèrent : Tukey si les variances sont comparables, Games-Howell sinon",
        "  g <- g[lengths(g) >= 2]; egales <- levene(g) >= 0.05; k <- length(g)",
        "  residuel <- sum(sapply(g, function(x) sum((x - mean(x))^2))) / (sum(lengths(g)) - k)",
        "  paires <- combn(k, 2, simplify = FALSE)",
        "  comparaisons <- lapply(paires, function(p) {",
        "    x <- g[[p[1]]]; z <- g[[p[2]]]; vx <- var(x) / length(x); vz <- var(z) / length(z)",
        "    if (egales) { se <- sqrt(residuel * (1 / length(x) + 1 / length(z))); ddl <- sum(lengths(g)) - k",
        "    } else { se <- sqrt(vx + vz); ddl <- (vx + vz)^2 / (vx^2 / (length(x) - 1) + vz^2 / (length(z) - 1)) }",
        "    ecart <- mean(x) - mean(z)",
        "    list(groupe_1 = names(g)[p[1]], groupe_2 = names(g)[p[2]], ecart = abs(ecart),",
        "         p_value = ptukey(abs(ecart) / se * sqrt(2), k, ddl, lower.tail = FALSE))",
        "  })",
        "  resultat$posthoc <- list(n_significatives = sum(sapply(comparaisons, function(c) c$p_value < 0.05)),",
        "                           comparaisons = comparaisons)",
        "}",
    ])


def emit_test_correlation(params: dict[str, Any]) -> CodeBlock:
    numeriques = colonnes_du_jeu(params, "numeriques")
    a = params.get("col1") or next(iter(numeriques), None)
    b = params.get("col2") or (numeriques[1] if len(numeriques) > 1 else None)
    if not (a and b):
        return _absente("Test de corrélation")
    return _r("testCorrelation", [
        f"d <- na.omit(as.data.frame(df)[, {r_cols([a, b])}])",
        "normales <- all(sapply(d, function(x) shapiro.test(head(x, 5000))$p.value > 0.05))",
        "r <- cor(d[[1]], d[[2]], method = if (normales) 'pearson' else 'spearman')",
        "t <- r * sqrt((nrow(d) - 2) / (1 - r^2))",
        "resultat <- list(test = if (normales) 'Pearson' else 'Spearman', coefficient = r,",
        "                 p_value = 2 * pt(-abs(t), nrow(d) - 2))",
    ])


def emit_independence(params: dict[str, Any]) -> CodeBlock:
    qualitatives = colonnes_du_jeu(params, "qualitatives")
    a = params.get("col1") or params.get("rowCol") or next(iter(qualitatives), None)
    b = params.get("col2") or params.get("colCol") or (qualitatives[1] if len(qualitatives) > 1 else None)
    if not (a and b):
        return _absente("Test d'indépendance")
    return _r("testIndependence", [
        f"tableau <- table(df[[{r_literal(a)}]], df[[{r_literal(b)}]])",
        "print(tableau)",
        "chi <- suppressWarnings(chisq.test(tableau)); p <- chi$p.value",
        "# Test exact de Fisher pour un tableau 2 x 2 aux effectifs trop faibles",
        "if (min(chi$expected) < 5 && all(dim(tableau) == 2)) p <- fisher.test(tableau)$p.value",
        "resultat <- list(statistic = unname(chi$statistic), p_value = p, degrees_of_freedom = unname(chi$parameter),",
        "                 min_expected_frequency = min(chi$expected),",
        "                 effect_size = list(cramers_v = sqrt(unname(chi$statistic) / (sum(tableau) * (min(dim(tableau)) - 1)))))",
    ])


def emit_normality(params: dict[str, Any]) -> CodeBlock:
    cols = columns_helper(params, "cols", "col", "columns") or colonnes_du_jeu(params, "numeriques")
    return _r("testNormality", [
        f"resultat <- list(tests = lapply({r_cols(cols)}, function(col) {{",
        "  s <- shapiro.test(head(na.omit(df[[col]]), 5000))",
        "  list(column = col, statistic = unname(s$statistic), p_value = s$p.value)",
        "}))",
    ])


def emit_bootstrap(params: dict[str, Any]) -> CodeBlock:
    col = params.get("column") or next(iter(colonnes_du_jeu(params, "numeriques")), None)
    if not col:
        return _absente("Bootstrap")
    nom = str(params.get("statistic") or "mean")
    calcul = {"median": "median(x)", "std": "sqrt(mean((x - mean(x))^2))"}.get(nom, "mean(x)")
    confiance = float(params.get("confidence") or 0.95)
    return _r("bootstrap", [
        "set.seed(42)",
        f"x0 <- na.omit(df[[{r_literal(col)}]]); stat <- function(x) {calcul}",
        f"tirages <- replicate({int(params.get('nBootstrap') or 1000)}, stat(sample(x0, replace = TRUE)))",
        f"bornes <- quantile(tirages, c({(1 - confiance) / 2:.6g}, {(1 + confiance) / 2:.6g}))",
        "resultat <- list(point_estimate = stat(x0), ci_lower = unname(bornes[1]), ci_upper = unname(bornes[2]), se = sd(tirages))",
    ], note="les tirages au hasard de R diffèrent de ceux de l'application : bornes très proches, pas identiques")


_DEUX_GROUPES = [
    "a <- g[[1]]; b <- g[[2]]; n1 <- length(a); n2 <- length(b); ddl <- n1 + n2 - 2",
    "ecart <- mean(a) - mean(b); s <- sqrt(((n1 - 1) * var(a) + (n2 - 1) * var(b)) / ddl)",
]


def emit_power(params: dict[str, Any]) -> CodeBlock:
    groupe, valeur = _groupe_valeur(params, "binaires")
    if not (groupe and valeur):
        return _absente("Puissance")
    alpha, visee = float(params.get("alpha") or 0.05), float(params.get("targetPower") or 0.8)
    return _r("powerAnalysis", [
        f"g <- groupes_de(df, {r_literal(groupe)}, {r_literal(valeur)})", *_DEUX_GROUPES,
        "puissance <- function(d, n1, n2) {",
        f"  ddl <- n1 + n2 - 2; nc <- d * sqrt(n1 * n2 / (n1 + n2)); seuil <- qt(1 - {alpha} / 2, ddl)",
        "  suppressWarnings(pt(seuil, ddl, nc, lower.tail = FALSE) + pt(-seuil, ddl, nc))",
        "}",
        "d <- ecart / s",
        f"minimal <- uniroot(function(e) puissance(e, n1, n2) - {visee}, c(1e-6, 10), tol = 1e-10)$root",
        f"requis <- uniroot(function(n) puissance(max(abs(d), 1e-9), n, n * n2 / n1) - {visee}, c(3, 1e9), tol = 1e-6)$root",
        "resultat <- list(effet_observe_d = d, ecart_observe = ecart, puissance_atteinte = puissance(abs(d), n1, n2),",
        "                 effet_minimal_detectable_d = minimal, effet_minimal_detectable_unites = minimal * s,",
        "                 n_requis_par_groupe = ceiling(requis))",
    ])


def emit_equivalence(params: dict[str, Any]) -> CodeBlock:
    groupe, valeur = _groupe_valeur(params, "binaires")
    if not (groupe and valeur):
        return _absente("Équivalence")
    alpha, marge = float(params.get("alpha") or 0.05), params.get("margin")
    return _r("equivalenceTest", [
        f"g <- groupes_de(df, {r_literal(groupe)}, {r_literal(valeur)})", *_DEUX_GROUPES,
        f"marge <- {float(marge)}" if marge else "marge <- 0.2 * s  # à fixer selon ce qui est négligeable chez vous",
        "se <- s * sqrt(1 / n1 + 1 / n2)",
        "p <- max(pt((ecart + marge) / se, ddl, lower.tail = FALSE), pt((ecart - marge) / se, ddl))",
        f"demi <- qt(1 - {alpha}, ddl) * se",
        "resultat <- list(difference_observee = ecart, marge_equivalence = marge, ic_90 = c(ecart - demi, ecart + demi),",
        "                 p_value_tost = p, p_value_test_classique = t.test(a, b, var.equal = TRUE)$p.value,",
        f"                 equivalent = p < {alpha})",
    ])
