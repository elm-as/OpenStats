import type { ReactElement } from 'react';

/**
 * Pictogrammes statistiques (viewBox 0 0 64 40) : chaque forme montre ce que
 * fait la méthode. Tout est dessiné en `currentColor` pour suivre la famille.
 */
type Point = readonly [number, number];

const dots = (points: readonly Point[], radius = 2, opacity = 0.55) =>
  points.map(([x, y]) => <circle key={`${x}-${y}`} cx={x} cy={y} r={radius} fill="currentColor" opacity={opacity} />);

const LINE = { fill: 'none', stroke: 'currentColor', strokeWidth: 2.2, strokeLinecap: 'round', strokeLinejoin: 'round' } as const;
const THIN = { ...LINE, strokeWidth: 1.6 } as const;

export type GlyphName =
  | 'histogram' | 'bars' | 'linear' | 'monotone' | 'overlap' | 'boxplots' | 'heatmap' | 'stationary'
  | 'didLines' | 'powerCurve' | 'equivalence' | 'regression' | 'classes' | 'survival' | 'panel'
  | 'quantile' | 'biplot' | 'factorMap' | 'transform' | 'chart' | 'code' | 'forecast' | 'tornado'
  | 'shield' | 'scaling' | 'shap' | 'insight' | 'report' | 'counts' | 'sparkle'
  | 'pie' | 'area' | 'violin' | 'radar' | 'bubbles' | 'stacked';

export const GLYPH_SHAPES: Record<GlyphName, () => ReactElement> = {
  histogram: () => (
    <>
      {[8, 14, 22, 30, 24, 15, 9].map((h, i) => (
        <rect key={i} x={6 + i * 7.4} y={36 - h} width={6} height={h} rx={1} fill="currentColor" opacity={0.25} />
      ))}
      <path d="M4 36 C18 36 22 6 32 6 S46 36 60 36" {...LINE} />
    </>
  ),
  bars: () => (
    <>{[42, 30, 22, 12].map((w, i) => <rect key={i} x={6} y={5 + i * 8.5} width={w} height={6} rx={1.5} fill="currentColor" opacity={1 - i * 0.2} />)}</>
  ),
  linear: () => (
    <>
      {dots([[8, 32], [14, 28], [18, 30], [24, 22], [30, 20], [34, 16], [40, 15], [46, 10], [52, 9], [56, 6], [20, 25], [44, 13]])}
      <line x1={5} y1={34} x2={59} y2={5} {...LINE} />
    </>
  ),
  monotone: () => (
    <>
      {dots([[8, 34], [14, 31], [20, 27], [26, 20], [32, 15], [38, 12], [44, 10], [50, 9], [56, 8]])}
      <path d="M5 35 C20 32 26 12 59 7" {...LINE} />
    </>
  ),
  overlap: () => (
    <>
      <circle cx={24} cy={20} r={13} fill="currentColor" opacity={0.22} stroke="currentColor" strokeWidth={1.5} />
      <circle cx={40} cy={20} r={13} fill="currentColor" opacity={0.22} stroke="currentColor" strokeWidth={1.5} />
    </>
  ),
  boxplots: () => (
    <>
      <line x1={20} y1={4} x2={20} y2={36} {...THIN} />
      <rect x={12} y={12} width={16} height={16} rx={2} fill="currentColor" fillOpacity={0.25} stroke="currentColor" strokeWidth={1.5} />
      <line x1={12} y1={19} x2={28} y2={19} {...LINE} />
      <line x1={44} y1={2} x2={44} y2={28} {...THIN} />
      <rect x={36} y={6} width={16} height={14} rx={2} fill="currentColor" fillOpacity={0.55} stroke="currentColor" strokeWidth={1.5} />
      <line x1={36} y1={12} x2={52} y2={12} {...LINE} />
    </>
  ),
  heatmap: () => (
    <>
      {[0.9, 0.3, 0.15, 0.5, 0.2, 0.7, 0.35, 0.1, 0.45, 0.15, 0.8, 0.3].map((opacity, i) => (
        <rect key={i} x={8 + (i % 4) * 12.5} y={4 + Math.floor(i / 4) * 11} width={11} height={10} rx={1.5} fill="currentColor" opacity={opacity} />
      ))}
    </>
  ),
  stationary: () => (
    <>
      <line x1={4} y1={20} x2={60} y2={20} stroke="currentColor" strokeDasharray="3 3" opacity={0.6} />
      <path d="M4 20 L9 12 L14 26 L19 15 L24 24 L29 11 L34 27 L39 16 L44 23 L49 13 L54 25 L60 18" {...LINE} strokeWidth={2} />
    </>
  ),
  didLines: () => (
    <>
      <path d="M4 30 L30 26 L60 22" {...LINE} opacity={0.45} />
      <path d="M4 26 L30 22 L60 6" {...LINE} />
      <line x1={30} y1={2} x2={30} y2={38} stroke="currentColor" strokeDasharray="2 3" opacity={0.6} />
    </>
  ),
  powerCurve: () => (
    <>
      <path d="M4 34 C24 34 28 6 60 6" {...LINE} />
      <line x1={4} y1={11} x2={60} y2={11} stroke="currentColor" strokeDasharray="3 3" opacity={0.5} />
      <circle cx={36} cy={11} r={3} fill="currentColor" />
    </>
  ),
  equivalence: () => (
    <>
      <line x1={14} y1={6} x2={14} y2={34} stroke="currentColor" strokeDasharray="3 3" />
      <line x1={50} y1={6} x2={50} y2={34} stroke="currentColor" strokeDasharray="3 3" />
      <path d="M22 15 V25 M22 20 H42 M42 15 V25" {...LINE} />
      <circle cx={32} cy={20} r={3.5} fill="currentColor" />
    </>
  ),
  regression: () => (
    <>
      {dots([[8, 30], [14, 31], [18, 25], [24, 26], [30, 19], [36, 20], [42, 13], [48, 14], [54, 8]], 2, 0.5)}
      <path d="M4 36 L60 4 L60 12 L4 40 Z" fill="currentColor" opacity={0.12} />
      <line x1={4} y1={34} x2={60} y2={6} {...LINE} />
    </>
  ),
  classes: () => (
    <>
      {dots([[10, 10], [16, 14], [12, 20], [20, 8], [18, 22]], 2.6, 1)}
      {([[44, 26], [50, 30], [46, 20], [54, 24], [40, 32]] as const).map(([x, y]) => (
        <rect key={`${x}-${y}`} x={x - 2.4} y={y - 2.4} width={4.8} height={4.8} fill="none" stroke="currentColor" strokeWidth={1.6} />
      ))}
      <path d="M24 38 C30 24 34 16 42 2" {...THIN} strokeDasharray="3 2" />
    </>
  ),
  survival: () => (
    <>
      <path d="M4 4 H14 V9 H22 V15 H30 V19 H38 V26 H48 V30 H60" {...LINE} />
      <path d="M4 4 H16 V12 H26 V20 H36 V28 H46 V34 H60" {...THIN} opacity={0.45} />
    </>
  ),
  panel: () => (
    <>{[8, 16, 24, 32].map((y, i) => <path key={y} d={`M4 ${y} L20 ${y - 3} L36 ${y - 1} L60 ${y - 6}`} {...THIN} opacity={0.35 + i * 0.2} />)}</>
  ),
  quantile: () => (
    <>
      {dots([[8, 30], [14, 26], [20, 28], [26, 20], [32, 24], [38, 14], [44, 20], [50, 10], [56, 16]], 1.8, 0.45)}
      <line x1={4} y1={38} x2={60} y2={22} {...THIN} opacity={0.5} />
      <line x1={4} y1={32} x2={60} y2={12} {...LINE} />
      <line x1={4} y1={26} x2={60} y2={2} {...THIN} opacity={0.5} />
    </>
  ),
  biplot: () => (
    <>
      <circle cx={32} cy={20} r={17} fill="none" stroke="currentColor" opacity={0.35} />
      <path d="M32 20 L47 9 M32 20 L45 30" {...LINE} strokeWidth={2} />
      <path d="M32 20 L18 8 M32 20 L20 31" {...LINE} strokeWidth={2} opacity={0.55} />
    </>
  ),
  factorMap: () => (
    <>
      <path d="M4 20 H60 M32 2 V38" stroke="currentColor" opacity={0.3} />
      {dots([[14, 10], [22, 30], [44, 12], [50, 28], [38, 24]], 3, 1)}
      {([[18, 14], [46, 30], [40, 8]] as const).map(([x, y]) => (
        <path key={`${x}-${y}`} d={`M${x} ${y - 3.5} L${x + 3.5} ${y + 3} L${x - 3.5} ${y + 3} Z`} fill="currentColor" opacity={0.5} />
      ))}
    </>
  ),
  transform: () => (
    <>
      <path d="M4 36 C10 36 14 34 18 28 C22 20 24 8 26 4" {...THIN} opacity={0.45} />
      <path d="M34 22 l6 -4 l-6 -4" {...THIN} />
      <path d="M42 34 C48 20 54 12 60 8" {...LINE} />
    </>
  ),
  chart: () => (
    <>
      {[14, 24, 18, 30].map((h, i) => <rect key={i} x={6 + i * 13} y={36 - h} width={9} height={h} rx={1.5} fill="currentColor" opacity={0.3} />)}
      <path d="M10 22 L23 12 L36 18 L49 6" {...LINE} />
    </>
  ),
  code: () => (
    <>
      <path d="M22 8 L10 20 L22 32 M42 8 L54 20 L42 32" {...LINE} strokeWidth={2.4} />
      <line x1={36} y1={6} x2={28} y2={34} {...LINE} strokeWidth={2} opacity={0.55} />
    </>
  ),
  forecast: () => (
    <>
      <path d="M40 16 L60 0 L60 14 Z" fill="currentColor" opacity={0.12} />
      <path d="M4 28 L10 24 L16 27 L22 18 L28 21 L34 13 L40 16" {...LINE} />
      <path d="M40 16 L46 10 L52 13 L60 6" {...LINE} strokeWidth={2} strokeDasharray="3 2" />
    </>
  ),
  tornado: () => (
    <>
      {[40, 32, 22, 14].map((w, i) => <rect key={w} x={32 - w / 2} y={5 + i * 8.5} width={w} height={6} rx={1.5} fill="currentColor" opacity={0.9 - i * 0.15} />)}
      <line x1={32} y1={2} x2={32} y2={38} stroke="currentColor" />
    </>
  ),
  shield: () => (
    <>
      <path d="M32 4 L50 10 V20 C50 30 42 36 32 38 C22 36 14 30 14 20 V10 Z" fill="currentColor" fillOpacity={0.16} stroke="currentColor" strokeWidth={2} />
      <path d="M24 21 L30 27 L41 15" {...LINE} strokeWidth={2.4} />
    </>
  ),
  scaling: () => (
    <>
      {dots([[10, 30], [18, 12], [26, 24], [34, 6], [42, 20], [50, 34]], 2.4, 0.3)}
      <path d="M8 20 H56" stroke="currentColor" strokeDasharray="3 3" />
      {dots([[10, 22], [18, 18], [26, 21], [34, 16], [42, 20], [50, 24]], 2.6, 1)}
    </>
  ),
  shap: () => (
    <>
      {([[18, -1], [12, -1], [26, 1], [8, 1], [16, -1]] as const).map(([w, side], i) => (
        <rect key={i} x={side < 0 ? 32 - w : 32} y={4 + i * 7} width={w} height={5} rx={1.5} fill="currentColor" opacity={side < 0 ? 0.45 : 1} />
      ))}
      <line x1={32} y1={2} x2={32} y2={38} stroke="currentColor" />
    </>
  ),
  insight: () => (
    <>
      <rect x={12} y={6} width={40} height={28} rx={3} fill="currentColor" fillOpacity={0.12} stroke="currentColor" strokeWidth={1.6} />
      {[12, 18, 24].map((y, i) => <line key={y} x1={18} y1={y} x2={46 - i * 8} y2={y} {...LINE} strokeWidth={2} opacity={i === 0 ? 1 : 0.5} />)}
      <circle cx={46} cy={28} r={3} fill="currentColor" />
    </>
  ),
  report: () => (
    <>
      <path d="M20 3 H38 L46 11 V37 H20 Z" fill="currentColor" fillOpacity={0.12} stroke="currentColor" strokeWidth={1.6} />
      <path d="M38 3 V11 H46" {...THIN} />
      {[17, 22, 27].map(y => <line key={y} x1={25} y1={y} x2={41} y2={y} stroke="currentColor" strokeWidth={1.8} opacity={0.7} />)}
      <rect x={25} y={30} width={10} height={4} fill="currentColor" />
    </>
  ),
  counts: () => (
    <>{[30, 22, 14, 9, 5, 3].map((h, i) => <rect key={i} x={8 + i * 8.5} y={36 - h} width={6} height={h} rx={1} fill="currentColor" opacity={1 - i * 0.1} />)}</>
  ),
  sparkle: () => (
    <>
      <path d="M32 4 L35 15 L46 18 L35 21 L32 32 L29 21 L18 18 L29 15 Z" fill="currentColor" />
      <path d="M50 26 L51.5 30.5 L56 32 L51.5 33.5 L50 38 L48.5 33.5 L44 32 L48.5 30.5 Z" fill="currentColor" opacity={0.6} />
    </>
  ),
  pie: () => (
    <>
      <circle cx={32} cy={20} r={16} fill="currentColor" opacity={0.25} />
      <path d="M32 20 L32 4 A16 16 0 0 1 46.5 26.8 Z" fill="currentColor" />
      <path d="M32 20 L46.5 26.8 A16 16 0 0 1 22 32.5 Z" fill="currentColor" opacity={0.6} />
    </>
  ),
  area: () => (
    <>
      <path d="M4 36 L4 26 L14 20 L24 24 L34 12 L44 16 L54 8 L60 10 L60 36 Z" fill="currentColor" opacity={0.25} />
      <path d="M4 26 L14 20 L24 24 L34 12 L44 16 L54 8 L60 10" {...LINE} strokeWidth={2} />
    </>
  ),
  violin: () => (
    <>
      {[18, 46].map((cx, i) => (
        <path key={cx} d={`M${cx} 3 C${cx + 4} 10 ${cx + 11} 16 ${cx + 9} 22 C${cx + 7} 28 ${cx + 3} 32 ${cx} 37 C${cx - 3} 32 ${cx - 7} 28 ${cx - 9} 22 C${cx - 11} 16 ${cx - 4} 10 ${cx} 3 Z`} fill="currentColor" opacity={i ? 0.45 : 0.8} />
      ))}
    </>
  ),
  radar: () => (
    <>
      <path d="M32 3 L48 14 L42 34 L22 34 L16 14 Z" {...THIN} opacity={0.4} />
      <path d="M32 9 L44 16 L38 29 L26 30 L22 16 Z" fill="currentColor" opacity={0.35} stroke="currentColor" strokeWidth={1.6} />
    </>
  ),
  bubbles: () => (
    <>{([[14, 26, 7, 0.5], [28, 14, 9, 0.8], [44, 24, 6, 0.6], [52, 10, 4, 0.9], [36, 32, 4, 0.4]] as const).map(([x, y, r, o]) => <circle key={`${x}-${y}`} cx={x} cy={y} r={r} fill="currentColor" opacity={o} />)}</>
  ),
  stacked: () => (
    <>
      {([[8, 22, 10], [20, 14, 14], [32, 18, 12], [44, 8, 16]] as const).map(([x, top, mid]) => (
        <g key={x}>
          <rect x={x} y={top} width={9} height={mid} rx={1} fill="currentColor" />
          <rect x={x} y={top + mid} width={9} height={36 - top - mid} rx={1} fill="currentColor" opacity={0.4} />
        </g>
      ))}
    </>
  ),
};
