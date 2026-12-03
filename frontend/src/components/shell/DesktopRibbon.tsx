import { Link, useLocation } from 'react-router-dom';
import {
  Table2, FileSpreadsheet, Compass, Workflow, Sliders, Network,
  Store, Upload, BookOpen, Settings,
} from 'lucide-react';

interface RibbonTab {
  key: string;
  label: string;
  hint: string;
  shortcut: string;
  icon: typeof Table2;
  path: string;
}

interface Props {
  activeDatasetId: string | null;
  buildHref: (path: string) => string;
}

const RIBBON_TABS: readonly RibbonTab[] = [
  { key: 'data', label: 'Données', hint: 'Tableur & variables du jeu actif', shortcut: 'Alt+1', icon: Table2, path: '/' },
  { key: 'prep', label: 'Typage & Nettoyage', hint: 'Profilage, types statistiques & versions', shortcut: 'Alt+2', icon: FileSpreadsheet, path: '/workflow' },
  { key: 'explorer', label: 'Explorateur FDR', hint: 'Sondes adaptatives & contrôle Benjamini-Hochberg', shortcut: 'Alt+3', icon: Compass, path: '/explorer' },
  { key: 'methodology', label: 'Méthodologie (11 ét.)', hint: 'Pipeline guidé, remédiations & benchmark', shortcut: 'Alt+4', icon: Workflow, path: '/analyzer' },
  { key: 'studio', label: 'Tests, Séries & Modèles', hint: 'Tests d’hypothèses, OLS/Panel, ACP, ARIMA/VAR, Python/R', shortcut: 'Alt+Shift+4', icon: Sliders, path: '/analyzer?tab=studio' },
  { key: 'canvas', label: 'Canvas Nodal', hint: 'Graphe visuel DuckDB & export code', shortcut: 'Alt+5', icon: Network, path: '/canvas' },
  { key: 'marketplace', label: 'Recettes', hint: 'Modèles réutilisables & extensions', shortcut: 'Alt+6', icon: Store, path: '/marketplace' },
];

function resolveRibbonPath(tab: RibbonTab, datasetId: string | null): string {
  if (tab.key === 'prep' && datasetId) {
    return `/workflow/${encodeURIComponent(datasetId)}/profile`;
  }
  return tab.path;
}

const STUDIO_TABS = new Set(['studio', 'overview', 'insights']);

function isRibbonTabActive(key: string, pathname: string, search: string): boolean {
  const inAnalyzer = pathname.startsWith('/analyzer');
  const tab = new URLSearchParams(search).get('tab');
  const isPrepSub = inAnalyzer && tab === 'prep';
  const isStudioSub = inAnalyzer && tab !== null && STUDIO_TABS.has(tab);
  if (key === 'data') return pathname === '/';
  if (key === 'prep') return pathname.startsWith('/workflow') || isPrepSub;
  if (key === 'explorer') return pathname.startsWith('/explorer');
  if (key === 'studio') return isStudioSub;
  if (key === 'methodology') return inAnalyzer && !isPrepSub && !isStudioSub;
  if (key === 'canvas') return pathname.startsWith('/canvas');
  if (key === 'marketplace') return pathname.startsWith('/marketplace');
  return false;
}

/**
 * Ruban logiciel d'analyses (navigation principale unique).
 * Donne un accès direct en un clic et au clavier (`Alt+1..6`) aux modules.
 */
export default function DesktopRibbon({ activeDatasetId, buildHref }: Props) {
  const { pathname, search } = useLocation();

  return (
    <div
      className="flex items-end gap-0.5 px-2 shrink-0 overflow-x-auto no-scrollbar select-none"
      style={{
        height: 32,
        background: 'var(--ui-bg-panel)',
        borderBottom: '1px solid var(--ui-border)',
      }}
      role="navigation"
      aria-label="Ruban des modules statistiques"
    >
      <div className="flex items-end gap-0.5 min-w-0 h-full">
        {RIBBON_TABS.map(tab => {
          const active = isRibbonTabActive(tab.key, pathname, search);
          const Icon = tab.icon;
          const target = buildHref(resolveRibbonPath(tab, activeDatasetId));

          return (
            <Link
              key={tab.key}
              to={target}
              title={`${tab.hint} (${tab.shortcut})`}
              aria-current={active ? 'page' : undefined}
              className="ui-focusable flex items-center gap-1.5 px-2.5 shrink-0 transition-colors duration-150"
              style={{
                height: 30,
                fontSize: 'var(--ui-fs-sm)',
                fontWeight: active ? 600 : 500,
                background: active ? 'var(--ui-bg-app)' : 'transparent',
                color: active ? 'var(--ui-text)' : 'var(--ui-text-muted)',
                borderTop: active ? '2px solid var(--ui-accent)' : '2px solid transparent',
                borderLeft: active ? '1px solid var(--ui-border)' : '1px solid transparent',
                borderRight: active ? '1px solid var(--ui-border)' : '1px solid transparent',
                borderRadius: '2px 2px 0 0',
              }}
            >
              <Icon
                className="w-3.5 h-3.5 shrink-0"
                style={{ color: active ? 'var(--ui-accent)' : 'var(--ui-text-faint)' }}
                aria-hidden="true"
              />
              <span>{tab.label}</span>
              <span className="hidden 2xl:inline ui-mono ui-t-muted">{tab.shortcut}</span>
            </Link>
          );
        })}
      </div>

      <div className="flex-1 min-w-[12px]" />

      <div className="flex items-center gap-1 shrink-0 self-center">
        <Link
          to="/workflow"
          className="ui-btn ui-focusable"
          style={{ height: 26, padding: '0 8px' }}
          title="Importer un nouveau fichier (CSV, XLSX, JSON, Parquet)"
        >
          <Upload className="w-3 h-3" aria-hidden="true" />
          <span className="hidden lg:inline">Importer</span>
        </Link>

        <Link
          to="/docs"
          className="ui-btn ui-btn-ghost ui-focusable"
          style={{
            height: 26,
            padding: '0 8px',
            color: pathname.startsWith('/docs') ? 'var(--ui-accent-text)' : undefined,
          }}
          title="Guide des méthodes statistiques (F1)"
        >
          <BookOpen className="w-3.5 h-3.5" aria-hidden="true" />
          <span className="hidden xl:inline">Guide</span>
          <span className="hidden 2xl:inline ui-mono ui-t-muted">F1</span>
        </Link>

        <Link
          to="/settings"
          className="ui-btn ui-btn-ghost ui-btn-icon ui-focusable"
          style={{
            width: 26,
            height: 26,
            color: pathname.startsWith('/settings') ? 'var(--ui-accent-text)' : undefined,
          }}
          title="Paramètres & diagnostics locaux"
          aria-label="Paramètres"
        >
          <Settings className="w-3.5 h-3.5" aria-hidden="true" />
        </Link>
      </div>
    </div>
  );
}
