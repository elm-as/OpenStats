import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';
import { API_V1_BASE, buildApiHeaders } from '../lib/apiBase';
import { SAAS_MODE, isLoggedIn } from '../lib/saas';
import { setAuthToken } from '../lib/apiBase';
import { demanderCompte, estUneAction } from '../lib/authGate';
import type { DatasetSummary, JobStatus } from '../types';

export type PaginatedDatasets = {
  datasets: DatasetSummary[];
  page: number;
  per_page: number;
  total: number;
  pages: number;
};

export type PaginatedJobs = {
  jobs: JobStatus[];
  page: number;
  per_page: number;
  total: number;
  pages: number;
  async_available: boolean;
};

export type StationarityResult = {
  column: string;
  n_obs: number;
  adf: {
    statistic: number;
    p_value: number;
    lags_used: number;
    n_obs: number;
    critical_values: Record<string, number>;
    is_stationary: boolean;
    interpretation: string;
    error?: string;
  };
  kpss: {
    statistic: number;
    p_value: number;
    lags_used: number;
    critical_values: Record<string, number>;
    is_stationary: boolean;
    interpretation: string;
    error?: string;
  };
  conclusion: string;
  is_stationary: boolean;
};

const LECTURE_MS = 120_000;
// Un calcul continue dans le moteur même si l'écran abandonne : entraîner tous
// les modèles sur un gros fichier peut dépasser plusieurs minutes.
const CALCUL_MS = 60 * 60_000;

const requete = fetchBaseQuery({
  baseUrl: API_V1_BASE,
  timeout: LECTURE_MS,
  prepareHeaders: headers => buildApiHeaders(headers),
});

const pause = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

interface TacheDifferee {
  status: string;
  resultat_statut: number | null;
  resultat: unknown;
}

/**
 * En ligne, un calcul lourd répond 202 {job_id, differe: true} : il tourne
 * dans un worker. On interroge la tâche jusqu'à la fin, puis on rend son
 * résultat comme si la requête avait répondu directement.
 */
async function attendreTache(jobId: string, api: Parameters<typeof requete>[1], extra: Parameters<typeof requete>[2]) {
  let delai = 500;
  for (;;) {
    if (api.signal.aborted) return { error: { status: 'FETCH_ERROR' as const, error: 'Calcul abandonné' } };
    await pause(delai);
    delai = Math.min(delai * 1.5, 3000);
    const suivi = await requete(`/jobs/${jobId}`, api, extra);
    if (suivi.error) return suivi;
    const tache = suivi.data as TacheDifferee;
    if (tache.status === 'pending' || tache.status === 'running') continue;
    const statut = tache.resultat_statut ?? 500;
    if (statut >= 400) return { error: { status: statut, data: tache.resultat } };
    return { data: tache.resultat, meta: suivi.meta };
  }
}

const requeteAvecSession: typeof requete = async (args, api, extra) => {
  const methode = typeof args === 'string' ? 'GET' : args.method;
  // Visite sans compte : une action ouvre l'inscription, sans appeler le serveur.
  if (SAAS_MODE && !isLoggedIn() && estUneAction(methode)) {
    demanderCompte('action');
    return { error: { status: 401, data: { code: 'auth_required', error: 'Créez un compte gratuit pour continuer.' } } };
  }
  const longue = typeof args !== 'string' && estUneAction(methode);
  const result = await requete(longue ? { timeout: CALCUL_MS, ...args } : args, api, extra);
  if (SAAS_MODE && result.error?.status === 401) {
    // Session expirée : on propose de se reconnecter sur place.
    if (isLoggedIn()) {
      setAuthToken(null);
      demanderCompte('session');
    } else if (estUneAction(methode)) {
      demanderCompte('action');
    }
  }
  const differe = result.data as { job_id?: string; differe?: boolean } | undefined;
  if (SAAS_MODE && result.meta?.response?.status === 202 && differe?.differe && differe.job_id) {
    return attendreTache(differe.job_id, api, extra);
  }
  return result;
};

export const baseApi = createApi({
  reducerPath: 'api',
  baseQuery: requeteAvecSession,
  tagTypes: ['Dataset', 'Analysis', 'Model', 'Insights', 'Diagnostics', 'Marketplace', 'Report'],
  endpoints: () => ({}),
});
