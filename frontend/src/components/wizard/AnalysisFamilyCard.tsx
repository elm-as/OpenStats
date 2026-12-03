import type { CSSProperties } from 'react';
import { ArrowRight, Lock } from 'lucide-react';
import type { AnalysisCapability } from '../../types';
import type { CategoryMeta } from './WizardTypes';

interface Props {
  meta: CategoryMeta;
  analyses: AnalysisCapability[];
  onOpenFamily: () => void;
  onSelectAnalysis: (analysis: AnalysisCapability) => void;
}

const shortLabel = (label: string) => label.split('—')[0].trim();

/** Première raison d'indisponibilité, pour expliquer une famille verrouillée. */
const lockReason = (analyses: AnalysisCapability[]) =>
  analyses.find(a => a.reason)?.reason ?? analyses[0]?.requires ?? 'Variables requises absentes';

/**
 * Carte d'une famille d'analyses : couleur de famille, compteur,
 * et chaque méthode cliquable directement.
 */
export function AnalysisFamilyCard({ meta, analyses, onOpenFamily, onSelectAnalysis }: Props) {
  const Icon = meta.icon;
  const available = analyses.filter(a => a.available);
  const isLocked = available.length === 0;
  const style = { '--family': meta.tone } as CSSProperties;

  return (
    <article className={`os-family${isLocked ? ' is-locked' : ''}`} style={style}>
      <button
        type="button"
        className="os-family-head ui-focusable"
        onClick={onOpenFamily}
        disabled={isLocked}
        aria-label={`${meta.label} : ${available.length} analyses disponibles sur ${analyses.length}`}
      >
        <span className="os-family-icon" aria-hidden="true">
          {isLocked ? <Lock /> : <Icon />}
        </span>
        <span className="os-family-titles">
          <span className="os-family-title">{meta.label}</span>
          <span className="os-family-blurb">{meta.blurb}</span>
        </span>
        <span className="os-family-count" aria-hidden="true">
          <span className="os-family-count-value ui-num">{available.length}</span>
          <span className="os-family-count-total ui-num">/ {analyses.length}</span>
        </span>
      </button>

      {isLocked ? (
        <p className="os-family-lock">{lockReason(analyses)}</p>
      ) : (
        <ul className="os-family-methods">
          {analyses.map(analysis => (
            <li key={analysis.key}>
              <button
                type="button"
                className="os-method ui-focusable"
                onClick={() => onSelectAnalysis(analysis)}
                disabled={!analysis.available}
                title={analysis.available ? analysis.description : analysis.reason ?? analysis.requires}
              >
                <span className="os-method-dot" aria-hidden="true" />
                <span className="os-method-label">{shortLabel(analysis.label)}</span>
                <ArrowRight className="os-method-arrow" aria-hidden="true" />
              </button>
            </li>
          ))}
        </ul>
      )}
    </article>
  );
}
