import { Fragment, type CSSProperties } from 'react';
import { ChevronDown, ChevronUp, Settings2, Trash2 } from 'lucide-react';
import { StatGlyph } from '../viz/StatGlyph';
import type { EditableStep } from './PipelineTypes';
import { PipelineStepOptions } from './PipelineStepOptions';
import { PHASES, lookOf, plainText } from './pipelinePresentation';

interface Props {
  steps: EditableStep[];
  onToggleEnabled: (index: number) => void;
  onToggleExpanded: (index: number) => void;
  onMove: (index: number, direction: 'up' | 'down') => void;
  onRemove: (index: number) => void;
  onUpdateParam: (index: number, key: string, value: unknown) => void;
}

/** Résumé lisible des réglages d'une étape, en pastilles. */
function summarizeParams(params: Record<string, unknown>): string[] {
  return Object.entries(params)
    .filter(([, value]) => value !== null && value !== undefined && value !== '' && value !== false && typeof value !== 'object')
    .slice(0, 3)
    .map(([key, value]) => (value === true ? key.replace(/_/g, ' ') : `${key.replace(/_/g, ' ')} : ${String(value)}`));
}

/** Pipeline en chaîne verticale : nœuds numérotés, regroupés par phase. */
export function PipelineChain({ steps, onToggleEnabled, onToggleExpanded, onMove, onRemove, onUpdateParam }: Props) {
  let previousPhase: string | null = null;

  return (
    <ol className="os-chain">
      {steps.map((step, index) => {
        const look = lookOf(step.operation, step.label);
        const phase = PHASES[look.phase];
        const showPhase = look.phase !== previousPhase;
        previousPhase = look.phase;
        const chips = summarizeParams(step.params ?? {});

        return (
          <Fragment key={step.key}>
            {showPhase && <li className="os-chain-phase" aria-hidden="true">{phase.label}</li>}
            <li
              className={`os-chain-node${step.enabled ? '' : ' is-off'}`}
              style={{ '--family': phase.tone } as CSSProperties}
            >
              <span className="os-chain-dot ui-num" aria-hidden="true">{index + 1}</span>
              <div className="os-chain-card">
                <div className="os-chain-main">
                  <span className="os-chain-art"><StatGlyph name={look.glyph} /></span>
                  <div className="os-chain-text">
                    <strong>{plainText(step.label)}</strong>
                    {chips.length > 0 && (
                      <span className="os-chain-params">{chips.map(chip => <span key={chip}>{chip}</span>)}</span>
                    )}
                    <span title={plainText(step.rationale)}>{plainText(step.rationale)}</span>
                  </div>
                  <div className="os-chain-tools">
                    <button type="button" className="os-chain-tool ui-focusable" aria-pressed={!!step.isExpanded} onClick={() => onToggleExpanded(index)} title="Réglages de l’étape" aria-label={`Réglages : ${step.label}`}>
                      <Settings2 aria-hidden="true" />
                    </button>
                    <button type="button" className="os-chain-tool ui-focusable" onClick={() => onMove(index, 'up')} disabled={index === 0} aria-label="Monter l’étape">
                      <ChevronUp aria-hidden="true" />
                    </button>
                    <button type="button" className="os-chain-tool ui-focusable" onClick={() => onMove(index, 'down')} disabled={index === steps.length - 1} aria-label="Descendre l’étape">
                      <ChevronDown aria-hidden="true" />
                    </button>
                    <button type="button" className="os-chain-tool is-danger ui-focusable" onClick={() => onRemove(index)} aria-label={`Supprimer : ${step.label}`}>
                      <Trash2 aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      role="switch"
                      aria-checked={step.enabled}
                      className="os-switch-btn ui-focusable"
                      onClick={() => onToggleEnabled(index)}
                      aria-label={step.enabled ? `Désactiver : ${step.label}` : `Activer : ${step.label}`}
                    >
                      <span className="os-switch" aria-hidden="true" />
                    </button>
                  </div>
                </div>
                {step.isExpanded && (
                  <div className="os-chain-options">
                    <PipelineStepOptions step={step} stepIdx={index} onUpdateStepParam={onUpdateParam} />
                  </div>
                )}
              </div>
            </li>
          </Fragment>
        );
      })}
    </ol>
  );
}
