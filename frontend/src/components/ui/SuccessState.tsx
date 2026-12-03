import type { ReactNode } from 'react';
import { CheckCircle2 } from 'lucide-react';

export interface SuccessStateProps {
  title: string;
  description?: string;
  meta?: ReactNode;
  action?: ReactNode;
  compact?: boolean;
  className?: string;
}

/**
 * État de succès sobre (instrument de laboratoire) : panneau neutre marqué d'un
 * filet vertical vert, sans halo ni dégradé décoratif.
 */
export function SuccessState({
  title,
  description,
  meta,
  action,
  compact = false,
  className = '',
}: SuccessStateProps) {
  return (
    <div
      role="status"
      aria-live="polite"
      className={`ui-panel flex items-start gap-2.5 ${compact ? 'px-3 py-2' : 'px-4 py-3'} ${className}`}
      style={{ borderLeft: '2px solid var(--ui-status-ok)' }}
    >
      <CheckCircle2
        className="w-4 h-4 shrink-0 mt-0.5"
        style={{ color: 'var(--ui-status-ok)' }}
        aria-hidden="true"
      />
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <p className="font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-sm)', lineHeight: 1.35 }}>
            {title}
          </p>
          {meta && <span className="ui-mono ui-t-muted">{meta}</span>}
        </div>
        {description && (
          <p className="ui-t-muted mt-0.5 break-words" style={{ fontSize: 'var(--ui-fs-xs)', lineHeight: 1.45 }}>
            {description}
          </p>
        )}
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  );
}
