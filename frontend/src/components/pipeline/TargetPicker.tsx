import { StatGlyph } from '../viz/StatGlyph';

interface Props {
  profile: {
    temporal_cols?: string[];
    numeric_cols?: string[];
    binary_cols?: string[];
    discrete_cols?: string[];
  };
  columns: string[];
  selectedTarget: string | null;
  onSelectTarget: (column: string | null) => void;
}

type ColumnKind = 'temporal' | 'binary' | 'continuous' | 'discrete' | 'categorical';

const KIND_META: Record<ColumnKind, { label: string; color: string }> = {
  continuous: { label: 'continue', color: 'var(--ui-type-continuous)' },
  discrete: { label: 'discrète', color: 'var(--ui-type-discrete)' },
  categorical: { label: 'catégorielle', color: 'var(--ui-type-categorical)' },
  binary: { label: 'binaire', color: 'var(--ui-type-binary)' },
  temporal: { label: 'temporelle', color: 'var(--ui-type-temporal)' },
};

/** Choix de la variable à expliquer : puces colorées par type, ou exploration sans cible. */
export function TargetPicker({ profile, columns, selectedTarget, onSelectTarget }: Props) {
  const kindOf = (column: string): ColumnKind => {
    if (profile.temporal_cols?.includes(column)) return 'temporal';
    if (profile.binary_cols?.includes(column)) return 'binary';
    if (profile.numeric_cols?.includes(column)) return 'continuous';
    if (profile.discrete_cols?.includes(column)) return 'discrete';
    return 'categorical';
  };
  const presentKinds = new Set(columns.map(kindOf));

  return (
    <div className="os-target">
      <button
        type="button"
        className="os-target-free ui-focusable"
        aria-pressed={selectedTarget === null}
        onClick={() => onSelectTarget(null)}
      >
        <StatGlyph name="factorMap" className="os-target-free-glyph" />
        <strong>Sans cible</strong>
        <span>Exploration libre du jeu</span>
      </button>

      <div>
        <div className="os-target-chips" role="group" aria-label="Variable à expliquer">
          {columns.map(column => {
            const kind = kindOf(column);
            return (
              <button
                key={column}
                type="button"
                className="os-target-chip ui-focusable"
                aria-pressed={selectedTarget === column}
                onClick={() => onSelectTarget(column)}
                title={`${column} — variable ${KIND_META[kind].label}`}
              >
                <span className="os-target-swatch" style={{ background: KIND_META[kind].color }} aria-hidden="true" />
                {column}
              </button>
            );
          })}
        </div>
        <ul className="os-target-legend" aria-label="Légende des types">
          {(Object.keys(KIND_META) as ColumnKind[]).filter(kind => presentKinds.has(kind)).map(kind => (
            <li key={kind}>
              <span className="os-target-swatch" style={{ background: KIND_META[kind].color }} aria-hidden="true" />
              {KIND_META[kind].label}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
