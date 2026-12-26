/** Noms français des réglages et résultats gardés par le serveur. */
const LABELS: Record<string, string> = {
  test_type: 'Type de test',
  group_col: 'Groupes',
  value_col: 'Variable comparée',
  value_cols: 'Variables',
  col: 'Variable',
  col1: 'Première variable',
  col2: 'Deuxième variable',
  columns: 'Variables',
  target: 'Variable à expliquer',
  target_col: 'Variable à expliquer',
  features: 'Variables explicatives',
  date_col: 'Date',
  horizon: 'Horizon de prévision',
  test_size: 'Part gardée pour le test',
  method: 'Méthode',
  test: 'Test',
  statistic: 'Statistique',
  p_value: 'Valeur p',
  significant: 'Écart ou lien net',
  effect_size: 'Taille de l’effet',
  interpretation: 'effet',
  d_cohen: 'd de Cohen',
  eta_squared: 'η²',
  eta_squared_h: 'η² (H)',
  cramers_v: 'V de Cramér',
  n_rows: 'Lignes',
  n_cols: 'Colonnes',
  best_model: 'Meilleur modèle',
  best_model_key: 'Meilleur modèle',
  model_count: 'Modèles comparés',
  ranking_count: 'Modèles classés',
  task_type: 'Type de prédiction',
};

const VALUES: Record<string, string> = {
  compare_means: 'Comparaison de moyennes',
  correlation: 'Corrélation',
  independence: 'Indépendance',
  regression: 'Régression',
  classification: 'Classification',
};

/** Un nom inconnu reste lisible, sans ses tirets bas. */
export const historyLabel = (name: string): string => LABELS[name] ?? name.replace(/_/g, ' ');

export function historyValue(value: unknown, name = ''): string {
  if (typeof value === 'boolean') return value ? 'oui' : 'non';
  if (typeof value === 'number') {
    if (name === 'p_value' && value < 0.0001) return '< 0,0001';
    return value.toLocaleString('fr-FR', { maximumFractionDigits: 4 });
  }
  if (Array.isArray(value)) return value.map(v => historyValue(v)).join(', ');
  if (typeof value === 'object' && value !== null) {
    return Object.entries(value).map(([k, v]) => `${historyLabel(k)} ${historyValue(v, k)}`).join(' · ');
  }
  // Seuls les types d'analyse se traduisent : une variable peut s'appeler « correlation ».
  if (name === 'test_type' || name === 'task_type') return VALUES[String(value)] ?? String(value);
  return String(value);
}
