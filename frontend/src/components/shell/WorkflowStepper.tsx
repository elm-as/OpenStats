import { Link, useLocation } from 'react-router-dom';
import { ChevronRight } from 'lucide-react';

interface WorkflowStep {
  key: 'data' | 'prep' | 'explorer' | 'model';
  label: string;
  resolvePath: (activeDatasetId: string | null) => string;
}

const WORKFLOW_STEPS: readonly WorkflowStep[] = [
  { key: 'data', label: 'Données', resolvePath: () => '/' },
  {
    key: 'prep',
    label: 'Nettoyage',
    resolvePath: id => (id ? `/workflow/${encodeURIComponent(id)}/profile` : '/workflow'),
  },
  { key: 'explorer', label: 'Explorer', resolvePath: () => '/explorer' },
  { key: 'model', label: 'Modéliser', resolvePath: () => '/analyzer' },
];

/**
 * Détermine l'étape active du flux analytique à partir de l'URL courante.
 * Retourne `-1` pour les écrans annexes (Guide, Paramètres, Recettes).
 */
export function resolveActiveWorkflowStep(pathname: string, search: string): number {
  if (pathname === '/') return 0;
  if (pathname.startsWith('/workflow')) return 1;
  const tab = new URLSearchParams(search).get('tab');
  if (pathname.startsWith('/analyzer') && tab === 'prep') return 1;
  if (pathname.startsWith('/explorer')) return 2;
  if (pathname.startsWith('/analyzer') || pathname.startsWith('/canvas')) return 3;
  return -1;
}

interface Props {
  activeDatasetId: string | null;
  buildHref: (path: string) => string;
}

/**
 * Indicateur de progression discret de la chaîne analytique :
 * `Données → Nettoyage → Explorer → Modéliser`, navigable en un clic.
 */
export default function WorkflowStepper({ activeDatasetId, buildHref }: Props) {
  const { pathname, search } = useLocation();
  const activeIndex = resolveActiveWorkflowStep(pathname, search);

  return (
    <div
      className="flex items-center justify-between gap-3 px-2.5 shrink-0 select-none overflow-x-auto no-scrollbar"
      style={{
        height: 26,
        background: 'var(--ui-bg-app)',
        borderBottom: '1px solid var(--ui-border)',
      }}
    >
      <nav aria-label="Chaîne analytique" className="flex items-center gap-1 min-w-0">
        {WORKFLOW_STEPS.map((step, index) => {
          const isCurrent = index === activeIndex;
          const isCompleted =
            (activeIndex > index) || (index === 0 && Boolean(activeDatasetId) && activeIndex !== 0);
          const dotColor = isCurrent
            ? 'var(--ui-accent)'
            : isCompleted
              ? 'var(--ui-status-ok)'
              : 'var(--ui-border-strong)';

          return (
            <div key={step.key} className="flex items-center gap-1 shrink-0">
              {index > 0 && (
                <ChevronRight
                  className="w-3 h-3 shrink-0"
                  style={{ color: 'var(--ui-text-faint)' }}
                  aria-hidden="true"
                />
              )}
              <Link
                to={buildHref(step.resolvePath(activeDatasetId))}
                aria-current={isCurrent ? 'step' : undefined}
                className="ui-focusable inline-flex items-center gap-1.5 px-1.5 py-0.5 rounded-[var(--ui-radius-sm)] transition-colors duration-150 hover:bg-[var(--ui-bg-hover)]"
                style={{
                  fontSize: 'var(--ui-fs-xs)',
                  fontWeight: isCurrent ? 600 : 500,
                  color: isCurrent
                    ? 'var(--ui-text)'
                    : isCompleted
                      ? 'var(--ui-text-secondary)'
                      : 'var(--ui-text-muted)',
                }}
              >
                <span
                  className="ui-status-dot"
                  aria-hidden="true"
                  style={{ background: dotColor }}
                />
                <span>{step.label}</span>
              </Link>
            </div>
          );
        })}
      </nav>

      <span className="hidden lg:inline ui-mono ui-t-muted shrink-0">
        Ctrl+K palette · Alt+1–6 modules · F1 guide
      </span>
    </div>
  );
}
