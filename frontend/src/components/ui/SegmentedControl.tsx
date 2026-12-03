import type { ReactNode } from 'react';

export interface SegmentedOption<T extends string> {
  value: T;
  label: string;
  icon?: ReactNode;
  title?: string;
  disabled?: boolean;
}

export interface SegmentedControlProps<T extends string> {
  value: T;
  options: readonly SegmentedOption<T>[];
  onChange: (value: T) => void;
  ariaLabel: string;
  role?: 'group' | 'tablist';
  className?: string;
}

/**
 * Sélecteur segmenté inline pour basculer entre sous-modes ou préférences
 * sans empiler de cartes ou d'onglets redondants.
 */
export function SegmentedControl<T extends string>({
  value,
  options,
  onChange,
  ariaLabel,
  role = 'group',
  className = '',
}: SegmentedControlProps<T>) {
  const isTablist = role === 'tablist';
  return (
    <div role={role} aria-label={ariaLabel} className={`ui-segmented ${className}`}>
      {options.map(option => {
        const active = option.value === value;
        return (
          <button
            key={option.value}
            type="button"
            role={isTablist ? 'tab' : undefined}
            disabled={option.disabled}
            title={option.title}
            aria-selected={isTablist ? active : undefined}
            aria-pressed={isTablist ? undefined : active}
            onClick={() => onChange(option.value)}
            className="ui-segmented-btn ui-focusable disabled:opacity-45 disabled:cursor-not-allowed"
          >
            {option.icon}
            <span>{option.label}</span>
          </button>
        );
      })}
    </div>
  );
}
