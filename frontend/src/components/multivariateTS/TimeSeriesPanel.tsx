import { useState } from 'react';
import type { TimeSeriesResults } from '../../types';
import {
  TrendingUp, Activity, AlertTriangle, Trophy,
} from 'lucide-react';
import { TSForecast, TSDecomposition, ACFPlot, QQPlot } from '../viz';
import { Card, Badge, Section } from '../ui';

interface Props {
  results: TimeSeriesResults;
  valueCol: string;
}

/** Résultat d'une série univariée ; le calcul est lancé par le bouton « Exécuter » de l'atelier. */
export default function TimeSeriesPanel({ results, valueCol }: Props) {
  const [choisi, setSelectedModel] = useState<string | null>(null);
  const selectedModel = choisi && results.models[choisi] ? choisi : results.best_model || null;

  const currentModelResult = selectedModel ? results.models[selectedModel] : null;

  return (
    <div className="section">
      {/* Overview strip */}
      <div className="ui-panel px-4 py-2.5 flex flex-wrap items-center gap-x-6 gap-y-1.5 text-xs ui-num">
        <span><span className="ui-t-muted">Observations :</span> <strong>{results.n_observations.toLocaleString()}</strong></span>
        <span><span className="ui-t-muted">Fréquence :</span> <strong>{results.frequency}</strong></span>
        <span>
          <span className="ui-t-muted">Saisonnalité :</span>{' '}
          <strong>{results.seasonal_period}</strong> ({results.seasonal_period > 1 ? 'détectée' : 'aucune'})
        </span>
        <span>
          <span className="ui-t-muted">Stationnarité :</span>{' '}
          <strong className={results.stationarity.is_stationary ? 'text-emerald-400' : 'text-amber-400'}>
            {results.stationarity.is_stationary ? 'OK' : 'Non'}
          </strong>
        </span>
      </div>

      {/* Stationnarité détails */}
      <Section
        title="Tests de stationnarité"
        icon={<AlertTriangle className="w-4 h-4 text-amber-400" />}
        subtitle={results.stationarity.conclusion}
      >
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {'adf' in results.stationarity && !('error' in (results.stationarity.adf as any)) && (
            <div className="ui-panel p-3.5">
              <p className="text-xs text-muted mb-1.5">ADF (H₀ : non-stationnaire)</p>
              <div className="ui-num text-xs space-y-1">
                <div className="text-default">stat = <span className="text-strong">{(results.stationarity.adf as any).statistic}</span></div>
                <div>p = <span className={(results.stationarity.adf as any).p_value < 0.05 ? 'text-emerald-400 font-bold' : 'text-red-400'}>
                  {(results.stationarity.adf as any).p_value < 0.001 ? '< 0.001' : (results.stationarity.adf as any).p_value}
                </span></div>
              </div>
              <p className="text-xs text-muted mt-1.5">{(results.stationarity.adf as any).interpretation}</p>
            </div>
          )}
          {'kpss' in results.stationarity && !('error' in (results.stationarity.kpss as any)) && (
            <div className="ui-panel p-3.5">
              <p className="text-xs text-muted mb-1.5">KPSS (H₀ : stationnaire)</p>
              <div className="ui-num text-xs space-y-1">
                <div className="text-default">stat = <span className="text-strong">{(results.stationarity.kpss as any).statistic}</span></div>
                <div>p = <span className={(results.stationarity.kpss as any).p_value > 0.05 ? 'text-emerald-400 font-bold' : 'text-red-400'}>
                  {(results.stationarity.kpss as any).p_value}
                </span></div>
              </div>
              <p className="text-xs text-muted mt-1.5">{(results.stationarity.kpss as any).interpretation}</p>
            </div>
          )}
        </div>
      </Section>

      {/* Décomposition Plotly stacked */}
      {results.decomposition &&
        !('error' in results.decomposition) &&
        Array.isArray(results.decomposition.observed) && (
        <Section
          title="Décomposition de la série"
          icon={<Activity className="w-4 h-4 text-accent-400" />}
          subtitle={`Modèle ${results.decomposition.model} • période ${results.decomposition.period}`}
        >
          <Card noPadding className="!p-0">
            <TSDecomposition
              dates={results.decomposition.dates ?? []}
              observed={(results.decomposition.observed ?? []).map(v => v ?? NaN)}
              trend={(results.decomposition.trend ?? []).map(v => v ?? NaN)}
              seasonal={(results.decomposition.seasonal ?? []).map(v => v ?? NaN)}
              residuals={(results.decomposition.residual ?? []).map(v => v ?? 0)}
            />
          </Card>
        </Section>
      )}

      {/* Model ranking */}
      {Array.isArray(results.ranking) && results.ranking.length > 0 && (
        <Section
          title="Classement des modèles"
          icon={<Trophy className="w-4 h-4 text-amber-400" />}
          subtitle="Sélectionnez un modèle pour voir ses prévisions"
        >
          <div className="space-y-1.5">
            {results.ranking.map((r, i) => {
              const active = selectedModel === r.key;
              return (
                <button
                  key={r.key}
                  onClick={() => setSelectedModel(r.key)}
                  className={`w-full text-left px-3 py-2.5 rounded border transition-colors ${
 active
 ? 'border-accent-500/40 bg-accent-500/10'
 : 'border-white/10 bg-white/[0.02] hover:bg-white/[0.04]'
 }`}
                >
                  <div className="flex items-center justify-between gap-3">
                    <div className="flex items-center gap-3">
                      {i === 0 ? (
                        <Trophy className="w-3.5 h-3.5 text-amber-400" />
                      ) : (
                        <span className="w-4 text-center text-xs text-muted ui-num">#{i + 1}</span>
                      )}
                      <span
                        className="font-medium text-xs"
                        style={{ color: active ? 'var(--ui-accent-text)' : 'var(--ui-text)' }}
                      >
                        {r.model}
                      </span>
                    </div>
                    <div className="flex items-center gap-3 text-xs ui-num">
                      <span className="text-muted">AIC <span className="text-default">{r.aic != null ? r.aic.toFixed(1) : '–'}</span></span>
                      {r.bic != null && <span className="text-muted">BIC <span className="text-default">{r.bic.toFixed(1)}</span></span>}
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        </Section>
      )}

      {/* Prévision du modèle choisi */}
      {currentModelResult && !currentModelResult.error && (
        <Section
          title={
            <>
              {currentModelResult.model}
              {currentModelResult.order && <span className="text-muted ml-1 text-xs">({currentModelResult.order.join(',')})</span>}
              {currentModelResult.seasonal_order && <span className="text-muted ml-1 text-xs">× ({currentModelResult.seasonal_order.join(',')})</span>}
            </>
          }
          icon={<TrendingUp className="w-4 h-4 text-accent-400" />}
        >
          <Card>
            <div className="flex flex-wrap gap-2 mb-4 ui-num">
              {currentModelResult.aic != null && <Badge variant="info">AIC {currentModelResult.aic.toFixed(2)}</Badge>}
              {currentModelResult.bic != null && <Badge variant="info">BIC {currentModelResult.bic.toFixed(2)}</Badge>}
              {currentModelResult.residuals_mean != null && <Badge variant="neutral">Résidus μ {currentModelResult.residuals_mean.toFixed(4)}</Badge>}
              {currentModelResult.residuals_std != null && <Badge variant="neutral">Résidus σ {currentModelResult.residuals_std.toFixed(4)}</Badge>}
            </div>

            {currentModelResult.history && currentModelResult.forecast && (
              <TSForecast
                history={{
                  dates: currentModelResult.history.dates ?? [],
                  values: (currentModelResult.history.values ?? []).map(v => v ?? NaN),
                }}
                fitted={Array.isArray(currentModelResult.history.fitted) ? {
                  dates: currentModelResult.history.dates ?? [],
                  values: currentModelResult.history.fitted.map(v => v ?? NaN),
                } : undefined}
                forecast={{
                  dates: currentModelResult.forecast.dates ?? [],
                  values: (
                    currentModelResult.forecast.values ??
                    (currentModelResult.forecast as any).mean ??
                    []
                  ).map((v: number | null) => v ?? NaN),
                  lower: (
                    currentModelResult.forecast.lower_ci ??
                    (currentModelResult.forecast as any).lower
                  )?.map((v: number | null) => v ?? NaN),
                  upper: (
                    currentModelResult.forecast.upper_ci ??
                    (currentModelResult.forecast as any).upper
                  )?.map((v: number | null) => v ?? NaN),
                }}
                yLabel={valueCol}
              />
            )}
          </Card>

          {(currentModelResult as any).residuals && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-4">
              {(currentModelResult as any).acf && (
                <Card>
                  <h4 className="text-strong mb-3 text-sm">ACF des résidus</h4>
                  <ACFPlot
                    values={(currentModelResult as any).acf}
                    sampleSize={results.n_observations}
                    type="ACF"
                  />
                </Card>
              )}
              <Card>
                <h4 className="text-strong mb-3 text-sm">Q-Q plot des résidus</h4>
                <QQPlot values={(currentModelResult as any).residuals} />
              </Card>
            </div>
          )}
        </Section>
      )}

      {currentModelResult?.error && (
        <Card className="!bg-red-500/5 !border-red-500/30">
          <p className="text-red-300 text-sm">{currentModelResult.error}</p>
        </Card>
      )}
    </div>
  );
}
