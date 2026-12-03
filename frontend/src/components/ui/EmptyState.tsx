import type { ReactNode } from 'react';

export interface EmptyStateProps {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: ReactNode;
  compact?: boolean;
  className?: string;
}

/**
 * État vide sobre et actionnable, calé sur la hiérarchie de surfaces `--ui-*`.
 */
export function EmptyState({
  icon,
  title,
  description,
  action,
  compact = false,
  className = '',
}: EmptyStateProps) {
  return (
    <div
      className={`empty-state ${compact ? 'py-5 px-4' : 'py-8 px-6'} ${className}`}
      style={{ background: 'var(--ui-bg-panel)', borderColor: 'var(--ui-border-strong)' }}
    >
      {icon && (
        <div className="ui-t-faint mb-2.5 [&>svg]:w-8 [&>svg]:h-8" aria-hidden="true">
          {icon}
        </div>
      )}
      <h4 className="font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-sm)' }}>
        {title}
      </h4>
      {description && (
        <p className="ui-t-muted mt-1 max-w-md" style={{ fontSize: 'var(--ui-fs-xs)' }}>
          {description}
        </p>
      )}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
