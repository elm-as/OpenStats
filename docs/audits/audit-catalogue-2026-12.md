# Audit du catalogue OpenStats, décembre 2026

## Pourquoi cet audit

OpenStats doit permettre à d'autres de faire seuls ce que demande une étude complète. Un exemple : les 36 projets du hub DataScience. Cela suppose un audit des données, un protocole de validation adapté et des décisions chiffrées. L'outil doit rester utilisable pour des analyses simples.

Avant de concevoir ce « palier 3 », il faut savoir trois choses :

- ce que chaque analyse du catalogue produit réellement ;
- ce que l'outil détecte seul ;
- ce qu'il laisse passer.

Cet audit exécute **chaque analyse** et confronte chaque résultat à une valeur vraie ou à une règle de cohérence. Il n'a modifié aucune ligne de l'application.

Fichiers :

- `docs/audits/audit-catalogue-2026-12-annexe.md` : matrice complète, un verdict par cas.
- `docs/audits/audit-catalogue-2026-12.json` : résultats bruts.
- `backend/scripts/audit_catalogue/` : le script, à relancer après chaque correction.

## Méthode

**Deux jeux de données.**

1. **Le corpus de démonstration** (`data/demo/`) : clients 2 400 × 22, séries 1 461 × 10 et panel 2 880 × 11. Il a été construit pour que chaque analyse soit applicable, avec des effets connus :
   - ATT de 45 et 38 ;
   - effet instrumenté de 14 ;
   - rupture au 2023-03-01 ;
   - Granger orienté trafic → ventes ;
   - rang de cointégration 1 ;
   - coefficients within du panel ;
   - R² d'environ 0,81 et AUC d'environ 0,77.

   Ces valeurs viennent des générateurs de `backend/scripts/demo_dataset/`.
2. **Un fichier piège** : l'enquête de satisfaction aérienne (103 905 lignes, 25 colonnes), déjà étudiée à la main dans le projet APSAT. Elle contient :
   - une ligne sentinelle (1e8 dans les 14 notes et les retards, 1e11 km, modalités `MMMMM` et `XXXXXXXX`) ;
   - des notes 0 qui signifient « non concerné » ;
   - deux identifiants numériques ;
   - 4 cibles manquantes et 310 retards manquants ;
   - des cellules où la satisfaction est quasi déterministe.

   Un **témoin** identique, sans la seule ligne sentinelle, isole l'effet de cette ligne.

**Exécution isolée.**

- `python -m scripts.audit_catalogue` crée l'application avec une base SQLite et des dossiers jetables (`backend/scripts/audit_catalogue/.execution/`).
- La base réelle `backend/data/openstats.db` et les dossiers de données ne sont pas touchés. Leur empreinte a été vérifiée avant et après.
- Les clés d'API des LLM sont vidées pendant l'exécution.
- Chaque analyse est appelée par la voie qu'utilise l'interface : route REST, nœud canvas (`/canvas/run_pipeline`) ou `/analysis/advanced`.

**Verdicts.**

- **OK** : l'analyse s'exécute et le contrôle passe.
- **Écart** : elle s'exécute mais le résultat est faux, incohérent ou trompeur.
- **Échec** : erreur.
- **Injoignable** : la route ne peut pas aboutir.

La colonne « Contrôle » de l'annexe indique ce qui a été vérifié : une valeur vraie, une règle de cohérence, ou la seule exécution.

## Résultat d'ensemble

142 cas exécutés en 26 minutes. Résultats :

- 23 cas comparés à une valeur vraie ;
- 32 cas jugés sur une règle de cohérence ;
- 87 cas jugés sur la seule exécution sans erreur.

| Famille | Cas | OK | Écart | Échec | Injoignable |
|---|---:|---:|---:|---:|---:|
| Décrire | 30 | 27 | 3 | 0 | 0 |
| Comparer | 15 | 11 | 4 | 0 | 0 |
| Puissance et équivalence | 2 | 2 | 0 | 0 | 0 |
| Modéliser | 13 | 9 | 3 | 0 | 1 |
| Simuler | 16 | 5 | 9 | 2 | 0 |
| Réduire et grouper | 12 | 8 | 4 | 0 | 0 |
| Économétrie | 7 | 6 | 1 | 0 | 0 |
| Temps | 14 | 9 | 5 | 0 | 0 |
| Préparer | 12 | 12 | 0 | 0 | 0 |
| Pipelines | 10 | 8 | 2 | 0 | 0 |
| Restituer | 11 | 9 | 0 | 2 | 0 |
| **Total** | **142** | **106** | **31** | **4** | **1** |

Un « OK » d'exécution signifie seulement que l'analyse tourne et rend un résultat exploitable. La justesse n'est établie que pour les cas « valeur vraie ».

**Valeurs vraies du corpus et valeurs trouvées.**

| Analyse | Vrai | Trouvé | Verdict |
|---|---|---|---|
| Normalité (Shapiro) | p(score_credit) = 0,28 | 0,28, mais `is_normal` vide | Écart |
| ANOVA + post-hoc | effet fort | F = 404, Games-Howell, mais `is_significant` vide | Écart |
| χ² segment × canal / région × genre | associé / indépendant | 547 (p ≈ 0) / 2,8 (p = 0,59) | OK |
| ADF et KPSS sur la température | désaccord attendu | ADF non stationnaire, KPSS stationnaire | OK |
| TOST | équivalence | écart −1,6 dans ±20 | OK |
| AFC segment × canal | structure à un axe | axe 1 = 94 % | OK |
| Classification `churn` | AUC ≈ 0,77 | 0,79, mais variable postérieure en tête | Écart |
| Régression `valeur_client` | R² ≈ 0,81 | 0,80 en validation croisée | OK |
| DiD clients / panel | 45 / 38 | 39,4 (ET 4,7) / 39,4 (ET 8,6) | OK |
| 2SLS | 14 (MCO ≈ 39) | 15,1 (MCO 39,4), F = 342 | OK |
| Panel à effets fixes | 8,4 / 2,4 / −1,9 | 8,31 / 2,86 / −1,91, Hausman FE | OK |
| Cox | HR 0,69 / 0,65 / 1,03 | 0,69 pour les produits ; satisfaction et distance exclues | Écart |
| Chow | rupture au 2023-03-01 | F = 139, p ≈ 0 | OK |
| GARCH(1,1) | effet ARCH | α = 0,09, β = 0,88 | OK |
| Granger trafic → ventes | p < 0,001 | matrice vide (3 chemins) | Écart |
| Cointégration | rang 1 | nœud : r = 0 rejeté seulement ; VECM : rang 0 | OK / Écart |
| Valeurs atypiques | taux réel | toujours 5 % (paramètre) | Écart |

**Ce qui fonctionne bien.** Le cœur économétrique retrouve les valeurs vraies du corpus :

- DiD : 39,4 pour un vrai de 45, et 39,4 pour un vrai de 38.
- 2SLS : 15,1 pour un vrai de 14, avec l'écart d'endogénéité face aux MCO (39,4) bien affiché.
- Panel :
  - coefficients within 8,31 / 2,86 / −1,91 pour 8,4 / 2,4 / −1,9 ;
  - Hausman en faveur des effets fixes.
- Séries : rupture de Chow au 2023-03-01 et GARCH(1,1) persistant (0,98).
- Tests :
  - ANOVA F = 404 et post-hoc de Games-Howell ;
  - χ² = 547 sur le couple associé, non significatif sur le couple indépendant ;
  - TOST ;
  - le cas ADF / KPSS sur la température.
- Analyses factorielles : AFC (94 % sur l'axe 1) et ACM (correction de Benzécri).
- Régression : R² validé croisé de 0,80 pour un vrai de 0,81.
- Classification : AUC de 0,79 pour un vrai de 0,77.

Les rapports PDF, Word, HTML et PowerPoint sont produits.

**Ce qui ne va pas.** Les défauts se concentrent là où se joue une étude complète :

- la qualité des données ligne par ligne ;
- la validation ;
- l'honnêteté du score ;
- la fidélité de l'export.

Sur ces quatre points, l'outil produit des résultats **plausibles et faux, sans avertissement**. C'est le cas le plus dangereux pour un utilisateur non expert.

## Défauts classés

Chaque défaut est reproduit par le script. La cause est indiquée dans le code. Le correctif est seulement suggéré : rien n'a été modifié.

### Critiques : résultat faux ou trompeur, sans avertissement

**C1. La causalité de Granger est vide partout.**
- *Constat* : la matrice de Granger est entièrement `null` sur tous les chemins : nœud `granger`, VAR, VECM et auto-pipeline. Sur le corpus, trafic → ventes devrait sortir avec p < 0,001.
- *Cause* : `core/timeseries/tests_multivariate.py:test_granger_causality` appelle `grangercausalitytests(..., verbose=False)`. Statsmodels 0.15 a supprimé ce paramètre et lève une `TypeError`, avalée par un `except` qui laisse `None`.
- *Correctif* : retirer `verbose`, et faire remonter l'erreur au lieu de renvoyer une matrice vide.

**C2. Une cible manquante devient une classe.**
- *Constat* : sur le fichier piège, `model/train` entraîne sur trois classes : `None`, `neutral or dissatisfied` et `satisfied`. Des passagers réels du test sont prédits dans la classe « None ». La matrice de confusion est 3 × 3.
- *Constat dans la méthodologie* : la classe manquante reçoit le code −1 et survit au `dropna`. XGBoost échoue alors sur les 5 plis.
- *Constat dans le nettoyage automatique* : il impute la cible par le mode, ce qui revient à inventer 4 réponses « non satisfait ».
- *Cause dans `model/train`* : `core/modeling_preparation.py:_sanitize_dataframe` applique `astype(str)` aux colonnes texte avant le `dropna(subset=[cible])` de `prepare_data`. La valeur manquante devient le texte « None » et n'est plus retirée.
- *Cause dans la méthodologie* : `core/pipeline/stages/stage_modeling.py` encode la cible par `pd.Categorical(...).codes`, qui donne −1 à une valeur manquante. Le `dropna` qui suit ne la voit donc pas.
- *Correctif* : écarter toute ligne sans cible, partout, et le dire. Ne jamais imputer une cible.

**C3. La référence naïve de la méthodologie est calculée sur la mauvaise métrique.**
- *Constat* : les modèles sont notés en exactitude équilibrée, mais la référence est l'exactitude simple de la classe majoritaire : 0,567 au lieu de 0,5. Le gain affiché est sous-estimé (0,39 au lieu de 0,46), et le sera davantage sur une classe rare.
- *Cause* : `core/pipeline/models_comparison.py:_baseline_scores`.
- *Correctif* : calculer la référence avec la même fonction de score que les candidats.

**C4. Score déclaré sain sans contrôle de fuite.**
- *Constat dans la méthodologie* : l'étape 10 affirme « le score n'est pas gonflé par le réapprentissage ». Pourtant les transformations, les quantiles de winsorisation et le choix des colonnes retirées sont calculés sur toutes les lignes avant la validation croisée.
- *Constat sur un score élevé* : un score de 0,958 est qualifié d'« élevé », sans question sur une étiquette dérivée ou une fuite.
- *Constat sur le corpus* : `model/train` prédit `churn` avec `duree_relation_observee` comme première variable. Cette durée court jusqu'au départ, elle n'est donc connue qu'après l'événement.
- *Cause* : il n'existe aucune notion de variable connue avant ou après la décision. Le seul garde-fou est le nom des colonnes (`modeling_preparation.py`, règle `<cible>_*`).
- *Correctif* : intégrer les corrections au pipeline de validation croisée, retirer la phrase sur le score non gonflé, et ajouter un contrat d'information (voir palier 3).

**C5. Identifiants numériques utilisés comme variables explicatives.**
- *Constat* :
  - `Numero` (numéro de ligne) et `id` sont typés « continu » ;
  - la méthodologie affiche « Identifiants exclus : aucun » ;
  - `model/train` les utilise ;
  - le script exporté aussi.
- *Incohérence* : la route des corrélations les retire, par une autre règle (`_is_id_like`). Il y a donc trois règles d'identifiant dans le code, appliquées à des endroits différents.
- *Correctif* : une seule détection d'identifiant (unicité ≥ 95 % et pas de pouvoir explicatif plausible, nombres compris), appliquée dès le profil et respectée partout.

**C6. Une seule ligne aberrante transforme toute l'analyse, et personne ne la nomme.**
- *Constat A/B* :
  - avec la ligne sentinelle, la méthodologie trouve 157 problèmes, dont 136 colinéarités bloquantes (r = 1,00 entre la distance et chaque note) ;
  - sans elle, 8 problèmes, dont 1 colinéarité.
- *Ce que fait ensuite la boucle* : elle applique un log1p ou un log aux 14 notes ordinales de 0 à 5, ce qui masque le symptôme sans désigner la ligne.
- *Ce que fait le nettoyage automatique* : il plafonne la ligne à 5 sans le dire.
- *Cause* : les diagnostics sont colonne par colonne (`measurements.py`). Le seuil de valeurs atypiques est de 2 % : une ligne sur 100 000 ne compte pas.
- *Correctif* : un contrôle par ligne, avec des valeurs hors domaine connu (une note est comprise entre 0 et 5) et une influence mesurée par l'écart des statistiques avec et sans la ligne. Désigner la ligne à l'utilisateur avant toute transformation.

**C7. Les corrélations changent selon un tirage au hasard caché.**
- *Constat* : au-delà de 30 000 lignes, `GET /analysis/correlations` calcule Pearson sur 30 000 lignes tirées au hasard (Spearman au-delà de 15 000), sans le signaler. Sur le fichier piège, ce tirage exclut la ligne sentinelle : la route affiche r = 0,13 entre deux notes, quand l'étape bivariée de la méthodologie affiche 1,00 sur les mêmes données.
- *Cause* : `core/analysis.py:compute_correlation_matrix`.
- *Correctif* : calculer sur toutes les lignes (Pearson reste rapide à 100 000 lignes), ou afficher l'échantillonnage et la taille.

**C8. Les simulations portent sur un autre modèle que celui de l'utilisateur.**
- *Constat* : après l'entraînement d'une régression sur `valeur_client`, les scénarios, Monte Carlo, tornado et stress test simulent le classifieur de churn. Ce classifieur a été entraîné par un nœud canvas exécuté ensuite, et les deux partagent le même cache de session.
- *Constat sur les sorties* : les prédictions simulées sont des classes 0/1 et non des probabilités. Un « scénario optimiste » vaut donc 0 % de churn pour tout le monde.
- *Cause* : `dataset_manager._get_cache(id)["model_results"]` est écrit par toute voie d'entraînement. Le canvas et les routes REST se l'écrasent.
- *Correctif* : désigner explicitement le modèle simulé (identifiant d'entraînement) et utiliser `predict_proba` pour un classifieur.

**C9. Le code exporté ne refait pas l'analyse.**
- *Constat sur le contenu* : le script Python exporté depuis la méthodologie du fichier piège s'exécute, mais il :
  - garde les seules colonnes numériques, identifiants compris ;
  - entraîne une forêt aléatoire sur un découpage 75/25 unique ;
  - ignore le typage déclaré (`infer_objects`).
- *Constat sur les scores* : l'application annonce LightGBM à 0,958 d'exactitude équilibrée en validation croisée. Le script affiche une AUC de 0,989 et une exactitude de 0,95. Les deux chiffres ne sont pas comparables.
- *Cause* : `code_generation/python_nodes_analysis.py:emit_classification` choisit `select_dtypes(include='number')` quand le nœud n'a pas de liste de variables, et `pipeline/to_canvas.py` n'en transmet jamais.
- *Correctif* : transmettre au canvas la liste exacte des variables, l'encodage, le protocole et le modèle retenus. Vérifier l'export en le rejouant et en comparant le score.

**C10. L'auto-pipeline annonce un succès quand des étapes échouent.**
- *Constat* : les étapes `survival`, `causal` et `manifold` échouent toujours, et la route répond tout de même HTTP 200.
- *Cause* : elles importent `app.core.survival`, `app.core.causal` et `factor_analysis.run_tsne`, qui n'existent pas (`core/auto_pipeline/executor.py:_dispatch`).
- *Correctif* : brancher ces étapes sur `survival_analysis.py`, `causal_inference.py` et le nœud manifold, et renvoyer un statut partiel.

### Majeurs : résultat incomplet ou mal choisi

**M1. Le modèle retenu par `model/train` est choisi sur le jeu de test.**
- *Constat* : sur `churn`, XGBoost est retenu (validation croisée 0,683) alors que la régression logistique fait mieux en validation croisée (0,702). Le jeu de test sert à la fois à choisir et à annoncer le score, qui est donc optimiste.
- *Cause* : `core/modeling_competitive.py`, lignes 132 à 134, trie sur `metrics.r2` ou `metrics.f1_weighted`, calculés sur le test.
- *Correctif* : choisir sur la moyenne de validation croisée, puis évaluer une seule fois le modèle retenu sur le test.

**M2. Le modèle de Cox impose ses covariables.**
- *Constat* : la survie prend les 5 premières colonnes numériques. Sur le corpus, la satisfaction et la distance (HR vrais 0,69 et 1,03) en sont exclues, et l'utilisateur ne peut pas les choisir.
- *Cause* : `core/survival_analysis.py`, vers la ligne 218.
- *Correctif* : accepter une liste de covariables, et proposer par défaut celles qui ne sont ni la durée ni l'événement.

**M3. L'analyse de sensibilité échoue dès qu'il existe une variable qualitative.**
- *Constat* : HTTP 500 « Could not convert string 'Jeune actifJeune actif…' », par la route REST comme par le nœud canvas.
- *Cause* : `core/scenarios_simulation.py` calcule la moyenne de chaque colonne du jeu, y compris les colonnes texte.
- *Correctif* : ne faire varier que les variables numériques du modèle, et fixer les qualitatives à leur mode.

**M4. Les exports Excel et JSON échouent après une analyse canvas.**
- *Constat Excel* : HTTP 500 « 'list' object has no attribute 'get' ». Le nœud `correlation` écrit son résultat à plat dans le cache (`analysis.correlations = {matrix, columns, …}`). L'export attend un dictionnaire par méthode (`{pearson: {…}}`) et parcourt donc `columns` comme une méthode.
- *Cause Excel* : `api/v1/canvas/nodes/descriptive.py:112` côté écriture, `core/export_frames_stats.py:_significant_correlations_frame` côté lecture.
- *Constat JSON* : HTTP 500 « Object of type Pipeline is not JSON serializable ».
- *Cause JSON* : le paquet d'export reprend `cache["model_results"]` tel quel (`services/dataset_versions.py:179`). Après un nœud de modélisation canvas, il contient l'objet scikit-learn.
- *Correctif* : un seul format de cache par analyse, quelle que soit la voie, et un export qui ne sérialise que des résumés.

**M5. Les plages de variables du modèle sont introuvables alors que la prédiction fonctionne.**
- *Constat* : `GET /model/feature-ranges` répond 404 « Aucun modèle entraîné » juste après un `model/train` réussi, alors que `model/predict` fonctionne.
- *Cause* : la route lit `ds.get("model_results")`, une clé que l'entraînement ne remplit pas. Il écrit dans le cache de session.
- *Correctif* : lire le même cache que `model/predict`.

**M6. Des modèles du catalogue échouent toujours.**
- *Constat* : AdaBoost échoue sur tous les jeux. QDA échoue sur le corpus et sur le fichier piège. L'échec n'est visible que dans `failed`.
- *Cause* : `core/modeling_registry.py:146` passe `algorithm=["SAMME"]`, paramètre absent de scikit-learn 1.9 (« Invalid parameter 'algorithm' »). QDA échoue car la matrice de covariance d'une classe n'est pas de rang plein (indicatrices colinéaires).
- *Correctif* : retirer `algorithm`, régulariser QDA (`reg_param`), et afficher les échecs à l'utilisateur.

**M7. Les rapports de cotes de la logistique sont illisibles.**
- *Constat* : le résumé statistique de la régression logistique donne des écarts-types de l'ordre de 1e7 et p = 1 pour les modalités.
- *Cause* : toutes les indicatrices et la constante sont gardées ensemble, ce qui crée une colinéarité parfaite.
- *Correctif* : retirer une modalité de référence par variable (`drop_first`) dans le modèle `statsmodels` du résumé.

**M8. L'explicabilité ajuste toujours un régresseur.**
- *Constat* : sur la cible binaire `churn`, le nœud `explainability` entraîne un `RandomForestRegressor`. Les valeurs SHAP portent sur un autre modèle que celui de l'utilisateur.
- *Correctif* : expliquer le modèle entraîné, ou au moins choisir un classifieur quand la cible est qualitative.

**M9. DBSCAN et la variété (t-SNE + DBSCAN) rendent 0 groupe sans avertissement.**
- *Constat* : tous les points sont classés comme bruit avec les paramètres par défaut.
- *Correctif* : estimer `eps` par la courbe des k plus proches voisins, et signaler un résultat sans groupe.

**M10. La vérification des hypothèses ne vérifie rien pour `compare_means`.**
- *Constat* : `check-assumptions` renvoie `checks: []` et `all_passed: true`.
- *Cause* : `recommendations_tests.py:check_assumptions_for_test` ne connaît que `means_comparison`, `t_test`, `anova` et `correlation`, alors que le type envoyé par l'interface est `compare_means`.
- *Correctif* : aligner les noms, et répondre « type inconnu » plutôt qu'un succès vide.

**M11. Prophet est exclu de la validation hors échantillon.**
- *Constat* : demandé avec ARIMA, SARIMA et Holt-Winters, Prophet est ajusté mais absent du classement hors échantillon. Il est ensuite placé dernier avec un AIC infini, quelle que soit sa précision.
- *Cause* : `core/timeseries/univariate.py`, lignes 257 à 263, et la liste des modèles de `backtest.py`.
- *Correctif* : inclure Prophet dans l'origine glissante.

**M12. Le rang de cointégration est mal établi.**
- *Constat VECM* : la route classe `indice_prix_matiere` en I(2) alors qu'il est I(1). Elle conclut à des ordres hétérogènes et retient le rang 0 (vrai : 1).
- *Constat sur le nœud `cointegration`* : il ne teste que r = 0 et ne donne pas de rang.
- *Correctif* : confirmer l'ordre d'intégration par ADF et KPSS ensemble avant de refuser Johansen, et publier la trace complète.

**M13. L'ACP et le VIF incluent la cible et les indicatrices binaires.**
- *Constat* : sur le corpus, `valeur_client`, `churn` et des variables 0/1 entrent dans l'ACP et le VIF. Les axes mélangent donc ce qu'on cherche à expliquer avec ce qui l'explique.
- *Correctif* : exclure la cible déclarée, et signaler les variables binaires.

**M14. Le stress test produit des valeurs impossibles.**
- *Constat* : un choc de −2 écarts-types donne un revenu de −10 433.
- *Correctif* : borner les chocs au domaine observé (minimum et maximum), ou appliquer le choc en relatif.

**M15. Les enseignements ignorent les analyses déjà faites.**
- *Constat* : après les statistiques descriptives, les tests et deux modèles, `insights` ne rend que 3 alertes d'asymétrie.
- *Cause* : la route lit un cache d'analyses que les autres routes ne remplissent pas.

**M16. Le nettoyage automatique modifie des valeurs sans le dire.**
- *Constat sur la cible* : il impute la cible (voir C2).
- *Constat sur les notes* : il relève au 1er centile les notes 0, qui signifient « non concerné » (472 en espace pour les jambes, 107 en restauration).
- *Constat sur les modalités* : il garde `MMMMM` et `XXXXXXXX`.
- *Constat sur le journal* : il annonce une imputation « médiane » pour des colonnes qualitatives.
- *Correctif* : ne jamais toucher la cible. Lister chaque modification dans le journal, avec le nombre de lignes concernées.

### Mineurs

- **Boîte à moustaches et violon** : `chart-data` de type `box` et `violin` ne renvoie que la moyenne par groupe, sans quartiles ni distribution.
- **Valeurs atypiques** : le nœud `outliers` annonce toujours 5 % de valeurs atypiques, car `contamination=0.05` est fixé (`api/v1/canvas/nodes/descriptive.py`, vers la ligne 201). Il faut l'indiquer, ou utiliser `contamination="auto"`.
- **Verdicts vides** : `is_normal` du nœud `testNormality` et `is_significant` du nœud `testAnova` valent `null`. Le booléen numpy n'est pas converti en booléen Python avant la sérialisation.
- **ANOVA classique** : `compare_means` applique une ANOVA classique avec `normality_assumed: true` sur un revenu log-normal, alors que Levene donne p ≈ 0. Le nœud canvas `testAnova` choisit correctement Welch et Games-Howell. Les deux voies ne suivent donc pas la même règle.
- **Profil** : la fiche du jeu affiche `active_columns: 0`.
- **Durée** : l'analyse méthodique d'une série quotidienne de 1 461 points prend environ 6 minutes, sans indication de progression.

## Fichier piège : ce que l'outil voit et ce qu'il rate

Le fichier piège teste ce qu'une analyste attentive relève sur la même table. Résultat : **0 détecté, 3 partiels, 9 ratés.** Le détail complet est dans l'annexe.

| # | Piège | Verdict | Ce que fait l'application | Où |
|---:|---|---|---|---|
| 1 | Ligne sentinelle (1e8, 1e11) | Partiel | Avec la ligne : 157 problèmes, dont 136 colinéarités. Sans elle : 8. Aucun message ne désigne la ligne. La boucle passe les notes au log, le nettoyage automatique la plafonne sans le dire, et la route des corrélations ne la tire pas. | C6, C7 |
| 2 | Modalités `MMMMM` et `XXXXXXXX` | Raté | Une ligne chacune, sans alerte dans le profil, la méthodologie ou le nettoyage. Elles restent après nettoyage. | `core/pipeline/measurements.py` |
| 3 | Note 0 = « non concerné » | Raté | 3 103 zéros pour le wifi et 4 487 pour la réservation sont traités comme de vraies notes. Le nettoyage automatique en remonte certains au 1er centile. | M16 |
| 4 | Identifiants `Numero` et `id` | Raté | Typés « continu ». « Identifiants exclus : aucun ». Utilisés par `model/train` et par le script exporté. | C5 |
| 5 | 4 cibles manquantes | Raté | `model/train` crée une classe « None » : matrice 3 × 3, et 179 passagers réels du test sont prédits dans cette classe. Le nettoyage automatique impute la cible par le mode. | C2 |
| 6 | 310 retards à l'arrivée manquants | Partiel | Lignes retirées par `dropna` (103 905 → 103 589), visibles seulement dans le nombre de lignes. Aucune imputation par le retard au départ. | `stage_modeling.py` |
| 7 | Cellule quasi déterministe | Raté | 0 satisfait sur 25 182 voyageurs personnels notant le wifi de 1 à 3. Aucune analyse ne croise les notes avec le type de voyage, et aucun message ne parle d'étiquette dérivée. | C4 |
| 8 | Variables qualitatives dominantes | Partiel | Bien utilisées par l'application (fidélité et type de voyage parmi les 6 premières), mais absentes du script exporté. | C9 |
| 9 | Référence naïve | Raté | 0,567 (exactitude simple) face à une exactitude équilibrée. Gain affiché 0,39 au lieu de 0,46. | C3 |
| 10 | Score sans alerte | Raté | 0,958 qualifié d'« élevé ». La validation affirme « le score n'est pas gonflé ». | C4 |
| 11 | Protocole de validation | Raté | Validation croisée stratifiée sur un échantillon de 25 000 lignes, ou découpage aléatoire. Aucun protocole groupé ni temporel, aucune comparaison. | palier 3 |
| 12 | Fidélité de l'export | Raté | Le script tourne mais calcule autre chose : forêt aléatoire sur colonnes numériques, AUC 0,989 contre LightGBM à 0,958 dans l'application. | C9 |

**Effet d'une seule ligne.** Le témoin ne diffère du fichier piège que par la ligne 249. Les diagnostics passent de 18 avis à 3, et les problèmes de la méthodologie de 157 à 8. Les corrections choisies changent aussi : log sur 14 notes avec la ligne, une seule winsorisation sans elle. Un utilisateur qui ne connaît pas la ligne n'a aucun moyen de comprendre ce changement.

## Conséquences pour le palier 3

Chaque groupe de défauts correspond à un module qui manque.

| Manque constaté | Module à concevoir |
|---|---|
| C4, C5, durée de relation utilisée pour prédire le départ | **Contrat d'information.** Chaque variable est déclarée connue avant ou après la décision, identifiant, cible ou groupe. Le contrat est proposé automatiquement (unicité, noms, corrélation quasi parfaite avec la cible) et validé par l'utilisateur. Il est respecté par la méthodologie, `model/train`, le canvas et l'export. |
| C2, C6, modalités invalides, zéros « non concerné » | **Contrôles de plausibilité par ligne et par modalité.** Domaines connus (notes de 0 à 5, durées positives), codes sentinelles (0, 999, 1e8), modalités à un seul individu, influence d'une ligne sur les statistiques. Les lignes sont désignées avant toute transformation, jamais corrigées en silence. |
| C3, C4, protocole unique en validation croisée aléatoire, modèle retenu sur le jeu de test | **Comparateur de protocoles.** Aléatoire, groupé (par client, agence, zone) et temporel, sur les mêmes modèles, avec corrections apprises dans chaque pli. Il affiche l'écart entre protocoles, comme dans BKMTL (0,95 → 0,74) ou HPAVM (7,9 % → 10,3 %). |
| C8, simulations sur des classes, scores sans traduction | **Module de décision.** Coûts et gains saisis par l'utilisateur, seuil de rentabilité, profit par politique, intervalles conformes pour la régression. Il utilise le modèle explicitement choisi. |
| C9 | **Export de projet fidèle.** Le script reprend les variables, l'encodage, le protocole et le modèle de l'application. Un test rejoue l'export et compare le score. |
| C1, C10, Échec et Injoignable de l'annexe | **Garde-fous d'exécution.** Une exception de calcul ne peut pas devenir un tableau vide ou un HTTP 200. Ce script d'audit doit tourner en intégration continue. |

## Reproduire

```bash
cd backend
.venv/Scripts/python.exe -m scripts.audit_catalogue --fichier-pieges <enquete_satisfaction.xlsx>
# une famille seulement, sans fichier piège :
.venv/Scripts/python.exe -m scripts.audit_catalogue --familles temps --sans-pieges
```

Le fichier piège n'est pas versionné : c'est le classeur de l'enquête, feuille `Data`. Sans lui, le script exécute tout le catalogue sur le corpus de démonstration.
