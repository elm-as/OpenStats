import { Database, FileText, Upload } from 'lucide-react';
import { Link } from 'react-router-dom';
import ReportWorkbench from '../components/report/ReportWorkbench';
import { EmptyState, Spinner } from '../components/ui';
import { useWorkspace } from '../components/shell/useWorkspace';

/** Module Rapport : le rapport d'analyse du jeu actif, en aperçu et à l'export. */
export default function ReportPage() {
  const { active, isLoading, datasets } = useWorkspace();

  if (isLoading) return <div className="grid place-items-center h-64"><Spinner /></div>;

  if (datasets.length === 0 || !active) {
    return (
      <EmptyState
        icon={<Database />}
        title="Aucun jeu de données"
        description="Importez un fichier, lancez vos analyses : le rapport se rédige à partir de leurs résultats."
        action={
          <Link to="/workflow" className="ui-btn ui-btn-primary ui-focusable">
            <Upload className="w-3.5 h-3.5" aria-hidden="true" />
            Importer un jeu de données
          </Link>
        }
      />
    );
  }

  return (
    <div className="os-ws">
      <header className="os-ws-head">
        <span className="os-ws-glyph" style={{ '--family': 'var(--ui-accent)' } as React.CSSProperties}>
          <FileText aria-hidden="true" />
        </span>
        <div className="os-ws-title">
          <h2>Rapport d’analyse</h2>
          <p>{active.name} · rédigé à partir des analyses lancées</p>
        </div>
      </header>
      <ReportWorkbench key={active.id} datasetId={active.id} datasetName={active.name} />
    </div>
  );
}
