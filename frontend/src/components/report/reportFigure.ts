/**
 * Image d'un graphique Plotly destinée au rapport imprimé.
 *
 * On exporte une copie de la figure (données + mise en page) et non le
 * graphique affiché : fond blanc, texte encre et grille claire, quel que soit
 * le thème de l'interface. Le titre est retiré, la légende numérotée du
 * rapport le porte déjà.
 */

const INK = '#14161a';
const GRID = '#e6e7ea';
const FONT = 'DejaVu Sans, IBM Plex Sans, Arial, sans-serif';

function printAxis(axis: Record<string, unknown> | undefined) {
  return {
    ...(axis || {}),
    color: INK,
    gridcolor: GRID,
    linecolor: '#9aa0a8',
    zerolinecolor: '#c9ccd1',
    tickfont: { color: INK, size: 15 },
    title: { ...((axis as any)?.title || {}), font: { color: INK, size: 16 } },
  };
}

/** Trouve le graphique Plotly rendu dans un conteneur. */
export function findPlotlyDiv(container: HTMLElement | null): HTMLElement | null {
  return container?.querySelector<HTMLElement>('.js-plotly-plot') ?? null;
}

/** PNG (data URL) d'un graphique, en style impression. */
export async function plotToReportPng(graphDiv: any): Promise<string> {
  const mod = await import('plotly.js/dist/plotly');
  const Plotly = (mod as any).default || mod;
  const layout = graphDiv.layout || {};
  const axes: Record<string, unknown> = {};
  for (const key of Object.keys(layout)) {
    if (/^[xy]axis\d*$/.test(key)) axes[key] = printAxis(layout[key]);
  }
  const printable = {
    ...layout,
    ...axes,
    title: undefined,
    paper_bgcolor: '#ffffff',
    plot_bgcolor: '#ffffff',
    font: { family: FONT, color: INK, size: 16 },
    separators: ', ',
    showlegend: (graphDiv.data || []).length > 1,
    legend: { ...(layout.legend || {}), font: { color: INK, size: 15 } },
    margin: { l: 80, r: 30, t: 20, b: 80 },
  };
  return Plotly.toImage(
    { data: graphDiv.data, layout: printable },
    { format: 'png', width: 900, height: 500, scale: 2 },
  );
}
