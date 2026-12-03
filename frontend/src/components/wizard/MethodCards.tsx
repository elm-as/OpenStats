import type { CSSProperties } from 'react';
import { Lock } from 'lucide-react';
import type { AnalysisCapability } from '../../types';
import { StatGlyph } from '../viz/StatGlyph';
import type { CategoryMeta } from './WizardTypes';
import { presentMethod } from './methodPresentation';

export interface CatalogFamily {
  key: string;
  meta: CategoryMeta;
  analyses: AnalysisCapability[];
}

export interface CatalogMethod {
  analysis: AnalysisCapability;
  meta: CategoryMeta;
}

interface Props {
  methods: CatalogMethod[];
  onSelectAnalysis: (analysis: AnalysisCapability) => void;
}

/** Fiches illustrées des méthodes : pictogramme, nom, variantes, prérequis. */
export function MethodCards({ methods, onSelectAnalysis }: Props) {
  if (methods.length === 0) {
    return <p className="os-cat-empty">Aucune méthode ne correspond.</p>;
  }

  return (
    <div className="os-method-grid">
      {methods.map(({ analysis, meta }) => {
        const view = presentMethod(analysis);
        return (
          <button
            key={analysis.key}
            type="button"
            className="os-method-card ui-focusable"
            style={{ '--family': meta.tone } as CSSProperties}
            onClick={() => onSelectAnalysis(analysis)}
            disabled={!analysis.available}
            title={analysis.description}
          >
            <span className="os-method-art">
              <StatGlyph name={view.glyph} className="os-method-glyph" />
            </span>
            <span className="os-method-body">
              <span className="os-method-name">{view.name}</span>
              <span className="os-method-detail">{view.detail}</span>
              {analysis.available ? (
                <span className="os-method-req">{analysis.requires}</span>
              ) : (
                <span className="os-method-req is-locked">
                  <Lock aria-hidden="true" />
                  {analysis.reason ?? analysis.requires}
                </span>
              )}
            </span>
          </button>
        );
      })}
    </div>
  );
}
