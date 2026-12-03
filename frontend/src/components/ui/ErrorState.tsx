import { AlertTriangle, RefreshCw } from 'lucide-react';
import type { ReactNode } from 'react';
import { extractErrorMessage } from './errorMessage';

export interface ErrorStateProps {
  title?: string;
  description?: string;
  error?: unknown;
  onRetry?: () => void;
  retryLabel?: string;
  action?: ReactNode;
  compact?: boolean;
  className?: string;
}

/**
 * État d'erreur lisible dans les deux thèmes, avec action de reprise explicite.
 */
export function ErrorState({
  title = 'Une erreur est survenue',
  description,
  error,
  onRetry,
  retryLabel = 'Réessayer',
  action,
  compact = false,
  className = '',
}: ErrorStateProps) {
  const detail = description ?? (error ? extractErrorMessage(error, '') || undefined : undefined);

  return (
    <div
      role="alert"
      aria-live="polite"
      className={`ui-panel flex flex-col items-center justify-center text-center ${
        compact ? 'py-5 px-4' : 'py-8 px-6'
      } ${className}`}
      style={{
        background: 'var(--ui-bg-panel)',
        borderColor: 'var(--ui-border-strong)',
        borderLeft: '2px solid var(--ui-danger)',
      }}
    >
      <div
        className="mb-2.5 inline-flex items-center justify-center w-9 h-9 rounded-[var(--ui-radius-sm)]"
        style={{ background: 'var(--ui-danger-soft)' }}
      >
        <AlertTriangle className="w-4 h-4" style={{ color: 'var(--ui-danger)' }} aria-hidden="true" />
      </div>
      <h4 className="font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-sm)' }}>
        {title}
      </h4>
      {detail && (
        <p className="ui-t-muted mt-1 max-w-md break-words" style={{ fontSize: 'var(--ui-fs-xs)' }}>
          {detail}
        </p>
      )}
      {(onRetry || action) && (
        <div className="mt-4 flex items-center gap-2">
          {onRetry && (
            <button type="button" className="ui-btn ui-focusable" onClick={onRetry}>
              <RefreshCw className="w-3.5 h-3.5" aria-hidden="true" />
              {retryLabel}
            </button>
          )}
          {action}
        </div>
      )}
    </div>
  );
}
