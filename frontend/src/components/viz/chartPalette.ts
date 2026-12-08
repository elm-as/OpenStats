/**
 * Palette graphique Okabe-Ito — miroir JS des tokens `--ui-chart-*`,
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
    categorical: ['#4ea6dd', '#f0b23e', '#33c49c', '#f08a45', '#8fd0f5', '#e3a2c8', '#a3b0bd', '#5a6676'],
    sequential: ['#132433', '#1d4566', '#2f6f9e', '#4ea6dd', '#a8d3ef'],
    diverging: ['#4ea6dd', '#1a1f27', '#f08a45'],
    ink: '#e7eaef',
    inkSecondary: '#aeb7c2',
    inkMuted: '#8b96a4',
    surface: '#1e242d',
    grid: 'rgba(231, 234, 239, 0.07)',
    axis: 'rgba(231, 234, 239, 0.22)',
    accent: '#8ea3ff',
  },
  light: {
    categorical: ['#0072b2', '#c97f00', '#00876a', '#c45200', '#3d95c9', '#b0578b', '#5c6672', '#8f887a'],
    sequential: ['#e3eef7', '#a9cbe6', '#5d9fd0', '#0072b2', '#004a75'],
    diverging: ['#0072b2', '#fcfbf8', '#c45200'],
    ink: '#1b1f24',
    inkSecondary: '#4a525d',
    inkMuted: '#5f6772',
    surface: '#ffffff',
    grid: 'rgba(27, 31, 36, 0.07)',
    axis: 'rgba(27, 31, 36, 0.28)',
    accent: '#2c49b8',
  },
};

export const CHART_FONT_FAMILY = "'IBM Plex Sans', 'Segoe UI', system-ui, sans-serif";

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
