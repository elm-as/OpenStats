/** Couleur et vitesse d'un lien, selon la famille du bloc de départ. */
export function resolveEdgeStyle(sourceType?: string): { color: string; speed: string; speedOffset: string } {
  if (['dataset', 'cleaning', 'transform', 'computeVariable', 'typing'].includes(sourceType || '')) {
    return { color: '#38bdf8', speed: '2s', speedOffset: '1s' };
  }
  if ([
    'descriptiveNumeric',
    'descriptiveCategorical',
    'correlation',
    'vif',
    'pca',
    'ca',
    'mca',
    'clustering',
  ].includes(sourceType || '')) {
    return { color: '#8b5cf6', speed: '3s', speedOffset: '1.5s' };
  }
  if (['regression', 'classification', 'timeseries', 'multivariateTimeseries', 'simulation'].includes(sourceType || '')) {
    return { color: '#10b981', speed: '1.5s', speedOffset: '0.75s' };
  }
  return { color: '#f59e0b', speed: '2.5s', speedOffset: '1.25s' };
}
