import type { ReactNode, HTMLAttributes } from 'react';
import { StatusDot, type StatusTone } from './StatusDot';

export type BadgeVariant = 'default' | 'success' | 'warning' | 'danger' | 'info' | 'neutral';

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  dot?: boolean;
  children?: ReactNode;
}

const VARIANT_CLASS: Record<BadgeVariant, string> = {
  default: 'badge',
  success: 'badge badge-success',
  warning: 'badge badge-warning',
  danger: 'badge badge-danger',
  info: 'badge badge-info',
  neutral: 'badge badge-neutral',
};

const DOT_COLOR: Record<BadgeVariant, string> = {
  default: 'var(--ui-accent)',
  success: 'var(--ui-status-ok)',
  warning: 'var(--ui-status-warn)',
  danger: 'var(--ui-status-err)',
  info: 'var(--ui-info)',
  neutral: 'var(--ui-text-faint)',
};

/**
 * Étiquette sémantique inline sans bordure ni fond en pastille.
 */
export function Badge({
  variant = 'default',
  dot = false,
  className = '',
  children,
  ...rest
}: BadgeProps) {
  return (
    <span className={`${VARIANT_CLASS[variant]} ${className}`} {...rest}>
      {dot && (
        <span
          className="ui-status-dot"
          aria-hidden="true"
          style={{ background: DOT_COLOR[variant] }}
        />
      )}
      {children}
    </span>
  );
}

export interface StatusBadgeProps {
  status: 'success' | 'error' | 'pending' | 'running' | 'idle';
  label?: string;
}

const STATUS_MAP: Record<StatusBadgeProps['status'], { tone: StatusTone; text: string }> = {
  success: { tone: 'success', text: 'Réussi' },
  error: { tone: 'danger', text: 'Erreur' },
  pending: { tone: 'warning', text: 'En attente' },
  running: { tone: 'info', text: 'En cours' },
  idle: { tone: 'neutral', text: 'Inactif' },
};

/** Indicateur d'état d'exécution normalisé par point coloré + libellé. */
export function StatusBadge({ status, label }: StatusBadgeProps) {
  const { tone, text } = STATUS_MAP[status];
  return <StatusDot tone={tone} label={label ?? text} />;
}
