import type { ReactNode } from 'react';

export interface PageTab<T extends string> {
  value: T;
  label: string;
  icon?: ReactNode;
}

interface Props<T extends string> {
  title: string;
  description?: ReactNode;
  actions?: ReactNode;
  tabs?: readonly PageTab<T>[];
  activeTab?: T;
  onTabChange?: (value: T) => void;
}

/**
 * En-tête de page compact, sur une seule ligne : titre en serif,
 * onglets soulignés, actions à droite. La description passe en infobulle
 * pour laisser la hauteur au contenu ; le surtitre n'est plus affiché
 * (le jeu actif est déjà dans la barre de titre).
 */
export function PageHeader<T extends string>({
  title, description, actions, tabs, activeTab, onTabChange,
}: Props<T>) {
  return (
    <header className="os-page-header">
      <h1 className="os-page-title" title={typeof description === 'string' ? description : undefined}>{title}</h1>
      {tabs && (
        <div className="os-page-tabs" role="tablist" aria-label={title}>
          {tabs.map(tab => (
            <button
              key={tab.value}
              type="button"
              role="tab"
              aria-selected={tab.value === activeTab}
              className="os-page-tab ui-focusable"
              onClick={() => onTabChange?.(tab.value)}
            >
              {tab.icon}
              {tab.label}
            </button>
          ))}
        </div>
      )}
      {actions && <div className="os-page-actions">{actions}</div>}
    </header>
  );
}
