import { describe, expect, it } from 'vitest';
import type { TestResult } from '../../../types';
import { verdictSentence } from './verdict-sentence';

const groupe = (group: string, mean: number, median = mean) => ({ group, n: 50, mean, median, std: 1 });
const resultat = (reste: Partial<TestResult>): TestResult => ({
  test: 'Test t de Student', statistic: 2, p_value: 0.01, significant: true, effect_size: {}, ...reste,
});

describe('verdictSentence', () => {
  it('cite les moyennes, écarte le hasard et donne la taille de l’effet', () => {
    expect(verdictSentence('test_compare_means', resultat({
      effect_size: { d_cohen: 0.6, interpretation: 'modéré' }, groups: [groupe('Garçons', 11.2), groupe('Filles', 12.84)],
    }))).toBe('Moyenne de 12,8 pour «\u00a0Filles\u00a0», contre 11,2 pour «\u00a0Garçons\u00a0». Le hasard seul donnerait rarement un tel résultat. L’effet est modéré.');
  });

  it('ne parle pas de taille quand le hasard peut suffire', () => {
    expect(verdictSentence('test_compare_means', resultat({
      significant: false, effect_size: { interpretation: 'faible' }, groups: [groupe('A', 6), groupe('B', 6.4)],
    }))).toBe('Moyenne de 6,4 pour «\u00a0B\u00a0», contre 6 pour «\u00a0A\u00a0». Le hasard peut suffire à l’expliquer.');
  });

  it('cite les médianes pour un test sur les rangs', () => {
    expect(verdictSentence('test_compare_means', resultat({
      normality_assumed: false, groups: [groupe('A', 100, 20), groupe('B', 50, 30)],
    }))).toContain('Médiane de 30 pour «\u00a0B\u00a0», contre 20 pour «\u00a0A\u00a0».');
  });

  it('donne le sens d’une corrélation', () => {
    expect(verdictSentence('test_correlation', resultat({ effect_size: { r: -0.4, interpretation: 'modéré' } })))
      .toBe('Quand l’une augmente, l’autre a tendance à diminuer. Le hasard seul donnerait rarement un tel résultat. L’effet est modéré.');
  });
});
