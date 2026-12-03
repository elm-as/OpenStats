import { Skeleton, SkeletonText } from '../ui';

export interface ExplorerSkeletonProps {
  variant?: 'page' | 'findings';
}

function FindingRowSkeleton() {
  return (
    <div className="ui-panel overflow-hidden" aria-hidden="true">
      <div className="flex items-center gap-2.5 px-3" style={{ minHeight: 38 }}>
        <Skeleton width={12} height={12} />
        <Skeleton width={18} height={12} />
        <Skeleton width={14} height={14} />
        <Skeleton width="52%" height={13} />
        <div className="flex-1" />
        <Skeleton width={76} height={12} className="hidden md:block" />
        <Skeleton width={54} height={12} />
      </div>
      <div style={{ height: 2, background: 'var(--ui-bg-raised)' }}>
        <Skeleton width="42%" height={2} />
      </div>
    </div>
  );
}

/**
 * Squelette de chargement pour l'écran Explorateur FDR (page complète ou liste de découvertes).
 */
export function ExplorerSkeleton({ variant = 'page' }: ExplorerSkeletonProps) {
  if (variant === 'findings') {
    return (
      <div className="flex flex-col" style={{ gap: 'var(--ui-gap-1)' }} aria-label="Chargement des découvertes">
        {Array.from({ length: 4 }).map((_, index) => (
          <FindingRowSkeleton key={index} />
        ))}
      </div>
    );
  }

  return (
    <div className="flex flex-col" style={{ gap: 'var(--ui-gap-3)' }} aria-label="Chargement de l'explorateur">
      <div
        className="ui-panel flex items-center flex-wrap"
        style={{ gap: 'var(--ui-gap-3)', padding: '0 var(--ui-pad-x)', minHeight: 46 }}
      >
        <Skeleton width={40} height={12} />
        <Skeleton width={180} height={28} />
        <Skeleton width={48} height={12} />
        <Skeleton width={210} height={28} />
        <div className="flex-1" />
        <Skeleton width={96} height={28} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-[minmax(0,1fr)_316px] items-start" style={{ gap: 'var(--ui-gap-3)' }}>
        <div className="flex flex-col min-w-0" style={{ gap: 'var(--ui-gap-2)' }}>
          <div className="ui-panel flex items-center justify-between gap-3 px-3 py-2.5">
            <Skeleton width="62%" height={14} />
            <Skeleton width={54} height={12} />
          </div>
          {Array.from({ length: 4 }).map((_, index) => (
            <FindingRowSkeleton key={index} />
          ))}
        </div>

        <aside className="flex flex-col" style={{ gap: 'var(--ui-gap-2)' }}>
          <section className="ui-panel overflow-hidden">
            <header className="ui-panel-header">
              <Skeleton width={92} height={12} />
              <Skeleton width={24} height={12} />
            </header>
            <div className="p-3 space-y-3">
              <SkeletonText lines={3} />
              <SkeletonText lines={2} />
            </div>
          </section>
          <section className="ui-panel overflow-hidden">
            <header className="ui-panel-header">
              <Skeleton width={128} height={12} />
              <Skeleton width={24} height={12} />
            </header>
            <div className="p-3 space-y-2.5">
              {Array.from({ length: 4 }).map((_, index) => (
                <div key={index} className="flex items-center gap-2">
                  <Skeleton width={88} height={12} />
                  <Skeleton className="flex-1" height={6} />
                  <Skeleton width={32} height={12} />
                </div>
              ))}
            </div>
          </section>
        </aside>
      </div>
    </div>
  );
}
