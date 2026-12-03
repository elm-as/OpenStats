import React from 'react';
import {
  Grid3x3, Hash, SlidersHorizontal, Stethoscope, Gauge, Equal,
  Database, LineChart, Brain, FileOutput, Eraser, BarChart2,
  Type, Activity, Layers, Wand2, PlayCircle, PieChart, TrendingUp,
  Link2, AlertTriangle, GitCompare, Grid3X3, Sparkles, Target,
  Shuffle, FlaskConical, Zap, Code2, FileBarChart, Radar,
} from 'lucide-react';
import { CANVAS_CATEGORIES, type CanvasCategoryKey } from './canvasCategories';

interface SidebarItem {
  type: string;
  label: string;
  icon: React.ElementType;
}

interface SidebarGroup {
  category: CanvasCategoryKey;
  items: SidebarItem[];
}

const SIDEBAR_GROUPS: readonly SidebarGroup[] = [
  {
    category: 'source',
    items: [
      { type: 'dataset', label: 'Source de données', icon: Database },
      { type: 'sql', label: 'Requête SQL', icon: Database },
    ],
  },
  {
    category: 'preparation',
    items: [
      { type: 'typing', label: 'Détection de types', icon: Type },
      { type: 'cleaning', label: 'Nettoyage', icon: Eraser },
      { type: 'transform', label: 'Transformation', icon: Wand2 },
      { type: 'computeVariable', label: 'Variable calculée', icon: Code2 },
      { type: 'python', label: 'Script Python', icon: Code2 },
    ],
  },
  {
    category: 'stats',
    items: [
      { type: 'descriptiveNumeric', label: 'Stats numériques', icon: BarChart2 },
      { type: 'descriptiveCategorical', label: 'Stats catégorielles', icon: PieChart },
      { type: 'bootstrap', label: 'Bootstrap IC (0.95)', icon: FlaskConical },
      { type: 'correlation', label: 'Matrice de corrélation', icon: TrendingUp },
      { type: 'vif', label: 'VIF (Multicolinéarité)', icon: AlertTriangle },
      { type: 'outliers', label: 'Détection d’anomalies', icon: AlertTriangle },
      { type: 'pca', label: 'ACP', icon: Layers },
      { type: 'ca', label: 'AFC', icon: Grid3X3 },
      { type: 'mca', label: 'ACM', icon: Layers },
      { type: 'visualization', label: 'Graphique', icon: FileBarChart },
      { type: 'insights', label: 'Insights narratifs', icon: Zap },
      { type: 'output', label: 'Rapport / Export', icon: FileOutput },
    ],
  },
  {
    category: 'tests',
    items: [
      { type: 'testCompareMeans', label: 'Comparaison moyennes', icon: GitCompare },
      { type: 'testAnova', label: 'ANOVA & Kruskal-Wallis', icon: GitCompare },
      { type: 'testCorrelation', label: 'Test de corrélation', icon: Link2 },
      { type: 'testIndependence', label: 'Test d’indépendance', icon: Grid3X3 },
      { type: 'powerAnalysis', label: 'Puissance & Effet', icon: Gauge },
      { type: 'equivalenceTest', label: 'Test d’équivalence (TOST)', icon: Equal },
      { type: 'testStationarity', label: 'Test stationnarité', icon: Activity },
      { type: 'testNormality', label: 'Test de normalité', icon: Activity },
      { type: 'granger', label: 'Causalité de Granger', icon: Shuffle },
      { type: 'cointegration', label: 'Cointégration (Johansen)', icon: Shuffle },
      { type: 'chowTest', label: 'Rupture de Chow', icon: Shuffle },
      { type: 'causal', label: 'Inférence causale (PSM / DiD)', icon: GitCompare },
    ],
  },
  {
    category: 'ml',
    items: [
      { type: 'regression', label: 'Régression', icon: TrendingUp },
      { type: 'classification', label: 'Classification', icon: Target },
      { type: 'explainability', label: 'Explicabilité SHAP', icon: Target },
      { type: 'regressionDiagnostics', label: 'Diagnostics régression', icon: Stethoscope },
      { type: 'clustering', label: 'Clustering K-Means', icon: Radar },
      { type: 'hierarchicalClustering', label: 'Clustering CAH', icon: Radar },
      { type: 'timeseries', label: 'Univariée (ARIMA)', icon: LineChart },
      { type: 'tsDecomposition', label: 'Décomposition STL', icon: LineChart },
      { type: 'garch', label: 'Volatilité GARCH(1,1)', icon: TrendingUp },
      { type: 'multivariateTimeseries', label: 'Multivariée (VAR)', icon: Shuffle },
      { type: 'panel', label: 'Panel (FE / RE)', icon: Grid3x3 },
      { type: 'countModel', label: 'Comptage (Poisson)', icon: Hash },
      { type: 'quantileRegression', label: 'Régression quantile', icon: SlidersHorizontal },
      { type: 'survival', label: 'Survie (KM & Cox)', icon: Activity },
      { type: 'manifold', label: 't-SNE & DBSCAN', icon: Layers },
      { type: 'simulation', label: 'Simulation & Scénarios', icon: PlayCircle },
      { type: 'ai', label: 'Assistant IA', icon: Brain },
      { type: 'extension', label: 'Extension IA', icon: Sparkles },
    ],
  },
];

/**
 * Palette latérale du Canvas Nodal regroupée en 5 catégories canoniques
 * (Source, Préparation, Stats, Tests, ML) avec pastilles d'icônes sobres.
 */
export default function Sidebar() {
  const onDragStart = (event: React.DragEvent, nodeType: string) => {
    event.dataTransfer.setData('application/reactflow', nodeType);
    event.dataTransfer.effectAllowed = 'move';
  };

  return (
    <aside
      className="w-56 shrink-0 flex flex-col z-10 overflow-hidden"
      style={{
        background: 'var(--ui-bg-sunken)',
        borderRight: '1px solid var(--ui-border)',
        color: 'var(--ui-text)',
      }}
      aria-label="Palette des blocs du pipeline"
    >
      <div
        className="px-3 flex items-center justify-between shrink-0"
        style={{ height: 36, borderBottom: '1px solid var(--ui-border)' }}
      >
        <span className="font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-xs)' }}>
          Blocs du pipeline
        </span>
        <span className="ui-mono ui-num ui-t-faint">5</span>
      </div>

      <div className="flex-1 overflow-y-auto ui-scroll px-2 py-2.5 space-y-3.5">
        {SIDEBAR_GROUPS.map(group => {
          const meta = CANVAS_CATEGORIES[group.category];
          return (
            <section key={group.category} className="space-y-1">
              <div className="flex items-center gap-1.5 px-1.5">
                <span
                  aria-hidden="true"
                  className="w-1.5 h-1.5 rounded-full shrink-0"
                  style={{ background: meta.color }}
                />
                <h3 className="ui-label">{meta.label}</h3>
              </div>

              <div className="space-y-0.5">
                {group.items.map(item => {
                  const Icon = item.icon;
                  return (
                    <div
                      key={item.type}
                      draggable
                      onDragStart={e => onDragStart(e, item.type)}
                      className="flex items-center gap-2 px-2 py-1.5 rounded-[var(--ui-radius-sm)] cursor-grab transition-colors hover:bg-[var(--ui-bg-hover)]"
                      style={{
                        fontSize: 'var(--ui-fs-xs)',
                        color: 'var(--ui-text-secondary)',
                      }}
                      title={`Glisser ${item.label} sur le canvas`}
                    >
                      <Icon size={13} className="shrink-0" style={{ color: meta.color }} />
                      <span className="truncate">{item.label}</span>
                    </div>
                  );
                })}
              </div>
            </section>
          );
        })}
      </div>
    </aside>
  );
}
