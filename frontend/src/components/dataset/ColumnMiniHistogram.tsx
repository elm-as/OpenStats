import { useMemo } from 'react';
import type { ColumnProfile } from '../../types';

interface Props {
  profile?: ColumnProfile;
  values: unknown[];
  highlighted?: boolean;
  height?: number;
}

const NUMERIC_BINS = 10;
const CATEGORICAL_BINS = 8;

function normalizeCounts(counts: number[]): number[] {
  const max = Math.max(...counts, 0);
  if (max <= 0) return counts.map(() => 0);
  return counts.map(c => c / max);
}

function buildCategoricalBars(topValues: unknown): number[] | null {
  if (!topValues || typeof topValues !== 'object') return null;
  const entries = Object.values(topValues as Record<string, unknown>)
    .map(Number)
    .filter(n => Number.isFinite(n) && n >= 0)
    .sort((a, b) => b - a)
    .slice(0, CATEGORICAL_BINS);
  if (entries.length === 0) return null;
  return normalizeCounts(entries);
}

function buildNumericBars(values: unknown[]): number[] | null {
  const nums: number[] = [];
  for (const raw of values) {
    const num = typeof raw === 'number' ? raw : Number(raw);
    if (raw !== null && raw !== undefined && raw !== '' && Number.isFinite(num)) {
      nums.push(num);
    }
  }
  if (nums.length < 2) return null;

  const min = Math.min(...nums);
  const max = Math.max(...nums);
  if (min === max) {
    return Array.from({ length: NUMERIC_BINS }, (_, idx) => (idx === 4 || idx === 5 ? 1 : 0));
  }

  const bins = new Array<number>(NUMERIC_BINS).fill(0);
  const span = max - min;
  for (const val of nums) {
    const ratio = (val - min) / span;
    const idx = Math.min(NUMERIC_BINS - 1, Math.floor(ratio * NUMERIC_BINS));
    bins[idx] += 1;
  }
  return normalizeCounts(bins);
}

function buildTemporalBars(values: unknown[]): number[] | null {
  const stamps: number[] = [];
  for (const raw of values) {
    if (typeof raw !== 'string' && typeof raw !== 'number') continue;
    const parsed = typeof raw === 'number' ? raw : Date.parse(raw);
    if (Number.isFinite(parsed)) stamps.push(parsed);
  }
  if (stamps.length < 2) return null;
  return buildNumericBars(stamps);
}

function buildFallbackBars(profile?: ColumnProfile): number[] {
  const stats = profile?.stats;
  if (!stats) return [];
  const p5 = Number(stats.p5);
  const p25 = Number(stats.p25);
  const med = Number(stats.median);
  const p75 = Number(stats.p75);
  const p95 = Number(stats.p95);
  if ([p5, p25, med, p75, p95].every(Number.isFinite) && p95 > p5) {
    const spread = p95 - p5;
    const center = (med - p5) / spread;
    const iqr = Math.max(0.12, (p75 - p25) / spread);
    return Array.from({ length: NUMERIC_BINS }, (_, i) => {
      const pos = (i + 0.5) / NUMERIC_BINS;
      const dist = (pos - center) / iqr;
      return Math.max(0.14, Math.exp(-dist * dist * 0.9));
    });
  }
  const min = Number(stats.min);
  const max = Number(stats.max);
  if (Number.isFinite(min) && Number.isFinite(max) && max > min) {
    const mean = Number(stats.mean);
    const center = Number.isFinite(mean) ? Math.max(0, Math.min(1, (mean - min) / (max - min))) : 0.5;
    return Array.from({ length: NUMERIC_BINS }, (_, i) => {
      const pos = (i + 0.5) / NUMERIC_BINS;
      const dist = Math.abs(pos - center);
      return Math.max(0.15, Math.exp(-dist * dist * 6));
    });
  }
  const card = Number(profile?.cardinalite ?? 0);
  if (card > 0) {
    return Array.from({ length: 6 }, (_, i) => Math.max(0.2, 1 - i * 0.14));
  }
  return [];
}

/** Variable 0/1 : deux barres (part de 0, part de 1) tirées de la moyenne, pas une courbe en cloche. */
function buildBinaryBars(profile?: ColumnProfile): number[] | null {
  const mean = Number(profile?.stats?.mean);
  if (!Number.isFinite(mean) || mean < 0 || mean > 1) return null;
  return normalizeCounts([1 - mean, mean]);
}

function computeHistogramBars(profile: ColumnProfile | undefined, values: unknown[]): number[] {
  const statType = profile?.type_statistique;

  if (statType === 'catégoriel_nominal' || statType === 'binaire') {
    const fromProfile = buildCategoricalBars(profile?.stats?.top_values);
    if (fromProfile) return fromProfile;
  }

  if (statType === 'binaire') {
    const binary = buildBinaryBars(profile);
    if (binary) return binary;
  }

  if (statType === 'temporel') {
    const fromDates = buildTemporalBars(values);
    if (fromDates) return fromDates;
  }

  const numericBars = buildNumericBars(values);
  if (numericBars) return numericBars;

  const categoricalFallback = buildCategoricalBars(profile?.stats?.top_values);
  if (categoricalFallback) return categoricalFallback;

  return buildFallbackBars(profile);
}

/**
 * Mini-histogramme SVG placé dans l'en-tête de chaque colonne du tableur.
 * Affiche la forme de distribution et une fine ligne d'avertissement si des NA existent.
 */
export default function ColumnMiniHistogram({
  profile,
  values,
  highlighted = false,
  height = 18,
}: Props) {
  const bars = useMemo(() => computeHistogramBars(profile, values), [profile, values]);
  const nullRate = Math.max(0, Math.min(1, profile?.taux_nullite ?? 0));

  if (bars.length === 0 && nullRate === 0) {
    return <div style={{ height }} aria-hidden="true" />;
  }

  const slotWidth = 100 / Math.max(bars.length, 1);
  const barWidth = Math.max(4, slotWidth - 2.2);
  const barColor = highlighted ? 'var(--ui-accent)' : 'var(--ui-text-faint)';

  return (
    <div className="w-full flex flex-col gap-[2px]" aria-hidden="true">
      <svg
        viewBox={`0 0 100 ${height}`}
        preserveAspectRatio="none"
        className="w-full block"
        style={{ height }}
      >
        {bars.map((norm, index) => {
          const h = norm > 0 ? Math.max(2, norm * (height - 1)) : 0;
          const x = index * slotWidth + (slotWidth - barWidth) / 2;
          return (
            <rect
              key={index}
              x={x}
              y={height - h}
              width={barWidth}
              height={h}
              rx={0.8}
              fill={barColor}
              opacity={highlighted ? 0.92 : 0.62}
            />
          );
        })}
      </svg>

      {nullRate > 0 && (
        <div
          className="w-full overflow-hidden rounded-full"
          style={{ height: 2, background: 'var(--ui-border)' }}
        >
          <div
            style={{
              width: `${Math.max(4, Math.round(nullRate * 100))}%`,
              height: '100%',
              background: 'var(--ui-warning)',
            }}
          />
        </div>
      )}
    </div>
  );
}
