"""
Survie, causalité, décomposition saisonnière, rupture et groupes en R.

Mêmes formules que l'application, mêmes noms de résultats.
"""

from __future__ import annotations

from typing import Any

from app.core.code_generation.emitter import CodeBlock, r_cols, r_literal
from app.core.code_generation.r_nodes_base import colonnes_du_jeu, columns_helper, target_helper
from app.core.code_generation.r_nodes_econometrics import AIDES_TEMPORELLES_R
from app.core.code_generation.r_nodes_tests import _absente, _r


def _numerique(colonnes: list[str], *exclues: str | None) -> str | None:
    return next((c for c in colonnes if c not in exclues), None)


def emit_survival(params: dict[str, Any]) -> CodeBlock:
    """Kaplan-Meier, log-rank (deux groupes) et modèle de Cox."""
    duree = params.get("durationCol") or params.get("duration_col") or _numerique(colonnes_du_jeu(params, "numeriques"))
    evenement = params.get("eventCol") or params.get("event_col") or _numerique(colonnes_du_jeu(params, "binaires"))
    if not duree or not evenement:
        return _absente("Survie")
    groupe = params.get("groupCol") or params.get("group_col")
    cols = [duree, evenement] + ([groupe] if groupe else [])
    covariables = [c for c in columns_helper(params, "covariates") or colonnes_du_jeu(params, "analysables") if c not in cols]
    corps = [
        f"d <- na.omit(as.data.frame(df)[, {r_cols(cols)}])",
        "km <- survfit(Surv(d[[1]], d[[2]] == 1) ~ 1); survie <- summary(km, times = km$time)",
        "plot(km, xlab = 'Durée', ylab = 'Survie', main = 'Kaplan-Meier')",
        "atteint <- which(round(km$surv, 4) <= 0.5)",
        "resultat <- list(n_observations = nrow(d), n_events = sum(d[[2]] == 1),",
        "                 median_survival_time = if (length(atteint)) km$time[atteint[1]] else NULL,",
        "                 survie = data.frame(time = km$time, survival_probability = km$surv))",
    ]
    if groupe:
        corps += [
            "if (length(unique(d[[3]])) == 2) {",
            "  lr <- survdiff(Surv(d[[1]], d[[2]] == 1) ~ d[[3]])",
            "  resultat$log_rank_test <- list(chi2_statistic = lr$chisq, p_value = pchisq(lr$chisq, 1, lower.tail = FALSE))",
            "}",
            "lines(survfit(Surv(d[[1]], d[[2]] == 1) ~ d[[3]]), col = seq_along(unique(d[[3]])) + 1)",
        ]
    if covariables:
        corps += [
            f"dc <- na.omit(as.data.frame(df)[, {r_cols([duree, evenement, *covariables])}])",
            "cox <- coxph(Surv(dc[[1]], dc[[2]] == 1) ~ as.matrix(dc[-(1:2)]), ties = 'breslow')",
            "s <- summary(cox)$coefficients; rownames(s) <- names(dc)[-(1:2)]",
            "resultat$cox_regression <- list(hazard_ratios = as.list(s[, 'exp(coef)', drop = FALSE][, 1]),",
            "                                p_values = as.list(s[, 'Pr(>|z|)', drop = FALSE][, 1]), log_likelihood = cox$loglik[2])",
        ]
    return _r("survival", corps, ["library(survival)"])


def emit_causal(params: dict[str, Any]) -> CodeBlock:
    """Différence de différences, appariement sur score de propension ou variables instrumentales."""
    numeriques, binaires = colonnes_du_jeu(params, "numeriques"), colonnes_du_jeu(params, "binaires")
    y = params.get("outcomeCol") or params.get("outcome_col") or _numerique(numeriques)
    t = params.get("treatmentCol") or params.get("treatment_col") or _numerique(binaires)
    methode = str(params.get("method") or "did")
    if not (y and t):
        return _absente("Causalité")
    if methode == "did":
        temps = params.get("timeCol") or params.get("time_col") or _numerique(binaires, t)
        if not temps:
            return _absente("Différence de différences")
        return _r("causal", [
            f"d <- na.omit(as.data.frame(df)[, {r_cols([y, t, temps])}]); names(d) <- c('y', 'traite', 'apres')",
            "s <- summary(lm(y ~ traite * apres, data = d)); e <- s$coefficients['traite:apres', ]",
            "resultat <- list(att_estimate = e[[1]], std_error = e[[2]], p_value = e[[4]], r_squared = s$r.squared, n_observations = nrow(d))",
        ])
    if methode == "psm":
        covariables = [c for c in columns_helper(params, "covariates") or numeriques if c not in (y, t)][:8]
        return _r("causal", [
            f"d <- na.omit(as.data.frame(df)[, {r_cols([y, t, *covariables])}]); names(d)[1:2] <- c('y', 'traite')",
            "score <- qlogis(pmin(pmax(fitted(glm(traite ~ . - y, data = d, family = binomial())), 1e-4), 1 - 1e-4))",
            "traites <- which(d$traite == 1); temoins <- which(d$traite == 0)",
            f"etrier <- {float(params.get('caliper') or 0.2)} * sd(score)",
            "# Chaque traité est apparié au témoin le plus proche, dans la limite de l'étrier",
            "proche <- sapply(traites, function(i) temoins[which.min(abs(score[temoins] - score[i]))])",
            "garde <- abs(score[proche] - score[traites]) <= etrier; n <- sum(garde)",
            "ecarts <- d$y[traites[garde]] - d$y[proche[garde]]; usage <- table(proche[garde])",
            "se <- sqrt(var(d$y[traites[garde]]) / n + sum(usage^2) / n^2 * var(d$y[as.integer(names(usage))]))",
            "resultat <- list(att = mean(ecarts), std_error = se, n_matched_pairs = n, p_value = 2 * pt(-abs(mean(ecarts) / se), n - 1))",
        ], note="score de propension estimé sans la pénalité de l'application : résultat proche, pas identique")
    instrument = params.get("instrumentCol") or params.get("instrument_col") or _numerique(numeriques, y, t)
    return _r("causal", [
        f"d <- na.omit(as.data.frame(df)[, {r_cols([y, t, instrument])}]); names(d) <- c('y', 'x', 'z')",
        "etape1 <- lm(x ~ z, data = d); b <- coef(lm(d$y ~ fitted(etape1)))",
        "residus <- d$y - b[[1]] - b[[2]] * d$x; ddl <- nrow(d) - 2",
        "se <- sqrt(sum(residus^2) / ddl / sum((fitted(etape1) - mean(d$x))^2))",
        "resultat <- list(coefficient = b[[2]], p_value = 2 * pt(-abs(b[[2]] / se), ddl), ols_coefficient = coef(lm(y ~ x, data = d))[[2]],",
        "                 first_stage_f = summary(etape1)$fstatistic[[1]], first_stage_r2 = summary(etape1)$r.squared, n_observations = nrow(d))",
    ])


def emit_decomposition(params: dict[str, Any]) -> CodeBlock:
    """Décomposition additive : moyenne mobile centrée, bords prolongés en ligne droite."""
    choix = params.get("_choix") or {}
    valeur = target_helper(params) or choix.get("column") or _numerique(colonnes_du_jeu(params, "numeriques"))
    date = params.get("dateCol") or _numerique(colonnes_du_jeu(params, "dates"))
    if not valeur:
        return _absente("Décomposition")
    tri = f"d <- d[order(d[[{r_literal(date)}]]), ]" if date else "# aucune date : ordre des lignes"
    return _r("tsDecomposition", [
        f"d <- as.data.frame(df)[!is.na(df[[{r_literal(valeur)}]]), ]", tri,
        f"x <- d[[{r_literal(valeur)}]]; n <- length(x); periode <- {int(params.get('period') or 7)}",
        "poids <- if (periode %% 2 == 0) c(0.5, rep(1, periode - 1), 0.5) / periode else rep(1 / periode, periode)",
        "tendance <- as.numeric(stats::filter(x, poids)); connus <- which(!is.na(tendance))",
        "prolonge <- function(i, vers) { b <- coef(lm(tendance[i] ~ i)); b[[1]] + b[[2]] * vers }",
        "avant <- seq_len(connus[1] - 1); apres <- if (max(connus) < n) (max(connus) + 1):n else integer(0)",
        "debut <- prolonge(head(connus, periode), avant); fin <- prolonge(head(tail(connus, periode + 1), periode), apres)",
        "tendance[avant] <- debut; tendance[apres] <- fin",
        "phase <- (seq_len(n) - 1) %% periode; effet <- tapply(x - tendance, phase, mean)",
        "saison <- as.numeric((effet - mean(effet))[as.character(phase)]); residu <- x - tendance - saison",
        "resultat <- list(trend_mean = mean(tendance), seasonal_std = sd(saison), resid_std = sd(residu))",
        "matplot(cbind(x, tendance), type = 'l', lty = 1, ylab = '', main = 'Série et tendance')",
    ])


def emit_chow(params: dict[str, Any]) -> CodeBlock:
    """Rupture de Chow : point choisi, ou celui où la statistique F est la plus forte."""
    choix = params.get("_choix") or {}
    numeriques = colonnes_du_jeu(params, "numeriques")
    date = params.get("dateCol") or _numerique(colonnes_du_jeu(params, "dates"))
    cible = target_helper(params) or _numerique(numeriques, date)
    variables = columns_helper(params, "featureCols") or [c for c in numeriques if c not in (cible, date)][:5]
    if not cible or not variables:
        return _absente("Test de Chow")
    rupture = params.get("breakPoint") or None
    tri = f"d <- d[order(d[[{r_literal(date)}]]), ]" if date else "# aucune date : ordre des lignes"
    if rupture and date:
        choisi = f"i <- which(as.character(d[[{r_literal(date)}]]) == {r_literal(str(rupture))})[1]"
    else:
        choisi = f"i <- {int(rupture) if str(rupture or '').isdigit() else 'essais[which.max(sapply(essais, f_chow))]'}"
    return _r("chowTest", [
        "d <- as.data.frame(df)", tri, choisi if rupture and date else "",
        f"m <- as.matrix(na.omit(d[, {r_cols([cible, *variables])}])); y <- m[, 1]; X <- cbind(1, m[, -1])",
        "n <- length(y); k <- ncol(X); rss <- function(l) sum(lm.fit(X[l, , drop = FALSE], y[l])$residuals^2)",
        "total <- rss(seq_len(n))",
        "f_chow <- function(i) { libre <- rss(seq_len(i)) + rss((i + 1):n); ((total - libre) / k) / (libre / (n - 2 * k)) }",
        "bord <- max(k + 1, as.integer(n * 0.15)); essais <- bord:(n - bord - 1)",
        "" if rupture and date else choisi,
        "resultat <- list(f_statistic = f_chow(i), p_value = pf(f_chow(i), k, n - 2 * k, lower.tail = FALSE), break_index = i)",
    ], [AIDES_TEMPORELLES_R], note="" if not choix.get("error") else str(choix["error"]))


def emit_cluster(params: dict[str, Any]) -> CodeBlock:
    """K-means ou CAH, avec le nombre de groupes retenu par l'application."""
    choix = params.get("_choix") or {}
    methode = str(params.get("method") or "kmeans")
    k = choix.get("k") or params.get("n_clusters") or params.get("k")
    if methode in ("dbscan", "gmm"):
        return CodeBlock(body=[f"warning('Méthode {methode} : utilisez le script Python, R donnerait d autres groupes', call. = FALSE)"],
                         supported=False, note=f"groupes {methode} : seulement dans le script Python")
    cols = columns_helper(params, "columns") or colonnes_du_jeu(params, "analysables")
    source = f"as.data.frame(df)[, {r_cols(cols)}]" if cols else "as.data.frame(df)[sapply(df, is.numeric)]"
    calcul = "kmeans(z, k, nstart = 25, iter.max = 100)$cluster" if methode == "kmeans" else "cutree(hclust(distances, 'ward.D2'), k)"
    return _r("clustering", [
        f"z <- scale(na.omit({source})); distances <- dist(z); set.seed(42)",
        f"k <- {int(k)}  # nombre de groupes retenu par l'application" if choix.get("k") else (
            f"k <- {int(k)}" if k else
            "k <- (2:6)[which.max(sapply(2:6, function(j) mean(cluster::silhouette(kmeans(z, j, nstart = 25)$cluster, distances)[, 3])))]"),
        f"groupe <- {calcul}",
        "resultat <- list(k = k, silhouette = mean(cluster::silhouette(groupe, distances)[, 3]), tailles = sort(as.integer(table(groupe))))",
        "plot(prcomp(z)$x[, 1:2], col = groupe, pch = 19, main = 'Groupes')",
    ], ["library(cluster)"], "silhouette calculée sur toutes les lignes (sur 500 lignes tirées au hasard dans l'application)")


def _seulement_python(quoi: str):
    def emettre(params: dict[str, Any]) -> CodeBlock:
        return CodeBlock(body=[f"warning({r_literal(quoi + ' : étape disponible dans le script Python seulement')}, call. = FALSE)"],
                         supported=False, note=f"{quoi} : seulement dans le script Python")
    return emettre


# Le hasard ou la bibliothèque d'origine n'existent pas en R : un équivalent donnerait d'autres chiffres.
SEULEMENT_PYTHON = {
    "outliers": _seulement_python("Valeurs atypiques (Isolation Forest)"),
    "manifold": _seulement_python("Projection t-SNE"),
    "garch": _seulement_python("Volatilité GARCH"),
    "simulation": _seulement_python("Simulation"),
}
