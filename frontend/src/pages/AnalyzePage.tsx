import { lazy, Suspense } from 'react';
import { Link } from 'react-router-dom';
import { Database, Upload } from 'lucide-react';
import ModuleFrame from '../components/shell/ModuleFrame';
import { useWorkspace } from '../components/shell/useWorkspace';
import { EmptyState, SkeletonTable } from '../components/ui';

const AnalysisWizard = lazy(() => import('../components/wizard/AnalysisWizard'));

/**
 * Module Analyser : le catalogue des méthodes, puis un espace de travail
 * où réglages et résultat tiennent sur le même écran.
 */
export default function AnalyzePage() {
  const { active, isLoading } = useWorkspace();

  return (
    <ModuleFrame title="Analyser">
      {isLoading ? (
        <SkeletonTable rows={6} columns={5} />
      ) : !active ? (
        <EmptyState
          icon={<Database />}
          title="Aucun jeu de données"
          description="Importez un fichier CSV, Excel, JSON ou Parquet pour lancer des tests, des modèles ou des séries temporelles."
          action={(
            <Link to="/import" className="ui-btn ui-btn-primary ui-focusable">
              <Upload className="w-3.5 h-3.5" aria-hidden="true" />
              Importer un jeu de données
            </Link>
          )}
        />
      ) : (
        <Suspense fallback={<SkeletonTable rows={6} columns={4} />}>
          <AnalysisWizard key={active.id} datasetId={active.id} />
        </Suspense>
      )}
    </ModuleFrame>
  );
}
