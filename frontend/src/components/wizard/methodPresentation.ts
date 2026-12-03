import type { AnalysisCapability } from '../../types';
import type { GlyphName } from '../viz/StatGlyph';

/**
 * Présentation d'une méthode dans le catalogue : pictogramme et nom court.
 * Le backend fournit des libellés longs ; on garde ici une forme lisible en fiche.
 */
const PRESENTATION: Record<string, { glyph: GlyphName; name?: string }> = {
  descriptive_numeric: { glyph: 'histogram', name: 'Descriptives numériques' },
  descriptive_categorical: { glyph: 'bars', name: 'Descriptives catégorielles' },
  correlation_pearson: { glyph: 'linear', name: 'Pearson' },
  correlation_spearman: { glyph: 'monotone', name: 'Spearman' },
  vif: { glyph: 'overlap', name: 'VIF' },
  test_compare_means: { glyph: 'boxplots' },
  test_correlation: { glyph: 'linear' },
  test_independence: { glyph: 'heatmap', name: 'Indépendance' },
  test_stationarity: { glyph: 'stationary', name: 'Stationnarité' },
  causal: { glyph: 'didLines' },
  powerAnalysis: { glyph: 'powerCurve', name: 'Puissance statistique' },
  equivalenceTest: { glyph: 'equivalence', name: 'Équivalence' },
  modeling_regression: { glyph: 'regression', name: 'Régression' },
  modeling_classification: { glyph: 'classes', name: 'Classification' },
  survival: { glyph: 'survival', name: 'Analyse de survie' },
  panel: { glyph: 'panel', name: 'Économétrie de panel' },
  quantileRegression: { glyph: 'quantile', name: 'Régression quantile' },
  pca: { glyph: 'biplot' },
  ca: { glyph: 'factorMap' },
  mca: { glyph: 'factorMap' },
  transforms: { glyph: 'transform', name: 'Transformations' },
  chart_builder: { glyph: 'chart', name: 'Constructeur de graphiques' },
  user_extension: { glyph: 'code', name: 'Scripts Python / R' },
  timeseries: { glyph: 'forecast', name: 'Séries univariées' },
  timeseries_multivariate: { glyph: 'forecast', name: 'Séries multivariées' },
  simulation: { glyph: 'regression', name: 'Simulation / prédiction' },
  scenarios: { glyph: 'tornado', name: 'Scénarios' },
};

/** « Nom (variantes) » ou « Nom — précision » → nom et sous-titre. */
function splitLabel(label: string): { name: string; detail: string | null } {
  const match = label.match(/^(.*?)\s*[(—]\s*(.*?)\)?$/);
  return match ? { name: match[1], detail: match[2] || null } : { name: label, detail: null };
}

export interface MethodPresentation {
  glyph: GlyphName;
  name: string;
  detail: string;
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
    detail: isRedundant ? analysis.description : detail,
  };
}
