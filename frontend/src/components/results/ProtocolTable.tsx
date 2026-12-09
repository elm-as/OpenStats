import type { ProtocolComparison } from '../../types';
import { fmtMetric } from '../wizard/WizardTypes';

/** Même modèle, plusieurs découpages : ce que la validation aléatoire promet de trop. */
export function ProtocolTable({ comparison }: { comparison: ProtocolComparison }) {
  return (
    <table className="ui-table w-full text-xs">
      <thead>
        <tr>
          <th>Protocole</th>
          <th className="ui-th-num">{comparison.metric}</th>
          <th className="ui-th-num">Écart-type</th>
          <th>Ce qu'il teste</th>
        </tr>
      </thead>
      <tbody>
        {comparison.protocols.map(p => (
          <tr key={p.key} className={p.score == null ? 'os-row-weak' : undefined}>
            <td>{p.label}</td>
            <td className="ui-td-num">{p.score == null ? '—' : fmtMetric(p.score)}</td>
            <td className="ui-td-num">{p.std == null ? '—' : fmtMetric(p.std)}</td>
            <td>{p.reason}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** Un protocole groupé ou chronologique a-t-il pu être évalué ? Sinon, rien à comparer à l'écran. */
export function hasStructuredProtocol(comparison?: ProtocolComparison | null): boolean {
  return Boolean(comparison?.protocols.some(p => p.key !== 'aleatoire' && p.score != null));
}
