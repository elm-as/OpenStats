interface Props {
  columns?: number;
  rows?: number;
}

/**
 * Squelette structuré de l'écran Données reproduisant l'en-tête typé
 * avec mini-histogrammes et la cadence des lignes tableur (~32 px).
 */
export default function SpreadsheetSkeleton({ columns = 7, rows = 14 }: Props) {
  const colIndices = Array.from({ length: columns }, (_, i) => i);
  const rowIndices = Array.from({ length: rows }, (_, i) => i);

  return (
    <div
      className="flex-1 min-h-0 flex flex-col overflow-hidden"
      role="status"
      aria-label="Chargement du jeu de données"
    >
      <div
        className="flex items-stretch shrink-0"
        style={{
          background: 'var(--ui-bg-panel)',
          borderBottom: '1px solid var(--ui-border-strong)',
        }}
      >
        <div
          className="shrink-0 flex items-center justify-end pr-2.5"
          style={{
            width: 48,
            background: 'var(--ui-bg-sunken)',
            borderRight: '1px solid var(--ui-border)',
          }}
        >
          <div className="ui-skeleton h-3 w-4" />
        </div>

        <div className="flex-1 grid" style={{ gridTemplateColumns: `repeat(${columns}, minmax(140px, 1fr))` }}>
          {colIndices.map(idx => (
            <div
              key={idx}
              className="px-2.5 py-2 flex flex-col gap-1.5"
              style={{ borderRight: '1px solid var(--ui-border)' }}
            >
              <div className="flex items-center gap-1.5">
                <div className="ui-skeleton h-3 w-3 shrink-0" />
                <div className="ui-skeleton h-3 flex-1 max-w-[92px]" />
              </div>
              <div className="ui-skeleton h-[18px] w-full" />
            </div>
          ))}
        </div>
      </div>

      <div className="flex-1 overflow-hidden">
        {rowIndices.map(r => (
          <div
            key={r}
            className="flex items-center"
            style={{
              height: 'var(--ui-row-h)',
              borderBottom: '1px solid var(--ui-border)',
            }}
          >
            <div
              className="shrink-0 h-full flex items-center justify-end pr-2.5"
              style={{
                width: 48,
                background: 'var(--ui-bg-sunken)',
                borderRight: '1px solid var(--ui-border)',
              }}
            >
              <div className="ui-skeleton h-2.5 w-5" />
            </div>
            <div
              className="flex-1 grid"
              style={{ gridTemplateColumns: `repeat(${columns}, minmax(140px, 1fr))` }}
            >
              {colIndices.map(c => (
                <div
                  key={c}
                  className="px-2.5 flex items-center"
                  style={{ borderRight: '1px solid var(--ui-border)', height: 'var(--ui-row-h)' }}
                >
                  <div
                    className="ui-skeleton h-3"
                    style={{ width: `${46 + ((r * 17 + c * 29) % 42)}%` }}
                  />
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
      <span className="sr-only">Chargement des observations…</span>
    </div>
  );
}
