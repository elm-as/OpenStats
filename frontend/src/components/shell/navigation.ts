import {
  Table2, ScanSearch, Compass, Workflow, FlaskConical, Sparkles, Network, FileText, Store, BookOpen, Settings,
  type LucideIcon,
} from 'lucide-react';

/**
 * Modules de l'atelier : source unique pour la barre d'activité,
 * la palette de commandes et les raccourcis `Alt+N`.
 */
export interface WorkbenchModule {
  key: string;
  label: string;
  /** Libellé court affiché sous l'icône de la barre d'activité. */
  shortLabel: string;
  hint: string;
  icon: LucideIcon;
  path: string;
  /** Chiffre du raccourci `Alt+N`. */
  shortcut?: string;
}

export const WORKBENCH_MODULES: readonly WorkbenchModule[] = [
  { key: 'data', label: 'Données', shortLabel: 'Données', hint: 'Tableur et variables du jeu actif', icon: Table2, path: '/', shortcut: '1' },
  { key: 'prep', label: 'Typage & Nettoyage', shortLabel: 'Typage', hint: 'Profilage, types statistiques et versions', icon: ScanSearch, path: '/workflow', shortcut: '2' },
  { key: 'studio', label: 'Analyses', shortLabel: 'Analyses', hint: 'Tests, modèles, factorielle et séries temporelles', icon: FlaskConical, path: '/analyzer?tab=studio', shortcut: '3' },
  { key: 'auto', label: 'Automatique', shortLabel: 'Auto', hint: 'Pipeline automatique et synthèse des insights', icon: Sparkles, path: '/analyzer?tab=overview', shortcut: '4' },
  { key: 'methodology', label: 'Méthodologie guidée', shortLabel: 'Méthode', hint: 'Pipeline en 11 étapes, remédiations et benchmark', icon: Workflow, path: '/analyzer', shortcut: '5' },
  { key: 'canvas', label: 'Canvas nodal', shortLabel: 'Canvas', hint: 'Graphe visuel DuckDB et export de code', icon: Network, path: '/canvas', shortcut: '6' },
  { key: 'report', label: 'Rapport', shortLabel: 'Rapport', hint: 'Rapport d’analyse rédigé, export PDF, Word ou HTML', icon: FileText, path: '/report', shortcut: '7' },
  { key: 'marketplace', label: 'Recettes', shortLabel: 'Recettes', hint: 'Modèles réutilisables et extensions', icon: Store, path: '/marketplace', shortcut: '8' },
];

/**
 * Modules accessibles par la palette de commandes et les menus, sans place
 * dans la barre d'activité.
 */
export const SECONDARY_MODULES: readonly WorkbenchModule[] = [
  { key: 'explorer', label: 'Explorateur FDR', shortLabel: 'Explorer', hint: 'Sondes adaptatives et contrôle Benjamini-Hochberg', icon: Compass, path: '/explorer' },
];

export const UTILITY_MODULES: readonly WorkbenchModule[] = [
  { key: 'docs', label: 'Guide des méthodes', shortLabel: 'Guide', hint: 'Fiches méthodologiques (F1)', icon: BookOpen, path: '/docs' },
  { key: 'settings', label: 'Paramètres', shortLabel: 'Réglages', hint: 'Apparence et moteur analytique', icon: Settings, path: '/settings' },
];

const AUTO_TABS = new Set(['overview', 'insights']);

/** Indique si un module correspond à l'emplacement courant. */
export function isModuleActive(key: string, pathname: string, search: string): boolean {
  const inAnalyzer = pathname.startsWith('/analyzer');
  const tab = new URLSearchParams(search).get('tab');
  const isPrepTab = inAnalyzer && tab === 'prep';
  const isStudioTab = inAnalyzer && tab === 'studio';
  // Les résultats du pipeline automatique s'ouvrent sur /analyzer/results.
  const isAutoTab = pathname.startsWith('/analyzer/results') || (inAnalyzer && tab !== null && AUTO_TABS.has(tab));
  switch (key) {
    case 'data': return pathname === '/';
    case 'prep': return pathname.startsWith('/workflow') || isPrepTab;
    case 'explorer': return pathname.startsWith('/explorer');
    case 'studio': return isStudioTab;
    case 'auto': return isAutoTab;
    case 'methodology': return inAnalyzer && !isPrepTab && !isStudioTab && !isAutoTab;
    case 'canvas': return pathname.startsWith('/canvas');
    case 'report': return pathname.startsWith('/report');
    case 'marketplace': return pathname.startsWith('/marketplace');
    case 'docs': return pathname.startsWith('/docs');
    case 'settings': return pathname.startsWith('/settings');
    default: return false;
  }
}

/** Le module Typage ouvre directement le profil du jeu actif. */
export function resolveModulePath(module: WorkbenchModule, datasetId: string | null): string {
  if (module.key === 'prep' && datasetId) return `/workflow/${encodeURIComponent(datasetId)}/profile`;
  return module.path;
}
