import { apiFetch } from '../../lib/apiBase';

export type CanvasExportLanguage = 'python' | 'r' | 'notebook';

export interface CanvasCodeExportPayload {
  nodes: unknown[];
  edges: unknown[];
  dataset_name: string;
  /** Le script relit le fichier comme à l'import : séparateur, encodage, virgules. */
  dataset_id?: string;
  language: CanvasExportLanguage;
  /** Mode rigoureux : ses calculs partent du jeu nettoyé, pas du fichier importé. */
  origin?: 'methodology';
  /** Résultats d'une analyse automatique exécutée : le script reprend ses choix. */
  results?: Record<string, unknown>;
}

export interface CanvasCodeExportResponse {
  code?: string;
  notebook_json?: Record<string, unknown>;
  filename?: string;
  unsupported_nodes?: string[];
  error?: string;
}

/**
 * Exporte un pipeline canvas en script Python, R ou notebook Jupyter via `/canvas/export_code`.
 * Lève une erreur explicite si la réponse HTTP n'est pas OK.
 */
export async function requestCanvasCodeExport(
  payload: CanvasCodeExportPayload
): Promise<CanvasCodeExportResponse> {
  const response = await apiFetch('/canvas/export_code', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = (await response.json()) as CanvasCodeExportResponse;
  if (!response.ok) {
    throw new Error(data.error || `Erreur export code (${response.status})`);
  }
  return data;
}

/**
 * Récupère en parallèle le code Python et le code R générés pour un pipeline canvas.
 */
export async function fetchPythonAndRCode(
  basePayload: Omit<CanvasCodeExportPayload, 'language'>
): Promise<{ pythonCode: string; rCode: string }> {
  const [pyResult, rResult] = await Promise.all([
    requestCanvasCodeExport({ ...basePayload, language: 'python' }),
    requestCanvasCodeExport({ ...basePayload, language: 'r' }),
  ]);
  return {
    pythonCode: pyResult.code || '',
    rCode: rResult.code || '',
  };
}

/** Champs utiles au script : le choix du modèle et ses réglages, sans prévisions ni objets lourds. */
const CHOIX_REPRIS = [
  'task_type', 'target', 'best', 'best_model_key', 'data_split', 'information_contract', 'ranking',
  'k', 'variables', 'column', 'entity_column', 'time_column', 'target_column', 'pooled_ols', 'logs',
  'granger_causality', 'data_regime',
];

/** Résultats du Flux réduits à ce que le script reprend, par identifiant de bloc. */
export function resultatsPourScript(
  resultats: Record<string, unknown> | null | undefined
): Record<string, unknown> | undefined {
  if (!resultats) return undefined;
  const sortie: Record<string, unknown> = {};
  for (const [id, bloc] of Object.entries(resultats)) {
    const { status, result } = (bloc ?? {}) as { status?: string; result?: unknown };
    if (status !== 'success' || !result || typeof result !== 'object' || Array.isArray(result)) continue;
    const complet = result as Record<string, unknown>;
    const choix = Object.fromEntries(CHOIX_REPRIS.filter(k => k in complet).map(k => [k, complet[k]]));
    const ordre = (complet.models as { arima?: { order?: unknown } } | undefined)?.arima?.order;
    if (ordre) choix.models = { arima: { order: ordre } };
    if (Array.isArray(choix.ranking)) choix.ranking = choix.ranking.slice(0, 1);
    sortie[id] = { status, result: choix };
  }
  return sortie;
}

interface NoeudDuFlux {
  id: string;
  type?: string;
  data: Record<string, unknown>;
}

/** Jeu de la source : nom du fichier, et identifiant s'il a été importé (pas une adresse web). */
export function jeuDuFlux(nodes: NoeudDuFlux[]): { dataset_name: string; dataset_id?: string } {
  const data = nodes.find(n => n.type === 'dataset')?.data;
  const brut = data?.fileName || data?.file || data?.label;
  const nom = typeof brut === 'string' ? brut : (brut as { name?: unknown } | undefined)?.name;
  const importe = (data?.importMode ?? 'existing') === 'existing';
  return {
    dataset_name: typeof nom === 'string' && nom.trim() ? nom : 'dataset.csv',
    dataset_id: importe && typeof data?.file === 'string' && data.file ? data.file : undefined,
  };
}

/** Un bloc et tout ce qui le précède : son script doit refaire le nettoyage en amont. */
export function amontDuBloc<N extends { id: string }, E extends { source: string; target: string }>(
  id: string, nodes: N[], edges: E[]
): { nodes: N[]; edges: E[] } {
  const gardes = new Set([id]);
  const aVoir = [id];
  while (aVoir.length) {
    const courant = aVoir.pop();
    for (const e of edges) {
      if (e.target === courant && !gardes.has(e.source)) {
        gardes.add(e.source);
        aVoir.push(e.source);
      }
    }
  }
  return {
    nodes: nodes.filter(n => gardes.has(n.id)),
    edges: edges.filter(e => gardes.has(e.source) && gardes.has(e.target)),
  };
}
