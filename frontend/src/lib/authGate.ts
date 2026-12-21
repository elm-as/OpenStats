import { useSyncExternalStore } from 'react';

/**
 * En ligne, on visite l'application sans compte. Le compte n'est demandé
 * qu'au moment d'agir : importer un fichier, lancer un calcul, enregistrer.
 */
export type MotifCompte = 'action' | 'session' | 'manuel';

interface EtatGate {
  ouvert: boolean;
  motif: MotifCompte;
  etapeInitiale: 'inscription' | 'connexion';
}

let etat: EtatGate = { ouvert: false, motif: 'action', etapeInitiale: 'inscription' };
const abonnes = new Set<() => void>();

function publier(suivant: EtatGate) {
  etat = suivant;
  abonnes.forEach(f => f());
}

/** Ouvre la fenêtre d'inscription (ou de connexion). */
export function demanderCompte(motif: MotifCompte = 'action', etapeInitiale: 'inscription' | 'connexion' = 'inscription') {
  if (etat.ouvert) return;
  publier({ ouvert: true, motif, etapeInitiale: motif === 'session' ? 'connexion' : etapeInitiale });
}

export function fermerDemandeCompte() {
  publier({ ...etat, ouvert: false });
}

export function useDemandeCompte(): EtatGate {
  return useSyncExternalStore(
    cb => {
      abonnes.add(cb);
      return () => abonnes.delete(cb);
    },
    () => etat,
  );
}

/** Une requête qui écrit ou calcule (tout sauf la lecture). */
export function estUneAction(methode?: string): boolean {
  const m = (methode || 'GET').toUpperCase();
  return m !== 'GET' && m !== 'HEAD' && m !== 'OPTIONS';
}
