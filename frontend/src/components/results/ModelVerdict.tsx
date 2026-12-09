import { AlertTriangle, Check } from 'lucide-react';
import type { ModelBaseline, ModelResults } from '../../types';
import { fmtMetric } from '../wizard/WizardTypes';
import { hasStructuredProtocol } from './ProtocolTable';

type Props = Pick<ModelResults, 'task_type' | 'ranking' | 'baselines' | 'diagnostics' | 'information_contract' | 'protocols'> & {
  data_split?: Partial<ModelResults['data_split']> | null;
};

const SPLIT_LABEL: Record<string, string> = { time: 'chronologique', random: 'aléatoire' };

/** Meilleure référence naïve (plus faible RMSE). */
export function bestBaseline(baselines?: ModelBaseline[]): ModelBaseline | null {
  if (!baselines?.length) return null;
  return [...baselines].sort((a, b) => (a.metrics.rmse ?? Infinity) - (b.metrics.rmse ?? Infinity))[0];
}

/**
 * Deux modèles dont les scores de validation croisée diffèrent de moins d'un
 * écart-type ne se départagent pas : le dire évite de surinterpréter le rang.
 */
function indiscernible(ranking: ModelResults['ranking']): string | null {
  const [first, second] = ranking;
  const a = first?.cv_scores;
  const b = second?.cv_scores;
  if (a?.mean == null || b?.mean == null || a.std == null) return null;
  if (Math.abs(a.mean - b.mean) >= a.std) return null;
  return `${first.model_name} et ${second.model_name} ne se distinguent pas en validation croisée `
    + `(${fmtMetric(a.mean)} contre ${fmtMetric(b.mean)}, écart-type ${fmtMetric(a.std)}) : préférer le plus simple à interpréter.`;
}

/**
 * Verdict d'un classement de modèles : le meilleur bat-il la prévision naïve ?
 * Puis, en clair, pourquoi le classement peut être trompeur (petit test, extrapolation).
 */
/** Variables tenues hors du modèle parce que connues après l'événement : le dire, et comment revenir dessus. */
function afterEventNote(contract: Props['information_contract']): string | null {
  const excluded = contract?.excluded ?? [];
  if (excluded.length === 0) return null;
  const listed = excluded.map(e => `${e.column} (${e.reason})`).join(', ');
  const suggested = excluded.some(e => e.source === 'suggeree');
  return `Écartée${excluded.length > 1 ? 's' : ''} du modèle, connue${excluded.length > 1 ? 's' : ''} après l'événement : ${listed}.`
    + (suggested ? ' Si c’est faux, la déclarer « Avant » dans le Dictionnaire.' : '');
}

export function ModelVerdict({ task_type, ranking, baselines, diagnostics, data_split, information_contract, protocols }: Props) {
  const best = ranking[0];
  if (!best) return null;
  const isRegression = task_type === 'regression';
  const reference = isRegression ? bestBaseline(baselines) : baselines?.[0] ?? null;
  const ok = diagnostics?.quality_flag !== 'critical';
  const contractNote = afterEventNote(information_contract);
  const messages = [
    ...(diagnostics?.messages ?? (diagnostics?.message ? [diagnostics.message] : [])),
    ...(contractNote ? [contractNote] : []),
    ...(protocols && hasStructuredProtocol(protocols) ? [protocols.verdict] : []),
  ];

  const title = ok ? `${best.model_name} retenu` : 'Aucun modèle fiable';
  const versus = reference && isRegression
    ? `RMSE ${fmtMetric(best.metrics.rmse as number)} contre ${fmtMetric(reference.metrics.rmse)} pour la ${reference.model_name.split(': ')[1] ?? reference.model_name}`
    : reference
      ? `Exactitude ${fmtMetric(best.metrics.accuracy as number)} contre ${fmtMetric(reference.metrics.accuracy)} pour la classe majoritaire`
      : null;
  const tie = indiscernible(ranking);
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
          {ok && tie && <p>{tie}</p>}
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
