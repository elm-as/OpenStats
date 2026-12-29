import type { AnalysisCapability, DataCapabilities } from '../../../types';
import { getModelsForType } from '../WizardTypes';
import { RoleSlot } from './RolePicker';

interface Props {
  analysis: AnalysisCapability;
  capabilities?: DataCapabilities;
  candidateTargets: { column: string }[];
  allColumns: string[];
  excludedSet: Set<string>;
  values: Record<string, string>;
  onChange: (values: Record<string, string>) => void;
  selectedModels: string[];
  onModelsChange: (models: string[]) => void;
}

const SPLITS = [
  { id: 'auto', label: 'Auto', title: 'Chronologique si un axe temporel est détecté, sinon aléatoire' },
  { id: 'time', label: 'Chronologique', title: 'Les observations les plus récentes servent au test' },
  { id: 'random', label: 'Aléatoire', title: 'Observations indépendantes, mélange aléatoire' },
] as const;

/** Réglages des modèles prédictifs : cible, découpage train/test, algorithmes. */
export function ModelingSettings(props: Props) {
  // Une date ne se prédit pas : elle n'est pas proposée comme cible.
  const dates = new Set(props.capabilities?.columns.temporal ?? []);
  const suggested = props.candidateTargets.map(c => c.column).filter(c => !dates.has(c));
  const others = Array.from(new Set([
    ...(props.analysis.applicable_columns ?? []),
    ...props.allColumns.filter(c => !props.excludedSet.has(c)),
  ])).filter(c => !suggested.includes(c) && !dates.has(c));
  const target = props.values.target_column ? [props.values.target_column] : [];
  const split = props.values.split_strategy || 'auto';
  const models = getModelsForType(props.analysis.key);

  const toggleModel = (key: string) => props.onModelsChange(
    props.selectedModels.includes(key) ? props.selectedModels.filter(k => k !== key) : [...props.selectedModels, key],
  );

  return (
    <>
      <RoleSlot
        label="Variable à prédire"
        need={suggested.length ? 'suggestions en premier' : '1 variable'}
        options={[...suggested, ...others]}
        selected={target}
        multiple={false}
        capabilities={props.capabilities}
        onChange={next => props.onChange({ ...props.values, target_column: next[0] ?? '' })}
      />

      <div className="os-role">
        <h3>Découpage entraînement / test</h3>
        <div className="ui-segmented os-ws-segmented" role="radiogroup" aria-label="Découpage entraînement / test">
          {SPLITS.map(option => (
            <button
              key={option.id}
              type="button"
              role="radio"
              aria-checked={split === option.id}
              aria-pressed={split === option.id}
              title={option.title}
              className="ui-segmented-item ui-focusable"
              onClick={() => props.onChange({ ...props.values, split_strategy: option.id })}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>

      {/* Replié par défaut : comparer tous les algorithmes est le bon choix de départ. */}
      <details className="os-role os-role-fold" open={props.selectedModels.length > 0}>
        <summary>
          <h3>Algorithmes<span>{props.selectedModels.length ? `${props.selectedModels.length} sur ${models.length}` : `les ${models.length}, comparés`}</span></h3>
        </summary>
        <div className="os-role-options">
          {models.map(model => (
            <button
              key={model.key}
              type="button"
              className="os-var-chip is-plain ui-focusable"
              aria-pressed={props.selectedModels.includes(model.key)}
              onClick={() => toggleModel(model.key)}
            >
              {model.label}
            </button>
          ))}
        </div>
      </details>
    </>
  );
}
