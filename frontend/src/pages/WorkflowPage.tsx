import { useEffect, useState } from 'react';
import { useParams, useNavigate, Navigate, Link } from 'react-router-dom';
import { Upload, Sparkles, Workflow, ArrowRight, FileSpreadsheet, Clock } from 'lucide-react';
import { useGetDatasetQuery } from '../store/api';
import { useAppDispatch } from '../hooks';
import { setCurrentDataset } from '../store/slices/datasetSlice';
import FileUpload from '../components/dataset/FileUpload';
import DataProfile from '../components/dataset/DataProfile';
import CleaningPanel from '../components/transform/CleaningPanel';
import HistoryPanel from '../components/dataset/HistoryPanel';
import { ErrorState, SegmentedControl, SkeletonTable } from '../components/ui';

const VALID_STEPS = new Set<string>(['upload', 'profile', 'clean']);
type StepKey = 'upload' | 'profile' | 'clean';
type WorkflowSubMode = 'profile' | 'clean' | 'history';

export default function WorkflowPage() {
  const { datasetId, step: urlStep } = useParams<{ datasetId: string; step: string }>();
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const [activeTab, setActiveTab] = useState<'profile' | 'history'>('profile');

  const currentStep: StepKey = (urlStep && VALID_STEPS.has(urlStep) ? urlStep : 'upload') as StepKey;

  const { data: dataset, isLoading, error, refetch } = useGetDatasetQuery(datasetId!, { skip: !datasetId });

  useEffect(() => {
    if (datasetId) {
      dispatch(setCurrentDataset(datasetId));
    }
  }, [datasetId, dispatch]);

  if (urlStep && !VALID_STEPS.has(urlStep)) {
    return <Navigate to={datasetId ? `/workflow/${datasetId}/profile` : '/workflow'} replace />;
  }

  if (!datasetId && currentStep !== 'upload') {
    return <Navigate to="/workflow" replace />;
  }

  const handleUploaded = (id: string) => {
    navigate(`/workflow/${id}/profile`, { replace: true });
  };

  const goToStep = (step: StepKey) => {
    if (step === 'upload') {
      navigate('/workflow');
      return;
    }
    if (datasetId && step !== currentStep) {
      navigate(`/workflow/${datasetId}/${step}`);
    }
  };

  const subMode: WorkflowSubMode = currentStep === 'clean' ? 'clean' : activeTab;

  const handleSubModeChange = (next: WorkflowSubMode) => {
    if (next === 'clean') {
      goToStep('clean');
      return;
    }
    setActiveTab(next);
    goToStep('profile');
  };

  return (
    <div className="flex flex-col space-y-3 animate-fade-in">
      {!datasetId ? (
        <FileUpload onUploaded={handleUploaded} />
      ) : (
        <>
          <div
            className="ui-panel px-3 py-1.5 flex flex-wrap items-center justify-between gap-2"
            style={{ minHeight: 42 }}
          >
            <SegmentedControl<WorkflowSubMode>
              value={subMode}
              onChange={handleSubModeChange}
              role="tablist"
              ariaLabel="Sous-modes typage et nettoyage"
              options={[
                { value: 'profile', label: 'Variables & Typage', icon: <FileSpreadsheet className="w-3.5 h-3.5" /> },
                { value: 'clean', label: 'Nettoyage rapide', icon: <Sparkles className="w-3.5 h-3.5" /> },
                { value: 'history', label: 'Versions', icon: <Clock className="w-3.5 h-3.5" /> },
              ]}
            />

            <div className="flex items-center gap-2 shrink-0">
              <Link to="/workflow" className="ui-btn ui-focusable">
                <Upload className="w-3.5 h-3.5" />
                <span>Nouveau fichier</span>
              </Link>
              <button
                type="button"
                onClick={() => navigate(`/analyzer?dataset=${encodeURIComponent(datasetId)}`)}
                className="ui-btn ui-btn-primary ui-focusable"
                title="Lancer l'audit qualité et les 11 étapes méthodiques"
              >
                <Workflow className="w-3.5 h-3.5" />
                <span>Lancer la méthodologie</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          {currentStep === 'upload' && <FileUpload onUploaded={handleUploaded} />}

          {currentStep === 'profile' && isLoading && !dataset && (
            <SkeletonTable rows={8} columns={6} />
          )}

          {currentStep === 'profile' && Boolean(error) && !dataset && (
            <ErrorState
              title="Impossible de charger le profil du jeu de données"
              error={error}
              onRetry={() => refetch()}
            />
          )}

          {currentStep === 'profile' && dataset && (
            <>
              {activeTab === 'profile' && (
                <DataProfile profile={dataset.profile} datasetId={datasetId} />
              )}
              {activeTab === 'history' && <HistoryPanel datasetId={datasetId} />}
            </>
          )}

          {currentStep === 'clean' && (
            <CleaningPanel datasetId={datasetId} onCleaned={() => goToStep('profile')} />
          )}
        </>
      )}
    </div>
  );
}
