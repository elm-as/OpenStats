import { useMemo, useState } from 'react';
import { EyeOff, ListFilter, Search, X } from 'lucide-react';
import type { AnalysisCapability } from '../../types';
import { CATEGORY_META } from './WizardTypes';
import { FamilyRibbon } from './FamilyRibbon';
import { MethodCards, type CatalogFamily, type CatalogMethod } from './MethodCards';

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
  onSelectAnalysis: (analysis: AnalysisCapability) => void;
}

const normalize = (text: string) => text.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

/** Catalogue : ruban de familles illustrées, puis fiches des méthodes de la famille choisie. */
export function WizardOverviewStep(props: WizardOverviewStepProps) {
  const [query, setQuery] = useState('');
  const [chosenFamily, setChosenFamily] = useState<string | null>(null);
  const excludedCount = props.capabilities.summary.excluded_count ?? 0;

  const families = useMemo<CatalogFamily[]>(() => Object.entries(CATEGORY_META)
    .map(([key, meta]) => ({ key, meta, analyses: props.grouped[key] ?? [] }))
    .filter(family => family.analyses.length > 0)
    // Familles exploitables d'abord ; les verrouillées ferment le ruban.
    .sort((a, b) => Number(b.analyses.some(x => x.available)) - Number(a.analyses.some(x => x.available))),
  [props.grouped]);

  // Par défaut : la famille la plus fournie, pour ouvrir sur un écran plein.
  const richestFamily = useMemo(() => families.reduce<CatalogFamily | null>((best, family) => {
    const count = family.analyses.filter(a => a.available).length;
    const bestCount = best ? best.analyses.filter(a => a.available).length : -1;
    return count > bestCount ? family : best;
  }, null), [families]);
  const activeFamily = families.find(f => f.key === chosenFamily) ?? richestFamily;
  const needle = normalize(query.trim());

  const methods = useMemo<CatalogMethod[]>(() => {
    if (needle) {
      return families.flatMap(family => family.analyses
        .filter(a => normalize(`${a.label} ${a.description}`).includes(needle))
        .map(analysis => ({ analysis, meta: family.meta })));
    }
    return activeFamily ? activeFamily.analyses.map(analysis => ({ analysis, meta: activeFamily.meta })) : [];
  }, [families, activeFamily, needle]);

  const selectFamily = (key: string) => {
    setChosenFamily(key);
    setQuery('');
  };

  return (
    <div className="os-catalog">
      <div className="os-cat-toolbar">
        <label className="os-cat-search">
          <Search aria-hidden="true" />
          <input
            value={query}
            onChange={event => setQuery(event.target.value)}
            placeholder="Chercher une méthode : régression, khi-deux, ACP…"
            aria-label="Chercher une méthode"
          />
          {query && (
            <button type="button" className="os-cat-search-clear" onClick={() => setQuery('')} aria-label="Effacer la recherche">
              <X aria-hidden="true" />
            </button>
          )}
        </label>
        <span className="os-cat-tally ui-num">
          <strong>{props.availableCount}</strong> méthodes applicables sur {props.totalCount}
        </span>
        <button
          type="button"
          onClick={() => props.setShowColumnFilter(!props.showColumnFilter)}
          className={`ui-btn ui-focusable${props.showColumnFilter ? ' ui-btn-primary' : ''}`}
          aria-expanded={props.showColumnFilter}
        >
          <ListFilter className="w-3.5 h-3.5" aria-hidden="true" />
          Colonnes{excludedCount > 0 && <span className="ui-num"> · {excludedCount} exclue{excludedCount > 1 ? 's' : ''}</span>}
        </button>
      </div>

      {props.showColumnFilter && (
        <section className="os-cat-columns" aria-label="Colonnes prises en compte">
          <header>
            <span>Colonnes prises en compte</span>
            <button type="button" onClick={props.onIncludeAll} className="ui-btn ui-btn-ghost ui-focusable">Tout inclure</button>
            <button type="button" onClick={props.onExcludeAll} className="ui-btn ui-btn-ghost ui-focusable">Tout exclure</button>
          </header>
          <div className="os-cat-columns-grid ui-scroll">
            {props.allColumns.map(col => {
              const isExcluded = props.excludedSet.has(col);
              return (
                <label key={col} className={isExcluded ? 'is-excluded' : undefined}>
                  <input type="checkbox" checked={!isExcluded} onChange={() => props.onToggleColumn(col)} />
                  <span>{col}</span>
                  {isExcluded && <EyeOff aria-hidden="true" />}
                </label>
              );
            })}
          </div>
        </section>
      )}

      <FamilyRibbon families={families} activeKey={needle ? null : activeFamily?.key ?? null} onSelect={selectFamily} />

      <div className="os-family-title">
        {needle ? (
          <>
            <h2>Résultats</h2>
            <span className="ui-num">{methods.length} méthode{methods.length > 1 ? 's' : ''} pour « {query.trim()} »</span>
          </>
        ) : activeFamily && (
          <>
            <h2>{activeFamily.meta.label}</h2>
            <span>{activeFamily.meta.blurb}</span>
          </>
        )}
      </div>

      <MethodCards methods={methods} onSelectAnalysis={props.onSelectAnalysis} />
    </div>
  );
}
