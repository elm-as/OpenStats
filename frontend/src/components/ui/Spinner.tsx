import { Loader2 } from 'lucide-react';
import type { ReactNode } from 'react';

export interface SpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  label?: string;
}

const SIZE: Record<NonNullable<SpinnerProps['size']>, string> = {
  sm: 'w-3 h-3',
  md: 'w-4 h-4',
  lg: 'w-6 h-6',
};

/** Indicateur d'activité calibré sur l'accent instrument. */
export function Spinner({ size = 'md', label }: SpinnerProps) {
  return (
    <span className="inline-flex items-center gap-2" role="status">
      <Loader2 className={`${SIZE[size]} animate-spin`} style={{ color: 'var(--ui-accent)' }} aria-hidden="true" />
      {label && <span className="ui-t-muted" style={{ fontSize: 'var(--ui-fs-xs)' }}>{label}</span>}
    </span>
  );
}

export interface LoadingOverlayProps {
  show: boolean;
  label?: string;
  children?: ReactNode;
}

/** Superposition de chargement respectant les thèmes clair et sombre. */
export function LoadingOverlay({ show, label, children }: LoadingOverlayProps) {
  if (!show) return <>{children}</>;
  return (
    <div className="relative">
      {children}
      <div
        className="absolute inset-0 flex items-center justify-center rounded-[var(--ui-radius)] z-10"
        style={{ background: 'var(--ui-backdrop)' }}
      >
        <div
          className="ui-panel-raised px-4 py-3 flex flex-col items-center gap-2"
          style={{ boxShadow: 'var(--ui-shadow-md)' }}
        >
          <Loader2 className="w-5 h-5 animate-spin" style={{ color: 'var(--ui-accent)' }} aria-hidden="true" />
          {label && <span className="ui-t-secondary" style={{ fontSize: 'var(--ui-fs-xs)' }}>{label}</span>}
        </div>
      </div>
    </div>
  );
}
