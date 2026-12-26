import { useState, useEffect, useRef, useMemo } from 'react';
import { getAvailableAnalyses } from './PipelineTypes';

export function usePipelineSelection(profile: any) {
  const [selectedTarget, setSelectedTarget] = useState<string | null>(null);
  const [selectedTaskType, setSelectedTaskType] = useState<
    'auto' | 'forecast' | 'regression' | 'classification' | 'exploration'
  >('auto');
  const [smartFeedback, setSmartFeedback] = useState<string | null>(null);

  const [selectedAnalyses, setSelectedAnalyses] = useState<Set<string>>(
    new Set([
      'clean',
      'descriptive',
      'correlations',
      'stationarity',
      'cointegration',
      'timeseries_forecast',
      'timeseries_multivariate',
      'vif',
      'transform',
      'pca',
      'model',
      'explainability',
      'insights',
      'report',
    ])
  );
  const [excludedColumns, setExcludedColumns] = useState<string[]>([]);
  const initializedRef = useRef(false);

  const allColumns = useMemo(() => {
    if (!profile) return [];
    const cols = new Set<string>();
    (profile.numeric_cols || []).forEach((c: string) => cols.add(c));
    (profile.categorical_cols || []).forEach((c: string) => cols.add(c));
    (profile.binary_cols || []).forEach((c: string) => cols.add(c));
    (profile.temporal_cols || []).forEach((c: string) => cols.add(c));
    (profile.discrete_cols || []).forEach((c: string) => cols.add(c));
    (profile.id_cols || []).forEach((c: string) => cols.add(c));
    return Array.from(cols);
  }, [profile]);

  const targetStatType = useMemo(() => {
    if (!selectedTarget || !profile) return null;
    return profile.column_types?.[selectedTarget] || 'numeric';
  }, [selectedTarget, profile]);

  const detectedProblem = useMemo(() => {
    if (selectedTaskType !== 'auto') return selectedTaskType;
    if (
      profile?.has_temporal &&
      selectedTarget &&
      targetStatType &&
      ['numeric', 'discrete', 'continu'].includes(targetStatType)
    ) {
      return 'forecast';
    }
    if (
      selectedTarget &&
      (targetStatType === 'binary' || profile?.binary_cols?.includes(selectedTarget))
    ) {
      return 'binary_classification';
    }
    if (selectedTarget && targetStatType === 'categorical') {
      return 'multiclass_classification';
    }
    if (selectedTarget) {
      return 'regression';
    }
    return profile?.problem_type || 'exploration';
  }, [selectedTaskType, profile, selectedTarget, targetStatType]);

  const handleSelectTarget = (col: string | null) => {
    if (!col) {
      setSelectedTarget(null);
      setSelectedTaskType('exploration');
      setSelectedAnalyses(
        new Set(['clean', 'descriptive', 'correlations', 'pca', 'manifold', 'insights', 'report'])
      );
      setSmartFeedback(
        "Mode exploration activé : focalisé sur les statistiques descriptives, corrélations et l'analyse factorielle (ACP)."
      );
      return;
    }

    setSelectedTarget(col);
    const colType = profile?.column_types?.[col] || 'numeric';
    const isBin = profile?.binary_cols?.includes(col) || colType === 'binary';
    const isCat = profile?.categorical_cols?.includes(col) || colType === 'categorical';
    const isTemp = profile?.temporal_cols?.includes(col) || colType === 'temporal';
    const hasTimeStructure = Boolean(profile?.has_temporal && profile?.temporal_cols?.length > 0);
    const isPanel = Boolean(profile?.is_panel);

    if (isTemp) {
      setSelectedTaskType('forecast');
      setSmartFeedback(`« ${col} » est une date : elle servira d’axe du temps pour vos prévisions.`);
    } else if (isBin || isCat) {
      setSelectedTaskType('classification');
      setSelectedAnalyses(
        new Set([
          'clean',
          'descriptive',
          'correlations',
          'transform',
          'model',
          'explainability',
          'insights',
          'report',
        ])
      );
      setSmartFeedback(
        `« ${col} » est une catégorie : OpenStats cherchera ce qui permet de la prévoir.`
      );
    } else if (isPanel) {
      // Empiler les entites sur les memes dates pour un ARIMA n'a pas de sens :
      // on preselectionne l'econometrie de panel, pas les modeles univaries.
      setSelectedTaskType('regression');
      setSelectedAnalyses(
        new Set([
          'clean',
          'descriptive',
          'correlations',
          'panel',
          'vif',
          'transform',
          'model',
          'explainability',
          'insights',
          'report',
        ])
      );
      setSmartFeedback(
        `Structure de panel détectée : ${profile?.panel_structure?.n_entities ?? '?'} entités × ` +
          `${profile?.panel_structure?.n_periods ?? '?'} périodes. Effets fixes, effets aléatoires ` +
          `et test de Hausman activés.`
      );
    } else if (hasTimeStructure) {
      setSelectedTaskType('forecast');
      setSelectedAnalyses(
        new Set([
          'clean',
          'descriptive',
          'correlations',
          'stationarity',
          'cointegration',
          'timeseries_forecast',
          'timeseries_multivariate',
          'vif',
          'transform',
          'model',
          'explainability',
          'insights',
          'report',
        ])
      );
      setSmartFeedback(
        `Vos données suivent le temps (« ${profile?.temporal_cols?.[0]} ») : les prévisions sont activées.`
      );
    } else {
      setSelectedTaskType('regression');
      setSelectedAnalyses(
        new Set([
          'clean',
          'descriptive',
          'correlations',
          'vif',
          'transform',
          'pca',
          'model',
          'explainability',
          'insights',
          'report',
        ])
      );
      setSmartFeedback(
        `« ${col} » est un nombre : OpenStats cherchera ce qui le fait varier.`
      );
    }
  };

  const handleSelectTaskType = (
    mode: 'auto' | 'forecast' | 'regression' | 'classification' | 'exploration'
  ) => {
    setSelectedTaskType(mode);
    if (mode === 'forecast') {
      setSelectedAnalyses(
        new Set([
          'clean',
          'descriptive',
          'correlations',
          'stationarity',
          'cointegration',
          'timeseries_forecast',
          'timeseries_multivariate',
          'vif',
          'transform',
          'model',
          'explainability',
          'insights',
          'report',
        ])
      );
      setSmartFeedback('Séries temporelles : tendance, saisons et prévisions activées.');
    } else if (mode === 'classification') {
      setSelectedAnalyses(
        new Set([
          'clean',
          'descriptive',
          'correlations',
          'transform',
          'model',
          'explainability',
          'insights',
          'report',
        ])
      );
      setSmartFeedback('Prédire une catégorie : plusieurs modèles seront comparés.');
    } else if (mode === 'regression') {
      setSelectedAnalyses(
        new Set([
          'clean',
          'descriptive',
          'correlations',
          'vif',
          'transform',
          'pca',
          'model',
          'explainability',
          'insights',
          'report',
        ])
      );
      setSmartFeedback('Prédire un nombre : plusieurs modèles seront comparés et vérifiés.');
    } else if (mode === 'exploration') {
      setSelectedAnalyses(
        new Set(['clean', 'descriptive', 'correlations', 'pca', 'manifold', 'insights', 'report'])
      );
      setSmartFeedback('Sans cible : OpenStats cherche les liens et les groupes dans vos données.');
    }
  };

  useEffect(() => {
    if (profile && !initializedRef.current) {
      if (profile.suggested_target) {
        handleSelectTarget(profile.suggested_target);
      } else {
        setSelectedTaskType('exploration');
      }
      const autoExcluded = [...(profile.id_cols || []), ...(profile.high_missing_cols || [])];
      if (autoExcluded.length > 0) {
        setExcludedColumns(autoExcluded);
      }
      initializedRef.current = true;
    }
  }, [profile]);

  const availableAnalyses = useMemo(
    () => getAvailableAnalyses(profile, selectedTarget),
    [profile, selectedTarget]
  );

  const toggleAnalysis = (key: string) => {
    setSelectedAnalyses(prev => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
  };

  const applyPreset = (preset: 'all' | 'recommended' | 'minimal') => {
    if (preset === 'all') {
      setSelectedAnalyses(new Set(availableAnalyses.map(a => a.key)));
      setSmartFeedback('Tous les modules sont activés.');
    } else if (preset === 'recommended') {
      setSelectedAnalyses(new Set(availableAnalyses.filter(a => a.recommended).map(a => a.key)));
      setSmartFeedback('Modules conseillés pour vos données.');
    } else if (preset === 'minimal') {
      setSelectedAnalyses(new Set(['clean', 'descriptive', 'model', 'insights']));
      setSmartFeedback('Le strict nécessaire, pour un résultat rapide.');
    }
  };

  return {
    selectedTarget,
    selectedTaskType,
    smartFeedback,
    selectedAnalyses,
    excludedColumns,
    allColumns,
    detectedProblem,
    availableAnalyses,
    handleSelectTarget,
    handleSelectTaskType,
    toggleAnalysis,
    applyPreset,
  };
}
