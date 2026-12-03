import type { CSSProperties } from 'react';
import { ChevronRight, Lock } from 'lucide-react';
import type { AnalysisCapability } from '../../types';
import type { CategoryMeta } from './WizardTypes';

export interface CatalogFamily {
  key: string;
  meta: CategoryMeta;
  analyses: AnalysisCapability[];
}

interface Props {
  families: CatalogFamily[];
  onSelectAnalysis: (analysis: AnalysisCapability) => void;
}

/** Sépare « Nom (variantes) » pour afficher les variantes en retrait. */
function splitLabel(label: string): { name: string; variants: string | null } {
  const match = label.match(/^(.*?)\s*[(—]\s*(.*?)\)?$/);
  if (!match) return { name: label, variants: null };
  return { name: match[1], variants: match[2] || null };
}

/**
 * Liste dense des méthodes, groupée par famille : une ligne par méthode,
 * avec description et prérequis, comme un index de logiciel statistique.
 */
export function CatalogMethodList({ families, onSelectAnalysis }: Props) {
  if (families.length === 0) {
    return <p className="os-cat-empty">Aucune méthode ne correspond à ce filtre.</p>;
  }

  return (
    <div className="os-cat-list">
      {families.map(family => {
        const Icon = family.meta.icon;
        const availableCount = family.analyses.filter(a => a.available).length;
        return (
          <section
            key={family.key}
            id={`famille-${family.key}`}
            className="os-cat-section"
            style={{ '--family': family.meta.tone } as CSSProperties}
            aria-labelledby={`famille-${family.key}-titre`}
          >
            <header className="os-cat-section-head">
              <Icon className="os-cat-section-icon" aria-hidden="true" />
              <h2 id={`famille-${family.key}-titre`}>{family.meta.label}</h2>
              <span className="os-cat-section-blurb">{family.meta.blurb}</span>
              <span className="os-cat-section-count ui-num">{availableCount}/{family.analyses.length}</span>
            </header>
            <ul>
              {family.analyses.map(analysis => {
                const { name, variants } = splitLabel(analysis.label);
                return (
                  <li key={analysis.key}>
                    <button
                      type="button"
                      className="os-cat-row ui-focusable"
                      onClick={() => onSelectAnalysis(analysis)}
                      disabled={!analysis.available}
                    >
                      <span className="os-cat-row-main">
                        <span className="os-cat-row-name">
                          {name}
                          {variants && <span className="os-cat-row-variants">{variants}</span>}
                        </span>
                        <span className="os-cat-row-desc">{analysis.description}</span>
                      </span>
                      <span className="os-cat-row-req">
                        {analysis.available ? analysis.requires : (
                          <><Lock aria-hidden="true" />{analysis.reason ?? analysis.requires}</>
                        )}
                      </span>
                      <ChevronRight className="os-cat-row-go" aria-hidden="true" />
                    </button>
                  </li>
                );
              })}
            </ul>
          </section>
        );
      })}
    </div>
  );
}
