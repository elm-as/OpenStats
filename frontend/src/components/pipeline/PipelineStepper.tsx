import { Fragment, type CSSProperties } from 'react';
import { Check } from 'lucide-react';
import { StatGlyph } from '../viz/StatGlyph';
import { PROBLEM_GLYPH } from './pipelinePresentation';

type Stage = 'configure' | 'pipeline' | 'results';

interface PipelineStepperProps {
  detectedProblem: string;
  structureLabel: string;
  workflowStage: Stage;
  setWorkflowStage: (stage: Stage) => void;
  activeStepsCount: number;
  executed: boolean;
  onGenerateIfNeeded: () => void;
}

const STAGES: readonly { id: Stage; label: string }[] = [
  { id: 'configure', label: 'Configurer' },
  { id: 'pipeline', label: 'Étapes' },
  { id: 'results', label: 'Résultats' },
];

/** Étapes du module Automatique, reliées par un rail, et problème détecté. */
export function PipelineStepper(props: PipelineStepperProps) {
  const currentIndex = STAGES.findIndex(s => s.id === props.workflowStage);
  const problem = PROBLEM_GLYPH[props.detectedProblem] ?? PROBLEM_GLYPH.exploration;

  const goTo = (stage: Stage) => {
    if (stage === 'pipeline') props.onGenerateIfNeeded();
    else props.setWorkflowStage(stage);
  };

  return (
    <div className="os-auto-steps">
      <ol className="os-stepper" aria-label="Avancement de l’analyse automatique">
        {STAGES.map((stage, index) => {
          const isDone = index < currentIndex;
          const isCurrent = index === currentIndex;
          const isReachable = stage.id !== 'results' || props.executed;
          return (
            <Fragment key={stage.id}>
              {index > 0 && <li aria-hidden="true" className={`os-stepper-rail${index <= currentIndex ? ' is-done' : ''}`} />}
              <li>
                <button
                  type="button"
                  className={`os-stepper-step ui-focusable${isCurrent ? ' is-current' : ''}${isDone ? ' is-done' : ''}`}
                  aria-current={isCurrent ? 'step' : undefined}
                  disabled={!isReachable}
                  onClick={() => goTo(stage.id)}
                >
                  <span className="os-stepper-dot ui-num">{isDone ? <Check aria-hidden="true" /> : index + 1}</span>
                  {stage.label}
                  {stage.id === 'pipeline' && props.activeStepsCount > 0 && (
                    <span className="os-stepper-count ui-num">{props.activeStepsCount}</span>
                  )}
                </button>
              </li>
            </Fragment>
          );
        })}
      </ol>

      <p className="os-problem" style={{ '--family': problem.tone } as CSSProperties}>
        <StatGlyph name={problem.glyph} className="os-problem-glyph" />
        <span>
          Analyse conseillée : <strong>{problem.label}</strong> · {props.structureLabel}
        </span>
      </p>
    </div>
  );
}
