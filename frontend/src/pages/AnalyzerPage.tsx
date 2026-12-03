import { lazy, Suspense } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { Activity, BarChart2, Database, Upload } from 'lucide-react';
import AutoPipelinePanel from '../components/pipeline/AutoPipelinePanel';
import InsightsPanel from '../components/results/InsightsPanel';
import DataPrepPanel from '../components/transform/DataPrepPanel';
import MethodologyPanel from '../components/methodology/MethodologyPanel';
import { useWorkspace } from '../components/shell/useWorkspace';
import { EmptyState, PageHeader, SkeletonTable } from '../components/ui';

const AnalysisWizard = lazy(() => import('../components/wizard/AnalysisWizard'));

// Module « Automatique » : pipeline de bout en bout et synthèse des insights.
const AUTO_TABS = [
  { key: 'overview', label: 'Pipeline automatique', icon: Activity },
  { key: 'insights', label: 'Synthèse des insights', icon: BarChart2 },
] as const;

type AutoSubMode = (typeof AUTO_TABS)[number]['key'];
type StudioSubMode = 'studio' | AutoSubMode;
const STUDIO_TABS = [{ key: 'studio' }, ...AUTO_TABS] as const;
type AnalyzerTab = 'methodology' | 'prep' | StudioSubMode;
const STUDIO_KEYS = new Set<string>(STUDIO_TABS.map(t => t.key));

function isAnalyzerTab(value: string | null): value is AnalyzerTab {
  return value === 'methodology' || value === 'prep' || (value !== null && STUDIO_KEYS.has(value));
}

/**
 * Écran Analyse : Méthodologie 11 étapes, Atelier statistique libre
 * (Tests d'hypothèses, Séries temporelles, ACP/AFC, Scénarios, Extensions),
 * Pipeline automatique, Insights & Préparation.
 */
export default function AnalyzerPage() {
  const { active, isLoading, datasets } = useWorkspace();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const rawTab = searchParams.get('tab');
  const tab: AnalyzerTab = isAnalyzerTab(rawTab) ? rawTab : 'methodology';

  const handleSelectTab = (next: AnalyzerTab) => {
    const updated = new URLSearchParams(searchParams);
    if (next === 'methodology') updated.delete('tab');
    else updated.set('tab', next);
    setSearchParams(updated, { replace: true });
  };

  if (isLoading) {
    return <SkeletonTable rows={6} columns={5} />;
  }

  if (datasets.length === 0 || !active) {
    return (
      <EmptyState
        icon={<Database />}
        title="Aucun jeu de données disponible"
        description="Importez un fichier CSV, XLSX, JSON ou Parquet pour lancer des tests, modèles ou séries temporelles."
        action={
          <Link to="/workflow" className="ui-btn ui-btn-primary ui-focusable">
            <Upload className="w-3.5 h-3.5" />
            <span>Importer un dataset</span>
          </Link>
        }
      />
    );
  }

  return (
    <div className="flex flex-col" style={{ gap: 'var(--ui-gap-3)' }}>
      {tab === 'studio' && (
        <PageHeader
          eyebrow={<>Jeu actif · <span className="ui-num">{active.name}</span></>}
          title="Analyses"
          description="Les méthodes compatibles avec les variables du jeu actif sont activées."
        />
      )}

      {(tab === 'overview' || tab === 'insights') && (
        <PageHeader<AutoSubMode>
          eyebrow={<>Jeu actif · <span className="ui-num">{active.name}</span></>}
          title="Automatique"
          description="OpenStats enchaîne seul profilage, tests et modèles, puis résume ce qu’il a trouvé."
          tabs={AUTO_TABS.map(entry => ({
            value: entry.key,
            label: entry.label,
            icon: <entry.icon className="w-4 h-4" aria-hidden="true" />,
          }))}
          activeTab={tab}
          onTabChange={next => handleSelectTab(next)}
        />
      )}

      {tab === 'methodology' && (
        <MethodologyPanel key={active.id} datasetId={active.id} datasetName={active.name} />
      )}

      {tab === 'studio' && (
        <Suspense fallback={<SkeletonTable rows={6} columns={4} />}>
          <AnalysisWizard key={active.id} datasetId={active.id} />
        </Suspense>
      )}

      {tab === 'overview' && (
        <AutoPipelinePanel
          key={active.id}
          datasetId={active.id}
          datasetName={active.name}
          onComplete={execution => {
            if (execution) {
              navigate('/analyzer/results', {
                state: { autoPipelineExecution: execution, datasetId: active.id },
              });
            }
          }}
        />
      )}

      {tab === 'insights' && <InsightsPanel key={active.id} datasetId={active.id} />}
      {tab === 'prep' && <DataPrepPanel key={active.id} datasetId={active.id} />}
    </div>
  );
}
