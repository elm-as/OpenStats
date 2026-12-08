import { Database, Upload } from 'lucide-react';
import { Link } from 'react-router-dom';
import ReportWorkbench from '../components/report/ReportWorkbench';
import { EmptyState, Spinner } from '../components/ui';
import { useWorkspace } from '../components/shell/useWorkspace';
import ModuleFrame from '../components/shell/ModuleFrame';

/** Module Rapport : le rapport d'analyse du jeu actif, en aperçu et à l'export. */
export default function ReportPage() {
  const { active, isLoading, datasets } = useWorkspace();

  if (isLoading) return <ModuleFrame title="Rapport"><div className="grid place-items-center h-64"><Spinner /></div></ModuleFrame>;

  if (datasets.length === 0 || !active) {
    return (
      <ModuleFrame title="Rapport">
      <EmptyState
        icon={<Database />}
        title="Aucun jeu de données"
        description="Importez un fichier, lancez vos analyses : le rapport se rédige à partir de leurs résultats."
        action={
          <Link to="/import" className="ui-btn ui-btn-primary ui-focusable">
            <Upload className="w-3.5 h-3.5" aria-hidden="true" />
            Importer un jeu de données
          </Link>
        }
      />
      </ModuleFrame>
    );
  }

  return (
    <ModuleFrame title="Rapport">
      <ReportWorkbench key={active.id} datasetId={active.id} datasetName={active.name} />
    </ModuleFrame>
  );
}
