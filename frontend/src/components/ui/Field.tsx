import {
  forwardRef,
  useId,
  type InputHTMLAttributes,
  type ReactNode,
  type SelectHTMLAttributes,
  type TextareaHTMLAttributes,
} from 'react';
import { ChevronDown } from 'lucide-react';

export interface FieldControlIds {
  id: string;
  'aria-describedby'?: string;
  'aria-invalid'?: boolean;
}

export interface FieldProps {
  label: ReactNode;
  hint?: ReactNode;
  error?: ReactNode;
  /** Le contrôle reçoit les identifiants qui le relient au libellé, à l'aide et à l'erreur. */
  children: (ids: FieldControlIds) => ReactNode;
  className?: string;
}

/** Champ de formulaire : libellé, contrôle, aide et message d'erreur reliés en ARIA. */
export function Field({ label, hint, error, children, className = '' }: FieldProps) {
  const id = useId();
  const hintId = hint ? `${id}-hint` : undefined;
  const errorId = error ? `${id}-error` : undefined;
  const describedBy = [hintId, errorId].filter(Boolean).join(' ') || undefined;

  return (
    <div className={`ui-field ${className}`}>
      <label htmlFor={id} className="ui-field-label">{label}</label>
      {children({ id, 'aria-describedby': describedBy, 'aria-invalid': error ? true : undefined })}
      {hint && !error && <p id={hintId} className="ui-field-hint">{hint}</p>}
      {error && <p id={errorId} role="alert" className="ui-field-error">{error}</p>}
    </div>
  );
}

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  /** Aligne à droite en chiffres tabulaires (saisie de seuils, alpha, effectifs). */
  numeric?: boolean;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(function Input(
  { numeric = false, className = '', ...rest },
  ref,
) {
  return <input ref={ref} className={`ui-input${numeric ? ' is-numeric' : ''} ${className}`} {...rest} />;
});

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaHTMLAttributes<HTMLTextAreaElement>>(function Textarea(
  { className = '', ...rest },
  ref,
) {
  return <textarea ref={ref} className={`ui-input ui-textarea ${className}`} {...rest} />;
});

export interface SelectOption<T extends string = string> {
  value: T;
  label: string;
  disabled?: boolean;
}

export interface SelectProps<T extends string = string>
  extends Omit<SelectHTMLAttributes<HTMLSelectElement>, 'onChange' | 'value'> {
  value: T;
  options: readonly SelectOption<T>[];
  onChange: (value: T) => void;
}

/**
 * Liste déroulante native stylée : on garde le `<select>` du système pour
 * l'accessibilité et le comportement clavier attendus sous Windows et Electron.
 */
export function Select<T extends string = string>({ value, options, onChange, className = '', ...rest }: SelectProps<T>) {
  return (
    <span className={`ui-select-wrap ${className}`}>
      <select
        className="ui-input ui-select-native"
        value={value}
        onChange={event => onChange(event.target.value as T)}
        {...rest}
      >
        {options.map(option => (
          <option key={option.value} value={option.value} disabled={option.disabled}>
            {option.label}
          </option>
        ))}
      </select>
      <ChevronDown size={14} className="ui-select-chevron" aria-hidden="true" />
    </span>
  );
}
