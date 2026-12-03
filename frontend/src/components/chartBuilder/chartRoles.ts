import type { GlyphName } from '../viz/StatGlyph';
import type { ChartType } from './chartBuilderConstants';

/** Pictogramme et libellé court de chaque type de graphique. */
export const CHART_LOOK: Record<ChartType, { glyph: GlyphName; short: string }> = {
  line: { glyph: 'forecast', short: 'Courbe' },
  bar: { glyph: 'bars', short: 'Barres' },
  stacked_bar: { glyph: 'stacked', short: 'Empilées' },
  pie: { glyph: 'pie', short: 'Secteurs' },
  scatter: { glyph: 'linear', short: 'Nuage' },
  bubble: { glyph: 'bubbles', short: 'Bulles' },
  area: { glyph: 'area', short: 'Aires' },
  histogram: { glyph: 'histogram', short: 'Histogramme' },
  box: { glyph: 'boxplots', short: 'Boîtes' },
  violin: { glyph: 'violin', short: 'Violon' },
  heatmap: { glyph: 'heatmap', short: 'Chaleur' },
  radar: { glyph: 'radar', short: 'Radar' },
};

export const UNIVARIATE: ReadonlySet<ChartType> = new Set(['histogram', 'box', 'violin']);

export interface ChartState {
  chartType: ChartType | null;
  xCol: string;
  yCols: string[];
  groupCol: string;
  colorCol: string;
  sizeCol: string;
}

/** Ce qu'il manque pour tracer, ou null si le graphique est prêt. */
export function missingRole(state: ChartState): string | null {
  const { chartType, xCol, yCols, sizeCol } = state;
  if (!chartType) return 'un type de graphique';
  if (chartType === 'pie') return xCol ? null : 'les étiquettes';
  if (UNIVARIATE.has(chartType)) return yCols.length ? null : 'au moins une variable numérique';
  if (!xCol) return 'la variable de l’axe X';
  if (yCols.length === 0) return 'au moins une variable Y';
  if (chartType === 'bubble' && !sizeCol) return 'la taille des bulles';
  return null;
}

/** Titre par défaut, lisible : « revenu_annuel selon age ». */
export function defaultTitle(state: ChartState): string {
  const ys = state.yCols.join(', ');
  if (state.chartType === 'pie') return `Répartition de ${state.xCol}`;
  if (state.chartType && UNIVARIATE.has(state.chartType)) return `Distribution de ${ys}`;
  return `${ys} selon ${state.xCol}`;
}
