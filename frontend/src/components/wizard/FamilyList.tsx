import type { CSSProperties } from 'react';
import { StatGlyph } from '../viz/StatGlyph';
import type { CatalogFamily } from './MethodCards';

interface Props {
  families: CatalogFamily[];
  activeKey: string | null;
  onSelect: (key: string) => void;
}

/** Liste verticale des familles : glyphe, nom et nombre de méthodes utilisables. */
export function FamilyList({ families, activeKey, onSelect }: Props) {
  return (
    <nav className="os-famlist" aria-label="Familles d’analyses">
      {families.map(family => {
        const available = family.analyses.filter(a => a.available).length;
        return (
          <button
            key={family.key}
            type="button"
            aria-current={family.key === activeKey ? 'true' : undefined}
            className={`os-famlist-item ui-focusable${available === 0 ? ' is-locked' : ''}`}
            style={{ '--family': family.meta.tone } as CSSProperties}
            onClick={() => onSelect(family.key)}
            title={available === 0 ? `${family.meta.label} : indisponible sur ce jeu` : family.meta.blurb}
          >
            <StatGlyph name={family.meta.glyph} className="os-famlist-glyph" />
            <span className="os-famlist-label">{family.meta.label}</span>
            <span className="os-famlist-count ui-num">{available}</span>
          </button>
        );
      })}
    </nav>
  );
}
