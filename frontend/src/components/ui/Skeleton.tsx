export interface SkeletonProps {
  className?: string;
  width?: string | number;
  height?: string | number;
}

/** Espace réservé animé discret pendant le chargement des données. */
export function Skeleton({ className = '', width, height }: SkeletonProps) {
  return (
    <div
      aria-hidden="true"
      className={`ui-skeleton ${className}`}
      style={{
        width: typeof width === 'number' ? `${width}px` : width,
        height: typeof height === 'number' ? `${height}px` : height,
      }}
    />
  );
}

/** Bloc de lignes squelettes pour paragraphes ou diagnostics. */
export function SkeletonText({ lines = 3, className = '' }: { lines?: number; className?: string }) {
  return (
    <div className={`space-y-2 ${className}`} aria-hidden="true">
      {Array.from({ length: lines }).map((_, i) => (
        <Skeleton key={i} height={12} className={i === lines - 1 ? 'w-2/3' : 'w-full'} />
      ))}
    </div>
  );
}

/** Squelette de carte générique pour grilles et panneaux. */
export function SkeletonCard({ lines = 2, className = '' }: { lines?: number; className?: string }) {
  return (
    <div className={`ui-panel p-4 space-y-3 ${className}`} aria-hidden="true">
      <div className="flex items-center justify-between gap-2">
        <Skeleton width="55%" height={14} />
        <Skeleton width={48} height={12} />
      </div>
      <SkeletonText lines={lines} />
      <Skeleton width="100%" height={28} />
    </div>
  );
}

/** Squelette de tableau respectant la hauteur de ligne `--ui-row-h`. */
export function SkeletonTable({ rows = 5, columns = 4 }: { rows?: number; columns?: number }) {
  return (
    <div className="ui-panel overflow-hidden" aria-hidden="true">
      <div
        className="grid gap-3 px-3 items-center"
        style={{
          height: 'var(--ui-row-h)',
          background: 'var(--ui-bg-sunken)',
          borderBottom: '1px solid var(--ui-border-strong)',
          gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))`,
        }}
      >
        {Array.from({ length: columns }).map((_, c) => (
          <Skeleton key={c} height={10} width="70%" />
        ))}
      </div>
      {Array.from({ length: rows }).map((_, r) => (
        <div
          key={r}
          className="grid gap-3 px-3 items-center"
          style={{
            height: 'var(--ui-row-h)',
            borderBottom: r === rows - 1 ? 'none' : '1px solid var(--ui-border)',
            gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))`,
          }}
        >
          {Array.from({ length: columns }).map((_, c) => (
            <Skeleton key={c} height={10} width={c === 0 ? '85%' : '60%'} />
          ))}
        </div>
      ))}
    </div>
  );
}

/** Squelette de graphe avec en-tête simulé. */
export function SkeletonChart({ height = 320 }: { height?: number }) {
  return (
    <div className="ui-panel p-4" aria-hidden="true">
      <div className="flex items-center justify-between mb-3">
        <Skeleton width={140} height={14} />
        <Skeleton width={80} height={12} />
      </div>
      <Skeleton width="100%" height={height} />
    </div>
  );
}
