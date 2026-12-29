import { useState, useMemo, useRef, useSyncExternalStore } from 'react';
import {
  useGetCapabilitiesQuery,
  useSetExcludedColumnsMutation,
  useDetectPipelineQuery,
} from '../../store/api';
import type { AnalysisCapability } from '../../types';
import { WizardOverviewStep } from './WizardOverviewStep';
import { WizardSelectStep } from './WizardSelectStep';
import { WizardWorkspaceStep, SELF_CONFIGURED } from './WizardWorkspaceStep';
import { ErrorState, SkeletonCard } from '../ui';
import { useAnalysisExecutor } from './useAnalysisExecutor';
import {
  getWizardSnapshot,
  subscribeWizardStore,
  updateWizardSession,
} from './wizardSessionStore';
import { FAMILY_OF, type WizardStep } from './WizardTypes';

interface Props {
  datasetId: string;
}

function validateAnalysisConfig(
  analysis: AnalysisCapability,
  configValues: Record<string, string>,
): string | null {
  for (const field of analysis.config_fields || []) {
    if (!field.optional && !configValues[field.key]) {
      return `Veuillez sélectionner : ${field.label}`;
    }
    if (!field.optional && field.type === 'multiselect' && configValues[field.key] && configValues[field.key].split(',').filter(Boolean).length < 2) {
      return `Veuillez sélectionner au moins 2 options pour : ${field.label}`;
    }
  }
  const twoVarTest = analysis.key === 'test_correlation' || analysis.key === 'test_independence';
  if (twoVarTest && configValues.col1 === configValues.col2) {
    return 'Les deux variables doivent être différentes';
  }
  if (analysis.key.startsWith('modeling_') && !configValues.target_column) {
    return 'Veuillez sélectionner la variable cible';
  }
  return null;
}

export default function AnalysisWizard({ datasetId }: Props) {
  const {
    data: capabilities,
    isLoading: loadingCaps,
    refetch: refetchCapabilities,
  } = useGetCapabilitiesQuery(datasetId);
  const [setExcludedColumns] = useSetExcludedColumnsMutation();

  const wizardSession = useSyncExternalStore(
    subscribeWizardStore,
    () => getWizardSnapshot(datasetId),
    () => getWizardSnapshot(undefined),
  );
  const { wizardStep, selectedAnalysis, configValues, selectedModels } = wizardSession;
  const setWizardStep = (next: WizardStep) => updateWizardSession(datasetId, { wizardStep: next });
  const setSelectedAnalysis = (next: AnalysisCapability | null) => updateWizardSession(datasetId, { selectedAnalysis: next });
  const setConfigValues = (
    updater: Record<string, string> | ((prev: Record<string, string>) => Record<string, string>),
  ) => {
    const next = typeof updater === 'function' ? updater(getWizardSnapshot(datasetId).configValues) : updater;
    setError(null);
    updateWizardSession(datasetId, { configValues: next });
  };
  const setSelectedModels = (
    updater: string[] | ((prev: string[]) => string[]),
  ) => {
    const next = typeof updater === 'function' ? updater(getWizardSnapshot(datasetId).selectedModels) : updater;
    updateWizardSession(datasetId, { selectedModels: next });
  };
  const [showColumnFilter, setShowColumnFilter] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);

  const wizardRef = useRef<HTMLDivElement>(null);

  const { data: pipelineDetection } = useDetectPipelineQuery({ id: datasetId });
  const suggestedTarget = pipelineDetection?.profile?.suggested_target ?? null;
  const candidateTargets = pipelineDetection?.profile?.candidate_targets ?? [];

  const {
    descriptiveStats,
    correlations,
    vif,
    testResult,
    stationarityResult,
    modelResults,
    advancedResult,
    timeseriesResult,
    seriesRun,
    error,
    setError,
    resetResults,
    executeAnalysis,
    isLoading,
  } = useAnalysisExecutor(datasetId);

  const grouped = useMemo(() => {
    if (!capabilities) return {};
    const groups: Record<string, AnalysisCapability[]> = {};
    for (const a of capabilities.analyses) {
      // Les transformations se font dans Données › Nettoyer.
      if (a.category === 'transformation') continue;
      const family = FAMILY_OF[a.category] ?? 'decrire';
      if (!groups[family]) groups[family] = [];
      groups[family].push(a);
    }
    return groups;
  }, [capabilities]);

  const hasResult = Boolean(
    descriptiveStats || correlations || vif.length || testResult || stationarityResult || modelResults || advancedResult
    || timeseriesResult || seriesRun,
  );

  const availableCount = capabilities?.analyses.filter(a => a.available).length ?? 0;
  const totalCount = capabilities?.analyses.length ?? 0;

  const allColumns = useMemo(() => {
    if (!capabilities) return [];
    const cols = new Set<string>();
    for (const list of Object.values(capabilities.columns)) {
      for (const c of list) cols.add(c);
    }
    for (const c of capabilities.excluded_columns || []) cols.add(c);
    return Array.from(cols);
  }, [capabilities]);

  const excludedSet = useMemo(
    () => new Set(capabilities?.excluded_columns || []),
    [capabilities]
  );

  const handleToggleColumn = async (col: string) => {
    const currentExcluded = capabilities?.excluded_columns || [];
    const newExcluded = excludedSet.has(col)
      ? currentExcluded.filter(c => c !== col)
      : [...currentExcluded, col];
    await setExcludedColumns({ id: datasetId, excluded_columns: newExcluded });
    refetchCapabilities();
  };

  const handleExcludeAll = async () => {
    await setExcludedColumns({ id: datasetId, excluded_columns: allColumns });
    refetchCapabilities();
  };

  const handleIncludeAll = async () => {
    await setExcludedColumns({ id: datasetId, excluded_columns: [] });
    refetchCapabilities();
  };

  const handleSelectAnalysis = (analysis: AnalysisCapability) => {
    if (!analysis.available) return;
    const defaults: Record<string, string> = {};
    for (const field of analysis.config_fields || []) {
      if (field.type !== 'select') continue;
      if (field.key === 'forecast_steps' && field.options.includes('10')) {
        defaults[field.key] = '10';
      } else if (field.key === 'method' && field.options.includes('psm')) {
        defaults[field.key] = 'psm';
      } else if (field.options.length === 1 && !field.optional) {
        defaults[field.key] = field.options[0];
      }
    }
    if (analysis.key.startsWith('modeling_') && suggestedTarget) defaults.target_column = suggestedTarget;
    setSelectedAnalysis(analysis);
    setConfigValues(defaults);
    setSelectedModels([]);
    resetResults();
    if (SELF_CONFIGURED.has(analysis.key)) {
      setWizardStep('results');
      return;
    }
    if (
      (analysis.config_fields && analysis.config_fields.length > 0) ||
      analysis.category === 'modeling'
    ) {
      setWizardStep('configure');
    } else {
      executeAnalysis({ analysis, config: {}, selectedModels, setWizardStep });
    }
  };

  const handleConfigure = () => {
    if (!selectedAnalysis) return;
    const validationError = validateAnalysisConfig(selectedAnalysis, configValues);
    if (validationError) {
      setError(validationError);
      return;
    }
    setError(null);
    executeAnalysis({ analysis: selectedAnalysis, config: configValues, selectedModels, setWizardStep });
  };

  const resetWizard = () => {
    setWizardStep('overview');
    setSelectedAnalysis(null);
    setConfigValues({});
    setSelectedModels([]);
    setSelectedCategory(null);
    resetResults();
  };

  const goToSelect = (category?: string) => {
    setSelectedCategory(category ?? null);
    setWizardStep('select');
    setTimeout(() => wizardRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 50);
  };

  if (loadingCaps) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3" role="status" aria-label="Chargement des capacités">
        <SkeletonCard />
        <SkeletonCard />
        <SkeletonCard />
      </div>
    );
  }

  if (!capabilities) {
    return (
      <ErrorState
        title="Impossible de charger les capacités d’analyse"
        onRetry={() => refetchCapabilities()}
      />
    );
  }

  return (
    <div className="flex flex-col" style={{ gap: 'var(--ui-gap-3)' }} ref={wizardRef}>
      {wizardStep === 'overview' && (
        <WizardOverviewStep
          capabilities={capabilities}
          availableCount={availableCount}
          totalCount={totalCount}
          showColumnFilter={showColumnFilter}
          setShowColumnFilter={setShowColumnFilter}
          allColumns={allColumns}
          excludedSet={excludedSet}
          onToggleColumn={handleToggleColumn}
          onIncludeAll={handleIncludeAll}
          onExcludeAll={handleExcludeAll}
          grouped={grouped}
          onSelectAnalysis={handleSelectAnalysis}
        />
      )}

      {wizardStep === 'select' && (
        <WizardSelectStep
          selectedCategory={selectedCategory}
          grouped={grouped}
          onSelectAnalysis={handleSelectAnalysis}
          onBack={() => {
            setSelectedCategory(null);
            setWizardStep('overview');
          }}
        />
      )}

      {(wizardStep === 'configure' || wizardStep === 'results') && selectedAnalysis && (
        <WizardWorkspaceStep
          datasetId={datasetId}
          selectedAnalysis={selectedAnalysis}
          capabilities={capabilities}
          configValues={configValues}
          setConfigValues={setConfigValues}
          selectedModels={selectedModels}
          setSelectedModels={setSelectedModels}
          candidateTargets={candidateTargets}
          allColumns={allColumns}
          excludedSet={excludedSet}
          pipelineDetection={pipelineDetection}
          descriptiveStats={descriptiveStats}
          correlations={correlations}
          vif={vif}
          testResult={testResult}
          stationarityResult={stationarityResult}
          modelResults={modelResults}
          advancedResult={advancedResult}
          timeseriesResult={timeseriesResult}
          seriesRun={seriesRun}
          hasResult={hasResult}
          isLoading={isLoading}
          error={error}
          onRun={handleConfigure}
          onReset={resetWizard}
          onRefetchCapabilities={refetchCapabilities}
        />
      )}
    </div>
  );
}
