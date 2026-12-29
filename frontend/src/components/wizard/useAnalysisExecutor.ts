import { extractErrorMessage } from '../ui/errorMessage';
import { useSyncExternalStore } from 'react';
import {
  useRunAnalysisMutation,
  useRunTestMutation,
  useTrainModelsMutation,
  useRunStationarityMutation,
  useRunAdvancedAnalysisMutation,
  useRunTimeSeriesMutation,
} from '../../store/api';
import type {
  AnalysisCapability,
  CorrelationResult,
  DescriptiveStats,
} from '../../types';
import type { WizardStep } from './WizardTypes';
import {
  SANS_RESULTAT,
  getWizardSnapshot,
  subscribeWizardStore,
  updateWizardSession,
  type WizardSessionState,
} from './wizardSessionStore';

const ADVANCED_KEYS = new Set([
  'survival',
  'causal',
  'panel',
  'quantileRegression',
  'powerAnalysis',
  'equivalenceTest',
  // Analyses de l'Atelier, avec les mêmes exécuteurs
  'bootstrap', 'outliers', 'testNormality', 'chowTest', 'granger', 'cointegration',
  'clustering', 'hierarchicalClustering', 'explainability', 'regressionDiagnostics',
  'tsDecomposition', 'garch', 'countModel', 'manifold', 'testAnova', 'insights',
]);

export interface ExecuteAnalysisOptions {
  analysis: AnalysisCapability;
  config: Record<string, string>;
  selectedModels: string[];
  setWizardStep: (step: WizardStep) => void;
}

const TEST_TYPES: Record<string, string> = {
  test_compare_means: 'compare_means',
  test_correlation: 'correlation',
  test_independence: 'independence',
};

export function useAnalysisExecutor(datasetId: string) {
  const [runAnalysis] = useRunAnalysisMutation();
  const [runTest] = useRunTestMutation();
  const [runStationarity] = useRunStationarityMutation();
  const [trainModels] = useTrainModelsMutation();
  const [runTimeSeries] = useRunTimeSeriesMutation();
  const [runAdvancedAnalysis] = useRunAdvancedAnalysisMutation();

  const session = useSyncExternalStore(
    subscribeWizardStore,
    () => getWizardSnapshot(datasetId),
    () => getWizardSnapshot(undefined),
  );

  /** Efface les résultats et abandonne le calcul en cours : sa réponse sera ignorée. */
  const resetResults = () => {
    updateWizardSession(datasetId, {
      ...SANS_RESULTAT,
      error: null,
      running: false,
      runId: getWizardSnapshot(datasetId).runId + 1,
    });
  };

  /** Lance l'analyse et rend la partie de la session qu'elle remplit. */
  const calculer = async (opts: ExecuteAnalysisOptions): Promise<Partial<WizardSessionState>> => {
    const { analysis, config, selectedModels } = opts;
    const { key } = analysis;

    if (key === 'descriptive_numeric' || key === 'descriptive_categorical') {
      const result = await runAnalysis(datasetId).unwrap();
      return { descriptiveStats: result.descriptive_stats as DescriptiveStats };
    }
    if (key === 'correlation_pearson' || key === 'correlation_spearman') {
      const result = await runAnalysis(datasetId).unwrap();
      const method = key === 'correlation_pearson' ? 'pearson' : 'spearman';
      const correlations = (result.correlations as Record<string, CorrelationResult & { error?: string }>)?.[method];
      if (!correlations || correlations.error) throw new Error(correlations?.error || 'Corrélations non calculées');
      return { correlations };
    }
    if (key === 'vif') {
      const vif = (await runAnalysis(datasetId).unwrap()).vif as WizardSessionState['vif'];
      if (!vif?.length) {
        throw new Error('Il faut au moins deux variables numériques, et assez de lignes sans valeur manquante.');
      }
      return { vif };
    }
    if (TEST_TYPES[key]) {
      const testType = TEST_TYPES[key];
      const testConfig: Record<string, string> =
        testType === 'compare_means'
          ? { test_type: testType, group_col: config.group_col, value_col: config.value_col }
          : { test_type: testType, col1: config.col1, col2: config.col2 };
      return { testResult: await runTest({ id: datasetId, config: testConfig }).unwrap() };
    }
    if (key === 'test_stationarity') {
      return { stationarityResult: await runStationarity({ id: datasetId, col: config.col }).unwrap() };
    }
    if (key.startsWith('modeling_')) {
      if (!config.target_column) throw new Error('Variable cible requise');
      return {
        modelResults: await trainModels({
          id: datasetId,
          target_column: config.target_column,
          models: selectedModels.length > 0 ? selectedModels : undefined,
          split_strategy: (config.split_strategy as any) || undefined,
        }).unwrap(),
      };
    }
    if (key === 'timeseries') {
      const timeseriesResult = await runTimeSeries({
        id: datasetId,
        date_col: config.date_col,
        value_col: config.value_col,
        forecast_steps: Number(config.forecast_steps) || 10,
      }).unwrap();
      if (timeseriesResult.error) throw new Error(timeseriesResult.error);
      return { timeseriesResult };
    }
    if (key === 'timeseries_multivariate') {
      return { seriesRun: getWizardSnapshot(datasetId).runId };
    }
    if (ADVANCED_KEYS.has(key)) {
      const res = await runAdvancedAnalysis({ id: datasetId, analysis_key: key, params: config }).unwrap();
      return { advancedResult: { key, data: res.result } };
    }
    throw new Error(`Analyse « ${analysis.label} » non prise en charge ici.`);
  };

  const executeAnalysis = async (opts: ExecuteAnalysisOptions) => {
    const runId = getWizardSnapshot(datasetId).runId + 1;
    updateWizardSession(datasetId, { error: null, running: true, runId });
    opts.setWizardStep('results');
    let suite: Partial<WizardSessionState>;
    try {
      suite = { ...SANS_RESULTAT, ...(await calculer(opts)) };
    } catch (err: any) {
      suite = { error: extractErrorMessage(err) };
    }
    // Une autre analyse a été ouverte entre-temps : ce résultat n'est plus attendu.
    if (getWizardSnapshot(datasetId).runId !== runId) return;
    updateWizardSession(datasetId, { ...suite, running: false });
  };

  return {
    descriptiveStats: session.descriptiveStats,
    correlations: session.correlations,
    vif: session.vif,
    testResult: session.testResult,
    stationarityResult: session.stationarityResult,
    modelResults: session.modelResults,
    advancedResult: session.advancedResult,
    timeseriesResult: session.timeseriesResult,
    seriesRun: session.seriesRun,
    error: session.error,
    setError: (error: string | null) => updateWizardSession(datasetId, { error }),
    resetResults,
    executeAnalysis,
    isLoading: session.running,
  };
}
