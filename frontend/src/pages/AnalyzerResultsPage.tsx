import { useLocation, useNavigate } from 'react-router-dom';
import ResultsWizard from '../components/wizard/ResultsWizard';

/**
 * Vue consolidée des résultats d'un pipeline automatique.
 * Délègue l'en-tête unique à `ResultsWizard` pour éviter toute double barre de titre.
 */
export default function AnalyzerResultsPage() {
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
    navigate('/analyzer', { replace: true });
    return null;
  }

  const { autoPipelineExecution: execution, datasetId } = state;

  return (
    <div className="animate-fade-in">
      <ResultsWizard
        datasetId={datasetId}
        execution={execution}
        onReset={() => navigate('/analyzer')}
        onLowCode={() => navigate('/canvas')}
      />
    </div>
  );
}
