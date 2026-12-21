import { useEffect, useRef } from 'react';
import { X } from 'lucide-react';
import { AuthCard } from './AuthCard';
import { fermerDemandeCompte, useDemandeCompte } from '../../lib/authGate';
import { setAuthToken } from '../../lib/apiBase';
import { useFocusTrap } from '../ui/useFocusTrap';

const ACCROCHES = {
  action: 'Créez un compte gratuit pour lancer cette analyse. Votre travail sera gardé.',
  session: undefined,
  manuel: undefined,
} as const;

/** Fenêtre d'inscription ouverte au moment d'agir, sans quitter l'écran en cours. */
export default function AuthDialog() {
  const { ouvert, motif, etapeInitiale } = useDemandeCompte();
  const fenetre = useRef<HTMLDivElement>(null);
  useFocusTrap(fenetre, ouvert);

  useEffect(() => {
    if (!ouvert) return;
    const surTouche = (e: KeyboardEvent) => { if (e.key === 'Escape') fermerDemandeCompte(); };
    window.addEventListener('keydown', surTouche);
    return () => window.removeEventListener('keydown', surTouche);
  }, [ouvert]);

  if (!ouvert) return null;

  const ouvrirSession = (token: string) => {
    setAuthToken(token);
    // Recharge sur place : toutes les données du compte arrivent, l'écran reste le même.
    window.location.reload();
  };

  return (
    <div className="os-auth-voile" onMouseDown={e => { if (e.target === e.currentTarget) fermerDemandeCompte(); }}>
      <div ref={fenetre} className="os-auth-fenetre" role="dialog" aria-modal="true" aria-label="Compte OpenStats">
        <button type="button" className="os-auth-fermer" aria-label="Fermer" onClick={fermerDemandeCompte}>
          <X size={18} aria-hidden="true" />
        </button>
        <AuthCard
          key={`${motif}-${etapeInitiale}`}
          etapeInitiale={etapeInitiale}
          accroche={ACCROCHES[motif]}
          onSession={ouvrirSession}
        />
      </div>
    </div>
  );
}
