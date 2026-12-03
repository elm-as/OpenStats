import { useMemo, useState, type CSSProperties } from 'react';
import { EyeOff, ListFilter, Search, X } from 'lucide-react';
import type { AnalysisCapability } from '../../types';
import { CATEGORY_META } from './WizardTypes';
import { CatalogMethodList, type CatalogFamily } from './CatalogMethodList';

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

const ALL = 'all';

function buildComposition(summary: CapabilitySummary) {
  return [
    { key: 'num', label: 'numériques', count: summary.numeric_count, color: 'var(--ui-type-continuous)' },
    { key: 'disc', label: 'discrètes', count: summary.discrete_count ?? 0, color: 'var(--ui-type-discrete)' },
    { key: 'cat', label: 'catégorielles', count: summary.categorical_count, color: 'var(--ui-type-categorical)' },
    { key: 'bin', label: 'binaires', count: summary.binary_count, color: 'var(--ui-type-binary)' },
    { key: 'temp', label: 'temporelles', count: summary.temporal_count, color: 'var(--ui-type-temporal)' },
  ];
}

const normalize = (text: string) => text.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

/** Catalogue des analyses : familles à gauche, index filtrable des méthodes à droite. */
export function WizardOverviewStep(props: WizardOverviewStepProps) {
  const [query, setQuery] = useState('');
  const [activeFamily, setActiveFamily] = useState<string>(ALL);
  const { summary } = props.capabilities;
  const excludedCount = summary.excluded_count ?? 0;
  const composition = buildComposition(summary);

  const families = useMemo<CatalogFamily[]>(() => Object.entries(CATEGORY_META)
    .map(([key, meta]) => ({ key, meta, analyses: props.grouped[key] ?? [] }))
    .filter(family => family.analyses.length > 0)
    // Familles exploitables d'abord ; les verrouillées ferment la liste.
    .sort((a, b) => Number(b.analyses.some(x => x.available)) - Number(a.analyses.some(x => x.available))),
  [props.grouped]);

  const visibleFamilies = useMemo(() => {
    const needle = normalize(query.trim());
    return families
      .filter(family => activeFamily === ALL || family.key === activeFamily)
      .map(family => ({
        ...family,
        analyses: needle
          ? family.analyses.filter(a => normalize(`${a.label} ${a.description}`).includes(needle))
          : family.analyses,
      }))
      .filter(family => family.analyses.length > 0);
  }, [families, activeFamily, query]);

  const navItem = (key: string, label: string, count: number, total: number, tone?: string) => (
    <li key={key}>
      <button
        type="button"
        className="os-cat-nav-item ui-focusable"
        aria-pressed={activeFamily === key}
        onClick={() => setActiveFamily(key)}
        disabled={count === 0 && key !== ALL}
        style={tone ? ({ '--family': tone } as CSSProperties) : undefined}
      >
        <span className="os-cat-nav-dot" aria-hidden="true" />
        <span className="os-cat-nav-label">{label}</span>
        <span className="os-cat-nav-count ui-num">{count === total ? count : `${count}/${total}`}</span>
      </button>
    </li>
  );

  return (
    <div className="os-cat">
      <aside className="os-cat-nav" aria-label="Familles d’analyses">
        <ul>
          {navItem(ALL, 'Toutes les familles', props.availableCount, props.totalCount)}
          {families.map(family => navItem(
            family.key,
            family.meta.label,
            family.analyses.filter(a => a.available).length,
            family.analyses.length,
            family.meta.tone,
          ))}
        </ul>

        <div className="os-cat-dataset">
          <p className="os-cat-dataset-title">Variables du jeu</p>
          <div className="os-cat-bar" aria-hidden="true">
            {composition.filter(p => p.count > 0).map(p => (
              <span key={p.key} style={{ flexGrow: p.count, background: p.color }} />
            ))}
          </div>
          <ul className="os-cat-legend">
            {composition.map(p => (
              <li key={p.key} className={p.count === 0 ? 'is-empty' : undefined}>
                <span className="os-cat-swatch" style={{ background: p.color }} aria-hidden="true" />
                <span className="ui-num">{p.count}</span> {p.label}
              </li>
            ))}
          </ul>
        </div>
      </aside>

      <div className="os-cat-main">
        <div className="os-cat-toolbar">
          <label className="os-cat-search">
            <Search aria-hidden="true" />
            <input
              value={query}
              onChange={event => setQuery(event.target.value)}
              placeholder="Filtrer : régression, khi-deux, ACP…"
              aria-label="Filtrer les méthodes"
            />
            {query && (
              <button type="button" className="os-cat-search-clear" onClick={() => setQuery('')} aria-label="Effacer le filtre">
                <X aria-hidden="true" />
              </button>
            )}
          </label>
          <span className="os-cat-tally ui-num">
            <strong>{props.availableCount}</strong> applicables sur {props.totalCount}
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

        <CatalogMethodList families={visibleFamilies} onSelectAnalysis={props.onSelectAnalysis} />
      </div>
    </div>
  );
}
