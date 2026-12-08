import { AlertTriangle } from 'lucide-react';
import type { RowChecksReport, RowFinding } from '../../types';

interface Props {
  report: RowChecksReport;
  zerosMissing: boolean;
  onZerosMissing: (value: boolean) => void;
}

const VISIBLE = 3;

const TONE: Record<RowFinding['level'], string> = {
  critique: 'var(--ui-danger)',
  attention: 'var(--ui-warning)',
  methodo: 'var(--ui-text-muted)',
  info: 'var(--ui-text-faint)',
};

function FindingLine({ finding }: { finding: RowFinding }) {
  return (
    <li className="os-rowcheck" style={{ borderLeftColor: TONE[finding.level] }}>
      <strong>{finding.title}</strong>
      <p>{finding.detail}</p>
    </li>
  );
}

/**
 * Ce qu'il faut regarder avant d'analyser : la ligne aberrante, la modalité
 * saisie par erreur. Le nettoyage automatique corrige les deux premiers types ;
 * les zéros hors échelle restent une question posée à l'utilisateur.
 */
export default function RowChecksPanel({ report, zerosMissing, onZerosMissing }: Props) {
  const findings = report.findings.filter(f => f.code !== 'duplicate_rows');
  if (findings.length === 0) return null;
  const zeros = findings.find(f => f.code === 'zero_outside_scale');
  const listed = findings.filter(f => f !== zeros);
  const influence = report.influence;

  return (
    <section className="ui-panel overflow-hidden">
      <header className="ui-panel-header">
        <span className="flex items-center gap-1.5" style={{ color: 'var(--ui-text)' }}>
          <AlertTriangle className="w-3.5 h-3.5" style={{ color: TONE[findings[0].level] }} aria-hidden="true" />
          À vérifier avant d'analyser
        </span>
      </header>
      <div className="p-3 space-y-2.5">
        {listed.length > 0 && (
          <ul className="os-rowchecks">
            {listed.slice(0, VISIBLE).map(f => <FindingLine key={f.title} finding={f} />)}
          </ul>
        )}
        {listed.length > VISIBLE && (
          <details className="os-clean-manual">
            <summary className="text-xs">{listed.length - VISIBLE} autre(s) constat(s)</summary>
            <ul className="os-rowchecks pt-2">
              {listed.slice(VISIBLE).map(f => <FindingLine key={f.title} finding={f} />)}
            </ul>
          </details>
        )}
        {influence && influence.max_shift >= 0.1 && (
          <p className="text-xs ui-t-muted">
            Effet de {influence.rows > 1 ? 'ces lignes' : 'cette ligne'} : la corrélation entre {influence.pair[0]} et{' '}
            {influence.pair[1]} vaut {influence.with_rows.toLocaleString('fr-FR')} avec, {influence.without_rows.toLocaleString('fr-FR')} sans.
          </p>
        )}
        {listed.length > 0 && (
          <p className="text-xs ui-t-muted">Le nettoyage automatique retire ces lignes et déclare ces modalités manquantes.</p>
        )}
        {zeros && (
          <label className="os-rowcheck-question">
            <input type="checkbox" checked={zerosMissing} onChange={e => onZerosMissing(e.target.checked)} />
            <span>
              <strong>{zeros.title}</strong>
              <span className="block ui-t-muted">{zeros.detail} Cocher pour les déclarer manquants au nettoyage.</span>
            </span>
          </label>
        )}
      </div>
    </section>
  );
}
