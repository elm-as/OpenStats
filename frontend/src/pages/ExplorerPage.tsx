import { Database, Upload } from 'lucide-react';
import { Link } from 'react-router-dom';
import ExplorerPanel from '../components/explorer/ExplorerPanel';
import { ExplorerSkeleton } from '../components/explorer/ExplorerSkeleton';
import { EmptyState } from '../components/ui';
import { useWorkspace } from '../components/shell/useWorkspace';

/**
 * Écran Explorateur FDR.
 *
 * Le dataset actif vient du châssis (barre de contexte).
 */
export default function ExplorerPage() {
  const { active, isLoading, datasets } = useWorkspace();

  if (isLoading) {
    return <ExplorerSkeleton variant="page" />;
  }

  if (datasets.length === 0 || !active) {
    return (
      <EmptyState
        icon={<Database />}
        title="Aucun dataset à explorer"
        description="Importez un fichier CSV, XLSX ou JSON pour lancer l'exploration automatique avec contrôle FDR."
        action={
          <Link to="/workflow" className="ui-btn ui-btn-primary ui-focusable">
            <Upload className="w-3.5 h-3.5" aria-hidden="true" />
            Importer un dataset
          </Link>
        }
      />
    );
  }

  return <ExplorerPanel key={active.id} datasetId={active.id} datasetName={active.name} />;
}
