import { AlertTriangle, Check } from 'lucide-react';
import type { ModelBaseline, ModelResults } from '../../types';
import { fmtMetric } from '../wizard/WizardTypes';

type Props = Pick<ModelResults, 'task_type' | 'ranking' | 'baselines' | 'diagnostics'> & {
  data_split?: Partial<ModelResults['data_split']> | null;
};

const SPLIT_LABEL: Record<string, string> = { time: 'chronologique', random: 'aléatoire' };

/** Meilleure référence naïve (plus faible RMSE). */
export function bestBaseline(baselines?: ModelBaseline[]): ModelBaseline | null {
  if (!baselines?.length) return null;
  return [...baselines].sort((a, b) => (a.metrics.rmse ?? Infinity) - (b.metrics.rmse ?? Infinity))[0];
}

/**
 * Verdict d'un classement de modèles : le meilleur bat-il la prévision naïve ?
 * Puis, en clair, pourquoi le classement peut être trompeur (petit test, extrapolation).
 */
export function ModelVerdict({ task_type, ranking, baselines, diagnostics, data_split }: Props) {
  const best = ranking[0];
  if (!best) return null;
  const isRegression = task_type === 'regression';
  const reference = isRegression ? bestBaseline(baselines) : baselines?.[0] ?? null;
  const ok = diagnostics?.quality_flag !== 'critical';
  const messages = diagnostics?.messages ?? (diagnostics?.message ? [diagnostics.message] : []);

  const title = ok ? `${best.model_name} retenu` : 'Aucun modèle fiable';
  const versus = reference && isRegression
    ? `RMSE ${fmtMetric(best.metrics.rmse as number)} contre ${fmtMetric(reference.metrics.rmse)} pour la ${reference.model_name.split(': ')[1] ?? reference.model_name}`
    : reference
      ? `Exactitude ${fmtMetric(best.metrics.accuracy as number)} contre ${fmtMetric(reference.metrics.accuracy)} pour la classe majoritaire`
      : null;
  const split = data_split?.test_size
    ? `Test sur ${data_split.test_size} obs. · découpage ${SPLIT_LABEL[data_split.strategy ?? 'random'] ?? data_split.strategy}`
      + (data_split.temporal_column ? ` (${data_split.temporal_column})` : '')
    : null;

  return (
    <div className="os-verdict-wrap os-model-verdict">
      <header className={`os-verdict${ok ? ' is-significant' : ' is-critical'}`}>
        <span className="os-verdict-mark" aria-hidden="true">{ok ? <Check /> : <AlertTriangle />}</span>
        <div>
          <h3>{title}</h3>
          <p>{[versus, split].filter(Boolean).join(' · ')}</p>
        </div>
      </header>
      {messages.length > 0 && (
        <ul className="os-model-reasons">
          {messages.map(message => <li key={message}>{message}</li>)}
        </ul>
      )}
    </div>
  );
}
