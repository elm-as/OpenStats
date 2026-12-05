import { TrendingUp } from 'lucide-react';
import { EmptyState } from './ResultAtoms';
import { CorrelationHeatmap } from '../viz';

interface CorrelationPairItem {
  label: string;
  r: number;
}

function extractTopPairs(matrix: Record<string, Record<string, number>>, cols: string[]): CorrelationPairItem[] {
  const pairs: CorrelationPairItem[] = [];
  for (let i = 0; i < cols.length; i += 1) {
    for (let j = i + 1; j < cols.length; j += 1) {
      const value = Number(matrix[cols[i]]?.[cols[j]]);
      if (!Number.isFinite(value)) continue;
      pairs.push({ label: `${cols[i]} × ${cols[j]}`, r: value });
    }
  }
  return pairs.sort((a, b) => Math.abs(b.r) - Math.abs(a.r)).slice(0, 8);
}

function TopCorrelationsChart({ pairs }: { pairs: CorrelationPairItem[] }) {
  if (pairs.length === 0) return null;
  const rowH = 22;
  const height = pairs.length * rowH + 18;
  const width = 520;
  const labelW = 220;
  const barAreaW = 220;
  const zeroX = labelW + barAreaW / 2;

  return (
    <section className="ui-panel overflow-hidden">
      <header className="ui-panel-header">
        <span style={{ color: 'var(--ui-text)' }}>Synthèse visuelle des plus fortes corrélations (r)</span>
        <span className="ui-mono ui-num text-xs ui-t-muted">Top {pairs.length}</span>
      </header>
      <div className="p-3 overflow-x-auto">
        <svg
          width={width}
          height={height}
          viewBox={`0 0 ${width} ${height}`}
          role="img"
          aria-label="Graphique des principales corrélations"
          className="block max-w-full"
        >
          <line x1={zeroX} y1={4} x2={zeroX} y2={height - 14} stroke="var(--ui-border-strong)" strokeWidth={1} />
          {pairs.map((pair, idx) => {
            const y = idx * rowH + 6;
            const mag = Math.min(1, Math.abs(pair.r)) * (barAreaW / 2 - 4);
            const barX = pair.r >= 0 ? zeroX : zeroX - mag;
            const color = pair.r >= 0 ? 'var(--ui-accent)' : 'var(--ui-danger)';
            const shortLabel = pair.label.length > 30 ? `${pair.label.slice(0, 29)}…` : pair.label;
            return (
              <g key={pair.label}>
                <text
                  x={labelW - 8}
                  y={y + 11}
                  textAnchor="end"
                  fill="var(--ui-text-secondary)"
                  fontSize="11"
                  fontFamily="var(--ui-font-mono)"
                >
                  {shortLabel}
                </text>
                <rect x={barX} y={y + 2} width={Math.max(2, mag)} height={11} rx={2} fill={color} fillOpacity={0.85} />
                <text
                  x={labelW + barAreaW + 10}
                  y={y + 11}
                  fill="var(--ui-text)"
                  fontSize="11"
                  fontFamily="var(--ui-font-mono)"
                >
                  {pair.r >= 0 ? `+${pair.r.toFixed(2)}` : pair.r.toFixed(2)}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
    </section>
  );
}

export function CorrelationsTab({ result }: { result?: any }) {
  if (!result) return <EmptyState message="Pas de résultats de corrélation disponibles" />;

  const matrix = result.matrix || result.correlations || {};
  const cols = Object.keys(matrix);
  const topPairs = extractTopPairs(matrix, cols);

  return (
    <div className="space-y-3">
      <section className="ui-panel overflow-hidden">
        <header className="ui-panel-header">
          <span className="flex items-center gap-1.5" style={{ color: 'var(--ui-text)' }}>
            <TrendingUp className="w-3.5 h-3.5" style={{ color: 'var(--ui-accent)' }} />
            Matrice de corrélation
          </span>
          <span className="ui-num text-xs ui-t-muted">{cols.length} var.</span>
        </header>

        {cols.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="ui-table w-full text-xs">
              <thead>
                <tr>
                  <th className="text-left">Variable</th>
                  {cols.map(c => (
                    <th key={c} className="ui-th-num" title={c}>{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {cols.map(row => (
                  <tr key={row}>
                    <td className="font-semibold" style={{ color: 'var(--ui-text)' }}>{row}</td>
                    {cols.map(col => {
                      const val = matrix[row]?.[col];
                      const v = val !== undefined ? Number(val) : null;
                      const abs = v !== null ? Math.abs(v) : 0;
                      const isDiag = row === col;

                      return (
                        <td
                          key={col}
                          className={`ui-td-num ${abs > 0.7 && !isDiag ? 'font-bold' : ''}`}
                          style={{
                            backgroundColor: isDiag || v === null
                              ? undefined
                              : v > 0
                                ? `rgba(249,115,22,${abs * 0.22})`
                                : `rgba(37,99,235,${abs * 0.22})`,
                            color: isDiag ? 'var(--ui-text-faint)' : undefined,
                          }}
                        >
                          {v !== null ? v.toFixed(2) : '—'}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState message="Aucune variable numérique pour la corrélation" />
        )}
      </section>

      {result.significant_pairs && result.significant_pairs.length > 0 && (
        <section className="ui-panel overflow-hidden">
          <header className="ui-panel-header">
            <span style={{ color: 'var(--ui-text)' }}>Corrélations significatives</span>
          </header>
          <div className="overflow-x-auto">
            <table className="ui-table w-full text-xs">
              <thead>
                <tr>
                  <th className="text-left">Variable A</th>
                  <th className="text-left">Variable B</th>
                  <th className="ui-th-num">r</th>
                  <th className="ui-th-num">p-value</th>
                  <th className="text-left">Intensité</th>
                </tr>
              </thead>
              <tbody>
                {result.significant_pairs.slice(0, 12).map((pair: any, i: number) => (
                  <tr key={i}>
                    <td className="ui-mono">{pair.var1}</td>
                    <td className="ui-mono">{pair.var2}</td>
                    <td className="ui-td-num font-bold" style={{ color: pair.coefficient > 0 ? 'var(--ui-div-pos)' : 'var(--ui-div-neg)' }}>
                      {pair.coefficient > 0 ? `+${pair.coefficient.toFixed(3)}` : pair.coefficient.toFixed(3)}
                    </td>
                    <td className="ui-td-num">
                      {pair.p_value !== undefined
                        ? pair.p_value < 0.0001
                          ? '< 0.0001'
                          : pair.p_value.toFixed(4)
                        : '—'}
                    </td>
                    <td className="ui-t-muted">{pair.strength}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {topPairs.length > 0 && <TopCorrelationsChart pairs={topPairs} />}

      {cols.length > 1 && (
        <div className="ui-panel p-3">
          <CorrelationHeatmap matrix={matrix} height={420} cluster={false} title="Matrice de corrélation (Heatmap)" />
        </div>
      )}
    </div>
  );
}
