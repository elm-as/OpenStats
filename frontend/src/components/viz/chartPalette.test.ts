import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { CHART_PALETTES, type ChartTheme } from './chartPalette';

const tokensCss = readFileSync(resolve(__dirname, '../../styles/tokens.css'), 'utf-8');

/** Extrait les déclarations `--name: value;` d'un bloc de thème de tokens.css. */
function readThemeBlock(theme: ChartTheme): Record<string, string> {
  const marker = theme === 'dark' ? ':root {' : ":root[data-theme='light'] {";
  const start = tokensCss.indexOf(marker);
  const block = tokensCss.slice(start, tokensCss.indexOf('\n}', start));
  const entries = [...block.matchAll(/(--[\w-]+):\s*([^;]+);/g)].map(m => [m[1], m[2].trim().toLowerCase()]);
  return Object.fromEntries(entries);
}

describe('chartPalette', () => {
  it.each(['dark', 'light'] as const)('reste synchronisée avec tokens.css (%s)', theme => {
    const css = readThemeBlock(theme);
    const palette = CHART_PALETTES[theme];
    palette.categorical.forEach((color, i) => expect(css[`--ui-chart-${i + 1}`]).toBe(color));
    palette.sequential.forEach((color, i) => expect(css[`--ui-seq-${i + 1}`]).toBe(color));
    expect([css['--ui-div-neg'], css['--ui-div-mid'], css['--ui-div-pos']]).toEqual([...palette.diverging]);
  });
});
