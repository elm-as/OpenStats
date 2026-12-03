import type { ButtonHTMLAttributes, CSSProperties, ReactNode } from 'react';
import { Loader2 } from 'lucide-react';

type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger' | 'success';
type ButtonSize = 'sm' | 'md' | 'lg';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  loading?: boolean;
  icon?: ReactNode;
  iconRight?: ReactNode;
  fullWidth?: boolean;
  children?: ReactNode;
}

const VARIANT_CLASS: Record<ButtonVariant, string> = {
  primary: 'btn-primary',
  secondary: 'btn-secondary',
  ghost: 'bg-transparent border border-transparent hover:bg-[var(--ui-bg-hover)] hover:border-[var(--ui-border)]',
  danger: 'border hover:opacity-90',
  success: 'border hover:opacity-90',
};

const VARIANT_STYLE: Partial<Record<ButtonVariant, CSSProperties>> = {
  ghost: { color: 'var(--ui-text-secondary)' },
  danger: {
    background: 'var(--ui-danger-soft)',
    borderColor: 'var(--ui-danger)',
    color: 'var(--ui-danger)',
  },
  success: {
    background: 'var(--ui-success-soft)',
    borderColor: 'var(--ui-status-ok)',
    color: 'var(--ui-status-ok)',
  },
};

const SIZE_CLASS: Record<ButtonSize, string> = {
  sm: 'h-7 px-2.5 text-[12px]',
  md: 'h-8 px-3.5 text-[13px]',
  lg: 'h-10 px-5 text-[14px]',
};

const BASE = 'inline-flex items-center justify-center gap-2 rounded-[var(--ui-radius-sm)] font-medium transition-colors duration-150 disabled:opacity-45 disabled:cursor-not-allowed ui-focusable';

/** Bouton d'action standardisé sur les tokens `--ui-*` avec transitions 150 ms. */
export function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  icon,
  iconRight,
  fullWidth = false,
  className = '',
  style,
  children,
  disabled,
  ...rest
}: ButtonProps) {
  return (
    <button
      className={`${BASE} ${SIZE_CLASS[size]} ${VARIANT_CLASS[variant]} ${fullWidth ? 'w-full' : ''} ${className}`}
      style={{ ...VARIANT_STYLE[variant], ...style }}
      disabled={disabled || loading}
      {...rest}
    >
      {loading ? <Loader2 className="w-3.5 h-3.5 animate-spin" aria-hidden="true" /> : icon}
      {children}
      {iconRight}
    </button>
  );
}

export interface IconButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  icon: ReactNode;
  size?: ButtonSize;
  variant?: ButtonVariant;
  label: string;
}

const ICON_SIZE: Record<ButtonSize, string> = {
  sm: 'w-7 h-7',
  md: 'w-8 h-8',
  lg: 'w-10 h-10',
};

/** Bouton icône accessible (libellé ARIA et infobulle synchronisés). */
export function IconButton({
  icon,
  size = 'md',
  variant = 'ghost',
  label,
  className = '',
  style,
  ...rest
}: IconButtonProps) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      className={`${BASE} ${ICON_SIZE[size]} ${VARIANT_CLASS[variant]} !px-0 ${className}`}
      style={{ ...VARIANT_STYLE[variant], ...style }}
      {...rest}
    >
      {icon}
    </button>
  );
}
