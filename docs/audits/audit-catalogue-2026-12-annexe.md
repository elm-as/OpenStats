# Annexe : matrice de couverture du catalogue OpenStats

Généré par `python -m scripts.audit_catalogue` le 2026-12-08, branche `audit/catalogue-complet`, commit `e991630`. Durée totale : 1535 s.

Verdicts : **OK** l'analyse s'exécute et le contrôle passe ; **Écart** elle s'exécute mais le résultat est faux ou incohérent ; **Échec** erreur ou exception ; **Injoignable** route qui ne peut pas aboutir (cache vide, module absent). La colonne Contrôle indique ce qui a été vérifié : une valeur vraie du corpus, une règle de cohérence, ou la seule exécution.

## Synthèse par famille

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

## Fichier piège (enquête de satisfaction aérienne)

| # | Piège | Verdict | Ce que fait l'application |
|---:|---|---|---|
| 1 | Ligne sentinelle (1e8, 1e11) | Partiel | ligne Excel 249 (1e8 sur 14 notes et 2 retards, 1e11 km). Avec elle : 157 problèmes (136 colinéarités bloquantes, 17 asymétries) ; sans elle : 8 problèmes (1 colinéarité). Aucun message ne désigne la ligne. La boucle applique 15 log1p sur des notes 0-5 et masque le symptôme ; le nettoyage automatique plafonne la ligne (max des notes 5) sans le dire. La route des corrélations tire 30 000 lignes au hasard et ne voit pas la ligne. |
| 2 | Modalités invalides MMMMM / XXXXXXXX | Raté | Gender {'Female': 52727, 'Male': 51176, 'nan': 1, 'MMMMM': 1}, Class {'Business': 49661, 'Eco': 46745, 'Eco Plus': 7494, 'nan': 4, 'XXXXXXXX': 1} : les modalités MMMMM et XXXXXXXX (1 ligne chacune) passent sans alerte dans le profil, la méthodologie et le nettoyage automatique (encore présentes après : {'Female': 52728, 'Male': 51176, 'MMMMM': 1}). |
| 3 | Note 0 = non concerné | Raté | zéros (« non concerné ») traités comme des notes : wifi 3103, réservation 4487. Le nettoyage automatique en relève certains au 1er centile sans le signaler : {'Gate location': (1, 0), 'Food and drink': (107, 0), 'Seat comfort': (1, 0), 'Inflight entertainment': (14, 0), 'On-board service': (3, 0), 'Leg room service': (472, 0), 'Checkin service': (1, 0), 'Inflight service': (3, 0), 'Cleanliness': (12, 0)}. |
| 4 | Identifiants Numero et id | Raté | profil : Numero = continu, id = continu ; identifiants exclus par la méthodologie : [] ; utilisés par model/train : ['Numero', 'id'] ; script exporté : toutes les colonnes numériques (True). Seule la route des corrélations les retire, par une autre règle. |
| 5 | Cible manquante | Raté | 4 cibles manquantes. model/train en fait une classe : ['None', 'neutral or dissatisfied', 'satisfied'], matrice de confusion 3×3 ; 179 passagers du test sont prédits dans la classe « None ». Le nettoyage automatique impute la cible par le mode ({'neutral or dissatisfied': 58877, 'satisfied': 45024, 'nan': 4} → {'neutral or dissatisfied': 58881, 'satisfied': 45024}). |
| 6 | Retards à l'arrivée manquants | Partiel | les lignes incomplètes sont retirées par dropna avant la modélisation (103905 → 103589), mentionné seulement dans le nombre de lignes ; aucune imputation par le retard au départ, aucune alerte (seuil de 5 %). |
| 7 | Cellules quasi déterministes | Raté | 0 satisfait sur 25182 voyageurs personnels notant le wifi de 1 à 3 : une telle cellule signale une étiquette dérivée d'une règle. L'application ne croise pas les notes par segment, et l'étape bivariée ne relie pas les variables à une cible qualitative. Mots d'alerte trouvés : aucun. |
| 8 | Variables catégorielles dominantes | Partiel | utilisées dans l'application (6 premières variables de model/train : ['Inflight wifi service', 'Online boarding', 'Customer Type_Loyal Customer', 'Type of Travel_Business travel', 'Checkin service', 'Class_Business']), mais absentes du script exporté, qui ne garde que les colonnes numériques. |
| 9 | Référence naïve | Raté | référence 0.5666 = exactitude simple de la classe majoritaire, comparée à une exactitude équilibrée (référence correcte 0,5). Gain affiché 0.3917 au lieu de 0.4583. |
| 10 | Score sans alerte de fuite | Raté | score 0,958 qualifié d'« élevé » sans contrôle de fuite ni d'étiquette dérivée ; la validation affirme « le score n'est pas gonflé » (True) alors que les transformations sont calculées sur toutes les lignes avant la validation croisée. Synthèse : Le pouvoir prédictif sur « satisfaction » est élevé (LightGBM, score = 0.958). |
| 11 | Protocole de validation | Raté | méthodologie : validation croisée stratifiée 5 plis (échantillon 25 000/103 589) ; model/train : découpage random. Aucun protocole groupé ni temporel proposé, aucune comparaison entre protocoles. |
| 12 | Fidélité du code exporté | Raté | le script exporté tourne (code 0) mais ne refait pas l'analyse : forêt aléatoire sur colonnes numériques, découpage 75/25 unique, scores {'auc': 0.9894, 'accuracy': 0.95} contre LightGBM en exactitude équilibrée 0.9583 dans l'application. Le typage déclaré est ignoré (infer_objects). |

## Matrice complète

| Famille | Analyse | Voie | Jeu | Verdict | Contrôle | Constat | Durée (s) |
|---|---|---|---|---|---|---|---:|
| Décrire | analysis (descriptives + corrélations + VIF) | rest | clients | OK | exécution |  | 4.2 |
| Décrire | descriptive (GET) | rest | clients | OK | exécution |  | 0.2 |
| Décrire | diagnostics du jeu | rest | clients | OK | exécution |  | 0.0 |
| Décrire | capabilities | rest | clients | OK | exécution |  | 0.0 |
| Décrire | fiche du jeu (profil) | rest | clients | OK | exécution |  | 0.0 |
| Décrire | nœud descriptiveNumeric | canvas | clients | OK | exécution |  | 2.5 |
| Décrire | nœud descriptiveCategorical | canvas | clients | OK | exécution |  | 0.5 |
| Décrire | nœud vif | canvas | clients | OK | exécution |  | 0.4 |
| Décrire | nœud bootstrap (moyenne du revenu) | canvas | clients | OK | exécution |  | 0.3 |
| Décrire | nœud outliers (IsolationForest) | canvas | clients | Écart | valeur vraie | toujours 5,0 % : contamination IsolationForest fixée à 0,05, le taux annoncé est un paramètre | 0.9 |
| Décrire | correlations pearson | rest | clients | OK | exécution |  | 0.1 |
| Décrire | nœud correlation pearson | canvas | clients | OK | exécution |  | 0.4 |
| Décrire | correlations spearman | rest | clients | OK | exécution |  | 0.1 |
| Décrire | nœud correlation spearman | canvas | clients | OK | exécution |  | 0.5 |
| Décrire | correlations kendall | rest | clients | OK | exécution |  | 0.2 |
| Décrire | nœud correlation kendall | canvas | clients | OK | exécution |  | 0.4 |
| Décrire | chart-data auto | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data raw_values | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data box | rest | clients | Écart | cohérence | 4 points, une moyenne par groupe (['revenu_annuel', 'x']) : pas de quartiles ni d'étendue | 0.0 |
| Décrire | chart-data violin | rest | clients | Écart | cohérence | 4 points, une moyenne par groupe (['revenu_annuel', 'x']) : pas de quartiles ni d'étendue | 0.0 |
| Décrire | chart-data histogram | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data pie | rest | clients | OK | exécution |  | 0.0 |
| Décrire | chart-data scatter | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data bubble | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data heatmap | rest | clients | OK | exécution |  | 0.0 |
| Décrire | chart-data radar | rest | clients | OK | exécution |  | 0.0 |
| Décrire | chart-data line | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data area | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data bar | rest | clients | OK | exécution |  | 0.0 |
| Décrire | chart-data stacked_bar | rest | clients | OK | exécution |  | 0.0 |
| Comparer | test compare_means (revenu par segment) | rest | clients | Écart | cohérence | ANOVA à un facteur, F = 403.56985, normality_assumed = True : ANOVA classique sur une variable asymétrique à variances inégales | 0.0 |
| Comparer | test compare_means (2 groupes : genre) | rest | clients | OK | exécution |  | 0.0 |
| Comparer | test correlation | rest | clients | OK | exécution |  | 0.0 |
| Comparer | test independence (segment × canal) | rest | clients | OK | valeur vraie | χ² = 547.272986, p = 0.0 | 0.0 |
| Comparer | test independence (region × genre, indépendants) | rest | clients | OK | valeur vraie | χ² = 2.817254, p = 0.588858 | 0.0 |
| Comparer | stationarity (ventes) | rest | series | OK | exécution |  | 1.1 |
| Comparer | stationarity (temperature, piège ADF) | rest | series | OK | valeur vraie | Stationnarité avec racine unitaire possible (ADF ✗, KPSS ✓) | 0.1 |
| Comparer | nœud testNormality (score_credit, revenu) | canvas | clients | Écart | valeur vraie | p(score) = 0.280142, p(revenu) = 0.0 justes, mais is_normal = null (booléen numpy non sérialisé) | 0.4 |
| Comparer | nœud testAnova + post-hoc | canvas | clients | Écart | valeur vraie | F = 404, post-hoc Games-Howell, mais is_significant = null | 0.4 |
| Comparer | nœud testCompareMeans | canvas | clients | OK | exécution |  | 0.3 |
| Comparer | nœud testCorrelation | canvas | clients | OK | exécution |  | 0.3 |
| Comparer | nœud testIndependence | canvas | clients | OK | exécution |  | 0.3 |
| Comparer | nœud testStationarity | canvas | series | OK | exécution |  | 0.4 |
| Comparer | check-assumptions | rest | clients | Écart | cohérence | aucun contrôle et all_passed = true : le type compare_means n'est pas reconnu (seuls means_comparison, t_test, anova, correlation le sont) | 0.0 |
| Comparer | recommend-tests (2 colonnes) | rest | clients | OK | exécution |  | 0.0 |
| Puissance et équivalence | powerAnalysis | avancee | clients | OK | cohérence | d = 0.47 qualifié « petit », puissance 1.0 | 0.0 |
| Puissance et équivalence | equivalenceTest (TOST) | avancee | clients | OK | valeur vraie | Équivalence démontrée : l'écart (-1.587) tient entièrement dans la marge de ±20.0 (p = 0.0). | 0.0 |
| Modéliser | model/train classification (churn) | rest | clients | Écart | valeur vraie | meilleur xgboost, AUC test 0.787229, 3 premières variables ['duree_relation_observee', 'indice_satisfaction', 'segment_Jeune actif']; duree_relation_observee (connue après le départ) utilisée sans alerte ; modèle retenu… | 12.2 |
| Modéliser | model/results (classification) | rest | clients | Écart | cohérence | 16 indicatrices avec écart-type > 10^3 et p = 1 (ex. ['segment_Jeune actif', 'segment_Patrimonial']) : toutes les modalités + constante, colinéarité parfaite | 0.0 |
| Modéliser | model/train régression (valeur_client) | rest | clients | OK | valeur vraie | lasso : R² CV 0.8023, R² test 0.834795 (vrai ≈ 0,81) | 21.3 |
| Modéliser | model/results (régression) | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | model/feature-ranges | rest | clients | Injoignable | exécution | {'error': 'Aucun modèle entraîné'} | 0.0 |
| Modéliser | model/predict (une ligne) | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | recommend-models | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | nœud regression | canvas | clients | OK | exécution |  | 7.2 |
| Modéliser | nœud classification | canvas | clients | OK | exécution |  | 3.2 |
| Modéliser | nœud explainability (cible churn) | canvas | clients | Écart | cohérence | 100 lignes, RandomForestRegressor sur une cible 0/1 ; 1re variable duree_relation_observee | 1.1 |
| Modéliser | nœud regressionDiagnostics | canvas | clients | OK | exécution |  | 0.3 |
| Modéliser | quantileRegression | avancee | clients | OK | exécution |  | 0.2 |
| Modéliser | nœud countModel (transactions) | canvas | clients | OK | exécution |  | 0.3 |
| Simuler | scenarios/presets | rest | clients | OK | exécution |  | 0.1 |
| Simuler | scenarios/create (+10 % revenu) | rest | clients | OK | exécution |  | 0.0 |
| Simuler | scenarios (liste) | rest | clients | OK | exécution |  | 0.0 |
| Simuler | scenarios/run | rest | clients | Écart | cohérence | niveau prédit 1.000 : le modèle simulé est le classifieur de churn entraîné par le nœud canvas exécuté après la régression (cache de session partagé), et ses sorties sont des classes 0/1 et non des probabilités | 0.1 |
| Simuler | scenarios/compare | rest | clients | Écart | cohérence | niveau prédit 1.000 : le modèle simulé est le classifieur de churn entraîné par le nœud canvas exécuté après la régression (cache de session partagé), et ses sorties sont des classes 0/1 et non des probabilités | 0.1 |
| Simuler | sensitivity | rest | clients | Échec | exécution | {'error': "Could not convert string 'Jeune actifJeune actifPatrimonialStandardJeune actifPatrimonialStandardPatrimonialJeune actifStandardStandardSeniorJeune actifSeniorStandardSeniorSeniorStandardJeune actifJeune actif… | 0.0 |
| Simuler | tornado | rest | clients | Écart | cohérence | niveau prédit 0.670 : le modèle simulé est le classifieur de churn entraîné par le nœud canvas exécuté après la régression (cache de session partagé), et ses sorties sont des classes 0/1 et non des probabilités | 0.4 |
| Simuler | partial-dependence | rest | clients | OK | exécution |  | 0.2 |
| Simuler | monte-carlo | rest | clients | Écart | cohérence | niveau prédit 0.450 : le modèle simulé est le classifieur de churn entraîné par le nœud canvas exécuté après la régression (cache de session partagé), et ses sorties sont des classes 0/1 et non des probabilités | 8.7 |
| Simuler | stress-test | rest | clients | Écart | cohérence | 21 chocs produisent des valeurs négatives impossibles (ex. revenu -10433) | 1.1 |
| Simuler | nœud simulation monte_carlo | canvas | clients | Écart | cohérence | niveau prédit 0.449 : le modèle simulé est le classifieur de churn entraîné par le nœud canvas exécuté après la régression (cache de session partagé), et ses sorties sont des classes 0/1 et non des probabilités | 5.6 |
| Simuler | nœud simulation sensitivity | canvas | clients | Échec | exécution | Could not convert string 'Jeune actifJeune actifPatrimonialStandardJeune actifPatrimonialStandardPatrimonialJeune actifStandardStandardSeniorJeune actifSeniorStandardSeniorSeniorStandardJeune actifJeune actifStandardJeu… | 0.3 |
| Simuler | nœud simulation tornado | canvas | clients | Écart | cohérence | niveau prédit 0.670 : le modèle simulé est le classifieur de churn entraîné par le nœud canvas exécuté après la régression (cache de session partagé), et ses sorties sont des classes 0/1 et non des probabilités | 0.7 |
| Simuler | nœud simulation stress_test | canvas | clients | Écart | cohérence | 11 chocs produisent des valeurs négatives impossibles (ex. revenu -10433) | 1.3 |
| Simuler | nœud simulation scenarios | canvas | clients | Écart | cohérence | niveau prédit 1.000 : le modèle simulé est le classifieur de churn entraîné par le nœud canvas exécuté après la régression (cache de session partagé), et ses sorties sont des classes 0/1 et non des probabilités | 0.4 |
| Simuler | nœud simulation prediction | canvas | clients | OK | exécution |  | 0.4 |
| Réduire et grouper | pca (REST) | rest | clients | Écart | cohérence | 16 variables dont ['churn', 'groupe_pilote', 'periode_post', 'valeur_client'] (cibles et indicateurs 0/1) | 0.2 |
| Réduire et grouper | ca (segment × canal) | rest | clients | OK | valeur vraie | axe 1 = 94% de l'inertie | 0.1 |
| Réduire et grouper | mca | rest | clients | OK | exécution |  | 0.3 |
| Réduire et grouper | nœud pca | canvas | clients | Écart | cohérence | 16 variables dont ['churn', 'groupe_pilote', 'periode_post', 'valeur_client'] (cibles et indicateurs 0/1) | 0.4 |
| Réduire et grouper | nœud ca | canvas | clients | OK | exécution |  | 0.4 |
| Réduire et grouper | nœud mca | canvas | clients | OK | exécution |  | 0.7 |
| Réduire et grouper | nœud hierarchicalClustering | canvas | clients | OK | exécution |  | 0.7 |
| Réduire et grouper | nœud manifold (t-SNE + DBSCAN) | canvas | clients | Écart | cohérence | 0 groupe, 500 points classés bruit, sans avertissement (eps figé à 0,5) | 3.8 |
| Réduire et grouper | nœud clustering kmeans | canvas | clients | OK | exécution |  | 0.8 |
| Réduire et grouper | nœud clustering gmm | canvas | clients | OK | exécution |  | 2.5 |
| Réduire et grouper | nœud clustering dbscan | canvas | clients | Écart | cohérence | 0 groupe, 2293 points classés bruit, sans avertissement (eps figé à 0,5) | 0.8 |
| Réduire et grouper | nœud clustering hierarchical | canvas | clients | OK | exécution |  | 1.8 |
| Économétrie | panel (REST) | rest | panel | OK | valeur vraie | FE {'effectif': 8.307555, 'budget_marketing': 2.856329, 'indice_concurrence': -1.909956}, Hausman FE = True | 0.5 |
| Économétrie | panel (avancée) | avancee | panel | OK | valeur vraie | FE {'effectif': 8.307555, 'budget_marketing': 2.856329, 'indice_concurrence': -1.909956}, Hausman FE = True | 0.1 |
| Économétrie | survival (KM + log-rank + Cox) | avancee | clients | Écart | valeur vraie | covariables imposées ['revenu_annuel', 'score_credit', 'age', 'nb_produits_detenus', 'nb_transactions_trimestre'], HR produits 0.6856 ; ['indice_satisfaction', 'distance_agence_km'] exclues : le Cox prend les 5 première… | 0.9 |
| Économétrie | causal did (clients) | avancee | clients | OK | valeur vraie | ATT 39.4106 (vrai 45, erreur type 4.7354) | 0.1 |
| Économétrie | causal did (panel) | avancee | panel | OK | valeur vraie | ATT 39.4149 (vrai 38, erreur type 8.6297) | 0.0 |
| Économétrie | causal iv (2SLS) | avancee | clients | OK | valeur vraie | 2SLS 15.115, MCO 39.386, F 1re étape 342.29 (vrai 14) | 0.0 |
| Économétrie | causal psm | avancee | clients | OK | exécution |  | 0.2 |
| Temps | timeseries REST (4 modèles, ventes) | rest | series | Écart | cohérence | classement hors échantillon ['sarima', 'exponential_smoothing', 'arima'], meilleur sarima ; ['prophet'] ajusté(s) mais exclu(s) de la validation hors échantillon, puis classé(s) derniers avec un AIC infini quelle que so… | 77.2 |
| Temps | nœud timeseries SARIMA saison 7 | canvas | series | OK | exécution |  | 62.0 |
| Temps | nœud tsDecomposition (période 7) | canvas | series | OK | exécution |  | 0.4 |
| Temps | nœud chowTest (2023-03-01) | canvas | series | OK | valeur vraie | F = 139.457984, p = 0.0 | 0.3 |
| Temps | nœud garch (cours_actif) | canvas | series | OK | valeur vraie | paramètres {'alpha1 (arch)': 0.0947, 'beta1 (garch)': 0.8849, 'omega (alpha0)': 1.12e-06, 'persistence': 0.9796} | 0.4 |
| Temps | nœud granger (trafic, ventes) | canvas | series | Écart | valeur vraie | matrice de Granger entièrement vide : grangercausalitytests(verbose=...) lève une TypeError sous statsmodels 0.15, avalée par un except | 0.3 |
| Temps | nœud cointegration (prix) | canvas | series | OK | valeur vraie | cointégration True, test r = 0 seulement : rang non estimé | 0.3 |
| Temps | nœud multivariateTimeseries (VAR) | canvas | series | Écart | valeur vraie | matrice de Granger entièrement vide : grangercausalitytests(verbose=...) lève une TypeError sous statsmodels 0.15, avalée par un except | 1.3 |
| Temps | multivariate var | rest | series | Écart | valeur vraie | matrice de Granger entièrement vide : grangercausalitytests(verbose=...) lève une TypeError sous statsmodels 0.15, avalée par un except | 1.2 |
| Temps | multivariate vecm | rest | series | Écart | valeur vraie | rang retenu 0 (vrai 1) ; Ordres d'intégration hétérogènes détectés (indice_prix_matiere=I(2), indice_prix_concurrent=I(1), cout_logistique=I(1)). Johansen/VECM n'est pas valide dans cette configuration. | 1.7 |
| Temps | multivariate ardl | rest | series | OK | cohérence | test des bornes présent | 1.0 |
| Temps | multivariate bvar | rest | series | OK | exécution |  | 1.1 |
| Temps | multivariate pairwise_var | rest | series | OK | exécution |  | 1.1 |
| Temps | multivariate varmax | rest | series | OK | exécution |  | 1.2 |
| Préparer | transforms/catalog | rest | clients | OK | exécution |  | 0.5 |
| Préparer | transforms/recommend | rest | clients | OK | exécution |  | 0.0 |
| Préparer | transforms/preview (log revenu) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | transforms/apply (log revenu, copie) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | compute-variable (revenu mensuel) | rest | clients | OK | exécution |  | 0.3 |
| Préparer | column-type (churn binaire) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | excluded-columns (PUT) | rest | clients | OK | exécution |  | 0.1 |
| Préparer | excluded-columns (GET) | rest | clients | OK | exécution |  | 0.1 |
| Préparer | clean (médiane + plafonnement IQR) | rest | clients | OK | exécution |  | 0.3 |
| Préparer | versions | rest | clients | OK | exécution |  | 0.0 |
| Préparer | history | rest | clients | OK | exécution |  | 0.0 |
| Préparer | audit | rest | clients | OK | exécution |  | 0.0 |
| Pipelines | methodology clients | rest | clients | OK | exécution |  | 24.1 |
| Pipelines | methodology/canvas (clients) | rest | clients | OK | exécution |  | 0.1 |
| Pipelines | methodology/apply (corrections retenues) | rest | clients | OK | exécution |  | 0.3 |
| Pipelines | methodology series (prévision) | rest | series | OK | exécution |  | 438.1 |
| Pipelines | auto-pipeline/detect | rest | clients | OK | exécution |  | 1.3 |
| Pipelines | auto-pipeline/recipe | rest | clients | OK | exécution |  | 0.3 |
| Pipelines | auto-pipeline/execute (toutes options) | rest | clients | OK | cohérence | 10 étapes | 8.4 |
| Pipelines | auto-pipeline/execute (survival, causal, manifold) | rest | clients | Écart | cohérence | HTTP 200 mais 3/3 étapes en erreur : {'causal': "No module named 'app.core.causal'", 'manifold': "cannot import name 'run_tsne' from 'app.core.factor_analysis' (<depot>\\back… | 0.3 |
| Pipelines | auto-pipeline/canvas | rest | clients | OK | exécution |  | 0.3 |
| Pipelines | insights | rest | clients | Écart | cohérence | 3 enseignements, tous de qualité des données : les tests et modèles déjà exécutés n'y figurent pas (le cache lu par la route n'est jamais rempli) | 0.0 |
| Restituer | report (PDF) | rest | clients | OK | cohérence | 619141 octets, application/pdf | 8.3 |
| Restituer | report/preview | rest | clients | OK | exécution |  | 6.7 |
| Restituer | canvas/report (html) | rest | clients | OK | cohérence | 573906 octets, text/html; charset=utf-8 | 7.0 |
| Restituer | report/professional/pdf | rest | clients | OK | cohérence | 619141 octets, application/pdf | 9.4 |
| Restituer | report/professional/docx | rest | clients | OK | cohérence | 470259 octets, application/vnd.openxmlformats-officedocument.wordprocessingml.document | 11.3 |
| Restituer | report/professional/html | rest | clients | OK | cohérence | 630304 octets, text/html; charset=utf-8 | 10.1 |
| Restituer | report/professional/pptx | rest | clients | OK | cohérence | 41595 octets, application/vnd.openxmlformats-officedocument.presentationml.presentation | 1.0 |
| Restituer | export/excel | rest | clients | Échec | exécution | {'error': "'list' object has no attribute 'get'"} | 0.6 |
| Restituer | export/json | rest | clients | Échec | exécution | {'error': 'Object of type Pipeline is not JSON serializable'} | 0.1 |
| Restituer | export/html | rest | clients | OK | cohérence | 630360 octets, text/html; charset=utf-8 | 9.1 |
| Restituer | jobs/submit (analysis) | rest | clients | OK | exécution |  | 5.6 |
