import { useState } from 'react';
import { Trophy } from 'lucide-react';
import type { ModelResults } from '../../types';
import { FeatureImportance } from '../viz';
import { fmtMetric } from './WizardTypes';
import { ModelVerdict } from '../results/ModelVerdict';
import { ProtocolTable, hasStructuredProtocol } from '../results/ProtocolTable';
import { ResultSections } from './ResultSections';

/** Modèles visibles d'emblée : au-delà, le classement se déplie à la demande. */
const VISIBLE_MODELS = 5;

export function ModelingResults({ results }: { results: ModelResults }) {
  const [showAll, setShowAll] = useState(false);
  const isRegression = results.task_type === 'regression';
  const hidden = Math.max(0, results.ranking.length - VISIBLE_MODELS);
  const shown = showAll ? results.ranking : results.ranking.slice(0, VISIBLE_MODELS);
  const rows = [...shown, ...(results.baselines ?? []).map(b => ({ ...b, rank: 0, cv_scores: undefined }))];

  const ranking = (
    <div className="overflow-x-auto">
      <table className="ui-table w-full text-sm">
        <thead>
          <tr>
            <th className="ui-th-num text-right py-2 px-3 w-12">#</th>
            <th className="text-left py-2 px-3">Modèle</th>
            {isRegression ? (
              <>
                <th className="ui-th-num text-right py-2 px-3">R²</th>
                <th className="ui-th-num text-right py-2 px-3">RMSE</th>
                <th className="ui-th-num text-right py-2 px-3">MAE</th>
              </>
            ) : (
              <>
                <th className="ui-th-num text-right py-2 px-3">Exactitude</th>
                <th className="ui-th-num text-right py-2 px-3">F1</th>
                <th className="ui-th-num text-right py-2 px-3">AUC</th>
              </>
            )}
            <th className="ui-th-num text-right py-2 px-3">Score CV</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(r => (
            <tr
              key={r.model_key}
              className={'baseline' in r ? 'os-row-baseline' : 'beats_baseline' in r && !r.beats_baseline ? 'os-row-weak' : undefined}
              title={'beats_baseline' in r && !r.beats_baseline ? 'Ne fait pas mieux que la prévision naïve' : undefined}
              style={r.rank === 1 ? { background: 'var(--ui-accent-soft)' } : undefined}
            >
              <td className="py-2 px-3 ui-td-num">
                {r.rank === 1 ? (
                  <Trophy className="w-3.5 h-3.5 text-amber-500 inline-block" />
                ) : (
                  r.rank || ''
                )}
              </td>
              <td className="py-2 px-3 font-medium">
                {r.model_name}
              </td>
              {isRegression ? (
                <>
                  <td className={`py-2 px-3 ui-td-num text-xs ${(r.metrics.r2 as number) < 0 ? 'ui-t-danger font-semibold' : ''}`}>
                    {fmtMetric(r.metrics.r2 as number)}
                  </td>
                  <td className="py-2 px-3 ui-td-num text-xs">
                    {fmtMetric(r.metrics.rmse as number)}
                  </td>
                  <td className="py-2 px-3 ui-td-num text-xs">
                    {fmtMetric(r.metrics.mae as number)}
                  </td>
                </>
              ) : (
                <>
                  <td className="py-2 px-3 ui-td-num text-xs">
                    {fmtMetric(r.metrics.accuracy as number)}
                  </td>
                  <td className="py-2 px-3 ui-td-num text-xs">
                    {fmtMetric(r.metrics.f1_weighted as number)}
                  </td>
                  <td className="py-2 px-3 ui-td-num text-xs">
                    {fmtMetric(r.metrics.auc_roc as number)}
                  </td>
                </>
              )}
              <td className="py-2 px-3 ui-td-num text-xs">
                {r.cv_scores && r.cv_scores.mean != null ? (
                  <span title={(r.cv_scores as any)?.rmse_mean ? `CV RMSE: ${(r.cv_scores as any).rmse_mean}` : undefined}>
                    {fmtMetric(r.cv_scores.mean)}
                  </span>
                ) : (
                  '—'
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {hidden > 0 && (
        <button type="button" className="ui-btn ui-btn-ghost text-xs mt-2" onClick={() => setShowAll(v => !v)}>
          {showAll ? 'Ne montrer que les premiers' : `Afficher les ${hidden} autres modèles`}
        </button>
      )}
    </div>
  );

  const best = results.ranking[0];
  const importance = best?.feature_importance?.length > 0 && (
    <div>
      <p className="os-rsec-caption">Importance des variables pour {best.model_name}</p>
      <FeatureImportance
        features={results.ranking[0].feature_importance.map(f => ({
          feature: f.feature,
          importance: f.importance,
        }))}
        topN={15}
      />
    </div>
  );

  const shap = results.shap?.global_importance && (
    <div>
      <p className="os-rsec-caption">Impact moyen de chaque variable sur la prédiction (SHAP)</p>
      <FeatureImportance
        features={results.shap.global_importance.map(s => ({
          feature: s.feature,
          importance: s.mean_shap,
        }))}
        topN={15}
        showSign
        xLabel="Impact SHAP moyen"
      />
    </div>
  );

  const failed = results.failed.length > 0 && (
    <div className="flex flex-col gap-2">
      {results.failed.map((f, i) => (
        <p key={i} className="text-sm" style={{ color: 'var(--ui-text-secondary)' }}>
          <span className="font-medium" style={{ color: 'var(--ui-danger)' }}>{f.model_name}</span> : {f.error}
        </p>
      ))}
    </div>
  );

  return (
    <>
      <ModelVerdict {...results} />
      <ResultSections
        sections={[
          { key: 'ranking', label: `Classement (${results.ranking.length})`, content: ranking },
          { key: 'importance', label: 'Variables importantes', content: importance || null },
          { key: 'shap', label: 'Explicabilité SHAP', content: shap || null },
          {
            key: 'protocols',
            label: 'Protocoles',
            content: results.protocols && hasStructuredProtocol(results.protocols)
              ? <ProtocolTable comparison={results.protocols} /> : null,
          },
          { key: 'failed', label: `Échecs (${results.failed.length})`, content: failed || null },
        ]}
      />
    </>
  );
}
