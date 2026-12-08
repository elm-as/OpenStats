import type { GlyphName } from '../viz/StatGlyph';

/**
 * Présentation visuelle du pipeline automatique : phases colorées,
 * pictogramme et nom court de chaque module ou opération.
 */
export type PipelinePhase = 'prep' | 'timeseries' | 'model' | 'output';

export const PHASES: Record<PipelinePhase, { label: string; tone: string }> = {
  prep: { label: 'Préparation', tone: 'var(--ui-chart-2)' },
  timeseries: { label: 'Séries temporelles', tone: 'var(--ui-chart-5)' },
  model: { label: 'Modèles', tone: 'var(--ui-chart-4)' },
  output: { label: 'Sorties', tone: 'var(--ui-chart-1)' },
};

export const PHASE_ORDER: readonly PipelinePhase[] = ['prep', 'timeseries', 'model', 'output'];

interface StepLook { glyph: GlyphName; phase: PipelinePhase; name: string }

/** Clé de module (configuration) ou opération (éditeur) → présentation. */
const LOOKS: Record<string, StepLook> = {
  clean: { glyph: 'shield', phase: 'prep', name: 'Intégrité & nettoyage' },
  descriptive: { glyph: 'histogram', phase: 'prep', name: 'Descriptives' },
  correlations: { glyph: 'linear', phase: 'prep', name: 'Corrélations' },
  correlation: { glyph: 'linear', phase: 'prep', name: 'Corrélations' },
  transform: { glyph: 'scaling', phase: 'prep', name: 'Normalisation' },
  pca: { glyph: 'biplot', phase: 'prep', name: 'ACP' },
  stationarity: { glyph: 'stationary', phase: 'timeseries', name: 'Stationnarité' },
  timeseries_stationarity: { glyph: 'stationary', phase: 'timeseries', name: 'Stationnarité' },
  cointegration: { glyph: 'didLines', phase: 'timeseries', name: 'Cointégration' },
  timeseries_cointegration: { glyph: 'didLines', phase: 'timeseries', name: 'Cointégration' },
  timeseries_forecast: { glyph: 'forecast', phase: 'timeseries', name: 'Prévision' },
  timeseries: { glyph: 'forecast', phase: 'timeseries', name: 'Prévision' },
  timeseries_multivariate: { glyph: 'forecast', phase: 'timeseries', name: 'VAR / VECM' },
  panel: { glyph: 'panel', phase: 'timeseries', name: 'Panel' },
  vif: { glyph: 'overlap', phase: 'prep', name: 'Multicolinéarité' },
  regression_diagnostics: { glyph: 'overlap', phase: 'model', name: 'Diagnostics du modèle' },
  count_model: { glyph: 'counts', phase: 'model', name: 'Modèle de comptage' },
  model: { glyph: 'regression', phase: 'model', name: 'Modèles ML' },
  explainability: { glyph: 'shap', phase: 'model', name: 'Explicabilité' },
  insights: { glyph: 'insight', phase: 'output', name: 'Synthèse' },
  report: { glyph: 'report', phase: 'output', name: 'Rapport' },
};

/** Retire le balisage Markdown léger (`code`, **gras**) des libellés renvoyés par le backend. */
export function plainText(text: string): string {
  return text.replace(/\*\*|`/g, '');
}

export function lookOf(key: string, fallbackName: string): StepLook {
  return LOOKS[key] ?? { glyph: 'chart', phase: 'prep', name: fallbackName };
}

export type TaskType = 'auto' | 'forecast' | 'regression' | 'classification' | 'exploration';

export const TASK_MODES: readonly { id: TaskType; label: string; hint: string; glyph: GlyphName; tone: string }[] = [
  { id: 'auto', label: 'Automatique', hint: 'Approche détectée pour vous', glyph: 'sparkle', tone: 'var(--ui-chart-1)' },
  { id: 'forecast', label: 'Séries temporelles', hint: 'ARIMA, VAR, cointégration', glyph: 'forecast', tone: 'var(--ui-chart-5)' },
  { id: 'regression', label: 'Régression', hint: 'Modèles prédictifs, VIF', glyph: 'regression', tone: 'var(--ui-chart-4)' },
  { id: 'classification', label: 'Classification', hint: 'Arbres, logit, ROC', glyph: 'classes', tone: 'var(--ui-chart-6)' },
  { id: 'exploration', label: 'Exploration', hint: 'Descriptives, ACP', glyph: 'factorMap', tone: 'var(--ui-chart-2)' },
];

/** Pictogramme du problème détecté par le backend. */
export const PROBLEM_GLYPH: Record<string, { glyph: GlyphName; label: string; tone: string }> = {
  regression: { glyph: 'regression', label: 'régression', tone: 'var(--ui-chart-4)' },
  binary_classification: { glyph: 'classes', label: 'classification binaire', tone: 'var(--ui-chart-6)' },
  multiclass_classification: { glyph: 'classes', label: 'classification multi-classes', tone: 'var(--ui-chart-6)' },
  forecast: { glyph: 'forecast', label: 'séries temporelles', tone: 'var(--ui-chart-5)' },
  exploration: { glyph: 'factorMap', label: 'exploration', tone: 'var(--ui-chart-2)' },
};
