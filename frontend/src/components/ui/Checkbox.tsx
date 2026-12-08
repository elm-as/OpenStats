import { useEffect, useRef, type ReactNode } from 'react';

export interface CheckboxProps {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label: ReactNode;
  /** État mixte (ex. « toutes les variables » partiellement cochées). */
  indeterminate?: boolean;
  disabled?: boolean;
  hint?: ReactNode;
}

/** Case à cocher native (clavier et lecteurs d'écran natifs) aux couleurs du thème. */
export function Checkbox({ checked, onChange, label, indeterminate = false, disabled = false, hint }: CheckboxProps) {
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    // `indeterminate` n'existe qu'en propriété DOM, pas en attribut HTML.
    if (inputRef.current) inputRef.current.indeterminate = indeterminate;
  }, [indeterminate]);

  return (
    <label className={`ui-checkbox${disabled ? ' is-disabled' : ''}`}>
      <input
        ref={inputRef}
        type="checkbox"
        checked={checked}
        disabled={disabled}
        onChange={event => onChange(event.target.checked)}
      />
      <span className="ui-checkbox-text">
        <span>{label}</span>
        {hint && <span className="ui-checkbox-hint">{hint}</span>}
      </span>
    </label>
  );
}
