import { X } from 'lucide-react';
import type { ColumnProfile } from '../../types';
import ColumnMiniHistogram from './ColumnMiniHistogram';
import VariableTypeGlyph, { getVariableTypeMeta } from './VariableTypeGlyph';

interface Props {
  column: ColumnProfile;
  sampleValues: unknown[];
  onClose: () => void;
}

function formatMetric(value: unknown): string {
  const num = Number(value);
  if (!Number.isFinite(num)) return '—';
  if (Math.abs(num) >= 1000) return num.toLocaleString('fr-FR', { maximumFractionDigits: 1 });
  return num.toLocaleString('fr-FR', { maximumFractionDigits: 3 });
}

interface StatRow {
  label: string;
  value: string;
}

function buildStatRows(column: ColumnProfile): StatRow[] {
  const stats = column.stats ?? {};
  const isNumeric = column.type_statistique === 'continu' || column.type_statistique === 'discret';
  const missingCount = Number(stats.null_count ?? 0);
  const missingPct = Math.round((column.taux_nullite ?? 0) * 1000) / 10;

  if (isNumeric) {
    return [
      { label: 'Moyenne', value: formatMetric(stats.mean) },
      { label: 'Médiane', value: formatMetric(stats.median) },
      { label: 'Écart-type', value: formatMetric(stats.std) },
      { label: 'Min – Max', value: `${formatMetric(stats.min)} – ${formatMetric(stats.max)}` },
      { label: 'Manquantes', value: `${missingCount.toLocaleString('fr-FR')} (${missingPct} %)` },
    ];
  }

  const rows: StatRow[] = [
    { label: 'Cardinalité', value: column.cardinalite.toLocaleString('fr-FR') },
    { label: 'Manquantes', value: `${missingCount.toLocaleString('fr-FR')} (${missingPct} %)` },
  ];

  const topValues = stats.top_values as Record<string, number> | undefined;
  if (topValues && typeof topValues === 'object') {
    const sorted = Object.entries(topValues)
      .sort((a, b) => Number(b[1]) - Number(a[1]))
      .slice(0, 3);
    for (const [modality, count] of sorted) {
      rows.push({
        label: modality || '(vide)',
        value: Number(count).toLocaleString('fr-FR'),
      });
    }
  }
  return rows;
}

/**
 * Fiche de synthèse rapide affichée dans le panneau latéral dès qu'une colonne est sélectionnée.
 * Consomme uniquement les statistiques déjà calculées dans `ColumnProfile`.
 */
export default function ColumnQuickSummary({ column, sampleValues, onClose }: Props) {
  const meta = getVariableTypeMeta(column.type_statistique);
  const rows = buildStatRows(column);

  return (
    <div
      className="shrink-0 p-3 flex flex-col gap-2.5"
      style={{
        background: 'var(--ui-bg-panel)',
        borderTop: '1px solid var(--ui-border-strong)',
      }}
    >
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0 flex items-center gap-1.5">
          <VariableTypeGlyph statType={column.type_statistique} size={13} />
          <span
            className="ui-mono truncate font-semibold"
            style={{ fontSize: 'var(--ui-fs-sm)', color: 'var(--ui-text)' }}
            title={column.nom_brut}
          >
            {column.nom_brut}
          </span>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="ui-btn ui-btn-ghost ui-focusable shrink-0"
          style={{ width: 22, height: 22, padding: 0 }}
          title="Fermer la fiche"
          aria-label="Fermer la fiche de variable"
        >
          <X className="w-3.5 h-3.5" />
        </button>
      </div>

      <div className="flex items-center justify-between gap-2" style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-muted)' }}>
        <span>{meta.shortLabel}</span>
        {column.unite_mesure && <span className="ui-mono">{column.unite_mesure}</span>}
      </div>

      <ColumnMiniHistogram profile={column} values={sampleValues} highlighted height={28} />

      <dl className="flex flex-col gap-1">
        {rows.map(item => (
          <div key={item.label} className="flex items-center justify-between gap-2" style={{ fontSize: 'var(--ui-fs-xs)' }}>
            <dt className="truncate" style={{ color: 'var(--ui-text-muted)' }} title={item.label}>
              {item.label}
            </dt>
            <dd className="ui-mono ui-num shrink-0" style={{ color: 'var(--ui-text)' }}>
              {item.value}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
