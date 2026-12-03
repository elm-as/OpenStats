/**
 * Palette graphique « Encre & Papier » — miroir JS des tokens `--ui-chart-*`,
 * `--ui-seq-*` et `--ui-div-*` de `styles/tokens.css`.
 *
 * Plotly valide ses couleurs avec tinycolor et refuse `var(--…)` : les graphes
 * ont donc besoin de valeurs littérales. `chartPalette.test.ts` vérifie que ce
 * fichier et tokens.css restent identiques.
 */

export type ChartTheme = 'dark' | 'light';

export interface ChartPalette {
  /** Séries catégorielles, ordonnées pour rester distinctes en luminance. */
  categorical: readonly string[];
  /** Rampe séquentielle (faible → fort). */
  sequential: readonly string[];
  /** Divergente : négatif, centre, positif. */
  diverging: readonly [string, string, string];
  ink: string;
  inkSecondary: string;
  inkMuted: string;
  surface: string;
  grid: string;
  axis: string;
  accent: string;
}

export const CHART_PALETTES: Record<ChartTheme, ChartPalette> = {
  dark: {
    categorical: ['#f0694b', '#7fa8d6', '#e2b24f', '#7cc08f', '#b79ad9', '#5fc4d0', '#d19a78', '#a3b1bc'],
    sequential: ['#3a1f18', '#6b2e20', '#a8412b', '#f0694b', '#f7b3a1'],
    diverging: ['#7fa8d6', '#1a2631', '#f0694b'],
    ink: '#e4ecf1',
    inkSecondary: '#b9c7d1',
    inkMuted: '#8597a4',
    surface: '#152029',
    grid: 'rgba(228, 236, 241, 0.07)',
    axis: 'rgba(228, 236, 241, 0.2)',
    accent: '#f0694b',
  },
  light: {
    categorical: ['#b8321a', '#1f4e79', '#c08a1e', '#3e7d5a', '#6b4c8a', '#2e8b9a', '#8c5a3c', '#5e5a52'],
    sequential: ['#f3ddd5', '#e3a795', '#cf6b52', '#b8321a', '#7e1f0e'],
    diverging: ['#1f4e79', '#f6f4ee', '#b8321a'],
    ink: '#17140f',
    inkSecondary: '#3d382f',
    inkMuted: '#635c50',
    surface: '#ffffff',
    grid: 'rgba(23, 20, 15, 0.07)',
    axis: 'rgba(23, 20, 15, 0.25)',
    accent: '#b8321a',
  },
};

export const CHART_FONT_FAMILY = "'Source Sans 3', 'Segoe UI', system-ui, sans-serif";

/** Échelle Plotly continue construite sur la rampe séquentielle du thème. */
export function buildSequentialColorscale(theme: ChartTheme): [number, string][] {
  const ramp = CHART_PALETTES[theme].sequential;
  return ramp.map((color, index) => [index / (ramp.length - 1), color]);
}

/** Échelle Plotly divergente (corrélations, résidus) centrée sur la surface du thème. */
export function buildDivergingColorscale(theme: ChartTheme): [number, string][] {
  const [negative, middle, positive] = CHART_PALETTES[theme].diverging;
  return [[0, negative], [0.5, middle], [1, positive]];
}
