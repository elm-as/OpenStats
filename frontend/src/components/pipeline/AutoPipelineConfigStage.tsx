import type { CSSProperties } from 'react';
import { ArrowRight, Loader2, Sparkles } from 'lucide-react';
import { StatGlyph } from '../viz/StatGlyph';
import { TargetPicker } from './TargetPicker';
import { ModulePicker, type PipelineModule } from './ModulePicker';
import { TASK_MODES, type TaskType } from './pipelinePresentation';

interface AutoPipelineConfigStageProps {
  profile: any;
  allColumns: string[];
  smartFeedback: string | null;
  selectedTarget: string | null;
  onSelectTarget: (col: string | null) => void;
  selectedTaskType: TaskType;
  onSelectTaskType: (mode: TaskType) => void;
  availableAnalyses: PipelineModule[];
  selectedAnalyses: Set<string>;
  onToggleAnalysis: (key: string) => void;
  onApplyPreset: (preset: 'all' | 'recommended' | 'minimal') => void;
  isBuilding: boolean;
  onGeneratePipeline: () => void;
}

const PRESETS = [
  { id: 'recommended', label: 'Recommandé' },
  { id: 'all', label: 'Tout' },
  { id: 'minimal', label: 'Minimal' },
] as const;

function SectionHead({ index, title, hint, children }: { index: number; title: string; hint?: string; children?: React.ReactNode }) {
  return (
    <header className="os-auto-section-head">
      <span className="os-auto-section-index ui-num">{index}</span>
      <h2>{title}</h2>
      {hint && <p>{hint}</p>}
      {children && <div className="os-auto-section-tools">{children}</div>}
    </header>
  );
}

/** Configuration du pipeline : cible, approche, modules, puis barre d'action fixe. */
export function AutoPipelineConfigStage(props: AutoPipelineConfigStageProps) {
  const moduleCount = props.selectedAnalyses.size;

  return (
    <div className="os-auto-config">
      <section className="os-auto-section">
        <SectionHead index={1} title="Variable à expliquer" hint="Le choix de la cible oriente les modules recommandés." />
        {props.smartFeedback && (
          <p className="os-auto-feedback"><Sparkles aria-hidden="true" />{props.smartFeedback}</p>
        )}
        <TargetPicker
          profile={props.profile}
          columns={props.allColumns}
          selectedTarget={props.selectedTarget}
          onSelectTarget={props.onSelectTarget}
        />
      </section>

      <section className="os-auto-section">
        <SectionHead index={2} title="Approche" />
        <div className="os-modes" role="radiogroup" aria-label="Approche d’analyse">
          {TASK_MODES.map(mode => (
            <button
              key={mode.id}
              type="button"
              role="radio"
              aria-checked={props.selectedTaskType === mode.id}
              className="os-mode ui-focusable"
              style={{ '--family': mode.tone } as CSSProperties}
              onClick={() => props.onSelectTaskType(mode.id)}
            >
              <span className="os-mode-art"><StatGlyph name={mode.glyph} /></span>
              <span className="os-mode-text">
                <strong>{mode.label}</strong>
                <span>{mode.hint}</span>
              </span>
            </button>
          ))}
        </div>
      </section>

      <section className="os-auto-section">
        <SectionHead
          index={3}
          title="Modules"
          hint={`${moduleCount} activé${moduleCount > 1 ? 's' : ''} · dépendances gérées automatiquement`}
        >
          {PRESETS.map(preset => (
            <button
              key={preset.id}
              type="button"
              className={`ui-btn ui-focusable${preset.id === 'recommended' ? ' os-preset-main' : ''}`}
              onClick={() => props.onApplyPreset(preset.id)}
            >
              {preset.label}
            </button>
          ))}
        </SectionHead>
        <ModulePicker modules={props.availableAnalyses} selected={props.selectedAnalyses} onToggle={props.onToggleAnalysis} />
      </section>

      <div className="os-auto-actionbar">
        <span className="os-auto-actionbar-label">Cible</span>
        <strong className="os-auto-actionbar-target">{props.selectedTarget ?? 'aucune (exploration)'}</strong>
        <span className="os-auto-actionbar-sep" aria-hidden="true">·</span>
        <span className="ui-num"><strong>{moduleCount}</strong> modules · environ {moduleCount * 2 + 5} s</span>
        <button
          type="button"
          className="ui-btn ui-btn-primary os-auto-cta ui-focusable"
          onClick={props.onGeneratePipeline}
          disabled={props.isBuilding || moduleCount === 0}
        >
          {props.isBuilding
            ? <><Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />Construction…</>
            : <>Construire le pipeline<ArrowRight className="w-4 h-4" aria-hidden="true" /></>}
        </button>
      </div>
    </div>
  );
}
