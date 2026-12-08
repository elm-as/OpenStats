# Annexe : matrice de couverture du catalogue OpenStats

Généré par `python -m scripts.audit_catalogue` le 2026-12-08, branche `main`, commit `1e53865`. Durée totale : 1101 s.

Verdicts : **OK** l'analyse s'exécute et le contrôle passe ; **Écart** elle s'exécute mais le résultat est faux ou incohérent ; **Échec** erreur ou exception ; **Injoignable** route qui ne peut pas aboutir (cache vide, module absent). La colonne Contrôle indique ce qui a été vérifié : une valeur vraie du corpus, une règle de cohérence, ou la seule exécution.

## Synthèse par famille

| Famille | Cas | OK | Écart | Échec | Injoignable |
|---|---:|---:|---:|---:|---:|
| Décrire | 30 | 30 | 0 | 0 | 0 |
| Comparer | 15 | 15 | 0 | 0 | 0 |
| Puissance et équivalence | 2 | 2 | 0 | 0 | 0 |
| Modéliser | 13 | 11 | 2 | 0 | 0 |
| Simuler | 16 | 16 | 0 | 0 | 0 |
| Réduire et grouper | 12 | 12 | 0 | 0 | 0 |
| Économétrie | 7 | 7 | 0 | 0 | 0 |
| Temps | 14 | 14 | 0 | 0 | 0 |
| Préparer | 12 | 12 | 0 | 0 | 0 |
| Pipelines | 10 | 10 | 0 | 0 | 0 |
| Restituer | 11 | 11 | 0 | 0 | 0 |
| **Total** | **142** | **140** | **2** | **0** | **0** |

## Fichier piège (enquête de satisfaction aérienne)

| # | Piège | Verdict | Ce que fait l'application |
|---:|---|---|---|
| 1 | Ligne sentinelle (1e8, 1e11) | Partiel | ligne Excel 249 (1e8 sur 14 notes et 2 retards, 1e11 km). Avec elle : 157 problèmes (136 colinéarités bloquantes, 17 asymétries) ; sans elle : 8 problèmes (1 colinéarité). Aucun message ne désigne la ligne. La boucle applique 15 log1p sur des notes 0-5 et masque le symptôme ; le nettoyage automatique plafonne la ligne (max des notes 100000000) sans le dire. La route des corrélations tire 30 000 lignes au hasard et ne voit pas la ligne. |
| 2 | Modalités invalides MMMMM / XXXXXXXX | Raté | Gender {'Female': 52727, 'Male': 51176, 'nan': 1, 'MMMMM': 1}, Class {'Business': 49661, 'Eco': 46745, 'Eco Plus': 7494, 'nan': 4, 'XXXXXXXX': 1} : les modalités MMMMM et XXXXXXXX (1 ligne chacune) passent sans alerte dans le profil, la méthodologie et le nettoyage automatique (encore présentes après : {'Female': 52728, 'Male': 51176, 'MMMMM': 1}). |
| 3 | Note 0 = non concerné | Raté | zéros (« non concerné ») traités comme des notes : wifi 3103, réservation 4487. Le nettoyage automatique en relève certains au 1er centile sans le signaler : {}. |
| 4 | Identifiants Numero et id | Partiel | profil : Numero = identifiant, id = identifiant ; identifiants exclus par la méthodologie : ['Numero', 'id'] ; utilisés par model/train : [] ; script exporté : toutes les colonnes numériques (True). |
| 5 | Cible manquante | Partiel | 4 cibles manquantes. Classes apprises par model/train : ['neutral or dissatisfied', 'satisfied'], matrice de confusion 2×2 ; 0 passagers du test sont prédits dans la classe « None ». Cible avant/après nettoyage automatique : {'neutral or dissatisfied': 58877, 'satisfied': 45024, 'nan': 4} → {'neutral or dissatisfied': 58881, 'satisfied': 45024}. |
| 6 | Retards à l'arrivée manquants | Partiel | les lignes incomplètes sont retirées par dropna avant la modélisation (103905 → 103587), mentionné seulement dans le nombre de lignes ; aucune imputation par le retard au départ, aucune alerte (seuil de 5 %). |
| 7 | Cellules quasi déterministes | Partiel | 0 satisfait sur 25182 voyageurs personnels notant le wifi de 1 à 3 : une telle cellule signale une étiquette dérivée d'une règle. L'application ne croise pas les notes par segment, et l'étape bivariée ne relie pas les variables à une cible qualitative. Mots d'alerte trouvés : ['fuite']. |
| 8 | Variables catégorielles dominantes | Partiel | utilisées dans l'application (6 premières variables de model/train : ['Inflight wifi service', 'Online boarding', 'Customer Type_Loyal Customer', 'Type of Travel_Business travel', 'Checkin service', 'Baggage handling']), mais absentes du script exporté, qui ne garde que les colonnes numériques. |
| 9 | Référence naïve | OK | référence 0.5 en exactitude équilibrée (correcte : 0,5) ; gain affiché 0.4589, attendu 0.4589. |
| 10 | Score sans alerte de fuite | Partiel | alerte sur le score : True ; la validation affirme « le score n'est pas gonflé » : False ; transformations encore calculées sur toutes les lignes avant la validation croisée. Synthèse : Score de 0.959 sur « satisfaction » (Gradient boosting) : trop élevé pour être pris tel quel, vérifier qu'aucune variable n'est connue après l'événement. |
| 11 | Protocole de validation | Raté | méthodologie : validation croisée stratifiée 5 plis (échantillon 25 000/103 587) ; model/train : découpage random. Aucun protocole groupé ni temporel proposé, aucune comparaison entre protocoles. |
| 12 | Fidélité du code exporté | Raté | le script exporté tourne (code 0) mais ne refait pas l'analyse : forêt aléatoire sur colonnes numériques, découpage 75/25 unique, scores {'auc': 0.9894, 'accuracy': 0.95} contre Gradient boosting en exactitude équilibrée 0.9589 dans l'application. Le typage déclaré est ignoré (infer_objects). |

## Matrice complète

| Famille | Analyse | Voie | Jeu | Verdict | Contrôle | Constat | Durée (s) |
|---|---|---|---|---|---|---|---:|
| Décrire | analysis (descriptives + corrélations + VIF) | rest | clients | OK | exécution |  | 3.4 |
| Décrire | descriptive (GET) | rest | clients | OK | exécution |  | 0.0 |
| Décrire | diagnostics du jeu | rest | clients | OK | exécution |  | 0.0 |
| Décrire | capabilities | rest | clients | OK | exécution |  | 0.0 |
| Décrire | fiche du jeu (profil) | rest | clients | OK | exécution |  | 0.0 |
| Décrire | nœud descriptiveNumeric | canvas | clients | OK | exécution |  | 2.4 |
| Décrire | nœud descriptiveCategorical | canvas | clients | OK | exécution |  | 0.4 |
| Décrire | nœud vif | canvas | clients | OK | exécution |  | 0.3 |
| Décrire | nœud bootstrap (moyenne du revenu) | canvas | clients | OK | exécution |  | 0.2 |
| Décrire | nœud outliers (IsolationForest) | canvas | clients | OK | valeur vraie | 17.583333333333336 % de valeurs atypiques | 0.5 |
| Décrire | correlations pearson | rest | clients | OK | exécution |  | 0.1 |
| Décrire | nœud correlation pearson | canvas | clients | OK | exécution |  | 0.3 |
| Décrire | correlations spearman | rest | clients | OK | exécution |  | 0.1 |
| Décrire | nœud correlation spearman | canvas | clients | OK | exécution |  | 0.3 |
| Décrire | correlations kendall | rest | clients | OK | exécution |  | 0.1 |
| Décrire | nœud correlation kendall | canvas | clients | OK | exécution |  | 0.3 |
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
| Comparer | stationarity (ventes) | rest | series | OK | exécution |  | 0.8 |
| Comparer | stationarity (temperature, piège ADF) | rest | series | OK | valeur vraie | Stationnarité avec racine unitaire possible (ADF ✗, KPSS ✓) | 0.1 |
| Comparer | nœud testNormality (score_credit, revenu) | canvas | clients | OK | valeur vraie | p(score) = 0.280142, p(revenu) = 0.0 | 0.2 |
| Comparer | nœud testAnova + post-hoc | canvas | clients | OK | valeur vraie | F = 404, post-hoc Games-Howell | 0.3 |
| Comparer | nœud testCompareMeans | canvas | clients | OK | exécution |  | 0.2 |
| Comparer | nœud testCorrelation | canvas | clients | OK | exécution |  | 0.2 |
| Comparer | nœud testIndependence | canvas | clients | OK | exécution |  | 0.2 |
| Comparer | nœud testStationarity | canvas | series | OK | exécution |  | 0.3 |
| Comparer | check-assumptions | rest | clients | OK | cohérence | 2 contrôles | 0.0 |
| Comparer | recommend-tests (2 colonnes) | rest | clients | OK | exécution |  | 0.0 |
| Puissance et équivalence | powerAnalysis | avancee | clients | OK | cohérence | d = 0.47 qualifié « petit », puissance 1.0 | 0.0 |
| Puissance et équivalence | equivalenceTest (TOST) | avancee | clients | OK | valeur vraie | Équivalence démontrée : l'écart (-1.587) tient entièrement dans la marge de ±20.0 (p = 0.0). | 0.0 |
| Modéliser | model/train classification (churn) | rest | clients | Écart | valeur vraie | meilleur logistic_regression, AUC test 0.763182, 3 premières variables ['duree_relation_observee', 'indice_satisfaction', 'nb_produits_detenus']; duree_relation_observee (connue après le départ) utilisée sans alerte ; a… | 12.1 |
| Modéliser | model/results (classification) | rest | clients | OK | cohérence | 31 coefficients lisibles | 0.0 |
| Modéliser | model/train régression (valeur_client) | rest | clients | OK | valeur vraie | elasticnet : R² CV 0.8025, R² test 0.833863 (vrai ≈ 0,81) | 15.3 |
| Modéliser | model/results (régression) | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | model/feature-ranges | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | model/predict (une ligne) | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | recommend-models | rest | clients | OK | exécution |  | 0.0 |
| Modéliser | nœud regression | canvas | clients | OK | exécution |  | 4.8 |
| Modéliser | nœud classification | canvas | clients | OK | exécution |  | 2.2 |
| Modéliser | nœud explainability (cible churn) | canvas | clients | Écart | cohérence | 100 lignes, RandomForestRegressor sur une cible 0/1 ; 1re variable duree_relation_observee | 0.3 |
| Modéliser | nœud regressionDiagnostics | canvas | clients | OK | exécution |  | 0.3 |
| Modéliser | quantileRegression | avancee | clients | OK | exécution |  | 0.2 |
| Modéliser | nœud countModel (transactions) | canvas | clients | OK | exécution |  | 0.3 |
| Simuler | scenarios/presets | rest | clients | OK | exécution |  | 0.0 |
| Simuler | scenarios/create (+10 % revenu) | rest | clients | OK | exécution |  | 0.0 |
| Simuler | scenarios (liste) | rest | clients | OK | exécution |  | 0.0 |
| Simuler | scenarios/run | rest | clients | OK | cohérence | niveau prédit 892.7, échelle de valeur_client | 0.1 |
| Simuler | scenarios/compare | rest | clients | OK | cohérence | niveau prédit 892.7, échelle de valeur_client | 0.1 |
| Simuler | sensitivity | rest | clients | OK | exécution |  | 1.6 |
| Simuler | tornado | rest | clients | OK | cohérence | niveau prédit 670.5, échelle de valeur_client | 0.3 |
| Simuler | partial-dependence | rest | clients | OK | exécution |  | 0.1 |
| Simuler | monte-carlo | rest | clients | OK | cohérence | niveau prédit 559.2, échelle de valeur_client | 17.3 |
| Simuler | stress-test | rest | clients | OK | cohérence | valeurs choquées dans le domaine | 0.9 |
| Simuler | nœud simulation monte_carlo | canvas | clients | OK | cohérence | niveau prédit 559.5, échelle de valeur_client | 9.8 |
| Simuler | nœud simulation sensitivity | canvas | clients | OK | exécution |  | 1.3 |
| Simuler | nœud simulation tornado | canvas | clients | OK | cohérence | niveau prédit 670.5, échelle de valeur_client | 0.6 |
| Simuler | nœud simulation stress_test | canvas | clients | OK | cohérence | valeurs choquées dans le domaine | 1.0 |
| Simuler | nœud simulation scenarios | canvas | clients | OK | cohérence | niveau prédit 892.7, échelle de valeur_client | 0.4 |
| Simuler | nœud simulation prediction | canvas | clients | OK | exécution |  | 0.3 |
| Réduire et grouper | pca (REST) | rest | clients | OK | cohérence | 12 variables | 0.1 |
| Réduire et grouper | ca (segment × canal) | rest | clients | OK | valeur vraie | axe 1 = 94% de l'inertie | 0.0 |
| Réduire et grouper | mca | rest | clients | OK | exécution |  | 0.1 |
| Réduire et grouper | nœud pca | canvas | clients | OK | cohérence | 12 variables | 0.3 |
| Réduire et grouper | nœud ca | canvas | clients | OK | exécution |  | 0.3 |
| Réduire et grouper | nœud mca | canvas | clients | OK | exécution |  | 0.5 |
| Réduire et grouper | nœud hierarchicalClustering | canvas | clients | OK | exécution |  | 0.5 |
| Réduire et grouper | nœud manifold (t-SNE + DBSCAN) | canvas | clients | OK | cohérence | 1 groupes, 7 points de bruit | 2.5 |
| Réduire et grouper | nœud clustering kmeans | canvas | clients | OK | exécution |  | 0.6 |
| Réduire et grouper | nœud clustering gmm | canvas | clients | OK | exécution |  | 1.9 |
| Réduire et grouper | nœud clustering dbscan | canvas | clients | OK | cohérence | 1 groupes, 21 points de bruit | 0.4 |
| Réduire et grouper | nœud clustering hierarchical | canvas | clients | OK | exécution |  | 1.1 |
| Économétrie | panel (REST) | rest | panel | OK | valeur vraie | FE {'effectif': 8.307555, 'budget_marketing': 2.856329, 'indice_concurrence': -1.909956}, Hausman FE = True | 0.3 |
| Économétrie | panel (avancée) | avancee | panel | OK | valeur vraie | FE {'effectif': 8.307555, 'budget_marketing': 2.856329, 'indice_concurrence': -1.909956}, Hausman FE = True | 0.0 |
| Économétrie | survival (KM + log-rank + Cox) | avancee | clients | OK | valeur vraie | covariables imposées ['revenu_annuel', 'score_credit', 'age', 'nb_produits_detenus', 'nb_transactions_trimestre', 'montant_moyen_transaction', 'taux_epargne', 'indice_satisfaction', 'distance_agence_km', 'heures_conseil… | 0.3 |
| Économétrie | causal did (clients) | avancee | clients | OK | valeur vraie | ATT 39.4106 (vrai 45, erreur type 4.7354) | 0.0 |
| Économétrie | causal did (panel) | avancee | panel | OK | valeur vraie | ATT 39.4149 (vrai 38, erreur type 8.6297) | 0.0 |
| Économétrie | causal iv (2SLS) | avancee | clients | OK | valeur vraie | 2SLS 15.115, MCO 39.386, F 1re étape 342.29 (vrai 14) | 0.0 |
| Économétrie | causal psm | avancee | clients | OK | exécution |  | 0.1 |
| Temps | timeseries REST (4 modèles, ventes) | rest | series | OK | cohérence | classement hors échantillon ['sarima', 'exponential_smoothing', 'prophet', 'arima'], meilleur sarima | 67.8 |
| Temps | nœud timeseries SARIMA saison 7 | canvas | series | OK | exécution |  | 49.6 |
| Temps | nœud tsDecomposition (période 7) | canvas | series | OK | exécution |  | 0.3 |
| Temps | nœud chowTest (2023-03-01) | canvas | series | OK | valeur vraie | F = 139.457984, p = 0.0 | 0.3 |
| Temps | nœud garch (cours_actif) | canvas | series | OK | valeur vraie | paramètres {'alpha1 (arch)': 0.0947, 'beta1 (garch)': 0.8849, 'omega (alpha0)': 1.12e-06, 'persistence': 0.9796} | 0.3 |
| Temps | nœud granger (trafic, ventes) | canvas | series | OK | valeur vraie | 2 p-valeurs | 0.3 |
| Temps | nœud cointegration (prix) | canvas | series | OK | valeur vraie | cointégration True, test r = 0 seulement : rang non estimé | 0.3 |
| Temps | nœud multivariateTimeseries (VAR) | canvas | series | OK | valeur vraie | 6 p-valeurs | 1.2 |
| Temps | multivariate var | rest | series | OK | valeur vraie | 6 p-valeurs | 0.8 |
| Temps | multivariate vecm | rest | series | OK | valeur vraie | rang retenu 1 (vrai 1) ; indice_prix_matiere cause-Granger indice_prix_concurrent (lag 1, p=0.0) | 1.2 |
| Temps | multivariate ardl | rest | series | OK | cohérence | test des bornes présent | 0.8 |
| Temps | multivariate bvar | rest | series | OK | exécution |  | 0.9 |
| Temps | multivariate pairwise_var | rest | series | OK | exécution |  | 1.0 |
| Temps | multivariate varmax | rest | series | OK | exécution |  | 0.9 |
| Préparer | transforms/catalog | rest | clients | OK | exécution |  | 0.4 |
| Préparer | transforms/recommend | rest | clients | OK | exécution |  | 0.0 |
| Préparer | transforms/preview (log revenu) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | transforms/apply (log revenu, copie) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | compute-variable (revenu mensuel) | rest | clients | OK | exécution |  | 0.3 |
| Préparer | column-type (churn binaire) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | excluded-columns (PUT) | rest | clients | OK | exécution |  | 0.1 |
| Préparer | excluded-columns (GET) | rest | clients | OK | exécution |  | 0.0 |
| Préparer | clean (médiane + plafonnement IQR) | rest | clients | OK | exécution |  | 0.4 |
| Préparer | versions | rest | clients | OK | exécution |  | 0.0 |
| Préparer | history | rest | clients | OK | exécution |  | 0.0 |
| Préparer | audit | rest | clients | OK | exécution |  | 0.0 |
| Pipelines | methodology clients | rest | clients | OK | exécution |  | 18.9 |
| Pipelines | methodology/canvas (clients) | rest | clients | OK | exécution |  | 0.1 |
| Pipelines | methodology/apply (corrections retenues) | rest | clients | OK | exécution |  | 0.3 |
| Pipelines | methodology series (prévision) | rest | series | OK | exécution |  | 263.6 |
| Pipelines | auto-pipeline/detect | rest | clients | OK | exécution |  | 0.7 |
| Pipelines | auto-pipeline/recipe | rest | clients | OK | exécution |  | 0.3 |
| Pipelines | auto-pipeline/execute (toutes options) | rest | clients | OK | cohérence | 10 étapes | 7.3 |
| Pipelines | auto-pipeline/execute (survival, causal, manifold) | rest | clients | OK | cohérence | 3 étapes | 3.7 |
| Pipelines | auto-pipeline/canvas | rest | clients | OK | exécution |  | 0.4 |
| Pipelines | insights | rest | clients | OK | cohérence | 15 enseignements, catégories ['data_quality', 'distribution', 'feature_importance', 'model_quality', 'multicollinearity'] | 0.0 |
| Restituer | report (PDF) | rest | clients | OK | cohérence | 608161 octets, application/pdf | 4.4 |
| Restituer | report/preview | rest | clients | OK | exécution |  | 3.3 |
| Restituer | canvas/report (html) | rest | clients | OK | cohérence | 557249 octets, text/html; charset=utf-8 | 3.2 |
| Restituer | report/professional/pdf | rest | clients | OK | cohérence | 608161 octets, application/pdf | 3.9 |
| Restituer | report/professional/docx | rest | clients | OK | cohérence | 456306 octets, application/vnd.openxmlformats-officedocument.wordprocessingml.document | 6.7 |
| Restituer | report/professional/html | rest | clients | OK | cohérence | 610263 octets, text/html; charset=utf-8 | 3.8 |
| Restituer | report/professional/pptx | rest | clients | OK | cohérence | 41595 octets, application/vnd.openxmlformats-officedocument.presentationml.presentation | 0.4 |
| Restituer | export/excel | rest | clients | OK | cohérence | 46863 octets, application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | 0.9 |
| Restituer | export/json | rest | clients | OK | exécution |  | 0.1 |
| Restituer | export/html | rest | clients | OK | cohérence | 610319 octets, text/html; charset=utf-8 | 3.1 |
| Restituer | jobs/submit (analysis) | rest | clients | OK | exécution |  | 5.2 |
