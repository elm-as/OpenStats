import type { CSSProperties } from 'react';
import { StatGlyph } from '../viz/StatGlyph';
import type { CatalogFamily } from './MethodCards';

interface Props {
  families: CatalogFamily[];
  activeKey: string | null;
  onSelect: (key: string) => void;
}

/** Ruban des familles d'analyses : une tuile illustrée par famille. */
export function FamilyRibbon({ families, activeKey, onSelect }: Props) {
  return (
    <div className="os-ribbon" role="tablist" aria-label="Familles d’analyses">
      {families.map(family => {
        const available = family.analyses.filter(a => a.available).length;
        const isLocked = available === 0;
        return (
          <button
            key={family.key}
            type="button"
            role="tab"
            aria-selected={family.key === activeKey}
            className={`os-ribbon-item ui-focusable${isLocked ? ' is-locked' : ''}`}
            style={{ '--family': family.meta.tone } as CSSProperties}
            onClick={() => onSelect(family.key)}
            title={isLocked ? `${family.meta.label} : indisponible sur ce jeu` : family.meta.blurb}
          >
            <span className="os-ribbon-count ui-num">{available}</span>
            <StatGlyph name={family.meta.glyph} className="os-ribbon-glyph" />
            <span className="os-ribbon-label">{family.meta.label}</span>
          </button>
        );
      })}
    </div>
  );
}
