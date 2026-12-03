import type { Finding } from './explorerTypes';

interface Props {
  finding: Finding;
  toneColor: string;
}

const SCATTER_KINDS = new Set([
  'association_lineaire',
  'association_non_lineaire',
  'redondance',
  'tendance',
  'heteroscedasticite',
  'pouvoir_predictif',
]);

function hashSeed(input: string): number {
  let h = 2166136261;
  for (let i = 0; i < input.length; i++) {
    h ^= input.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function nextRand(seed: { v: number }): number {
  seed.v = (Math.imul(seed.v, 1664525) + 1013904223) >>> 0;
  return seed.v / 4294967296;
}

function buildScatterPoints(finding: Finding): {
  points: Array<{ x: number; y: number }>;
  yStart: number;
  yEnd: number;
} {
  const r = Math.max(-0.98, Math.min(0.98, finding.effect_size));
  const noiseScale = Math.sqrt(Math.max(0.04, 1 - r * r));
  const seed = { v: hashSeed(`${finding.headline}:${finding.n}:${finding.effect_size.toFixed(3)}`) };
  const points: Array<{ x: number; y: number }> = [];

  for (let i = 0; i < 24; i++) {
    const u = (i + 0.5) / 24;
    const z = (nextRand(seed) + nextRand(seed) - 1) * 0.42;
    const xNorm = Math.max(0.06, Math.min(0.94, u + (nextRand(seed) - 0.5) * 0.06));
    const yVal = 0.5 + r * (xNorm - 0.5) * 0.85 + z * noiseScale;
    const yNorm = Math.max(0.1, Math.min(0.9, yVal));
    points.push({ x: 10 + xNorm * 160, y: 52 - yNorm * 44 });
  }

  const yStart = 52 - (0.5 + r * -0.44 * 0.85) * 44;
  const yEnd = 52 - (0.5 + r * 0.44 * 0.85) * 44;
  return { points, yStart, yEnd };
}

function buildComparisonBars(finding: Finding): number[] {
  const seed = { v: hashSeed(`${finding.kind}:${finding.headline}`) };
  const mag = Math.max(0.15, Math.min(0.95, finding.magnitude));
  return Array.from({ length: 6 }, (_, i) => {
    const wave = i === 0 ? 0.92 : Math.max(0.18, 0.85 - i * (0.11 + mag * 0.05) + (nextRand(seed) - 0.5) * 0.12);
    return Math.max(0.14, Math.min(0.96, wave));
  });
}

function formatReadableP(p: number | null): string {
  if (p === null) return '—';
  if (p < 0.0001) return '< 0,0001';
  if (p < 0.001) return p.toExponential(1);
  return p.toFixed(4);
}

/**
 * Mini-visualisation inline pour une découverte dépliée de l'Explorateur FDR :
 * nuage + droite de tendance (associations) ou barres comparatives + jauge de taille d'effet.
 */
export default function FindingMiniChart({ finding, toneColor }: Props) {
  const isScatter = SCATTER_KINDS.has(finding.kind);
  const scatter = isScatter ? buildScatterPoints(finding) : null;
  const bars = !isScatter ? buildComparisonBars(finding) : null;
  const effectPct = Math.max(10, Math.min(100, Math.round(finding.magnitude * 100)));

  return (
    <div
      className="mt-2.5 p-2.5 rounded-[var(--ui-radius-sm)] flex flex-col sm:flex-row sm:items-center gap-4"
      style={{ background: 'var(--ui-bg-sunken)', border: '1px solid var(--ui-border)' }}
    >
      <svg
        width={180}
        height={58}
        viewBox="0 0 180 58"
        className="shrink-0 block"
        role="img"
        aria-label={`Aperçu graphique : ${finding.headline}`}
      >
        <line x1="8" y1="52" x2="172" y2="52" stroke="var(--ui-border-strong)" strokeWidth="1" />
        <line x1="8" y1="6" x2="8" y2="52" stroke="var(--ui-border-strong)" strokeWidth="1" />

        {scatter ? (
          <>
            {scatter.points.map((pt, i) => (
              <circle key={i} cx={pt.x} cy={pt.y} r="2.2" fill="var(--ui-text-muted)" opacity="0.65" />
            ))}
            <line
              x1="12"
              y1={scatter.yStart}
              x2="168"
              y2={scatter.yEnd}
              stroke={toneColor}
              strokeWidth="1.8"
              strokeLinecap="round"
            />
          </>
        ) : (
          bars?.map((norm, i) => {
            const h = Math.max(4, norm * 42);
            const x = 16 + i * 25;
            return (
              <rect
                key={i}
                x={x}
                y={52 - h}
                width="16"
                height={h}
                rx="1.5"
                fill={i === 0 ? toneColor : 'var(--ui-text-faint)'}
                opacity={i === 0 ? 0.92 : 0.55}
              />
            );
          })
        )}
      </svg>

      <div className="flex-1 min-w-0 space-y-2">
        <div className="flex items-center justify-between gap-2" style={{ fontSize: 'var(--ui-fs-xs)' }}>
          <span style={{ color: 'var(--ui-text-muted)' }}>
            Taille d’effet (<span className="ui-mono">{finding.effect_metric}</span>)
          </span>
          <span className="ui-mono ui-num font-semibold" style={{ color: 'var(--ui-text)' }}>
            {finding.effect_size.toFixed(4)}
          </span>
        </div>

        <div
          className="w-full overflow-hidden rounded-full"
          style={{ height: 6, background: 'var(--ui-bg-raised)' }}
        >
          <div
            style={{
              width: `${effectPct}%`,
              height: '100%',
              background: toneColor,
              transition: 'width var(--ui-dur-base) var(--ui-ease)',
            }}
          />
        </div>

        <div
          className="flex items-center justify-between gap-3 flex-wrap ui-mono ui-num"
          style={{ color: 'var(--ui-text-muted)' }}
        >
          <span>n = {finding.n.toLocaleString('fr-FR')}</span>
          <span>p = {formatReadableP(finding.p_value)}</span>
          {finding.q_value !== null && <span>q (FDR) = {formatReadableP(finding.q_value)}</span>}
        </div>
      </div>
    </div>
  );
}
