import { CheckCircle2, Lock, MinusCircle, Unlock, Timer } from 'lucide-react';
import { HelpTip } from '../ui/Tooltip';
import { factLabel, type CovariateScore, type ProbeInfo, type TraceStep } from './explorerTypes';

function getStepDotColor(status: TraceStep['status']): string {
  if (status === 'running') return 'var(--ui-accent)';
  if (status === 'success') return 'var(--ui-status-ok)';
  if (status === 'error') return 'var(--ui-status-err)';
  return 'var(--ui-text-faint)';
}

/**
 * Raisonnement en direct présenté en timeline verticale sobre.
 * Chaque sonde apparaît comme un jalon relié par un rail vertical continu.
 */
export function ReasoningTrace({ trace, running }: { trace: TraceStep[]; running: boolean }) {
  if (trace.length === 0) {
    return (
      <p className="ui-t-faint py-5 text-center" style={{ fontSize: 'var(--ui-fs-xs)' }}>
        {running ? 'Préparation du contexte…' : 'Le raisonnement s’affichera ici pendant la recherche.'}
      </p>
    );
  }

  return (
    <ol
      className="relative space-y-2.5 pl-4 ml-1.5"
      style={{ borderLeft: '2px solid var(--ui-border-strong)' }}
    >
      {trace.map((step, index) => {
        const dotColor = getStepDotColor(step.status);
        const isRunning = step.status === 'running';

        return (
          <li
            key={`${step.key}-${index}`}
            className="relative rounded-[var(--ui-radius-sm)] px-2 py-1.5 transition-colors"
            style={{ background: isRunning ? 'var(--ui-bg-raised)' : 'transparent' }}
          >
            <span
              aria-hidden="true"
              className={`absolute -left-[22px] top-2.5 w-2.5 h-2.5 rounded-full ${isRunning ? 'animate-pulse' : ''}`}
              style={{
                background: dotColor,
                boxShadow: '0 0 0 2px var(--ui-bg-panel)',
              }}
            />

            <div className="min-w-0">
              <div className="flex items-baseline gap-2 flex-wrap">
                <span className="font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-xs)' }}>
                  {step.label}
                </span>
                {step.durationMs !== undefined && (
                  <span className="ui-mono ui-num ui-t-faint">{step.durationMs} ms</span>
                )}
                {step.nFindings !== undefined && step.nFindings > 0 && (
                  <span className="ui-mono ui-num ui-t-success font-medium">
                    +{step.nFindings} découverte{step.nFindings > 1 ? 's' : ''}
                  </span>
                )}
              </div>

              {step.triggeredBy.length > 0 ? (
                <p className="ui-t-accent mt-0.5 flex items-center gap-1" style={{ fontSize: 'var(--ui-fs-xs)' }}>
                  <Unlock className="w-3 h-3 shrink-0" />
                  <span>Débloquée par : {step.triggeredBy.map(factLabel).join(', ')}</span>
                </p>
              ) : (
                <p className="ui-t-faint mt-0.5" style={{ fontSize: 'var(--ui-fs-xs)', lineHeight: 1.45 }}>
                  {step.explains}
                </p>
              )}

              {step.error && (
                <p className="ui-t-danger mt-0.5" style={{ fontSize: 'var(--ui-fs-xs)' }}>
                  {step.error}
                </p>
              )}
            </div>
          </li>
        );
      })}
    </ol>
  );
}

/** Classement des covariables : la réponse à « sur quoi je vais chercher ». */
export function CovariateRanking({ ranking }: { ranking: CovariateScore[] }) {
  if (ranking.length === 0) {
    return (
      <p className="ui-t-faint" style={{ fontSize: 'var(--ui-fs-xs)' }}>
        Choisissez une cible pour classer les variables.
      </p>
    );
  }

  return (
    <ul className="space-y-2">
      {ranking.slice(0, 10).map(item => (
        <li key={item.column} className="flex items-center gap-2.5">
          <span
            className="ui-mono ui-t-secondary truncate shrink-0 max-w-[144px]"
            title={item.column}
          >
            {item.column}
          </span>
          <span className="flex-1 h-1.5 rounded-full overflow-hidden" style={{ background: 'var(--ui-bg-raised)' }}>
            <span
              className="block h-full transition-all"
              style={{
                width: `${Math.max(4, Math.round(item.mutual_info * 100))}%`,
                background: 'var(--ui-accent)',
                transitionDuration: 'var(--ui-dur-base)',
              }}
            />
          </span>
          <span className="ui-mono ui-t-muted ui-num w-9 text-right shrink-0">
            {item.mutual_info.toFixed(2)}
          </span>
        </li>
      ))}
    </ul>
  );
}

/** Le plan : ce qui est possible d'emblée, et ce qui attend un résultat. */
export function ProbePlan({ probes }: { probes: ProbeInfo[] }) {
  const admissible = probes.filter(p => p.admissible);
  const excluded = probes.filter(p => !p.admissible);

  return (
    <div className="space-y-3">
      <ul className="space-y-2">
        {admissible.map(probe => (
          <li key={probe.key} className="flex items-start gap-2">
            {probe.gated ? (
              <Lock className="w-3.5 h-3.5 ui-t-warning shrink-0 mt-0.5" />
            ) : (
              <CheckCircle2 className="w-3.5 h-3.5 ui-t-success shrink-0 mt-0.5" />
            )}
            <div className="min-w-0">
              <p className="font-medium ui-t-secondary leading-tight" style={{ fontSize: 'var(--ui-fs-xs)' }}>
                {probe.label}
              </p>
              <p className="ui-t-faint leading-snug mt-0.5" style={{ fontSize: 'var(--ui-fs-xs)' }}>
                {probe.gated
                  ? `Attend : ${probe.triggered_by.map(factLabel).join(' ou ')}`
                  : probe.explains}
              </p>
            </div>
          </li>
        ))}
      </ul>

      {excluded.length > 0 && (
        <details className="pt-1">
          <summary className="ui-t-faint cursor-pointer hover:ui-t-muted transition-colors" style={{ fontSize: 'var(--ui-fs-xs)' }}>
            {excluded.length} sonde{excluded.length > 1 ? 's' : ''} sans objet sur ce dataset
          </summary>
          <ul className="mt-2 space-y-1 pl-1">
            {excluded.map(probe => (
              <li key={probe.key} className="ui-t-faint flex items-center gap-1.5" style={{ fontSize: 'var(--ui-fs-xs)' }}>
                <MinusCircle className="w-3 h-3 shrink-0" />
                <span>{probe.label}</span>
              </li>
            ))}
          </ul>
        </details>
      )}
    </div>
  );
}

/** Le panneau d'honnêteté : combien de fois on a regardé. */
export function HonestyPanel(props: {
  tested: number;
  surviving: number;
  descriptive: number;
  probesRun: number;
  probesAvailable: number;
  elapsed: number;
  budgetExhausted: boolean;
}) {
  return (
    <div
      className="ui-panel"
      style={{ padding: 'var(--ui-gap-2) var(--ui-pad-x)' }}
    >
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <p className="ui-t-secondary flex items-center gap-1.5 flex-wrap" style={{ fontSize: 'var(--ui-fs-sm)' }}>
          <span>
            <span className="font-semibold ui-t ui-mono ui-num">{props.tested}</span> hypothèse
            {props.tested > 1 ? 's' : ''} testée{props.tested > 1 ? 's' : ''} sur{' '}
            <span className="font-semibold ui-t ui-mono ui-num">
              {props.probesRun}/{props.probesAvailable}
            </span>{' '}
            sondes —{' '}
            <span className="font-semibold ui-t-success ui-mono ui-num">{props.surviving}</span> retenue
            {props.surviving > 1 ? 's' : ''} (FDR 5 %)
            {props.descriptive > 0 && (
              <span className="ui-t-muted ui-num">
                , +{props.descriptive} descriptive{props.descriptive > 1 ? 's' : ''}
              </span>
            )}
            .
          </span>
          <HelpTip
            label="Contrôle FDR 5 %"
            content={
              'Correction de Benjamini-Hochberg appliquée à l’ensemble des tests exécutés durant la session.'
              + (props.budgetExhausted ? ' Le budget temps a été atteint avant la fin.' : '')
            }
          />
        </p>
        <span className="flex items-center gap-1.5 ui-mono ui-t-muted ui-num shrink-0">
          <Timer className="w-3.5 h-3.5" />
          {props.elapsed.toFixed(1)} s
        </span>
      </div>
    </div>
  );
}
