import {
  BarChart3,
  TrendingUp,
  AlertTriangle,
  GitCompare,
  Layers,
  PieChart,
  Link2,
  Grid3X3,
  Brain,
  Target,
  Zap,
  Sparkles,
  LineChart as LineChartIcon,
} from 'lucide-react';
import type { GlyphName } from '../viz/StatGlyph';

export type WizardStep = 'overview' | 'select' | 'configure' | 'results';

export interface CategoryMeta {
  label: string;
  icon: typeof BarChart3;
  /** Couleur de famille (token de la palette catégorielle). */
  tone: string;
  /** Phrase courte qui dit à quoi sert la famille. */
  blurb: string;
  /** Pictogramme de la famille dans le ruban. */
  glyph: GlyphName;
}

export const CATEGORY_META: Record<string, CategoryMeta> = {
  descriptive: { label: 'Statistiques descriptives', icon: BarChart3, tone: 'var(--ui-chart-2)', blurb: 'Résumer chaque variable : tendance, dispersion, forme.', glyph: 'histogram' },
  correlation: { label: 'Corrélations', icon: TrendingUp, tone: 'var(--ui-chart-6)', blurb: 'Mesurer la force des liaisons entre variables.', glyph: 'linear' },
  hypothesis: { label: "Tests d'hypothèses", icon: GitCompare, tone: 'var(--ui-chart-1)', blurb: 'Comparer des groupes, tester l’indépendance, l’équivalence.', glyph: 'boxplots' },
  modeling: { label: 'Modélisation', icon: Brain, tone: 'var(--ui-chart-4)', blurb: 'Expliquer ou prédire une cible : régression, survie, panel.', glyph: 'regression' },
  factorielle: { label: 'Analyse factorielle', icon: Layers, tone: 'var(--ui-chart-5)', blurb: 'Réduire la dimension : ACP, AFC, ACM.', glyph: 'biplot' },
  diagnostic: { label: 'Diagnostics', icon: AlertTriangle, tone: 'var(--ui-chart-3)', blurb: 'Vérifier les hypothèses : colinéarité, résidus.', glyph: 'overlap' },
  timeseries: { label: 'Séries temporelles', icon: LineChartIcon, tone: 'var(--ui-chart-6)', blurb: 'Tendance, saisonnalité, prévision ARIMA et VAR.', glyph: 'forecast' },
  transformation: { label: 'Transformations', icon: Zap, tone: 'var(--ui-chart-7)', blurb: 'Normaliser, recoder, dériver de nouvelles variables.', glyph: 'transform' },
  simulation: { label: 'Simulation', icon: Target, tone: 'var(--ui-chart-1)', blurb: 'Scénarios, Monte-Carlo et prédiction contrefactuelle.', glyph: 'tornado' },
  visualization: { label: 'Visualisation', icon: PieChart, tone: 'var(--ui-chart-2)', blurb: 'Construire des graphiques prêts à publier.', glyph: 'chart' },
  extension: { label: 'Extensions IA', icon: Sparkles, tone: 'var(--ui-chart-5)', blurb: 'Scripts Python/R et extensions assistées.', glyph: 'code' },
};

export const ICON_MAP: Record<string, typeof BarChart3> = {
  bar_chart: BarChart3,
  pie_chart: PieChart,
  trending_up: TrendingUp,
  alert_triangle: AlertTriangle,
  git_compare: GitCompare,
  link: Link2,
  grid: Grid3X3,
  layers: Layers,
};

export function fmt(val: number | undefined): string {
  if (val == null) return '—';
  return val.toFixed(3);
}

/** Métrique lisible : milliers groupés sans décimales, petites valeurs à 3 décimales. */
export function fmtMetric(val: number | undefined | null): string {
  if (val == null || !Number.isFinite(val)) return '—';
  const abs = Math.abs(val);
  if (abs >= 1000) return val.toLocaleString('fr-FR', { maximumFractionDigits: 0 });
  if (abs >= 100) return val.toLocaleString('fr-FR', { maximumFractionDigits: 1 });
  return val.toLocaleString('fr-FR', { minimumFractionDigits: 3, maximumFractionDigits: 3 });
}

export function getModelsForType(analysisKey: string) {
  const regression = [
    { key: 'linear_regression', label: 'Régression Linéaire (OLS)' },
    { key: 'ridge', label: 'Ridge (L2)' },
    { key: 'lasso', label: 'Lasso (L1)' },
    { key: 'elasticnet', label: 'ElasticNet' },
    { key: 'polynomial_regression', label: 'Régression Polynomiale' },
    { key: 'decision_tree', label: 'Arbre de Décision' },
    { key: 'random_forest', label: 'Random Forest' },
    { key: 'gradient_boosting', label: 'Gradient Boosting' },
    { key: 'xgboost', label: 'XGBoost' },
    { key: 'lightgbm', label: 'LightGBM' },
    { key: 'svr', label: 'SVR (SVM Régression)' },
    { key: 'knn', label: 'K-Plus Proches Voisins' },
  ];
  const classification = [
    { key: 'logistic_regression', label: 'Régression Logistique' },
    { key: 'decision_tree', label: 'Arbre de Décision' },
    { key: 'random_forest', label: 'Random Forest' },
    { key: 'gradient_boosting', label: 'Gradient Boosting' },
    { key: 'adaboost', label: 'AdaBoost' },
    { key: 'xgboost', label: 'XGBoost' },
    { key: 'lightgbm', label: 'LightGBM' },
    { key: 'svm', label: 'Support Vector Machine (SVM)' },
    { key: 'knn', label: 'K-Plus Proches Voisins' },
    { key: 'lda', label: 'Analyse Discriminante Linéaire (LDA)' },
    { key: 'qda', label: 'Analyse Discriminante Quadratique (QDA)' },
  ];
  return analysisKey === 'modeling_regression' ? regression : classification;
}
