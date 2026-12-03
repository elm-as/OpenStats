import { useState, useEffect } from 'react';
import type { Layout, Config } from 'plotly.js';

export type { BuildThemedAxesOptions, ChartCustomizeOptions } from './plotlyLayoutBuilder';
export { buildThemedAxes, customizePlotTraces, customizePlotLayout } from './plotlyLayoutBuilder';

// ── Thème dark partagé (graphite chaud + cobalt) pour tous les graphes scientifiques ──
export const DARK_TEMPLATE: Partial<Layout> = {
  paper_bgcolor: 'rgba(0,0,0,0)',
  plot_bgcolor: 'rgba(0,0,0,0)',
  font: {
    family: 'Inter, system-ui, sans-serif',
    color: '#cbc7be',
    size: 12,
  },
  xaxis: {
    automargin: true,
    gridcolor: 'rgba(243,241,236,0.06)',
    zerolinecolor: 'rgba(243,241,236,0.16)',
    linecolor: 'rgba(243,241,236,0.16)',
    tickfont: { color: '#969188', size: 12 },
    title: { font: { color: '#f3f1ec', size: 12 } },
  },
  yaxis: {
    automargin: true,
    gridcolor: 'rgba(243,241,236,0.06)',
    zerolinecolor: 'rgba(243,241,236,0.16)',
    linecolor: 'rgba(243,241,236,0.16)',
    tickfont: { color: '#969188', size: 12 },
    title: { font: { color: '#f3f1ec', size: 12 } },
  },
  legend: {
    bgcolor: 'rgba(33,32,29,0.92)',
    bordercolor: 'rgba(243,241,236,0.14)',
    borderwidth: 1,
    font: { color: '#f3f1ec', size: 12 },
  },
  margin: { l: 60, r: 20, t: 40, b: 50 },
  hoverlabel: {
    bgcolor: '#2a2825',
    bordercolor: '#4e96e3',
    font: { family: 'Inter, system-ui, sans-serif', color: '#f3f1ec', size: 12 },
  },
};

// ── Thème light partagé (papier chaud + bleu de Prusse) pour tous les graphes ──
export const LIGHT_TEMPLATE: Partial<Layout> = {
  paper_bgcolor: 'rgba(0,0,0,0)',
  plot_bgcolor: 'rgba(0,0,0,0)',
  font: {
    family: 'Inter, system-ui, sans-serif',
    color: '#434039',
    size: 12,
  },
  xaxis: {
    automargin: true,
    gridcolor: 'rgba(28,27,24,0.06)',
    zerolinecolor: 'rgba(28,27,24,0.15)',
    linecolor: 'rgba(28,27,24,0.15)',
    tickfont: { color: '#6c685f', size: 12 },
    title: { font: { color: '#1c1b18', size: 12 } },
  },
  yaxis: {
    automargin: true,
    gridcolor: 'rgba(28,27,24,0.06)',
    zerolinecolor: 'rgba(28,27,24,0.15)',
    linecolor: 'rgba(28,27,24,0.15)',
    tickfont: { color: '#6c685f', size: 12 },
    title: { font: { color: '#1c1b18', size: 12 } },
  },
  legend: {
    bgcolor: 'rgba(252,251,248,0.94)',
    bordercolor: 'rgba(28,27,24,0.14)',
    borderwidth: 1,
    font: { color: '#1c1b18', size: 12 },
  },
  margin: { l: 60, r: 20, t: 40, b: 50 },
  hoverlabel: {
    bgcolor: '#ffffff',
    bordercolor: '#1d5fa7',
    font: { family: 'Inter, system-ui, sans-serif', color: '#1c1b18', size: 12 },
  },
};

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

// Palette scientifique accessible (bleu de Prusse en tête, lisible daltoniens et N&B)
export const SCI_COLORS = [
  '#1d5fa7', // bleu de Prusse
  '#c28121', // ambre ocre
  '#1f7349', // vert laboratoire
  '#b83b3b', // rouge brique
  '#4e96e3', // cobalt clair
  '#9b5539', // terre cuite
  '#286c96', // acier minéral
  '#6c685f', // graphite
];

export const PALETTES: Record<string, { label: string; colors: string[] }> = {
  default: { label: 'Scientifique (Prusse & Okabe-Ito)', colors: SCI_COLORS },
  emerald: {
    label: 'Forêt & Minéral',
    colors: ['#1f7349', '#286c96', '#4ea87c', '#185c3a', '#4e94a8', '#72bf99'],
  },
  cool: {
    label: 'Prusse & Cobalt',
    colors: ['#1d5fa7', '#164d8a', '#4e96e3', '#286c96', '#6aa9eb', '#2364a8'],
  },
  warm: {
    label: 'Terre & Ambre',
    colors: ['#c28121', '#a66314', '#b83b3b', '#9b5539', '#d99b3c', '#7e432c'],
  },
  publication: {
    label: 'Publication R (Contrastée)',
    colors: ['#1c1b18', '#1d5fa7', '#b83b3b', '#1f7349', '#c28121', '#6c685f'],
  },
  monochrome: {
    label: 'Monochrome graphite',
    colors: ['#2a2825', '#434039', '#6c685f', '#969188', '#1c1b18', '#cbc7be'],
  },
};

export const COLORSCALE_VIRIDIS = 'Viridis';
export const COLORSCALE_RDBU = 'RdBu';
