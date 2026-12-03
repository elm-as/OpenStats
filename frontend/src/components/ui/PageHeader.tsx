import type { ReactNode } from 'react';

export interface PageTab<T extends string> {
  value: T;
  label: string;
  icon?: ReactNode;
}

interface Props<T extends string> {
  /** Surtitre court (module, jeu actif). */
  eyebrow?: ReactNode;
  title: string;
  description?: ReactNode;
  actions?: ReactNode;
  tabs?: readonly PageTab<T>[];
  activeTab?: T;
  onTabChange?: (value: T) => void;
}

/**
 * En-tête de page de l'atelier : titre éditorial en serif,
 * description, actions à droite et onglets soulignés en pied.
 */
export function PageHeader<T extends string>({
  eyebrow, title, description, actions, tabs, activeTab, onTabChange,
}: Props<T>) {
  return (
    <header className={`os-page-header${tabs ? ' has-tabs' : ''}`}>
      <div className="os-page-header-main">
        <div className="os-page-header-text">
          {eyebrow && <p className="os-page-eyebrow">{eyebrow}</p>}
          <h1 className="os-page-title">{title}</h1>
          {description && <p className="os-page-description">{description}</p>}
        </div>
        {actions && <div className="os-page-actions">{actions}</div>}
      </div>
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
    </header>
  );
}
