import { useLocation, useNavigate } from 'react-router-dom';
import ResultsWizard from '../components/wizard/ResultsWizard';
import ModuleFrame from '../components/shell/ModuleFrame';

/**
 * Vue consolidée des résultats d'un pipeline automatique.
 * Délègue l'en-tête unique à `ResultsWizard` pour éviter toute double barre de titre.
 */
export default function AutoResultsPage() {
  const location = useLocation();
  const navigate = useNavigate();

  let state = location.state as { autoPipelineExecution?: any; datasetId?: string } | null;

  if (!state?.autoPipelineExecution || !state?.datasetId) {
    try {
      const stored = sessionStorage.getItem('autoPipelineExecution');
      const storedDs = sessionStorage.getItem('autoPipelineDatasetId');
      if (stored && storedDs) {
        state = {
          autoPipelineExecution: JSON.parse(stored),
          datasetId: storedDs,
        };
      }
    } catch {
      /* sessionStorage indisponible */
    }
  }

  if (!state?.autoPipelineExecution || !state?.datasetId) {
    navigate('/auto', { replace: true });
    return null;
  }

  const { autoPipelineExecution: execution, datasetId } = state;

  return (
    <ModuleFrame title="Automatique">
      <ResultsWizard
        datasetId={datasetId}
        execution={execution}
        onReset={() => navigate('/auto')}
        onLowCode={() => navigate('/flow')}
      />
    </ModuleFrame>
  );
}
