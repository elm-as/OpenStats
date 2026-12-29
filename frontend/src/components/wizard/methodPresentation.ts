import type { AnalysisCapability } from '../../types';
import type { GlyphName } from '../viz/StatGlyph';

/**
 * Présentation d'une méthode dans le catalogue : pictogramme et nom court.
 * Le backend fournit des libellés longs ; on garde ici une forme lisible en fiche.
 */
const PRESENTATION: Record<string, { glyph: GlyphName; name?: string; detail?: string; rang?: number }> = {
  descriptive_numeric: { glyph: 'histogram', name: 'Chiffres clés', detail: 'Moyenne, médiane et dispersion de chaque variable numérique' },
  descriptive_categorical: { glyph: 'bars', name: 'Répartition des catégories', detail: 'Combien de lignes dans chaque catégorie, et laquelle domine' },
  correlation_pearson: { glyph: 'linear', name: 'Lien en ligne droite (Pearson)', detail: 'Deux variables montent-elles ou descendent-elles ensemble, à rythme constant ?' },
  correlation_spearman: { glyph: 'monotone', name: 'Lien par le rang (Spearman)', detail: 'Même question, sans exiger une ligne droite ; résiste mieux aux extrêmes' },
  vif: { glyph: 'overlap', name: 'Variables redondantes (VIF)', detail: 'Vérifier que les variables explicatives ne disent pas la même chose avant un modèle', rang: 5 },
  test_compare_means: { glyph: 'boxplots', name: 'Comparer des moyennes', detail: 'Un groupe a-t-il une moyenne plus élevée qu’un autre ? Le bon test est choisi pour vous' },
  test_correlation: { glyph: 'linear', name: 'Tester un lien', detail: 'Le lien entre deux variables numériques est-il réel ou dû au hasard ?' },
  test_independence: { glyph: 'heatmap', name: 'Croiser deux catégories', detail: 'Le choix dépend-il du groupe ? (khi-deux, Fisher)' },
  test_stationarity: { glyph: 'stationary', name: 'Stationnarité', detail: 'La série garde-t-elle le même comportement dans le temps ? (ADF, KPSS)' },
  causal: { glyph: 'didLines', name: 'Mesurer l’effet d’une action', detail: 'Une formation, un prix ou une aide a-t-il changé le résultat ? (PSM, DiD)' },
  powerAnalysis: { glyph: 'powerCurve', name: 'Taille d’échantillon', detail: 'Combien de personnes interroger pour voir l’effet attendu (puissance)' },
  equivalenceTest: { glyph: 'equivalence', name: 'Vérifier que deux groupes se valent', detail: 'Montrer que l’écart est trop petit pour compter (TOST)' },
  modeling_regression: { glyph: 'regression', name: 'Prédire un nombre', detail: 'Régression : un prix, un revenu, une note… à partir des autres variables', rang: 1 },
  modeling_classification: { glyph: 'classes', name: 'Prédire une catégorie', detail: 'Classification : oui ou non, un segment, un risque… à partir des autres variables', rang: 2 },
  survival: { glyph: 'survival', name: 'Analyse de survie', detail: 'Combien de temps avant un événement (départ d’un client, panne, rechute)', rang: 4 },
  panel: { glyph: 'panel', name: 'Données de panel', detail: 'Mêmes individus suivis sur plusieurs périodes (effets fixes ou aléatoires)', rang: 6 },
  quantileRegression: { glyph: 'quantile', name: 'Régression quantile', detail: 'Expliquer les valeurs basses, médianes ou hautes, pas seulement la moyenne', rang: 3 },
  pca: { glyph: 'biplot', detail: 'Résumer beaucoup de colonnes numériques en deux ou trois axes' },
  ca: { glyph: 'factorMap', detail: 'Voir quelles lignes et colonnes d’un tableau croisé s’attirent' },
  mca: { glyph: 'factorMap', detail: 'Voir quelles réponses vont ensemble dans un questionnaire' },
  transforms: { glyph: 'transform', name: 'Transformations' },
  chart_builder: { glyph: 'chart', name: 'Créer un graphique', detail: 'Courbe, barres, secteurs, nuage de points… à partir de vos colonnes' },
  user_extension: { glyph: 'code', name: 'Scripts Python / R', detail: 'Écrire sa propre analyse en Python ou en R' },
  timeseries: { glyph: 'forecast', name: 'Séries univariées', detail: 'Prévoir la suite d’une série : ventes, prix, fréquentation (ARIMA)' },
  timeseries_multivariate: { glyph: 'forecast', name: 'Séries multivariées', detail: 'Étudier plusieurs séries qui s’influencent (VAR, VECM)' },
  simulation: { glyph: 'regression', name: 'Simulation / prédiction', detail: 'Changer une valeur et voir ce que le modèle prédit' },
  scenarios: { glyph: 'tornado', name: 'Scénarios', detail: 'Comparer un cas favorable, moyen et défavorable' },
  bootstrap: { glyph: 'histogram', name: 'Marge d’erreur', detail: 'Entre quelles valeurs se situe la vraie moyenne ou médiane (bootstrap)' },
  outliers: { glyph: 'boxplots', name: 'Valeurs atypiques', detail: 'Repérer les lignes qui ne ressemblent pas aux autres (Isolation Forest)' },
  testAnova: { glyph: 'boxplots', name: 'ANOVA et paires', detail: 'Au moins trois groupes : lesquels diffèrent vraiment ? (ANOVA, post-hoc)' },
  insights: { glyph: 'bars', name: 'Constats rédigés', detail: 'Les points marquants du jeu, en phrases' },
  testNormality: { glyph: 'histogram', name: 'Normalité', detail: 'Les valeurs suivent-elles une courbe en cloche ? (Shapiro-Wilk)' },
  granger: { glyph: 'forecast', name: 'Causalité de Granger', detail: 'Le passé d’une série aide-t-il à prévoir l’autre ?' },
  cointegration: { glyph: 'forecast', name: 'Cointégration', detail: 'Deux séries évoluent-elles ensemble sur le long terme ?' },
  chowTest: { glyph: 'forecast', name: 'Rupture (Chow)', detail: 'La relation a-t-elle changé à une date précise ?' },
  tsDecomposition: { glyph: 'forecast', name: 'Saisonnalité (décomposition)', detail: 'Séparer la tendance, les saisons et le reste' },
  garch: { glyph: 'forecast', name: 'Volatilité (GARCH)', detail: 'Mesurer les périodes calmes et agitées' },
  regressionDiagnostics: { glyph: 'regression', name: 'Diagnostics de régression', detail: 'Vérifier que l’on peut se fier à un modèle' },
  explainability: { glyph: 'regression', name: 'Explication (SHAP)', detail: 'Quelles variables pèsent le plus dans la prédiction' },
  countModel: { glyph: 'regression', name: 'Comptage (Poisson)', detail: 'Expliquer un nombre de fois : visites, pannes, absences' },
  clustering: { glyph: 'biplot', name: 'Groupes automatiques', detail: 'Regrouper les lignes qui se ressemblent (k-means, DBSCAN)' },
  hierarchicalClustering: { glyph: 'biplot', name: 'Groupes (CAH)', detail: 'Regrouper pas à pas et voir l’arbre des ressemblances' },
  manifold: { glyph: 'biplot', name: 'Projection (t-SNE)', detail: 'Placer les lignes sur une carte, les proches côte à côte' },
};

/** « Nom (variantes) » ou « Nom — précision » → nom et sous-titre. */
function splitLabel(label: string): { name: string; detail: string | null } {
  const match = label.match(/^(.*?)\s*[(—:]\s*(.*?)\)?$/);
  return match ? { name: match[1], detail: match[2] || null } : { name: label, detail: null };
}

export interface MethodPresentation {
  glyph: GlyphName;
  name: string;
  detail: string;
}

/** Ordre d'affichage dans une famille : les méthodes les plus demandées d'abord. */
export function rangMethode(key: string): number {
  return PRESENTATION[key]?.rang ?? 50;
}

export function presentMethod(analysis: AnalysisCapability): MethodPresentation {
  const preset = PRESENTATION[analysis.key];
  const { name, detail } = splitLabel(analysis.label);
  const shownName = preset?.name ?? name;
  // Une précision déjà contenue dans le nom court n'apporte rien : on montre la description.
  const isRedundant = !detail || (preset?.name !== undefined && preset.name.toLowerCase().includes(detail.toLowerCase()));
  return {
    glyph: preset?.glyph ?? 'chart',
    name: shownName,
    detail: preset?.detail ?? (isRedundant ? analysis.description : detail),
  };
}
