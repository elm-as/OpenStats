# Annexe : matrice de couverture du catalogue OpenStats

Généré par `python -m scripts.audit_catalogue` le 2026-12-09, branche `feat/b3-protocoles`, commit `e457728`. Durée totale : 1104 s.

Verdicts : **OK** l'analyse s'exécute et le contrôle passe ; **Écart** elle s'exécute mais le résultat est faux ou incohérent ; **Échec** erreur ou exception ; **Injoignable** route qui ne peut pas aboutir (cache vide, module absent). La colonne Contrôle indique ce qui a été vérifié : une valeur vraie du corpus, une règle de cohérence, ou la seule exécution.

## Synthèse par famille

| Famille | Cas | OK | Écart | Échec | Injoignable |
|---|---:|---:|---:|---:|---:|
| Décrire | 30 | 30 | 0 | 0 | 0 |
| Comparer | 15 | 15 | 0 | 0 | 0 |
| Puissance et équivalence | 2 | 2 | 0 | 0 | 0 |
| Modéliser | 13 | 12 | 1 | 0 | 0 |
| Simuler | 16 | 16 | 0 | 0 | 0 |
| Réduire et grouper | 12 | 12 | 0 | 0 | 0 |
| Économétrie | 7 | 7 | 0 | 0 | 0 |
| Temps | 14 | 14 | 0 | 0 | 0 |
| Préparer | 12 | 12 | 0 | 0 | 0 |
| Pipelines | 10 | 10 | 0 | 0 | 0 |
| Restituer | 11 | 11 | 0 | 0 | 0 |
| **Total** | **142** | **141** | **1** | **0** | **0** |

## Fichier piège (enquête de satisfaction aérienne)

| # | Piège | Verdict | Ce que fait l'application |
|---:|---|---|---|
| 1 | Ligne sentinelle (1e8, 1e11) | Détecté | ligne Excel 249 : contrôles par ligne la nomment (lignes signalées [249], 0 sur le témoin) ; méthodologie : problème sentinel_row, ligne retirée par la boucle (162 problèmes avec elle, 9 sans) ; nettoyage automatique : 103904 lignes, max des notes 5. |
| 2 | Modalités invalides MMMMM / XXXXXXXX | Détecté | Gender {'Female': 52727, 'Male': 51176, 'nan': 1, 'MMMMM': 1}, Class {'Business': 49661, 'Eco': 46745, 'Eco Plus': 7494, 'nan': 4, 'XXXXXXXX': 1} : modalités signalées ['MMMMM', 'XXXXXXXX'] ; après nettoyage automatique, encore présentes dans aucune colonne. |
| 3 | Note 0 = non concerné | Détecté | zéros (« non concerné ») : wifi 3103, réservation 4487 ; question posée sur 13 colonne(s) de notes (dont wifi et réservation) ; zéros modifiés en silence par le nettoyage automatique : aucun. |
| 4 | Identifiants Numero et id | Partiel | profil : Numero = identifiant, id = identifiant ; identifiants exclus par la méthodologie : ['Numero', 'id'] ; utilisés par model/train : [] ; script exporté : toutes les colonnes numériques (True). |
| 5 | Cible manquante | Partiel | 4 cibles manquantes. Classes apprises par model/train : ['neutral or dissatisfied', 'satisfied'], matrice de confusion 2×2 ; 0 passagers du test sont prédits dans la classe « None ». Cible avant/après nettoyage automatique : {'neutral or dissatisfied': 58877, 'satisfied': 45024, 'nan': 4} → {'neutral or dissatisfied': 58881, 'satisfied': 45023}. |
| 6 | Retards à l'arrivée manquants | Partiel | les lignes incomplètes sont retirées par dropna avant la modélisation (103905 → 103586), mentionné seulement dans le nombre de lignes ; aucune imputation par le retard au départ, aucune alerte (seuil de 5 %). |
| 7 | Cellules quasi déterministes | Partiel | 0 satisfait sur 25182 voyageurs personnels notant le wifi de 1 à 3 : une telle cellule signale une étiquette dérivée d'une règle. L'application ne croise pas les notes par segment, et l'étape bivariée ne relie pas les variables à une cible qualitative. Mots d'alerte trouvés : ['fuite', 'ligne ']. |
| 8 | Variables catégorielles dominantes | Partiel | utilisées dans l'application (6 premières variables de model/train : ['Inflight wifi service', 'Online boarding', 'Customer Type_Loyal Customer', 'Type of Travel_Business travel', 'Checkin service', 'Baggage handling']), mais absentes du script exporté, qui ne garde que les colonnes numériques. |
| 9 | Référence naïve | OK | référence 0.5 en exactitude équilibrée (correcte : 0,5) ; gain affiché 0.459, attendu 0.459. |
| 10 | Score sans alerte de fuite | Détecté | alerte sur le score : True ; la validation affirme « le score n'est pas gonflé » : False ; corrections apprises dans chaque pli : True. Synthèse : Score de 0.959 sur « satisfaction » (LightGBM) : trop élevé pour être pris tel quel, vérifier qu'aucune variable n'est connue après l'événement. |
| 11 | Protocole de validation | Détecté | méthodologie : validation croisée stratifiée 5 plis (échantillon 25 000/103 586) ; protocoles évalués ['Aléatoire 0.9573'] ; [('Par groupe', 'aucune colonne de groupe aux valeurs répétées (client, agence…)'), ('Chronologique', 'aucune colonne de date ou de période')] ; conclusion : Pas de groupe répété ni d'ordre du temps détecté : la validation aléatoire convient. Si les lignes viennent de mêmes clients ou de dates successives, le déclarer pour la comparer. ; model/train : découpage random. |
| 12 | Fidélité du code exporté | Raté | le script exporté tourne (code 0) mais ne refait pas l'analyse : forêt aléatoire sur colonnes numériques, découpage 75/25 unique, scores {'auc': 0.9894, 'accuracy': 0.95} contre LightGBM en exactitude équilibrée 0.959 dans l'application. Le typage déclaré est ignoré (infer_objects). |

## Matrice complète

| Famille | Analyse | Voie | Jeu | Verdict | Contrôle | Constat | Durée (s) |
|---|---|---|---|---|---|---|---:|
| Décrire | analysis (descriptives + corrélations + VIF) | rest | clients | OK | exécution |  | 3.6 |
| Décrire | descriptive (GET) | rest | clients | OK | exécution |  | 0.0 |
| Décrire | diagnostics du jeu | rest | clients | OK | exécution |  | 0.0 |
| Décrire | capabilities | rest | clients | OK | exécution |  | 0.0 |
| Décrire | fiche du jeu (profil) | rest | clients | OK | exécution |  | 0.0 |
| Décrire | nœud descriptiveNumeric | canvas | clients | OK | exécution |  | 2.5 |
| Décrire | nœud descriptiveCategorical | canvas | clients | OK | exécution |  | 0.4 |
| Décrire | nœud vif | canvas | clients | OK | exécution |  | 0.3 |
| Décrire | nœud bootstrap (moyenne du revenu) | canvas | clients | OK | exécution |  | 0.2 |
| Décrire | nœud outliers (IsolationForest) | canvas | clients | OK | valeur vraie | 17.583333333333336 % de valeurs atypiques | 0.5 |
| Décrire | correlations pearson | rest | clients | OK | exécution |  | 0.1 |
| Décrire | nœud correlation pearson | canvas | clients | OK | exécution |  | 0.2 |
| Décrire | correlations spearman | rest | clients | OK | exécution |  | 0.1 |
| Décrire | nœud correlation spearman | canvas | clients | OK | exécution |  | 0.3 |
| Décrire | correlations kendall | rest | clients | OK | exécution |  | 0.1 |
| Décrire | nœud correlation kendall | canvas | clients | OK | exécution |  | 0.4 |
| Décrire | chart-data auto | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data raw_values | rest | clients | OK | exécution |  | 0.1 |
| Décrire | chart-data box | rest | clients | OK | cohérence | quartiles fournis | 0.0 |
| Décrire | chart-data violin | rest | clients | OK | cohérence | quartiles fournis | 0.0 |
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
| Comparer | test compare_means (revenu par segment) | rest | clients | OK | cohérence | ANOVA de Welch (variances inégales), F = 208.059489, normality_assumed = True | 0.0 |
| Comparer | test compare_means (2 groupes : genre) | rest | clients | OK | exécution |  | 0.0 |
| Comparer | test correlation | rest | clients | OK | exécution |  | 0.0 |
| Comparer | test independence (segment × canal) | rest | clients | OK | valeur vraie | χ² = 547.272986, p = 0.0 | 0.0 |
| Comparer | test independence (region × genre, indépendants) | rest | clients | OK | valeur vraie | χ² = 2.817254, p = 0.588858 | 0.0 |
| Comparer | stationarity (ventes) | rest | series | OK | exécution |  | 0.9 |
| Comparer | stationarity (temperature, piège ADF) | rest | series | OK | valeur vraie | Stationnarité avec racine unitaire possible (ADF ✗, KPSS ✓) | 0.1 |
| Comparer | nœud testNormality (score_credit, revenu) | canvas | clients | OK | valeur vraie | p(score) = 0.280142, p(revenu) = 0.0 | 0.2 |
| Comparer | nœud testAnova + post-hoc | canvas | clients | OK | valeur vraie | F = 404, post-hoc Games-Howell | 0.3 |
| Comparer | nœud testCompareMeans | canvas | clients | OK | exécution |  | 0.2 |
| Comparer | nœud testCorrelation | canvas | clients | OK | exécution |  | 0.2 |
| Comparer | nœud testIndependence | canvas | clients | OK | exécution |  | 0.3 |
| Comparer | nœud testStationarity | canvas | series | OK | exécution |  | 0.3 |
| Comparer | check-assumptions | rest | clients | OK | cohérence | 2 contrôles | 0.0 |
| Comparer | recommend-tests (2 colonnes) | rest | clients | OK | exécution |  | 0.0 |
| Puissance et équivalence | powerAnalysis | avancee | clients | OK | cohérence | d = 0.47 qualifié « petit », puissance 1.0 | 0.0 |
| Puissance et équivalence | equivalenceTest (TOST) | avancee | clients | OK | valeur vraie | Équivalence démontrée : l'écart (-1.587) tient entièrement dans la marge de ±20.0 (p = 0.0). | 0.0 |
| Modéliser | model/train classification (churn) | rest | clients | Écart | valeur vraie | meilleur logistic_regression, AUC test 0.717552, 3 premières variables ['indice_satisfaction', 'nb_produits_detenus', 'score_credit']; aucun diagnostic de classification (comparaison à la référence absente) | 8.9 |
| Modéliser | model/results (classification) | rest | clients | OK | cohérence | 30 coefficients lisibles | 0.0 |
| Modéliser | model/train régression (valeur_client) | rest | clients | OK | valeur vraie | elasticnet : R² CV 0.8027, R² test 0.833859 (vrai ≈ 0,81) | 14.9 |
| Modéliser | model/results (régression) | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | model/feature-ranges | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | model/predict (une ligne) | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | recommend-models | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | nœud regression | canvas | clients | OK | exécution |  | 4.7 |
| Modéliser | nœud classification | canvas | clients | OK | exécution |  | 2.2 |
| Modéliser | nœud explainability (cible churn) | canvas | clients | OK | cohérence | 100 lignes, modèle expliqué : Régression Logistique ; 1re variable indice_satisfaction | 0.2 |
| Modéliser | nœud regressionDiagnostics | canvas | clients | OK | exécution |  | 0.3 |
| Modéliser | quantileRegression | avancee | clients | OK | exécution |  | 0.3 |
| Modéliser | nœud countModel (transactions) | canvas | clients | OK | exécution |  | 0.3 |
| Simuler | scenarios/presets | rest | clients | OK | exécution |  | 0.1 |
| Simuler | scenarios/create (+10 % revenu) | rest | clients | OK | exécution |  | 0.0 |
| Simuler | scenarios (liste) | rest | clients | OK | exécution |  | 0.0 |
| Simuler | scenarios/run | rest | clients | OK | cohérence | niveau prédit 891.5, échelle de valeur_client | 0.1 |
| Simuler | scenarios/compare | rest | clients | OK | cohérence | niveau prédit 891.5, échelle de valeur_client | 0.1 |
| Simuler | sensitivity | rest | clients | OK | exécution |  | 1.9 |
| Simuler | tornado | rest | clients | OK | cohérence | niveau prédit 670.4, échelle de valeur_client | 0.3 |
| Simuler | partial-dependence | rest | clients | OK | exécution |  | 0.2 |
| Simuler | monte-carlo | rest | clients | OK | cohérence | niveau prédit 559.0, échelle de valeur_client | 16.1 |
| Simuler | stress-test | rest | clients | OK | cohérence | valeurs choquées dans le domaine | 1.0 |
| Simuler | nœud simulation monte_carlo | canvas | clients | OK | cohérence | niveau prédit 559.1, échelle de valeur_client | 7.5 |
| Simuler | nœud simulation sensitivity | canvas | clients | OK | exécution |  | 1.2 |
| Simuler | nœud simulation tornado | canvas | clients | OK | cohérence | niveau prédit 670.4, échelle de valeur_client | 0.5 |
| Simuler | nœud simulation stress_test | canvas | clients | OK | cohérence | valeurs choquées dans le domaine | 0.8 |
| Simuler | nœud simulation scenarios | canvas | clients | OK | cohérence | niveau prédit 891.5, échelle de valeur_client | 0.3 |
| Simuler | nœud simulation prediction | canvas | clients | OK | exécution |  | 0.3 |
| Réduire et grouper | pca (REST) | rest | clients | OK | cohérence | 12 variables | 0.1 |
| Réduire et grouper | ca (segment × canal) | rest | clients | OK | valeur vraie | axe 1 = 94% de l'inertie | 0.0 |
| Réduire et grouper | mca | rest | clients | OK | exécution |  | 0.1 |
| Réduire et grouper | nœud pca | canvas | clients | OK | cohérence | 12 variables | 0.3 |
| Réduire et grouper | nœud ca | canvas | clients | OK | exécution |  | 0.3 |
| Réduire et grouper | nœud mca | canvas | clients | OK | exécution |  | 0.4 |
| Réduire et grouper | nœud hierarchicalClustering | canvas | clients | OK | exécution |  | 0.5 |
| Réduire et grouper | nœud manifold (t-SNE + DBSCAN) | canvas | clients | OK | cohérence | 1 groupes, 7 points de bruit | 2.1 |
| Réduire et grouper | nœud clustering kmeans | canvas | clients | OK | exécution |  | 0.6 |
| Réduire et grouper | nœud clustering gmm | canvas | clients | OK | exécution |  | 1.7 |
| Réduire et grouper | nœud clustering dbscan | canvas | clients | OK | cohérence | 1 groupes, 21 points de bruit | 0.4 |
| Réduire et grouper | nœud clustering hierarchical | canvas | clients | OK | exécution |  | 1.0 |
| Économétrie | panel (REST) | rest | panel | OK | valeur vraie | FE {'effectif': 8.307555, 'budget_marketing': 2.856329, 'indice_concurrence': -1.909956}, Hausman FE = True | 0.2 |
| Économétrie | panel (avancée) | avancee | panel | OK | valeur vraie | FE {'effectif': 8.307555, 'budget_marketing': 2.856329, 'indice_concurrence': -1.909956}, Hausman FE = True | 0.0 |
| Économétrie | survival (KM + log-rank + Cox) | avancee | clients | OK | valeur vraie | covariables imposées ['revenu_annuel', 'score_credit', 'age', 'nb_produits_detenus', 'nb_transactions_trimestre', 'montant_moyen_transaction', 'taux_epargne', 'indice_satisfaction', 'distance_agence_km', 'heures_conseil… | 0.3 |
| Économétrie | causal did (clients) | avancee | clients | OK | valeur vraie | ATT 39.4106 (vrai 45, erreur type 4.7354) | 0.0 |
| Économétrie | causal did (panel) | avancee | panel | OK | valeur vraie | ATT 39.4149 (vrai 38, erreur type 8.6297) | 0.0 |
| Économétrie | causal iv (2SLS) | avancee | clients | OK | valeur vraie | 2SLS 15.115, MCO 39.386, F 1re étape 342.29 (vrai 14) | 0.0 |
| Économétrie | causal psm | avancee | clients | OK | exécution |  | 0.1 |
| Temps | timeseries REST (4 modèles, ventes) | rest | series | OK | cohérence | classement hors échantillon ['sarima', 'exponential_smoothing', 'prophet', 'arima'], meilleur sarima | 71.8 |
| Temps | nœud timeseries SARIMA saison 7 | canvas | series | OK | exécution |  | 76.0 |
| Temps | nœud tsDecomposition (période 7) | canvas | series | OK | exécution |  | 0.3 |
| Temps | nœud chowTest (2023-03-01) | canvas | series | OK | valeur vraie | F = 139.457984, p = 0.0 | 0.3 |
| Temps | nœud garch (cours_actif) | canvas | series | OK | valeur vraie | paramètres {'alpha1 (arch)': 0.0947, 'beta1 (garch)': 0.8849, 'omega (alpha0)': 1.12e-06, 'persistence': 0.9796} | 0.3 |
| Temps | nœud granger (trafic, ventes) | canvas | series | OK | valeur vraie | 2 p-valeurs | 0.3 |
| Temps | nœud cointegration (prix) | canvas | series | OK | valeur vraie | cointégration True, test r = 0 seulement : rang non estimé | 0.3 |
| Temps | nœud multivariateTimeseries (VAR) | canvas | series | OK | valeur vraie | 6 p-valeurs | 1.4 |
| Temps | multivariate var | rest | series | OK | valeur vraie | 6 p-valeurs | 1.1 |
| Temps | multivariate vecm | rest | series | OK | valeur vraie | rang retenu 1 (vrai 1) ; indice_prix_matiere cause-Granger indice_prix_concurrent (lag 1, p=0.0) | 1.7 |
| Temps | multivariate ardl | rest | series | OK | cohérence | test des bornes présent | 1.1 |
| Temps | multivariate bvar | rest | series | OK | exécution |  | 1.2 |
| Temps | multivariate pairwise_var | rest | series | OK | exécution |  | 1.1 |
| Temps | multivariate varmax | rest | series | OK | exécution |  | 1.2 |
| Préparer | transforms/catalog | rest | clients | OK | exécution |  | 0.4 |
| Préparer | transforms/recommend | rest | clients | OK | exécution |  | 0.0 |
| Préparer | transforms/preview (log revenu) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | transforms/apply (log revenu, copie) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | compute-variable (revenu mensuel) | rest | clients | OK | exécution |  | 0.4 |
| Préparer | column-type (churn binaire) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | excluded-columns (PUT) | rest | clients | OK | exécution |  | 0.1 |
| Préparer | excluded-columns (GET) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | clean (médiane + plafonnement IQR) | rest | clients | OK | exécution |  | 0.5 |
| Préparer | versions | rest | clients | OK | exécution |  | 0.0 |
| Préparer | history | rest | clients | OK | exécution |  | 0.0 |
| Préparer | audit | rest | clients | OK | exécution |  | 0.0 |
| Pipelines | methodology clients | rest | clients | OK | exécution |  | 29.7 |
| Pipelines | methodology/canvas (clients) | rest | clients | OK | exécution |  | 0.1 |
| Pipelines | methodology/apply (corrections retenues) | rest | clients | OK | exécution |  | 0.4 |
| Pipelines | methodology series (prévision) | rest | series | OK | exécution |  | 298.6 |
| Pipelines | auto-pipeline/detect | rest | clients | OK | exécution |  | 0.7 |
| Pipelines | auto-pipeline/recipe | rest | clients | OK | exécution |  | 0.2 |
| Pipelines | auto-pipeline/execute (toutes options) | rest | clients | OK | cohérence | 10 étapes | 4.4 |
| Pipelines | auto-pipeline/execute (survival, causal, manifold) | rest | clients | OK | cohérence | 3 étapes | 3.4 |
| Pipelines | auto-pipeline/canvas | rest | clients | OK | exécution |  | 0.3 |
| Pipelines | insights | rest | clients | OK | cohérence | 15 enseignements, catégories ['data_quality', 'distribution', 'feature_importance', 'model_quality', 'multicollinearity'] | 0.0 |
| Restituer | report (PDF) | rest | clients | OK | cohérence | 605675 octets, application/pdf | 3.7 |
| Restituer | report/preview | rest | clients | OK | exécution |  | 3.8 |
| Restituer | canvas/report (html) | rest | clients | OK | cohérence | 557227 octets, text/html; charset=utf-8 | 3.3 |
| Restituer | report/professional/pdf | rest | clients | OK | cohérence | 605675 octets, application/pdf | 3.7 |
| Restituer | report/professional/docx | rest | clients | OK | cohérence | 453621 octets, application/vnd.openxmlformats-officedocument.wordprocessingml.document | 3.9 |
| Restituer | report/professional/html | rest | clients | OK | cohérence | 606735 octets, text/html; charset=utf-8 | 3.1 |
| Restituer | report/professional/pptx | rest | clients | OK | cohérence | 41623 octets, application/vnd.openxmlformats-officedocument.presentationml.presentation | 0.4 |
| Restituer | export/excel | rest | clients | OK | cohérence | 46744 octets, application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | 0.8 |
| Restituer | export/json | rest | clients | OK | exécution |  | 0.1 |
| Restituer | export/html | rest | clients | OK | cohérence | 606791 octets, text/html; charset=utf-8 | 3.0 |
| Restituer | jobs/submit (analysis) | rest | clients | OK | exécution |  | 4.8 |
