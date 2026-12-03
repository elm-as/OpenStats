import React from 'react';
import { ArrowLeft, ChevronLeft, Play, Loader2 } from 'lucide-react';
import type { AnalysisCapability } from '../../types';
import { StationarityBadge } from './HypothesisResultsView';
import { getModelsForType } from './WizardTypes';
import { HelpTip } from '../ui/Tooltip';
import WizardContextualHelp from './WizardContextualHelp';

interface WizardConfigureStepProps {
  selectedAnalysis: AnalysisCapability;
  selectedCategory: string | null;
  configValues: Record<string, string>;
  setConfigValues: React.Dispatch<React.SetStateAction<Record<string, string>>>;
  selectedModels: string[];
  setSelectedModels: React.Dispatch<React.SetStateAction<string[]>>;
  candidateTargets: any[];
  capabilities: any;
  allColumns: string[];
  excludedSet: Set<string>;
  pipelineDetection?: any;
  error: string | null;
  isLoading: boolean;
  onBack: () => void;
  onRun: () => void;
}

/**
 * Formulaire de configuration borné à 640 px avec volet d'aide contextuelle à droite
 * (hypothèses et prérequis) et diagnostic de stationnarité tabulaire.
 */
export function WizardConfigureStep(props: WizardConfigureStepProps) {
  const { selectedAnalysis, configValues, setConfigValues } = props;

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault();
    props.onRun();
  };

  return (
    <div className="space-y-3">
      <div className="ui-panel px-3 py-2 flex items-center justify-between gap-2">
        <div className="min-w-0">
          <h2 className="font-semibold ui-t truncate" style={{ fontSize: 'var(--ui-fs-base)' }}>
            {selectedAnalysis.label}
          </h2>
        </div>
        <button type="button" onClick={props.onBack} className="ui-btn ui-btn-ghost ui-focusable shrink-0">
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Retour</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-[minmax(0,640px)_minmax(240px,1fr)] gap-4 items-start">
        <form
          onSubmit={handleSubmit}
          noValidate
          className="ui-panel p-4 space-y-3.5 w-full max-w-[640px]"
        >
          {selectedAnalysis.config_fields && selectedAnalysis.config_fields.length > 0 && (
            <div className="space-y-3">
              {selectedAnalysis.config_fields.map(field => (
                <div key={field.key}>
                  <label className="ui-label block mb-1">{field.label}</label>
                  {field.type === 'multiselect' ? (
                    <div
                      className="rounded-[var(--ui-radius-sm)] p-2 max-h-44 overflow-y-auto ui-scroll space-y-1"
                      style={{ background: 'var(--ui-bg-sunken)', border: '1px solid var(--ui-border)' }}
                    >
                      {field.options.length === 0 && (
                        <p className="ui-t-muted" style={{ fontSize: 'var(--ui-fs-xs)' }}>
                          Aucune option disponible
                        </p>
                      )}
                      {field.options.map(opt => {
                        const selected = (configValues[field.key] || '').split(',').filter(Boolean);
                        const isChecked = selected.includes(opt);
                        return (
                          <label
                            key={opt}
                            className="flex items-center gap-2 cursor-pointer px-2 py-1 rounded-[var(--ui-radius-sm)] transition-colors hover:bg-[var(--ui-bg-hover)]"
                            style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text)' }}
                          >
                            <input
                              type="checkbox"
                              checked={isChecked}
                              onChange={e => {
                                const next = e.target.checked
                                  ? [...selected, opt]
                                  : selected.filter(s => s !== opt);
                                setConfigValues({ ...configValues, [field.key]: next.join(',') });
                              }}
                            />
                            <span className="ui-mono">{opt}</span>
                          </label>
                        );
                      })}
                      {(configValues[field.key] || '').split(',').filter(Boolean).length > 0 && (
                        <p className="ui-t-accent ui-mono ui-num pt-1">
                          {(configValues[field.key] || '').split(',').filter(Boolean).length} sélectionnée(s)
                        </p>
                      )}
                    </div>
                  ) : (
                    <select
                      value={configValues[field.key] || ''}
                      onChange={e => setConfigValues({ ...configValues, [field.key]: e.target.value })}
                      className="ui-select ui-focusable w-full"
                      title={field.key}
                    >
                      <option value="">Sélectionner…</option>
                      {field.options.map(opt => (
                        <option key={opt} value={opt}>{opt}</option>
                      ))}
                    </select>
                  )}
                </div>
              ))}
            </div>
          )}

          {(selectedAnalysis.key === 'timeseries' || selectedAnalysis.key === 'timeseries_multivariate')
            && props.pipelineDetection?.profile?.stationarity_summary
            && props.pipelineDetection.profile.stationarity_summary !== 'unknown' && (
              <StationarityBadge
                summary={props.pipelineDetection.profile.stationarity_summary}
                orders={props.pipelineDetection.profile.integration_orders ?? {}}
                cointegrationLikely={props.pipelineDetection.profile.cointegration_likely ?? false}
                configCol={configValues.value_col ?? configValues.value_cols?.split(',')[0]}
              />
            )}

          {selectedAnalysis.key.startsWith('modeling_') && (
            <div className="space-y-3">
              <div>
                <label className="ui-label block mb-1">Variable cible (Y)</label>
                {props.candidateTargets.length > 0 && (
                  <div className="mb-2 flex flex-wrap items-center gap-1.5">
                    <span style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-muted)' }}>
                      Suggestions :
                    </span>
                    {props.candidateTargets.slice(0, 5).map(c => {
                      const active = configValues.target_column === c.column;
                      return (
                        <button
                          key={c.column}
                          type="button"
                          onClick={() => setConfigValues({ ...configValues, target_column: c.column })}
                          className={`ui-btn ui-focusable ${active ? 'ui-btn-primary' : ''}`}
                          style={{ height: 24, padding: '0 8px', fontSize: 'var(--ui-fs-xs)' }}
                        >
                          <span className="ui-mono">{c.column}</span>
                        </button>
                      );
                    })}
                  </div>
                )}
                <select
                  value={configValues.target_column || ''}
                  onChange={e => setConfigValues({ ...configValues, target_column: e.target.value })}
                  className="ui-select ui-focusable w-full"
                  title="Variable cible"
                >
                  <option value="">Sélectionner la variable à prédire…</option>
                  {Array.from(
                    new Set([
                      ...(selectedAnalysis.applicable_columns || []),
                      ...props.allColumns.filter(c => !props.excludedSet.has(c)),
                    ]),
                  ).map(col => (
                    <option key={col} value={col}>
                      {col}
                      {props.capabilities?.column_groups[col]
                        ? ` (${props.capabilities.column_groups[col]} classes)`
                        : ''}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="ui-label flex items-center gap-1.5 mb-1">
                  <span>Stratégie de séparation train / test</span>
                  <HelpTip
                    label="Stratégie train/test"
                    content="Automatique privilégie un découpage chronologique lorsqu'un axe temporel existe ; le découpage aléatoire évite les biais de dérive lorsque la série suit une tendance sans retards explicatifs."
                  />
                </label>
                <select
                  value={configValues.split_strategy || 'auto'}
                  onChange={e => setConfigValues({ ...configValues, split_strategy: e.target.value })}
                  className="ui-select ui-focusable w-full"
                  title="Stratégie train/test"
                >
                  <option value="auto">Automatique (temporelle si axe temps détecté)</option>
                  <option value="time">Chronologique (out-of-time)</option>
                  <option value="random">Mélange aléatoire (observations indépendantes)</option>
                </select>
              </div>

              <div>
                <label className="ui-label block mb-1.5">Algorithmes (vide = tous)</label>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-1.5">
                  {getModelsForType(selectedAnalysis.key).map(m => (
                    <label
                      key={m.key}
                      className="flex items-center gap-2 cursor-pointer px-2 py-1.5 rounded-[var(--ui-radius-sm)] transition-colors hover:bg-[var(--ui-bg-hover)]"
                      style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text)' }}
                    >
                      <input
                        type="checkbox"
                        checked={props.selectedModels.includes(m.key)}
                        onChange={e => {
                          if (e.target.checked) props.setSelectedModels([...props.selectedModels, m.key]);
                          else props.setSelectedModels(props.selectedModels.filter(k => k !== m.key));
                        }}
                      />
                      <span>{m.label}</span>
                    </label>
                  ))}
                </div>
              </div>
            </div>
          )}

          {props.error && (
            <div
              role="alert"
              className="px-3 py-2 rounded-[var(--ui-radius-sm)] ui-t-danger"
              style={{
                background: 'var(--ui-danger-soft)',
                borderLeft: '2px solid var(--ui-danger)',
                fontSize: 'var(--ui-fs-xs)',
              }}
            >
              {props.error}
            </div>
          )}

          <div className="pt-2 flex items-center gap-2" style={{ borderTop: '1px solid var(--ui-border)' }}>
            <button type="button" onClick={props.onBack} className="ui-btn ui-focusable">
              <ChevronLeft className="w-3.5 h-3.5" />
              <span>Retour</span>
            </button>
            <button
              type="submit"
              disabled={props.isLoading}
              className="ui-btn ui-btn-primary ui-focusable"
            >
              {props.isLoading ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  <span>Calcul en cours…</span>
                </>
              ) : (
                <>
                  <Play className="w-3.5 h-3.5" />
                  <span>Exécuter l&apos;analyse</span>
                </>
              )}
            </button>
          </div>
        </form>

        <WizardContextualHelp analysis={selectedAnalysis} />
      </div>
    </div>
  );
}
