# Feuille de route OpenStats

Objectif : un outil de statistiques simple pour tous, qui permet aussi à un professionnel de mener seul une étude complète du niveau des projets du hub DataScience. L'écran ne doit pas se charger pour autant : chaque fonction avancée apparaît dans un écran existant, sous forme d'une ligne dont le détail est replié.

Point de départ : l'audit du catalogue (`docs/audits/audit-catalogue-2026-12.md`). Après chaque lot, relancer `python -m scripts.audit_catalogue` et comparer.

## Phase A : corriger l'existant

| Lot | Contenu | Défauts | Contrôle |
|---|---|---|---|
| 1. Données d'entraînement | Cible manquante jamais transformée en classe ni imputée, une seule règle d'identifiant, nettoyage automatique qui ne touche pas la cible et note chaque modification | C2, C5, M16 | Pièges 4 et 5 |
| 2. Score honnête | Référence naïve sur la même métrique, modèle choisi en validation croisée, corrections apprises dans chaque pli, AdaBoost et QDA, logistique avec modalité de référence | C3, M1, C4, M6, M7 | Pièges 9 et 10 |
| 3. Caches et exports | Corrélations sur toutes les lignes, un format de cache par analyse, exports Excel et JSON, simulations sur le modèle choisi avec probabilités et chocs bornés, explicabilité du vrai modèle | C7, C8, M3, M4, M5, M8, M14, M15 | Exports sans erreur après le canvas |
| 4. Analyses restantes | Covariables de Cox, `eps` de DBSCAN, vérification des hypothèses, Prophet validé, rang de cointégration, ACP et VIF sans la cible, défauts mineurs, liens des gabarits de Flux | M2, M9 à M13, mineurs | Valeurs vraies du corpus |

En continu : un test pytest par défaut corrigé, et l'audit complet chaque nuit en intégration continue.

## Phase C : alléger les écrans

Revue de chaque module sur captures : ce qu'on retire, ce qu'on replie, ce qu'on fusionne. Elle se fait avant d'ajouter les modules de la phase B.

## Phase B : modules professionnels

| Ordre | Module | Emplacement | Contenu |
|---|---|---|---|
| B1 | Contrôles par ligne et par modalité | Données | Domaines connus, codes sentinelles, modalités isolées, doublons, influence d'une ligne |
| B2 | Contrat d'information | Colonne « rôle » du Dictionnaire | Identifiant, cible, groupe, date, connue avant ou après la décision, date d'observation pour les jointures |
| B3 | Comparateur de protocoles | Résultat d'un modèle | Aléatoire, groupé, temporel et pseudo temps réel ; tests de Diebold-Mariano et Clark-West pour les prévisions |
| B4 | Export fidèle | Export de Flux | Le script reprend variables, encodage, protocole et modèle, puis est rejoué pour comparer le score |
| B5 | Décision chiffrée | Onglet du résultat de classification ou de régression | Calibration (Platt, isotonique), seuil (Youden, coûts), profit par politique, top-k, intervalles conformes |

## Phase D : méthodes métier

| Lot | Méthodes | Projets du hub |
|---|---|---|
| D1 | GLM Gamma et Tweedie, probit, courbes de Gini et de lift | MTPLP, RCPRB, CRDPD, CBKEW |
| D2 | IPW, double machine learning, effets fixes à deux dimensions | SCLDO, ERGF, GGVCF |
| D3 | VaR et ES avec backtests de Kupiec et Christoffersen, scorecard WoE | MRVAR, CRDPD |
| D4 | Chain-ladder et Mack, BG/NBD et Gamma-Gamma | LRSCP, CLVBG |
| D5 | Extensions installables : portefeuille, Nelson-Siegel-Svensson, réconciliation hiérarchique, LambdaRank, ZOIB | PTFOS, YCFMD, ATMLO, BNBOR, LGDIF |

Hors périmètre : images, réseaux de graphes, traitement du texte. Le bloc Script Python couvre ces cas.

## Études témoins

Un bloc est terminé quand OpenStats retrouve la conclusion du projet témoin.

| Projet | Ce qu'il vérifie |
|---|---|
| APSAT | Audit des données |
| BKMTL | Fuites et validation temporelle |
| HREOP | Validation groupée |
| HPAVM | Intervalles conformes |
| CCARP | Décision chiffrée |
| INFMD | Prévision |
| MTPLP | Modèles linéaires généralisés |
