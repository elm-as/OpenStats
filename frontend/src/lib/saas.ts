import { retourAccueil } from './accueil';
import { getAuthToken, setAuthToken } from './apiBase';

/** Version en ligne : visite libre, compte demandé pour agir. Le desktop et le dev local restent sans compte. */
export const SAAS_MODE = import.meta.env.VITE_SAAS_MODE === 'true';

export function isLoggedIn(): boolean {
  return Boolean(getAuthToken());
}

/** Efface le jeton et revient à l'accueil, que l'on peut visiter sans compte. */
export function logout(): void {
  setAuthToken(null);
  if (typeof window !== 'undefined') retourAccueil();
}
