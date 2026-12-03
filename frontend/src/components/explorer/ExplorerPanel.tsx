import { useEffect } from 'react';
import { Compass, Play, Square, RotateCcw, Search } from 'lucide-react';
import { useStatus } from '../shell/StatusBar';
import { EmptyState, ErrorState, SegmentedControl, StatusDot } from '../ui';
import { HelpTip } from '../ui/Tooltip';
import FindingCard from './FindingCard';
import { ExplorerSkeleton } from './ExplorerSkeleton';
import { CovariateRanking, HonestyPanel, ProbePlan, ReasoningTrace } from './ExplorerTrace';
import { factLabel } from './explorerTypes';
import { useExplorer } from './useExplorer';

interface Props {
  datasetId: string;
  datasetName?: string;
}

type BudgetKey = '10' | '25' | '60';

const BUDGET_OPTIONS: readonly { value: BudgetKey; label: string }[] = [
  { value: '10', label: 'Rapide' },
  { value: '25', label: 'Standard' },
  { value: '60', label: 'Approfondi' },
];

function toBudgetKey(seconds: number): BudgetKey {
  if (seconds <= 15) return '10';
  if (seconds >= 45) return '60';
  return '25';
}

/**
 * Explorateur statistique adaptatif (FDR).
 * Contrôle par segmented control, découvertes dépliables et timeline verticale de raisonnement.
 */
export default function ExplorerPanel({ datasetId, datasetName }: Props) {
  const {
    capabilities, loadingCapabilities, target, setTarget, budget, setBudget,
    running, trace, facts, findings, result, error,
    run, stop, reset,
  } = useExplorer(datasetId);

  const budgetKey = toBudgetKey(budget);
  const { setStatus } = useStatus();

  useEffect(() => {
    if (running) {
      const current = trace.find(t => t.status === 'running');
      setStatus({
        busy: true,
        message: current ? `${current.label}…` : 'Exploration en cours…',
        items: [
          { id: 'probes', label: `${trace.filter(t => t.status !== 'running').length} sondes` },
          { id: 'found', label: `${findings.length} trouvée(s)`, tone: findings.length ? 'accent' : 'neutral' },
        ],
      });
    } else if (result) {
      setStatus({
        busy: false,
        message: null,
        items: [
          { id: 'probes', label: `${result.summary.probes_run}/${result.summary.probes_available} sondes` },
          { id: 'tested', label: `${result.summary.hypotheses_tested} testées` },
          {
            id: 'fdr',
            label: `${result.summary.surviving_fdr} retenues`,
            tone: result.summary.surviving_fdr > 0 ? 'success' : 'neutral',
          },
          { id: 'time', label: `${result.elapsed_sec.toFixed(1)} s` },
        ],
      });
    } else {
      setStatus({ busy: false, message: null, items: [] });
    }
  }, [running, trace, findings.length, result, setStatus]);

  useEffect(() => () => setStatus({ busy: false, message: null, items: [] }), [setStatus]);

  const columns = capabilities?.columns
    ? [
        ...capabilities.columns.numeric,
        ...capabilities.columns.categorical,
        ...capabilities.columns.temporal,
      ]
    : [];
  const started = trace.length > 0 || result !== null;

  return (
    <div className="flex flex-col" style={{ gap: 'var(--ui-gap-3)' }}>
      <div
        className="ui-panel flex items-center flex-wrap"
        style={{ padding: 'var(--ui-gap-2) var(--ui-pad-x)', gap: 'var(--ui-gap-3)' }}
      >
        <div className="flex items-center gap-2">
          <Compass className="w-4 h-4" style={{ color: 'var(--ui-accent)' }} />
          <span className="font-semibold" style={{ fontSize: 'var(--ui-fs-base)' }}>Explorateur</span>
        </div>

        <label className="flex items-center gap-2">
          <span className="ui-label">Cible</span>
          <select
            value={target ?? ''}
            onChange={e => { setTarget(e.target.value || null); reset(); }}
            disabled={running || loadingCapabilities}
            className="ui-select ui-focusable"
            style={{ minWidth: 180 }}
          >
            <option value="">Sans cible (exploration libre)</option>
            {columns.map(col => <option key={col} value={col}>{col}</option>)}
          </select>
        </label>

        <div className="flex items-center gap-2">
          <span className="ui-label">Budget</span>
          <SegmentedControl<BudgetKey>
            value={budgetKey}
            onChange={val => !running && setBudget(Number(val))}
            ariaLabel="Budget d'exploration"
            options={BUDGET_OPTIONS.map(opt => ({ ...opt, disabled: running }))}
          />
        </div>

        <div className="flex-1" />

        {started && !running && (
          <button type="button" onClick={reset} className="ui-btn ui-btn-ghost ui-focusable" title="Effacer la session">
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Effacer</span>
          </button>
        )}

        {running ? (
          <button type="button" onClick={stop} className="ui-btn ui-focusable">
            <Square className="w-3.5 h-3.5" />
            <span>Arrêter</span>
          </button>
        ) : (
          <button type="button" onClick={() => run(budget)} className="ui-btn ui-btn-primary ui-focusable">
            <Play className="w-3.5 h-3.5" />
            <span>{started ? 'Relancer' : 'Explorer'}</span>
          </button>
        )}
      </div>

      {facts.length > 0 && (
        <div
          className="ui-panel flex items-center flex-wrap gap-3"
          style={{ padding: 'var(--ui-gap-2) var(--ui-pad-x)' }}
        >
          <span className="ui-label shrink-0">Faits établis</span>
          {facts.map(fact => (
            <StatusDot key={fact} tone="accent" label={factLabel(fact)} />
          ))}
        </div>
      )}

      {error && (
        <ErrorState
          compact
          title="Exploration interrompue"
          description={error}
          onRetry={() => run(budget)}
        />
      )}

      <div
        className="grid items-start"
        style={{ gap: 'var(--ui-gap-3)', gridTemplateColumns: 'minmax(0, 1fr) 316px' }}
      >
        <div className="flex flex-col min-w-0" style={{ gap: 'var(--ui-gap-2)' }}>
          {result && (
            <HonestyPanel
              tested={result.summary.hypotheses_tested}
              surviving={result.summary.surviving_fdr}
              descriptive={result.summary.descriptive_findings}
              probesRun={result.summary.probes_run}
              probesAvailable={result.summary.probes_available}
              elapsed={result.elapsed_sec}
              budgetExhausted={result.budget_exhausted}
            />
          )}

          {findings.length > 0 ? (
            <>
              <div className="flex items-center justify-between px-0.5">
                <span className="ui-label">
                  {result ? 'Découvertes, classées par intérêt' : 'Découvertes en cours'}
                </span>
                <span className="ui-mono ui-num ui-t-faint">{findings.length}</span>
              </div>
              <div className="flex flex-col" style={{ gap: 'var(--ui-gap-1)' }}>
                {findings.map((finding, index) => (
                  <FindingCard
                    key={`${finding.probe}-${finding.kind}-${finding.variables.join('-')}-${index}`}
                    finding={finding}
                    rank={index + 1}
                  />
                ))}
              </div>
            </>
          ) : running ? (
            <ExplorerSkeleton />
          ) : (
            <EmptyState
              icon={<Search />}
              title={started ? 'Aucune découverte retenue' : 'Prêt à explorer'}
              description={
                started
                  ? 'Aucune relation dépassant le seuil FDR 5 % n’a été retenue sur cette session.'
                  : `Sélectionnez une variable cible dans ${datasetName ?? 'ce jeu'} puis lancez la recherche adaptative.`
              }
            />
          )}
        </div>

        <aside className="flex flex-col" style={{ gap: 'var(--ui-gap-2)', position: 'sticky', top: 0 }}>
          <Panel title="Raisonnement" badge={trace.length ? `${trace.length}` : undefined}>
            <ReasoningTrace trace={trace} running={running} />
          </Panel>

          <Panel
            title="Variables informatives"
            badge={
              <span className="inline-flex items-center gap-1">
                <span className="ui-mono">IM</span>
                <HelpTip
                  label="Information mutuelle"
                  content="Information mutuelle (IM) : mesure la dépendance linéaire et non linéaire avec la cible."
                />
              </span>
            }
          >
            <CovariateRanking ranking={result?.covariate_ranking ?? capabilities?.covariate_ranking ?? []} />
          </Panel>

          {capabilities && (
            <Panel title="Plan d’analyse" badge={`${capabilities.n_admissible}/${capabilities.probes.length}`}>
              <ProbePlan probes={capabilities.probes} />
            </Panel>
          )}

          {result && result.notes.length > 0 && (
            <Panel title="Réserves">
              <ul className="flex flex-col" style={{ gap: 6 }}>
                {result.notes.map((note, index) => (
                  <li key={index} className="ui-t-muted flex gap-1.5" style={{ fontSize: 'var(--ui-fs-xs)', lineHeight: 1.5 }}>
                    <span style={{ color: 'var(--ui-warning)' }}>•</span>
                    <span>{note}</span>
                  </li>
                ))}
              </ul>
            </Panel>
          )}
        </aside>
      </div>
    </div>
  );
}

function Panel({ title, badge, children }: { title: string; badge?: React.ReactNode; children: React.ReactNode }) {
  return (
    <section className="ui-panel overflow-hidden">
      <header className="ui-panel-header">
        <span>{title}</span>
        {badge && <span className="ui-mono ui-num">{badge}</span>}
      </header>
      <div className="ui-scroll" style={{ padding: 'var(--ui-gap-2) var(--ui-pad-x)', maxHeight: 380, overflowY: 'auto' }}>
        {children}
      </div>
    </section>
  );
}
