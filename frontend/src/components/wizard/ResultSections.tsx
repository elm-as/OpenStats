import { useState, type ReactNode } from 'react';

export interface ResultSection {
  key: string;
  label: string;
  content: ReactNode;
}

/**
 * Sous le verdict, une seule preuve à la fois : classement, importance,
 * explicabilité… L'utilisateur choisit ce qu'il veut voir au lieu de
 * tout lire d'un bloc.
 */
export function ResultSections({ sections }: { sections: ResultSection[] }) {
  const visible = sections.filter(s => s.content);
  const [active, setActive] = useState(visible[0]?.key ?? '');
  const current = visible.find(s => s.key === active) ?? visible[0];
  if (!current) return null;

  return (
    <section className="os-rsec">
      {visible.length > 1 && (
        <div className="os-rsec-tabs" role="tablist" aria-label="Détail du résultat">
          {visible.map(section => (
            <button
              key={section.key}
              type="button"
              role="tab"
              aria-selected={section.key === current.key}
              className="os-rsec-tab ui-focusable"
              onClick={() => setActive(section.key)}
            >
              {section.label}
            </button>
          ))}
        </div>
      )}
      <div className="os-rsec-body" role="tabpanel">{current.content}</div>
    </section>
  );
}
