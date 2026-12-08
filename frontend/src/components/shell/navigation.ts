import {
  Table2, FlaskConical, Sparkles, Network, FileText, BookOpen, Settings,
  type LucideIcon,
} from 'lucide-react';

/**
 * Modules de l'atelier : source unique pour la barre d'activité,
 * la palette de commandes et les raccourcis `Alt+N`.
 * Une seule porte par intention : préparer, analyser soi-même,
 * laisser OpenStats enchaîner, construire un flux, rédiger.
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
  { key: 'data', label: 'Données', shortLabel: 'Données', hint: 'Tableur, dictionnaire, nettoyage et versions', icon: Table2, path: '/', shortcut: '1' },
  { key: 'analyze', label: 'Analyser', shortLabel: 'Analyser', hint: 'Tests, modèles, factorielle et séries temporelles', icon: FlaskConical, path: '/analyze', shortcut: '2' },
  { key: 'auto', label: 'Automatique', shortLabel: 'Auto', hint: 'OpenStats enchaîne profilage, tests et modèles', icon: Sparkles, path: '/auto', shortcut: '3' },
  { key: 'flow', label: 'Flux', shortLabel: 'Flux', hint: 'Pipeline visuel et export de code', icon: Network, path: '/flow', shortcut: '4' },
  { key: 'report', label: 'Rapport', shortLabel: 'Rapport', hint: 'Rapport rédigé, export PDF, Word ou HTML', icon: FileText, path: '/report', shortcut: '5' },
];

export const UTILITY_MODULES: readonly WorkbenchModule[] = [
  { key: 'guide', label: 'Guide des méthodes', shortLabel: 'Guide', hint: 'Fiches méthodologiques (F1)', icon: BookOpen, path: '/guide' },
  { key: 'settings', label: 'Réglages', shortLabel: 'Réglages', hint: 'Apparence et moteur local (Ctrl+,)', icon: Settings, path: '/settings' },
];

/** Indique si un module correspond à l'emplacement courant. */
export function isModuleActive(key: string, pathname: string): boolean {
  switch (key) {
    case 'data': return pathname === '/' || pathname.startsWith('/data') || pathname.startsWith('/import');
    case 'analyze': return pathname.startsWith('/analyze');
    case 'auto': return pathname.startsWith('/auto');
    case 'flow': return pathname.startsWith('/flow');
    case 'report': return pathname.startsWith('/report');
    case 'guide': return pathname.startsWith('/guide');
    case 'settings': return pathname.startsWith('/settings');
    default: return false;
  }
}
