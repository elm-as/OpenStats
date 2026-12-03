import { AlertTriangle, ArrowLeft, FileCode, Layers, Loader2, Play, Plus } from 'lucide-react';
import type { EditableStep } from './PipelineTypes';
import { PipelineChain } from './PipelineChain';
import { Dialog } from '../ui';
import { StatGlyph } from '../viz/StatGlyph';
import { PHASES, PHASE_ORDER, lookOf, plainText } from './pipelinePresentation';

interface AutoPipelineRecipeStageProps {
  pipelineTitle: string;
  pipelineDesc: string;
  pipelineWarnings?: string[];
  editableSteps: EditableStep[];
  activeSteps: EditableStep[];
  rowCount?: number;
  isExecuting: boolean;
  isGeneratingCanvas: boolean;
  showAddStepModal: boolean;
  setShowAddStepModal: (show: boolean) => void;
  availableAnalyses: Array<{ key: string; label: string; description: string }>;
  onBack: () => void;
  onAddStepFromCatalog: (key: string) => void;
  onShowCodeModal: () => void;
  onOpenCanvas: () => void;
  onExecute: () => void;
  onToggleStepEnabled: (idx: number) => void;
  onToggleStepExpanded: (idx: number) => void;
  onMoveStep: (idx: number, direction: 'up' | 'down') => void;
  onRemoveStep: (idx: number) => void;
  onUpdateStepParam: (idx: number, key: string, value: any) => void;
}

/** Éditeur du pipeline : chaîne des étapes à gauche, résumé et actions à droite. */
export function AutoPipelineRecipeStage(props: AutoPipelineRecipeStageProps) {
  const { editableSteps, activeSteps } = props;
  // Répartition des étapes actives par phase, pour la barre de composition.
  const phaseCounts = PHASE_ORDER.map(phase => ({
    phase,
    count: activeSteps.filter(step => lookOf(step.operation, step.label).phase === phase).length,
  })).filter(entry => entry.count > 0);

  return (
    <div className="os-recipe">
      <div className="os-recipe-main">
        {(props.pipelineWarnings ?? []).length > 0 && (
          <div className="os-recipe-warnings" role="status">
            {props.pipelineWarnings!.map(message => (
              <p key={message}><AlertTriangle aria-hidden="true" />{message}</p>
            ))}
          </div>
        )}
        <PipelineChain
          steps={editableSteps}
          onToggleEnabled={props.onToggleStepEnabled}
          onToggleExpanded={props.onToggleStepExpanded}
          onMove={props.onMoveStep}
          onRemove={props.onRemoveStep}
          onUpdateParam={props.onUpdateStepParam}
        />
      </div>

      <aside className="os-recipe-side">
        <div className="os-recipe-box">
          <h3>{plainText(props.pipelineTitle)}</h3>
          <p>{plainText(props.pipelineDesc)}</p>
          <div className="os-recipe-bar" aria-hidden="true">
            {phaseCounts.map(({ phase, count }) => (
              <span key={phase} style={{ flexGrow: count, background: PHASES[phase].tone }} />
            ))}
          </div>
          <dl className="os-recipe-facts ui-num">
            <dt>Étapes actives</dt><dd>{activeSteps.length} / {editableSteps.length}</dd>
            <dt>Durée estimée</dt><dd>≈ {activeSteps.length * 2 + 5} s</dd>
            {props.rowCount != null && <><dt>Observations</dt><dd>{props.rowCount.toLocaleString('fr-FR')}</dd></>}
          </dl>
          <button
            type="button"
            className="ui-btn ui-btn-primary os-recipe-run ui-focusable"
            onClick={props.onExecute}
            disabled={props.isExecuting || activeSteps.length === 0}
          >
            {props.isExecuting
              ? <><Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />Exécution…</>
              : <><Play className="w-4 h-4" aria-hidden="true" />Exécuter le pipeline</>}
          </button>
          <button type="button" className="ui-btn ui-focusable" onClick={() => props.setShowAddStepModal(true)}>
            <Plus className="w-4 h-4" aria-hidden="true" />Ajouter une étape
          </button>
          <button type="button" className="ui-btn ui-focusable" onClick={props.onShowCodeModal}>
            <FileCode className="w-4 h-4" aria-hidden="true" />Voir le code Python / R
          </button>
          <button type="button" className="ui-btn ui-focusable" onClick={props.onOpenCanvas} disabled={props.isGeneratingCanvas}>
            {props.isGeneratingCanvas
              ? <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />
              : <Layers className="w-4 h-4" aria-hidden="true" />}
            Ouvrir dans le Canvas
          </button>
          <button type="button" className="ui-btn ui-btn-ghost ui-focusable" onClick={props.onBack}>
            <ArrowLeft className="w-4 h-4" aria-hidden="true" />Revenir à la configuration
          </button>
        </div>
      </aside>

      <Dialog
        isOpen={props.showAddStepModal}
        onClose={() => props.setShowAddStepModal(false)}
        title="Ajouter une étape"
        description="Les étapes s’insèrent dans la chaîne ; vous pourrez les réordonner."
      >
        <ul className="os-add-step-list">
          {props.availableAnalyses.map(analysis => {
            const look = lookOf(analysis.key, analysis.label);
            return (
              <li key={analysis.key}>
                <button type="button" className="os-add-step ui-focusable" onClick={() => props.onAddStepFromCatalog(analysis.key)}>
                  <span className="os-add-step-art" style={{ color: PHASES[look.phase].tone }}><StatGlyph name={look.glyph} /></span>
                  <span>
                    <strong>{look.name}</strong>
                    <span>{analysis.description}</span>
                  </span>
                  <Plus aria-hidden="true" />
                </button>
              </li>
            );
          })}
        </ul>
      </Dialog>
    </div>
  );
}
