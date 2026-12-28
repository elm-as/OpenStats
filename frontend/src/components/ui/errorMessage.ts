/** Échecs sans réponse du serveur : le navigateur n'en donne qu'un texte technique en anglais. */
const SANS_REPONSE: Record<string, string> = {
  FETCH_ERROR: 'OpenStats ne répond pas. Vérifiez la connexion, puis réessayez.',
  TIMEOUT_ERROR: 'La réponse met trop de temps à arriver. Réessayez, ou réduisez la quantité de données.',
};

/** Extract a human-readable message from any thrown/RTKQ error-like value. */
export function extractErrorMessage(err: unknown, fallback = 'Une erreur est survenue'): string {
  if (!err) return fallback;
  if (typeof err === 'string') return err;
  if (typeof err === 'object') {
    const e = err as {
      message?: string;
      data?: { detail?: string; message?: string; error?: string };
      error?: string;
      status?: number | string;
    };
    // « Calcul abandonné » et les messages déjà écrits par l'application sont gardés.
    const technique = !e.error || /^\w*Error\b/.test(e.error);
    if (typeof e.status === 'string' && e.status in SANS_REPONSE && technique) return SANS_REPONSE[e.status];
    return (
      e.data?.detail ||
      e.data?.message ||
      e.data?.error ||
      e.message ||
      e.error ||
      (typeof e.status !== 'undefined' ? `Erreur ${e.status}` : fallback)
    );
  }
  return fallback;
}
