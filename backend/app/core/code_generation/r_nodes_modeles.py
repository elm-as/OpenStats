"""
Modèles économétriques, analyses factorielles et classification hiérarchique en R.

Mêmes formules que l'application, mêmes noms de résultats.
"""

from __future__ import annotations

import re
from typing import Any

from app.core.code_generation.emitter import CodeBlock, r_cols, r_literal
from app.core.code_generation.r_nodes_base import colonnes_du_jeu, columns_helper, target_helper
from app.core.code_generation.r_nodes_tests import _absente, _r


def _cible_variables(params: dict[str, Any], *cles: str) -> tuple[str | None, list[str]]:
    """Cible et variables explicatives, avec le même repli que l'application."""
    analysables = colonnes_du_jeu(params, "analysables")
    cible = target_helper(params) or (analysables[-1] if analysables else None)
    variables = [c for c in columns_helper(params, *cles) if c != cible]
    return cible, variables or [c for c in analysables if c != cible][:6]


def _donnees(cible: str, variables: list[str]) -> list[str]:
    return [
        f"d <- na.omit(as.data.frame(df)[, {r_cols([cible, *variables])}]); y <- d[[1]]",
        "X <- explicatives(d[-1])  # constante et indicatrices",
    ]


def emit_count(params: dict[str, Any]) -> CodeBlock:
    cible = target_helper(params) or next(iter(colonnes_du_jeu(params, "comptages")), None)
    variables = columns_helper(params, "covariates") or (
        [c for c in colonnes_du_jeu(params, "analysables") if c != cible][:5] + colonnes_du_jeu(params, "modalites")[:2])
    if not cible or not variables:
        return _absente("Modèle de comptage")
    exposition = params.get("exposureCol") or params.get("exposure_col")
    offset = f", offset = log(df[[{r_literal(exposition)}]][as.integer(rownames(d))])" if exposition else ""
    return _r("countModel", [
        *_donnees(cible, [v for v in variables if v != cible]),
        "coefficients_de <- function(m) { s <- summary(m, dispersion = 1)$coefficients",
        "  lapply(rownames(s), function(v) list(variable = sub('(Intercept)', 'const', v, fixed = TRUE), coefficient = s[v, 1],",
        "                                       incidence_rate_ratio = exp(s[v, 1]), std_error = s[v, 2], p_value = s[v, 4])) }",
        f"poisson_m <- glm(y ~ X - 1, family = poisson(){offset})",
        "names(poisson_m$coefficients) <- colnames(X)",
        "dispersion <- sum(residuals(poisson_m, 'pearson')^2) / poisson_m$df.residual",
        "resultat <- list(mean_count = mean(y), variance_count = var(y), dispersion = dispersion,",
        "                 poisson = list(coefficients = coefficients_de(poisson_m), aic = AIC(poisson_m)))",
        "if (dispersion > 1.5) {",
        "  # Variance trop forte pour un Poisson : binomiale négative",
        "  alpha <- max(1e-6, (dispersion - 1) / mean(y))",
        f"  nb <- glm(y ~ X - 1, family = MASS::negative.binomial(theta = 1 / alpha){offset})",
        "  names(nb$coefficients) <- colnames(X)",
        "  resultat$negative_binomial <- list(alpha = alpha, coefficients = coefficients_de(nb))",
        "}",
    ])


def emit_diagnostics(params: dict[str, Any]) -> CodeBlock:
    cible, variables = _cible_variables(params, "featureCols", "feature_cols", "features")
    if not cible or not variables:
        return _absente("Diagnostics de régression")
    return _r("regressionDiagnostics", [
        *_donnees(cible, variables),
        "m <- lm(y ~ X - 1); e <- residuals(m); n <- length(y); k <- ncol(X) - 1",
        "r2 <- 1 - sum(e^2) / sum((y - mean(y))^2)",
        "bp <- n * summary(lm(e^2 ~ X[, -1]))$r.squared",
        "aplatissement <- mean((e - mean(e))^4) / mean((e - mean(e))^2)^2",
        "jb <- n / 6 * (asymetrie(e)^2 + (aplatissement - 3)^2 / 4)",
        "reset <- anova(m, lm(y ~ X + I(fitted(m)^2) - 1))",
        "p <- c('Breusch-Pagan' = pchisq(bp, k, lower.tail = FALSE), 'Jarque-Bera' = pchisq(jb, 2, lower.tail = FALSE),",
        "       'Ljung-Box' = Box.test(e, lag = min(10, max(1, n %/% 5)), type = 'Ljung-Box')$p.value, 'RESET' = reset$`Pr(>F)`[2])",
        "resultat <- list(r_squared = r2, r_squared_adj = 1 - (1 - r2) * (n - 1) / (n - k - 1),",
        "                 durbin_watson = sum(diff(e)^2) / sum(e^2),",
        "                 hypotheses = lapply(names(p), function(h) list(hypothese = h, p_value = unname(p[h]))))",
    ])


def emit_quantile(params: dict[str, Any]) -> CodeBlock:
    cible, variables = _cible_variables(params, "featureCols", "features")
    if not cible or not variables:
        return _absente("Régression quantile")
    taux = [float(q) for q in re.findall(r"\d*\.?\d+", str(params.get("quantiles") or ""))] or [0.1, 0.25, 0.5, 0.75, 0.9]
    taux = sorted(q / 100 if q > 1 else q for q in taux)
    return _r("quantileRegression", [
        *_donnees(cible, variables),
        f"resultat <- list(par_quantile = lapply(c({', '.join(map(str, taux))}), function(q) {{",
        "  b <- coef(quantreg::rq(y ~ X - 1, tau = q))",
        "  list(quantile = q, coefficients = lapply(seq_along(b), function(i) list(variable = sub('(Intercept)', 'const', colnames(X)[i],",
        "                                                                           fixed = TRUE), coefficient = unname(b[i]))))",
        "}))",
    ], ["library(quantreg)"], "erreurs standard non reprises : quantreg et statsmodels les estiment autrement")


def emit_panel(params: dict[str, Any]) -> CodeBlock:
    choix = params.get("_choix") or {}
    entite = params.get("entityCol") or params.get("entity_col") or choix.get("entity_column")
    temps = params.get("timeCol") or params.get("time_col") or choix.get("time_column")
    cible = params.get("targetCol") or params.get("target_col") or choix.get("target_column")
    variables = columns_helper(params, "covariates") or [
        c["variable"] for c in (choix.get("pooled_ols") or {}).get("coefficients", []) if c["variable"] != "const"]
    if not (entite and temps and cible and variables):
        return _absente("Panel")
    return _r("panel", [
        f"d <- na.omit(as.data.frame(df)[, {r_cols([entite, temps, cible, *variables])}])",
        "d <- d[order(d[[1]], d[[2]]), ]; id <- factor(d[[1]]); y <- d[[3]]; X <- as.matrix(d[-(1:3)])",
        "n <- length(y); N <- nlevels(id); moyenne <- function(v) ave(v, id)",
        "lister <- function(b, se, p) lapply(names(b), function(v) list(variable = v, coefficient = b[[v]], std_error = se[[v]], p_value = p[[v]]))",
        "Xm <- apply(X, 2, moyenne); varie <- apply(X - Xm, 2, var) > 1e-10",
        "Xf <- (X - Xm)[, varie, drop = FALSE]; k <- ncol(Xf)",
        "# Effets fixes : écarts à la moyenne de chaque entité",
        "inverse <- solve(crossprod(Xf)); bf <- drop(inverse %*% crossprod(Xf, y - moyenne(y)))",
        "ddl <- n - N - k; s2 <- sum((y - moyenne(y) - Xf %*% bf)^2) / ddl; vf <- inverse * s2; sef <- sqrt(diag(vf))",
        "# Effets aléatoires : pondération de Swamy-Arora",
        "inter <- lm(tapply(y, id, mean) ~ apply(X[, varie, drop = FALSE], 2, function(v) tapply(v, id, mean)))",
        "s2b <- sum(residuals(inter)^2) / (N - k - 1); s2u <- max(0, s2b - s2 / (n / N))",
        "theta <- 1 - sqrt(s2 / (s2 + n / N * s2u))",
        "Xr <- cbind(X[, varie, drop = FALSE] - theta * Xm[, varie, drop = FALSE], const = 1 - theta)",
        "re <- summary(lm(I(y - theta * moyenne(y)) ~ Xr - 1)); cr <- re$coefficients; rownames(cr) <- colnames(Xr); v <- names(bf)",
        "ecart <- bf - cr[v, 1]; vr <- vcov(re)[seq_along(v), seq_along(v), drop = FALSE]",
        "sv <- svd(vf - vr); garde <- sv$d > max(sv$d) * 1e-15",
        "pinv <- sv$v[, garde, drop = FALSE] %*% (t(sv$u[, garde, drop = FALSE]) / sv$d[garde])",
        "h <- max(0, drop(t(ecart) %*% pinv %*% ecart))",
        "resultat <- list(n_observations = n, n_entities = N,",
        "  pooled_ols = list(r2 = summary(lm(y ~ X))$r.squared),",
        "  fixed_effects = list(coefficients = lister(bf, sef, 2 * pt(-abs(bf / sef), ddl)), sigma2_fe = s2),",
        "  random_effects = list(coefficients = lister(cr[v, 1], cr[v, 2], cr[v, 4]), theta_weight = theta),",
        "  hausman_test = list(statistic = h, p_value = pchisq(h, k, lower.tail = FALSE)))",
    ])


def emit_vif(params: dict[str, Any]) -> CodeBlock:
    cols = colonnes_du_jeu(params, "analysables")
    source = f"as.data.frame(df)[, {r_cols(cols)}]" if cols else "as.data.frame(df)[sapply(df, is.numeric)]"
    return _r("vif", [
        "# Lignes complètes sur toutes les colonnes numériques, comme l'application",
        f"d <- {source}[complete.cases(df[sapply(df, is.numeric)]), ]",
        "resultat <- lapply(names(d), function(v) list(variable = v, vif = 1 / (1 - summary(lm(d[[v]] ~ as.matrix(d[setdiff(names(d), v)])))$r.squared)))",
    ])


def emit_pca(params: dict[str, Any]) -> CodeBlock:
    cible = params.get("targetCol")
    cols = columns_helper(params, "columns") or (params.get("_choix") or {}).get("variables") or [
        c for c in colonnes_du_jeu(params, "analysables") if c != cible]
    source = f"as.data.frame(df)[, {r_cols(cols)}]" if cols else "as.data.frame(df)[sapply(df, is.numeric)]"
    n = str(params.get("nComponents") or params.get("n_components") or "auto")
    return _r("pca", [
        f"d <- na.omit({source})",
        "acp <- prcomp(d, scale. = TRUE); valeurs <- acp$sdev^2",
        f"n_axes <- {int(n)}" if n.isdigit() else "n_axes <- max(2, sum(valeurs > 1))  # critère de Kaiser",
        "n_axes <- min(n_axes, length(valeurs)); garde <- seq_len(n_axes)",
        "print(round(sweep(acp$rotation[, garde, drop = FALSE], 2, acp$sdev[garde], '*'), 3))",
        "resultat <- list(n_components = n_axes, eigenvalues = valeurs[garde], explained_variance_ratio = (valeurs / sum(valeurs))[garde],",
        "                 cumulative_variance = cumsum(valeurs / sum(valeurs))[garde])",
        "biplot(acp, main = 'ACP')",
    ])


def emit_ca(params: dict[str, Any]) -> CodeBlock:
    qualitatives = colonnes_du_jeu(params, "categorielles")
    a = params.get("rowCol") or next(iter(qualitatives), None)
    b = params.get("colCol") or (qualitatives[1] if len(qualitatives) > 1 else None)
    if not (a and b):
        return _absente("AFC")
    return _r("ca", [
        f"P <- prop.table(table(df[[{r_literal(a)}]], df[[{r_literal(b)}]])); l <- rowSums(P); c_ <- colSums(P)",
        "sv <- svd((P - outer(l, c_)) / sqrt(outer(l, c_))); garde <- seq_len(min(dim(P)) - 1)",
        "valeurs <- sv$d[garde]^2",
        "lignes <- sweep(sv$u[, garde, drop = FALSE], 2, sv$d[garde], '*') / sqrt(l); rownames(lignes) <- names(l)",
        "print(round(lignes, 3))",
        "resultat <- list(eigenvalues = valeurs, explained_variance_ratio = valeurs / sum(valeurs))",
    ])


def emit_mca(params: dict[str, Any]) -> CodeBlock:
    cols = columns_helper(params, "columns") or colonnes_du_jeu(params, "categorielles")
    source = f"as.data.frame(df)[, {r_cols(cols)}]" if cols else "as.data.frame(df)[!sapply(df, is.numeric)]"
    return _r("mca", [
        f"d <- na.omit({source}); d[] <- lapply(d, factor)",
        "Z <- do.call(cbind, lapply(d, function(v) model.matrix(~ v - 1)))",
        "P <- Z / sum(Z); l <- rowSums(P); c_ <- colSums(P)",
        "valeurs <- svd((P - outer(l, c_)) / sqrt(outer(l, c_)))$d^2",
        "resultat <- list(eigenvalues = head(valeurs, min(ncol(Z) - ncol(d), 10)))",
    ])


def emit_hierarchical(params: dict[str, Any]) -> CodeBlock:
    cols = columns_helper(params, "features") or colonnes_du_jeu(params, "numeriques")
    methode = str(params.get("method") or "ward")
    distance = {"cityblock": "manhattan"}.get(str(params.get("metric")), "euclidean") if methode != "ward" else "euclidean"
    source = f"as.data.frame(df)[, {r_cols(cols)}]" if cols else "as.data.frame(df)[sapply(df, is.numeric)]"
    lien = "ward.D2" if methode == "ward" else methode
    return _r("hierarchicalClustering", [
        f"d <- na.omit({source}); k <- {int(params.get('k') or params.get('n_clusters') or 3)}",
        "z <- scale(d) * sqrt(nrow(d) / (nrow(d) - 1))  # écart-type de l'application (division par n)",
        f"distances <- dist(z, method = {r_literal(distance)}); arbre <- hclust(distances, method = {r_literal(lien)})",
        "groupe <- cutree(arbre, k)",
        "plot(arbre, labels = FALSE, hang = -1, main = 'Dendrogramme'); rect.hclust(arbre, k)",
        "print(aggregate(d, list(groupe = groupe), mean))",
        "resultat <- list(silhouette_score = mean(cluster::silhouette(groupe, distances)[, 3]),",
        "                 tailles = sort(as.integer(table(groupe))))",
    ], ["library(cluster)"])


def emit_compute(params: dict[str, Any]) -> CodeBlock:
    """Formule arithmétique simple : même écriture en R. Sinon, on le dit."""
    nom, formule = params.get("newColumn"), str(params.get("formula") or "")
    if not nom or not re.fullmatch(r"[\w\s.+\-*/()]+", formule):
        return CodeBlock(body=[f"# Formule d'origine, à écrire en R : {formule}",
                               "warning('Variable calculée non reproduite : formule à porter en R', call. = FALSE)"],
                         supported=False, note="formule de variable calculée à porter en R")
    return CodeBlock(body=[f"df[[{r_literal(nom)}]] <- with(df, {formule})"])
