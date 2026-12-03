import { EyeOff, ListFilter, ChevronRight } from 'lucide-react';
import type { AnalysisCapability } from '../../types';
import { CATEGORY_META } from './WizardTypes';
import { AnalysisFamilyCard } from './AnalysisFamilyCard';

interface CapabilitySummary {
  numeric_count: number;
  discrete_count?: number;
  categorical_count: number;
  binary_count: number;
  temporal_count: number;
  excluded_count?: number;
}

interface WizardOverviewStepProps {
  capabilities: { summary: CapabilitySummary };
  availableCount: number;
  totalCount: number;
  showColumnFilter: boolean;
  setShowColumnFilter: (show: boolean) => void;
  allColumns: string[];
  excludedSet: Set<string>;
  onToggleColumn: (col: string) => void;
  onIncludeAll: () => void;
  onExcludeAll: () => void;
  grouped: Record<string, AnalysisCapability[]>;
  onGoToCategory: (catKey: string) => void;
  onSelectAnalysis: (analysis: AnalysisCapability) => void;
  onViewAllAnalyses: () => void;
}

/** Composition du jeu par type statistique, dans l'ordre de lecture habituel. */
function buildComposition(summary: CapabilitySummary) {
  return [
    { key: 'continuous', label: 'Numériques', count: summary.numeric_count, color: 'var(--ui-type-continuous)' },
    { key: 'discrete', label: 'Discrètes', count: summary.discrete_count ?? 0, color: 'var(--ui-type-discrete)' },
    { key: 'categorical', label: 'Catégorielles', count: summary.categorical_count, color: 'var(--ui-type-categorical)' },
    { key: 'binary', label: 'Binaires', count: summary.binary_count, color: 'var(--ui-type-binary)' },
    { key: 'temporal', label: 'Temporelles', count: summary.temporal_count, color: 'var(--ui-type-temporal)' },
  ];
}

export function WizardOverviewStep(props: WizardOverviewStepProps) {
  const { summary } = props.capabilities;
  const excludedCount = summary.excluded_count ?? 0;
  const composition = buildComposition(summary);
  const totalVariables = composition.reduce((sum, part) => sum + part.count, 0) || 1;
  const families = Object.entries(CATEGORY_META)
    .map(([key, meta]) => ({ key, meta, analyses: props.grouped[key] ?? [] }))
    .filter(family => family.analyses.length > 0)
    // Familles disponibles d'abord : on ne fait pas défiler l'utilisateur vers des cartes verrouillées.
    .sort((a, b) => Number(b.analyses.some(x => x.available)) - Number(a.analyses.some(x => x.available)));

  return (
    <div className="os-catalog">
      <section className="os-catalog-summary" aria-label="Résumé du jeu de données">
        <div className="os-catalog-score">
          <span className="os-catalog-score-value ui-num">{props.availableCount}</span>
          <span className="os-catalog-score-label">
            analyses applicables
            <span className="ui-num"> sur {props.totalCount}</span>
          </span>
        </div>

        <div className="os-composition">
          <div className="os-composition-bar" role="img" aria-label="Répartition des variables par type">
            {composition.filter(p => p.count > 0).map(part => (
              <span key={part.key} style={{ flexGrow: part.count / totalVariables, background: part.color }} />
            ))}
          </div>
          <ul className="os-composition-legend">
            {composition.map(part => (
              <li key={part.key} className={part.count === 0 ? 'is-empty' : undefined}>
                <span className="os-composition-swatch" style={{ background: part.color }} aria-hidden="true" />
                <span className="ui-num os-composition-count">{part.count}</span> {part.label}
              </li>
            ))}
          </ul>
        </div>

        <div className="os-catalog-actions">
          <button
            type="button"
            onClick={() => props.setShowColumnFilter(!props.showColumnFilter)}
            className={`ui-btn ui-focusable${props.showColumnFilter ? ' ui-btn-primary' : ''}`}
            aria-expanded={props.showColumnFilter}
          >
            <ListFilter className="w-4 h-4" aria-hidden="true" />
            Colonnes
            {excludedCount > 0 && <span className="ui-num">· {excludedCount} exclue{excludedCount > 1 ? 's' : ''}</span>}
          </button>
          <button type="button" onClick={props.onViewAllAnalyses} className="ui-btn ui-btn-primary ui-focusable">
            Toutes les analyses
            <ChevronRight className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>
      </section>

      {props.showColumnFilter && (
        <section className="os-column-filter" aria-label="Sélection des colonnes">
          <header>
            <h3>Colonnes prises en compte</h3>
            <div>
              <button type="button" onClick={props.onIncludeAll} className="ui-btn ui-btn-ghost ui-focusable">Tout inclure</button>
              <button type="button" onClick={props.onExcludeAll} className="ui-btn ui-btn-ghost ui-focusable">Tout exclure</button>
            </div>
          </header>
          <div className="os-column-grid ui-scroll">
            {props.allColumns.map(col => {
              const isExcluded = props.excludedSet.has(col);
              return (
                <label key={col} className={`os-column-chip${isExcluded ? ' is-excluded' : ''}`}>
                  <input type="checkbox" checked={!isExcluded} onChange={() => props.onToggleColumn(col)} />
                  <span>{col}</span>
                  {isExcluded && <EyeOff aria-hidden="true" />}
                </label>
              );
            })}
          </div>
        </section>
      )}

      <div className="os-family-grid">
        {families.map(family => (
          <AnalysisFamilyCard
            key={family.key}
            meta={family.meta}
            analyses={family.analyses}
            onOpenFamily={() => props.onGoToCategory(family.key)}
            onSelectAnalysis={props.onSelectAnalysis}
          />
        ))}
      </div>
    </div>
  );
}
