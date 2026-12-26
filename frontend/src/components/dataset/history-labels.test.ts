import { describe, expect, it } from 'vitest';
import { historyLabel, historyValue } from './history-labels';

describe('détails de l’historique', () => {
  it('traduit les noms connus et garde les autres lisibles', () => {
    expect(historyLabel('group_col')).toBe('Groupes');
    expect(historyLabel('nb_essais')).toBe('nb essais');
  });

  it('n’affiche jamais une valeur p nulle', () => {
    expect(historyValue(0, 'p_value')).toBe('< 0,0001');
    expect(historyValue(0, 'n_rows')).toBe('0');
  });

  it('traduit le type de test, pas le nom d’une variable', () => {
    expect(historyValue('correlation', 'test_type')).toBe('Corrélation');
    expect(historyValue('correlation', 'col1')).toBe('correlation');
  });
});
