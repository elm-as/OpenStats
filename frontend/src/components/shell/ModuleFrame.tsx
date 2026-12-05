import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';

export interface ModuleTab {
  key: string;
  label: string;
  icon?: ReactNode;
  /** Lien de l'onglet ; sans lien, l'onglet appelle `onTabChange`. */
  to?: string;
  badge?: number | string;
  disabled?: boolean;
}

interface Props {
  title: string;
  tabs?: readonly ModuleTab[];
  activeTab?: string;
  onTabChange?: (key: string) => void;
  /** Zone entre les onglets et les actions (étapes, contrôle segmenté…). */
  center?: ReactNode;
  actions?: ReactNode;
  /**
   * `scroll` : le contenu défile dans une colonne de lecture aérée.
   * `fill` : le contenu occupe tout le cadre et gère lui-même ses panneaux.
   */
  layout?: 'scroll' | 'fill';
  children: ReactNode;
}

/**
 * Cadre commun à tous les modules : un en-tête identique partout
 * (titre, onglets, actions à droite) et un corps plein cadre.
 * L'œil retrouve toujours titre, onglets et actions au même endroit.
 */
export default function ModuleFrame({
  title, tabs, activeTab, onTabChange, center, actions, layout = 'scroll', children,
}: Props) {
  return (
    <div className="os-mod">
      <header className="os-mod-head">
        <h1 className="os-mod-title">{title}</h1>
        {tabs && tabs.length > 0 && (
          <nav className="os-mod-tabs" aria-label={`Onglets ${title}`}>
            {tabs.map(tab => <TabItem key={tab.key} tab={tab} active={tab.key === activeTab} onSelect={onTabChange} />)}
          </nav>
        )}
        {center && <div className="os-mod-center">{center}</div>}
        {actions && <div className="os-mod-actions">{actions}</div>}
      </header>
      {layout === 'fill' ? (
        <div className="os-mod-fill">{children}</div>
      ) : (
        <div className="os-mod-scroll ui-scroll">
          <div className="os-mod-page">{children}</div>
        </div>
      )}
    </div>
  );
}

function TabItem({ tab, active, onSelect }: { tab: ModuleTab; active: boolean; onSelect?: (key: string) => void }) {
  const content = (
    <>
      {tab.icon}
      <span>{tab.label}</span>
      {tab.badge != null && <span className="os-mod-tab-badge ui-num">{tab.badge}</span>}
    </>
  );
  if (tab.to && !tab.disabled) {
    return (
      <Link
        to={tab.to}
        className="os-mod-tab ui-focusable"
        aria-current={active ? 'page' : undefined}
      >
        {content}
      </Link>
    );
  }
  return (
    <button
      type="button"
      className="os-mod-tab ui-focusable"
      aria-current={active ? 'page' : undefined}
      disabled={tab.disabled}
      onClick={() => onSelect?.(tab.key)}
    >
      {content}
    </button>
  );
}
