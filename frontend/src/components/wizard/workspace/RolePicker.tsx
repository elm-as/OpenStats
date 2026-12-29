import { useState } from 'react';
import { Pencil, X } from 'lucide-react';
import type { ConfigField, DataCapabilities } from '../../../types';

type Kind = 'numeric' | 'discrete' | 'categorical' | 'binary' | 'temporal';

const KIND_META: Record<Kind, { color: string; one: string; many: string }> = {
  numeric: { color: 'var(--ui-type-continuous)', one: 'numérique', many: 'numériques' },
  discrete: { color: 'var(--ui-type-discrete)', one: 'discrète', many: 'discrètes' },
  categorical: { color: 'var(--ui-type-categorical)', one: 'catégorielle', many: 'catégorielles' },
  binary: { color: 'var(--ui-type-binary)', one: 'binaire', many: 'binaires' },
  temporal: { color: 'var(--ui-type-temporal)', one: 'temporelle', many: 'temporelles' },
};

/** Type d'une colonne d'après les capacités du jeu (binaire et temporel d'abord). */
export function columnKind(capabilities: DataCapabilities | undefined, column: string): Kind {
  const cols = capabilities?.columns;
  if (cols?.binary.includes(column)) return 'binary';
  if (cols?.temporal.includes(column)) return 'temporal';
  if (cols?.numeric.includes(column)) return 'numeric';
  if (cols?.discrete.includes(column)) return 'discrete';
  return 'categorical';
}

export function kindColor(capabilities: DataCapabilities | undefined, column: string): string {
  return KIND_META[columnKind(capabilities, column)].color;
}

/** « 1 numérique », « 2+ catégorielles »… d'après les options proposées. */
function needLabel(field: ConfigField, capabilities?: DataCapabilities): string {
  if (field.option_labels) return field.optional ? 'facultatif' : 'au choix';
  const kinds = new Set(field.options.map(opt => columnKind(capabilities, opt)));
  const kind = kinds.size === 1 ? [...kinds][0] : null;
  const count = field.type === 'multiselect' ? '2 ou plus' : '1';
  const noun = kind ? (field.type === 'multiselect' ? KIND_META[kind].many : KIND_META[kind].one) : 'variable';
  return field.optional ? `facultatif · ${noun}` : `${count} ${noun}`;
}

interface RoleProps {
  label: string;
  need?: string;
  options: string[];
  selected: string[];
  multiple: boolean;
  /** Rôle facultatif : replié tant qu'on ne l'ouvre pas. */
  optional?: boolean;
  capabilities?: DataCapabilities;
  /** Texte affiché quand l'option est un code. */
  libelles?: Record<string, string>;
  onChange: (next: string[]) => void;
}

/** Un rôle (ex. « Variable à comparer ») : emplacement rempli + puces à cliquer. */
export function RoleSlot({ label, need, options, selected, multiple, optional, capabilities, libelles, onChange }: RoleProps) {
  const texte = (option: string) => libelles?.[option] ?? option;
  // Une fois le rôle rempli, la liste se replie : la colonne reste courte.
  // À choix multiple, elle reste ouverte : il faut encore ajouter des variables.
  const [editing, setEditing] = useState(false);
  const open = editing || (selected.length === 0 && !optional);
  const toggle = (option: string) => {
    if (selected.includes(option)) onChange(selected.filter(s => s !== option));
    else {
      onChange(multiple ? [...selected, option] : [option]);
      setEditing(multiple);
    }
  };

  return (
    <div className="os-role">
      <h3>{label}{need && <span>{need}</span>}</h3>
      <div className={`os-role-slot${selected.length ? ' is-filled' : ''}`}>
        {selected.length === 0 && (
          <span className="os-role-placeholder">{optional ? 'Aucune' : 'Cliquez une variable ci-dessous'}</span>
        )}
        {selected.map(option => (
          <button key={option} type="button" className="os-var-chip is-on ui-focusable" onClick={() => toggle(option)} aria-label={`Retirer ${texte(option)}`}>
            <span className="os-var-swatch" aria-hidden="true" />{texte(option)}<X aria-hidden="true" />
          </button>
        ))}
        {(selected.length > 0 || optional) && (
          <button
            type="button"
            className="os-role-edit ui-focusable"
            aria-expanded={open}
            onClick={() => setEditing(value => !value)}
          >
            {open ? 'Fermer' : <><Pencil aria-hidden="true" />{selected.length === 0 ? 'Choisir' : multiple ? 'Ajouter' : 'Changer'}</>}
          </button>
        )}
      </div>
      {open && <div className="os-role-options" role="group" aria-label={label}>
        {options.map(option => (
          <button
            key={option}
            type="button"
            className="os-var-chip ui-focusable"
            aria-pressed={selected.includes(option)}
            onClick={() => toggle(option)}
          >
            <span className="os-var-swatch" style={{ background: kindColor(capabilities, option) }} aria-hidden="true" />
            {texte(option)}
          </button>
        ))}
        {options.length === 0 && <span className="os-role-placeholder">Aucune variable compatible</span>}
      </div>}
    </div>
  );
}

interface PickerProps {
  fields: ConfigField[];
  values: Record<string, string>;
  capabilities?: DataCapabilities;
  onChange: (values: Record<string, string>) => void;
}

/** Réglages génériques d'une méthode : un emplacement par champ de configuration. */
export function RolePicker({ fields, values, capabilities, onChange }: PickerProps) {
  return (
    <>
      {fields.map(field => {
        if (field.type === 'number') {
          return (
            <label key={field.key} className="os-role">
              <h3>{field.label}<span>facultatif</span></h3>
              <input
                type="number"
                step="any"
                className="ui-input ui-focusable"
                value={values[field.key] || ''}
                onChange={event => onChange({ ...values, [field.key]: event.target.value })}
              />
            </label>
          );
        }
        const selected = (values[field.key] || '').split(',').filter(Boolean);
        return (
          <RoleSlot
            key={field.key}
            label={field.label}
            need={needLabel(field, capabilities)}
            options={field.options}
            selected={selected}
            multiple={field.type === 'multiselect'}
            optional={field.optional}
            capabilities={capabilities}
            libelles={field.option_labels}
            onChange={next => onChange({ ...values, [field.key]: next.join(',') })}
          />
        );
      })}
    </>
  );
}
