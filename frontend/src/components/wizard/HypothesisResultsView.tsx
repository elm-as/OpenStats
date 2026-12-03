import { useState } from 'react';
import { useDispatch } from 'react-redux';
import { GitCompare, Bookmark, Check } from 'lucide-react';
import type { TestResult } from '../../types';
import type { StationarityResult } from '../../store/api';
import { addPinnedItem } from '../../store/slices/pinnedNotesSlice';
import { StatusDot } from '../ui';

export function HypothesisTestResults(props: {
  result: TestResult;
  config: Record<string, string>;
}) {
  const { result, config } = props;
  const dispatch = useDispatch();
  const [pinned, setPinned] = useState(false);

  const handlePin = () => {
    dispatch(
      addPinnedItem({
        title: `${result.test} (${config.value_col || config.col1 || 'Variables'})`,
        category: 'test',
        badge: `p = ${result.p_value < 0.0001 ? '< 0.0001' : result.p_value.toFixed(4)} (${result.significant ? 'H₀ rejetée' : 'H₀ non rejetée'})`,
        details: `Statistique: ${result.statistic.toFixed(4)} | Interprétation: ${result.interpretation || 'N/A'}`,
      }),
    );
    setPinned(true);
    setTimeout(() => setPinned(false), 2000);
  };

  return (
    <div className="space-y-3">
      <section className="ui-panel overflow-hidden">
        <header className="ui-panel-header">
          <span className="flex items-center gap-2.5" style={{ color: 'var(--ui-text)' }}>
            <GitCompare className="w-3.5 h-3.5" style={{ color: 'var(--ui-accent)' }} />
            <span>{result.test}</span>
            <StatusDot
              tone={result.significant ? 'success' : 'neutral'}
              label={result.significant ? 'Significatif' : 'Non significatif'}
            />
          </span>
          <button
            type="button"
            onClick={handlePin}
            className="ui-btn ui-focusable"
            title="Épingler ce résultat au carnet de bord"
          >
            {pinned ? <Check className="w-3.5 h-3.5 ui-t-success" /> : <Bookmark className="w-3.5 h-3.5" />}
            <span>{pinned ? 'Épinglé' : 'Épingler'}</span>
          </button>
        </header>

        <div className="overflow-x-auto ui-scroll">
          <table className="ui-table w-full">
            <thead>
              <tr>
                <th className="ui-th-num">Statistique</th>
                <th className="ui-th-num">p-value</th>
                <th className="ui-th-num">Seuil α</th>
                <th>Décision</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="ui-td-num font-semibold">{result.statistic.toFixed(4)}</td>
                <td
                  className="ui-td-num font-semibold"
                  style={{ color: result.p_value < 0.05 ? 'var(--ui-success)' : undefined }}
                >
                  {result.p_value < 0.0001 ? '< 0.0001' : result.p_value.toFixed(4)}
                </td>
                <td className="ui-td-num">0.05</td>
                <td>
                  <StatusDot
                    tone={result.significant ? 'success' : 'warning'}
                    label={result.significant ? 'H₀ rejetée' : 'H₀ non rejetée'}
                  />
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        {result.effect_size && Object.keys(result.effect_size).length > 0 && (
          <div
            className="px-3 py-2 flex flex-wrap items-center gap-3"
            style={{ borderTop: '1px solid var(--ui-border)' }}
          >
            <span className="ui-label">Taille d’effet</span>
            {Object.entries(result.effect_size).map(([key, val]) => (
              <span key={key} className="ui-mono ui-num ui-t-accent">
                {key} = {typeof val === 'number' ? val.toFixed(4) : String(val)}
              </span>
            ))}
          </div>
        )}

        {result.interpretation && (
          <div
            className="px-3 py-2.5 ui-t-secondary"
            style={{
              borderTop: '1px solid var(--ui-border)',
              background: 'var(--ui-bg-sunken)',
              fontSize: 'var(--ui-fs-xs)',
              lineHeight: 1.55,
            }}
          >
            <strong className="ui-t">Interprétation :</strong> {result.interpretation}
          </div>
        )}
      </section>
    </div>
  );
}

/**
 * Tableau compact de diagnostic de stationnarité :
 * variable | ordre d'intégration | p (ADF), sans pastilles bordées.
 */
export function StationarityBadge(props: {
  summary: string;
  orders: Record<
    string,
    { order: number; is_stationary: boolean; adf_p: number | null; kpss_p: number | null }
  >;
  cointegrationLikely: boolean;
  configCol?: string;
}) {
  const entries = Object.entries(props.orders);

  const metaMap: Record<string, { tone: 'success' | 'info' | 'warning'; title: string; rec: string }> = {
    all_stationary: {
      tone: 'success',
      title: 'Séries stationnaires I(0)',
      rec: 'VAR en niveaux ou ARIMA d = 0.',
    },
    all_nonstationary: {
      tone: props.cointegrationLikely ? 'info' : 'warning',
      title: props.cointegrationLikely
        ? `${entries.length} séries I(1) — cointégration probable`
        : 'Séries non-stationnaires I(1)',
      rec: props.cointegrationLikely ? 'VECM recommandé.' : 'ARIMA d = 1 ou VAR en différences.',
    },
    mixed: {
      tone: 'info',
      title: 'Stationnarité mixte I(0) / I(1)',
      rec: 'ARDL recommandé.',
    },
  };

  const meta = metaMap[props.summary] ?? metaMap.all_nonstationary;
  const focusCol = props.configCol && props.orders[props.configCol];

  return (
    <div
      className="rounded-[var(--ui-radius-sm)] overflow-hidden"
      style={{ background: 'var(--ui-bg-sunken)', border: '1px solid var(--ui-border)' }}
    >
      <div
        className="px-3 py-2 flex items-center justify-between gap-2 flex-wrap"
        style={{ borderBottom: entries.length > 0 ? '1px solid var(--ui-border)' : undefined }}
      >
        <StatusDot tone={meta.tone} label={meta.title} />
        <span style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-muted)' }}>
          {meta.rec}
        </span>
      </div>

      {entries.length > 0 && (
        <div className="overflow-x-auto ui-scroll">
          <table className="ui-table w-full">
            <thead>
              <tr>
                <th>Variable</th>
                <th>Ordre d’intégration</th>
                <th className="ui-th-num">p (ADF)</th>
              </tr>
            </thead>
            <tbody>
              {entries.slice(0, 8).map(([col, info]) => {
                const isFocus = col === props.configCol;
                const tone = info.order === 0 ? 'success' : info.order === 1 ? 'warning' : 'danger';
                return (
                  <tr
                    key={col}
                    style={isFocus ? { background: 'var(--ui-bg-col-selected)' } : undefined}
                  >
                    <td className="ui-mono" style={{ color: isFocus ? 'var(--ui-text)' : 'var(--ui-text-secondary)' }}>
                      {col}
                    </td>
                    <td>
                      <StatusDot tone={tone} label={`I(${info.order})`} />
                    </td>
                    <td className="ui-td-num">
                      {info.adf_p !== null ? (info.adf_p < 0.001 ? '< 0.001' : info.adf_p.toFixed(3)) : '—'}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {focusCol && (
        <p
          className="px-3 py-2 ui-num"
          style={{
            borderTop: '1px solid var(--ui-border)',
            fontSize: 'var(--ui-fs-xs)',
            color: focusCol.order > 0 ? 'var(--ui-warning)' : 'var(--ui-success)',
          }}
        >
          <strong className="ui-mono">{props.configCol}</strong> :{' '}
          {focusCol.order === 0
            ? 'stationnaire (d = 0).'
            : `non-stationnaire I(${focusCol.order}) — ${focusCol.order} différenciation(s) recommandée(s).`}
        </p>
      )}
    </div>
  );
}

function TestResultRow(props: {
  name: string;
  data: any;
  h0: string;
  nObs: number;
}) {
  const fmtVal = (v: number | undefined) => (v !== undefined ? v.toFixed(4) : '—');
  const { name, data, h0, nObs } = props;
  if (!data || data.error) {
    return (
      <tr>
        <td className="font-semibold">{name}</td>
        <td colSpan={5} className="ui-t-danger">{data?.error ?? 'Erreur inconnue'}</td>
      </tr>
    );
  }
  return (
    <tr>
      <td>
        <div className="font-medium ui-t">{name}</div>
        <div className="ui-t-faint" style={{ fontSize: 'var(--ui-fs-xs)' }}>H₀ : {h0}</div>
      </td>
      <td className="ui-td-num font-semibold">{fmtVal(data.statistic)}</td>
      <td
        className="ui-td-num font-semibold"
        style={{ color: data.is_stationary ? 'var(--ui-success)' : 'var(--ui-warning)' }}
      >
        {data.p_value < 0.0001 ? '< 0.0001' : fmtVal(data.p_value)}
      </td>
      <td className="ui-td-num">{data.lags_used ?? '—'}</td>
      <td className="ui-td-num">{data.n_obs ?? nObs}</td>
      <td>
        <StatusDot tone={data.is_stationary ? 'success' : 'warning'} label={data.interpretation} />
      </td>
    </tr>
  );
}

export function StationarityResults({ result }: { result: StationarityResult }) {
  return (
    <div className="space-y-3">
      <section className="ui-panel overflow-hidden">
        <header className="ui-panel-header">
          <span className="flex items-center gap-2.5" style={{ color: 'var(--ui-text)' }}>
            <StatusDot
              tone={result.is_stationary ? 'success' : 'warning'}
              label={result.is_stationary ? 'Stationnaire' : 'Non-stationnaire'}
            />
            <span className="ui-mono">{result.column}</span>
          </span>
          <span className="ui-mono ui-num ui-t-muted">{result.n_obs.toLocaleString('fr-FR')} obs.</span>
        </header>

        <div className="overflow-x-auto ui-scroll">
          <table className="ui-table w-full">
            <thead>
              <tr>
                <th>Test</th>
                <th className="ui-th-num">Statistique</th>
                <th className="ui-th-num">p-value</th>
                <th className="ui-th-num">Lags</th>
                <th className="ui-th-num">n</th>
                <th>Verdict</th>
              </tr>
            </thead>
            <tbody>
              <TestResultRow
                name="ADF (Augmented Dickey-Fuller)"
                data={result.adf}
                h0="Racine unitaire (non-stationnaire)"
                nObs={result.n_obs}
              />
              <TestResultRow
                name="KPSS (Kwiatkowski-Phillips-Schmidt-Shin)"
                data={result.kpss}
                h0="Série stationnaire"
                nObs={result.n_obs}
              />
            </tbody>
          </table>
        </div>

        <div
          className="px-3 py-2.5 ui-t-secondary"
          style={{ borderTop: '1px solid var(--ui-border)', fontSize: 'var(--ui-fs-xs)', lineHeight: 1.55 }}
        >
          {result.conclusion}
        </div>
      </section>
    </div>
  );
}
