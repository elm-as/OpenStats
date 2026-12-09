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

Bilan au 2026-12-08 (`docs/audits/audit-catalogue-2026-12-apres-phase-a.json`) : 140 cas OK sur 142, contre 106 dans l'audit de départ. Restent deux écarts qui relèvent de la phase B : la durée de relation observée, connue après le départ du client, entre dans le modèle de churn (contrat d'information, B2), et l'apprentissage des corrections dans chaque pli (B3). Pièges : 1 OK, 7 partiels, 4 ratés (modalités invalides, zéros « non concerné », protocole de validation, fidélité du code exporté), tous traités par B1 à B5.

## Phase C : alléger les écrans

Revue de chaque module sur captures : ce qu'on retire, ce qu'on replie, ce qu'on fusionne. Elle se fait avant d'ajouter les modules de la phase B.

Constat de la revue (captures 1440 × 860, jeu `openstats_clients`) : les écrans d'entrée sont sobres ; la charge vient des résultats et de quelques réglages dépliés d'office.

| Écran | Ce qui chargeait | Fait |
|---|---|---|
| Analyser › Régression et Classification | 12 algorithmes affichés d'office, classement de 13 lignes, une coche verte par ligne, aucun mot sur les ex aequo | Algorithmes repliés sur une ligne (« les 12, comparés ») ; 5 premiers modèles et la référence, le reste sur demande ; modèle sous la référence en gris ; le verdict dit quand les deux premiers ne se distinguent pas en validation croisée |
| Analyser › Descriptives | Nombres au format anglais, colonne « Nullité » à 0,0 % partout | Format français ; colonne des manquants seulement s'il y en a, sinon « aucune valeur manquante » |
| Données › Nettoyer | Deux boutons principaux côte à côte | Une action principale ; « Régler soi-même » replié avec un bouton secondaire |
| Données › Dictionnaire | Fausses unités (« l » pour `revenu_annuel`), libellé répété sous chaque nom, colonne de zéros | Unités seulement après un séparateur, y compris pour les jeux déjà importés ; libellé affiché seulement s'il apporte quelque chose ; « — » au lieu de 0,0 % |
| Flux › Gabarits | Blocs qui se chevauchent et cachent des liens | Gabarits replacés au chargement |
| Analyser (toutes méthodes) | Colonne de réglages de 340 px gardée après le calcul | Réglages repliés en rail dès qu'un résultat s'affiche (Ctrl+B pour les rouvrir), relance depuis le rail |
| Dictionnaire et Tableur | Courbe en cloche dessinée pour les variables 0/1 | Deux barres : part de 0, part de 1 |

À faire ensuite : verdict en tête des descriptives (variables très asymétriques, manquants, constantes).

## Phase B : modules professionnels

| Ordre | Module | Emplacement | Contenu |
|---|---|---|---|
| B1 | Contrôles par ligne et par modalité | Données | Domaines connus, codes sentinelles, modalités isolées, doublons, influence d'une ligne |
| B2 | Contrat d'information | Colonne « rôle » du Dictionnaire | Identifiant, cible, groupe, date, connue avant ou après la décision, date d'observation pour les jointures |
| B3 | Comparateur de protocoles | Résultat d'un modèle | Aléatoire, groupé, temporel et pseudo temps réel ; tests de Diebold-Mariano et Clark-West pour les prévisions |
| B4 | Export fidèle | Export de Flux | Le script reprend variables, encodage, protocole et modèle, puis est rejoué pour comparer le score |
| B5 | Décision chiffrée | Onglet du résultat de classification ou de régression | Calibration (Platt, isotonique), seuil (Youden, coûts), profit par politique, top-k, intervalles conformes |

### B3 fait en partie (2026-12-09)

Domaine `app/core/protocols`.

- Corrections apprises dans chaque pli : la méthodologie ne rejoue avant la validation que les corrections structurelles (lignes retirées, modalités recodées, colonnes retirées) ; imputation et transformations sont apprises sur le pli d'entraînement puis rejouées sur le pli de test (interpolation monotone, plafonnement aux bords). La validation ne dit plus que les corrections ont été choisies sur toutes les lignes.
- Comparateur de protocoles : le meilleur modèle est réévalué en découpage aléatoire, par groupe (unité d'observation répétée : client, agence… ; jamais une région ou un pays) et chronologique (date, même écrite en texte). Conclusion sous le verdict et onglet « Protocoles » dans Analyser, tableau dans la méthodologie. Sur le panel de démo, régression du chiffre d'affaires : R² 0,538 en aléatoire, 0,497 par agence, 0,503 en chronologique ; OpenStats conseille d'annoncer le score par groupe.

- Diagnostic de classification : le meilleur classifieur est comparé à la classe majoritaire sur l'exactitude et l'AUC ; quand une classe domine, le verdict dit de juger sur l'AUC.

Audit complet après B1 à B3 (`docs/audits/audit-catalogue-2026-12-apres-b3.json`) : 141 cas OK sur 142 ; le modèle de churn n'utilise plus `duree_relation_observee`, seul manquait le diagnostic de classification, ajouté depuis : la famille « modéliser » rejouée passe à 13 cas OK sur 13, soit 142 sur 142 pour le catalogue. Pièges : 1 OK, 5 détectés, 5 partiels, 1 raté (fidélité du code exporté, B4).

Reste pour B3 : pseudo temps réel (fenêtre glissante avec réentraînement) et tests de Diebold-Mariano et Clark-West pour comparer des prévisions.

### B2 fait (2026-12-08)

Colonne « Connue » du Dictionnaire (Avant, Après, ou rien) enregistrée dans `datasets.information_contract` ; routes `GET` et `PUT /datasets/<id>/information-contract`. Toute modélisation (route `model/train`, Analyser, Flux) retire d'abord les variables connues après l'événement et le dit sous le verdict.

Sans déclaration, OpenStats suggère : nom évoquant une mesure prise à l'issue (observée, résiliation, clôture, final) ou variable qui prédit à elle seule une cible binaire (AUC ≥ 0,97). Une déclaration « Avant » l'emporte toujours. Sur le jeu de démo, `duree_relation_observee` sort du modèle de churn ; aucune suggestion sur les jeux panel et série, ni sur le fichier piège.

Reste pour B2 : rôles groupe et date d'observation (jointures), utilisés par B3 ; constaté au passage, la classification d'Analyser prend par défaut la dernière colonne numérique (`valeur_client`) comme cible et entraîne alors des régressions.

### B1 fait (2026-12-08)

Domaine `app/core/row_checks`, route `GET /datasets/<id>/row-checks`, encadré « À vérifier avant d'analyser » dans Données › Nettoyer.

| Contrôle | Règle | Correction |
|---|---|---|
| Ligne sentinelle | Valeur à plus de 100 fois le 99e centile, sans valeur intermédiaire (une longue traîne continue n'est pas visée) ; « code de saisie probable » seulement pour une valeur ronde ou faite de 9 | Ligne retirée par le nettoyage automatique et, en méthodologie, avant toute transformation |
| Modalité invalide | Lettre répétée (« MMMMM ») portée par 3 lignes au plus | Déclarée manquante |
| Catégorie très rare | Moins de 1 % et 3 lignes au plus, à côté d'au moins deux modalités majeures | Signalée seulement, jamais modifiée |
| Zéro hors échelle | Notes 1 à K (K ≤ 7) avec des 0 à part | Question posée ; recodé seulement si l'utilisateur coche |
| Doublons | Lignes identiques hors identifiants, à partir de 3 colonnes | Doublon retiré |
| Influence | Écart de corrélation avec et sans les lignes sentinelles | Affiché |

Sur le fichier piège, la gravité du diagnostic passe de 124 à 5,6 dès la première itération (une ligne retirée, trois modalités recodées) ; la boucle n'applique plus de log1p à des notes de 0 à 5. Audit des pièges : ligne sentinelle, modalités invalides et zéros « non concerné » passent à « Détecté » (pièges : 4 OK, 6 partiels, 2 ratés, contre 1, 7 et 4). Aucun signalement sur les trois jeux de démo. Sur 25 jeux du hub DataScience, restent des lignes de crypto-actifs aux valeurs réelles extrêmes (signalées « à vérifier », retirées par le nettoyage automatique) et des catégories rares légitimes (signalées, non modifiées).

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
