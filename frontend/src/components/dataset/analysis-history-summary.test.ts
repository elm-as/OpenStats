import { describe, expect, it } from 'vitest';
import type { AnalysisHistoryEntry } from '../../types';
import { formatDuration, summarizeHistoryEntry } from './analysis-history-summary';

const entree = (parameters: object, result_summary: object | null = null) =>
  ({ id: '1', analysis_type: 'test', status: 'completed', dataset_version: 1, created_at: '', parameters, result_summary }) as unknown as AnalysisHistoryEntry;

describe('summarizeHistoryEntry', () => {
  it('dit ce qui a été comparé et ce que ça donne', () => {
    expect(summarizeHistoryEntry(entree(
      { test_type: 'compare_means', value_col: 'note', group_col: 'genre', col1: null },
      { p_value: 0.0123, significant: true, test: 'Test t de Student' },
    ))).toEqual({ subject: 'note selon genre', finding: 'écart net, p = 0,012 (Test t de Student)' });
  });

  it('n’invente rien quand le serveur ne dit rien', () => {
    expect(summarizeHistoryEntry(entree({}, { has_vif: true }))).toEqual({ subject: null, finding: null });
  });

  it('raccourcit une longue liste de colonnes', () => {
    expect(summarizeHistoryEntry(entree({ columns: ['a', 'b', 'c', 'd', 'e'] })).subject).toBe('a, b, c et 2 autres');
  });

  it('écrit les très petites p-valeurs et les durées à la française', () => {
    expect(summarizeHistoryEntry(entree({ test_type: 'independence', col1: 'x', col2: 'y' }, { p_value: 1e-9, significant: true })).finding).toBe('lien net, p < 0,001');
    expect(formatDuration(9)).toBe('9 ms');
    expect(formatDuration(1240)).toBe('1,2 s');
  });
});
