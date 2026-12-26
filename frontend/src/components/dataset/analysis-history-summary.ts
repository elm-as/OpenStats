import type { AnalysisHistoryEntry } from '../../types';

/** Une analyse de l'historique, dite en une ligne plutôt qu'en JSON. */
export interface HistorySummary {
  /** Sur quoi portait l'analyse : « note_maths selon genre ». */
  subject: string | null;
  /** Ce qu'elle a donné : « écart net, p = 0,012 (Test t de Student) ». */
  finding: string | null;
}

const TEST_SUBJECT: Record<string, (p: Record<string, unknown>) => string | null> = {
  compare_means: p => (p.value_col && p.group_col ? `${p.value_col} selon ${p.group_col}` : null),
  correlation: p => (p.col1 && p.col2 ? `${p.col1} et ${p.col2}` : null),
  independence: p => (p.col1 && p.col2 ? `${p.col1} et ${p.col2}` : null),
};

const SUBJECT_KEYS = ['target', 'target_col', 'value_col', 'col', 'columns', 'value_cols'] as const;

const FINDING: Record<string, [net: string, rien: string]> = {
  compare_means: ['écart net', 'pas d’écart net'],
  correlation: ['lien net', 'pas de lien net'],
  independence: ['lien net', 'pas de lien net'],
};

export function formatPValue(p: number): string {
  return p < 0.001 ? 'p < 0,001' : `p = ${p.toLocaleString('fr-FR', { maximumFractionDigits: 3 })}`;
}

export function formatDuration(ms: number): string {
  if (ms < 1000) return `${Math.round(ms)} ms`;
  return `${(ms / 1000).toLocaleString('fr-FR', { maximumFractionDigits: 1 })} s`;
}

/** Résume une entrée ; un champ absent du serveur donne `null`, jamais un texte inventé. */
export function summarizeHistoryEntry(entry: AnalysisHistoryEntry): HistorySummary {
  const params = (entry.parameters ?? {}) as Record<string, unknown>;
  const result = (entry.result_summary ?? {}) as Record<string, unknown>;
  const testType = String(params.test_type ?? '');

  let subject = TEST_SUBJECT[testType]?.(params) ?? null;
  if (!subject) {
    const found = SUBJECT_KEYS.map(k => params[k]).find(v => (Array.isArray(v) ? v.length > 0 : Boolean(v)));
    if (Array.isArray(found)) subject = found.length > 3 ? `${found.slice(0, 3).join(', ')} et ${found.length - 3} autres` : found.join(', ');
    else if (found) subject = String(found);
  }

  let finding: string | null = null;
  if (typeof result.p_value === 'number') {
    const words = FINDING[testType];
    const verdict = words && typeof result.significant === 'boolean' ? `${words[result.significant ? 0 : 1]}, ` : '';
    finding = `${verdict}${formatPValue(result.p_value)}${result.test ? ` (${result.test})` : ''}`;
  }
  return { subject, finding };
}
