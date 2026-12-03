import type { HTMLAttributes } from 'react';

export type StatusTone = 'neutral' | 'accent' | 'success' | 'warning' | 'danger' | 'info';

export interface StatusDotProps extends HTMLAttributes<HTMLSpanElement> {
  tone?: StatusTone;
  label: string;
  size?: 'sm' | 'md';
}

const TONE_COLOR: Record<StatusTone, string> = {
  neutral: 'var(--ui-text-muted)',
  accent: 'var(--ui-accent-text)',
  success: 'var(--ui-success)',
  warning: 'var(--ui-warning)',
  danger: 'var(--ui-danger)',
  info: 'var(--ui-info)',
};

const DOT_COLOR: Record<StatusTone, string> = {
  neutral: 'var(--ui-text-faint)',
  accent: 'var(--ui-accent)',
  success: 'var(--ui-status-ok)',
  warning: 'var(--ui-status-warn)',
  danger: 'var(--ui-status-err)',
  info: 'var(--ui-info)',
};

/**
 * Indicateur sémantique sobre : point coloré (6–8 px) + libellé en casse normale,
 * sans bordure ni fond en pastille.
 */
export function StatusDot({
  tone = 'neutral',
  label,
  size = 'sm',
  className = '',
  style,
  ...rest
}: StatusDotProps) {
  const px = size === 'md' ? 8 : 6;
  return (
    <span
      className={`inline-flex items-center gap-1.5 whitespace-nowrap ${className}`}
      style={{
        fontSize: 'var(--ui-fs-xs)',
        fontWeight: 500,
        color: TONE_COLOR[tone],
        ...style,
      }}
      {...rest}
    >
      <span
        className="ui-status-dot"
        aria-hidden="true"
        style={{ width: px, height: px, background: DOT_COLOR[tone] }}
      />
      <span>{label}</span>
    </span>
  );
}
