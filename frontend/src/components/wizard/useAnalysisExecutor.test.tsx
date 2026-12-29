import { act, renderHook, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { AnalysisCapability } from '../../types';
import { updateWizardSession } from './wizardSessionStore';

const { appels, reponse } = vi.hoisted(() => ({
  appels: { modele: vi.fn(), series: vi.fn(), avancee: vi.fn() },
  reponse: (f: (arg: unknown) => Promise<unknown>) => () => [(arg: unknown) => ({ unwrap: () => f(arg) }), {}],
}));
vi.mock('../../store/api', () => ({
  useRunAnalysisMutation: reponse(async () => ({ vif: [] })),
  useRunTestMutation: reponse(async () => ({})),
  useRunStationarityMutation: reponse(async () => ({})),
  useTrainModelsMutation: reponse(arg => appels.modele(arg)),
  useRunTimeSeriesMutation: reponse(arg => appels.series(arg)),
  useRunAdvancedAnalysisMutation: reponse(arg => appels.avancee(arg)),
}));

import { useAnalysisExecutor } from './useAnalysisExecutor';

const analyse = (key: string) => ({ key, label: key }) as AnalysisCapability;
const options = (key: string, config: Record<string, string> = {}) => ({
  analysis: analyse(key), config, selectedModels: [], setWizardStep: vi.fn(),
});

describe('useAnalysisExecutor', () => {
  beforeEach(() => updateWizardSession('jeu', { runId: 0, running: false, error: null, modelResults: null, timeseriesResult: null }));

  it('calcule la série univariée dès « Exécuter »', async () => {
    appels.series.mockResolvedValue({ best_model: 'arima', models: {}, ranking: [] });
    const { result } = renderHook(() => useAnalysisExecutor('jeu'));
    await act(() => result.current.executeAnalysis(options('timeseries', { date_col: 'date', value_col: 'ventes', forecast_steps: '20' })));
    expect(appels.series).toHaveBeenCalledWith({ id: 'jeu', date_col: 'date', value_col: 'ventes', forecast_steps: 20 });
    expect(result.current.timeseriesResult?.best_model).toBe('arima');
  });

  it('ouvre le panneau des séries multivariées', async () => {
    const { result } = renderHook(() => useAnalysisExecutor('jeu'));
    await act(() => result.current.executeAnalysis(options('timeseries_multivariate')));
    expect(result.current.seriesRun).toBeGreaterThan(0);
  });

  it('un modèle en cours ne bloque pas une autre analyse et n’écrase pas son résultat', async () => {
    let finir: (v: unknown) => void = () => {};
    appels.modele.mockReturnValue(new Promise(r => { finir = r; }));
    appels.avancee.mockResolvedValue({ result: { ok: 1 } });
    const { result } = renderHook(() => useAnalysisExecutor('jeu'));
    act(() => { void result.current.executeAnalysis(options('modeling_regression', { target_column: 'y' })); });
    expect(result.current.isLoading).toBe(true);
    act(() => result.current.resetResults());
    expect(result.current.isLoading).toBe(false);
    await act(() => result.current.executeAnalysis(options('garch')));
    await act(async () => { finir({ ranking: [] }); });
    await waitFor(() => expect(result.current.advancedResult?.key).toBe('garch'));
    expect(result.current.modelResults).toBeNull();
  });

  it('dit pourquoi le VIF est vide au lieu de ne rien afficher', async () => {
    const { result } = renderHook(() => useAnalysisExecutor('jeu'));
    await act(() => result.current.executeAnalysis(options('vif')));
    expect(result.current.error).toContain('deux variables numériques');
  });
});
