import { useState, useEffect } from 'react';
import type { Layout, Config } from 'plotly.js';
import { CHART_FONT_FAMILY, CHART_PALETTES, type ChartTheme } from './chartPalette';

export type { BuildThemedAxesOptions, ChartCustomizeOptions } from './plotlyLayoutBuilder';
export { buildThemedAxes, customizePlotTraces, customizePlotLayout } from './plotlyLayoutBuilder';
export { CHART_PALETTES, buildSequentialColorscale, buildDivergingColorscale } from './chartPalette';
export type { ChartTheme, ChartPalette } from './chartPalette';

/** Gabarit Plotly dérivé de la palette du thème (axes, légende, survol). */
function buildChartTemplate(theme: ChartTheme): Partial<Layout> {
  const p = CHART_PALETTES[theme];
  const axis = {
    automargin: true,
    gridcolor: p.grid,
    zerolinecolor: p.axis,
    linecolor: p.axis,
    tickfont: { color: p.inkMuted, size: 12 },
    title: { font: { color: p.ink, size: 12 } },
  };
  return {
    paper_bgcolor: 'rgba(0,0,0,0)',
    plot_bgcolor: 'rgba(0,0,0,0)',
    colorway: [...p.categorical],
    font: { family: CHART_FONT_FAMILY, color: p.inkSecondary, size: 12 },
    xaxis: axis,
    yaxis: axis,
    legend: {
      bgcolor: 'rgba(0,0,0,0)',
      bordercolor: p.grid,
      borderwidth: 0,
      font: { color: p.ink, size: 12 },
    },
    margin: { l: 60, r: 20, t: 40, b: 50 },
    // Format français : virgule décimale, espace pour les milliers.
    separators: ', ',
    hoverlabel: {
      bgcolor: p.surface,
      bordercolor: p.accent,
      font: { family: CHART_FONT_FAMILY, color: p.ink, size: 12 },
    },
  };
}

export const DARK_TEMPLATE: Partial<Layout> = buildChartTemplate('dark');
export const LIGHT_TEMPLATE: Partial<Layout> = buildChartTemplate('light');

/** Observe le changement de thème clair/sombre sur l'élément racine HTML. */
export function useCurrentTheme(): 'dark' | 'light' {
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    if (typeof window === 'undefined') return 'dark';
    return (document.documentElement.dataset.theme as 'dark' | 'light') || 'dark';
  });

  useEffect(() => {
    const observer = new MutationObserver(mutations => {
      if (!mutations.some(m => m.attributeName === 'data-theme')) return;
      const currentTheme = document.documentElement.dataset.theme as 'dark' | 'light';
      setTheme(currentTheme || 'dark');
    });

    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme'],
    });

    return () => observer.disconnect();
  }, []);

  return theme;
}

export const DEFAULT_CONFIG: Partial<Config> = {
  displayModeBar: true,
  displaylogo: false,
  modeBarButtonsToRemove: ['lasso2d', 'select2d', 'autoScale2d'],
  toImageButtonOptions: {
    format: 'png',
    height: 700,
    width: 1200,
    scale: 3,
  },
};

/**
 * Palette par défaut indépendante du thème : celle du papier, lisible à
 * l'impression et à l'export. À l'écran, PlotlyBase lui substitue la palette
 * catégorielle du thème actif (`resolveSeriesColors`).
 */
export const SCI_COLORS = [...CHART_PALETTES.light.categorical];

export const PALETTES: Record<string, { label: string; colors: string[] }> = {
  default: { label: 'Encre & Papier (défaut)', colors: SCI_COLORS },
  emerald: {
    label: 'Forêt & Lagune',
    colors: ['#3e7d5a', '#2e8b9a', '#2f6b3f', '#6cc795', '#1f4e79', '#8fb996'],
  },
  cool: {
    label: 'Encres bleues',
    colors: ['#1f4e79', '#2e6e8e', '#7fa8d6', '#14354f', '#6fb5d2', '#3f6f9f'],
  },
  warm: {
    label: 'Vermillon & Ocre',
    colors: ['#b8321a', '#c08a1e', '#8c5a3c', '#e2b24f', '#7e1f0e', '#d19a78'],
  },
  publication: {
    label: 'Publication (contrastée)',
    colors: ['#17140f', '#b8321a', '#1f4e79', '#3e7d5a', '#c08a1e', '#635c50'],
  },
  monochrome: {
    label: 'Monochrome encre',
    colors: ['#17140f', '#3d382f', '#635c50', '#8a8376', '#b5ae9f', '#2a2620'],
  },
};

/** Couleurs de séries : palette du thème pour « default », palette choisie sinon. */
export function resolveSeriesColors(palette: string, theme: ChartTheme): string[] {
  if (palette === 'default' || !PALETTES[palette]) return [...CHART_PALETTES[theme].categorical];
  return PALETTES[palette].colors;
}

export const COLORSCALE_VIRIDIS = 'Viridis';
export const COLORSCALE_RDBU = 'RdBu';
