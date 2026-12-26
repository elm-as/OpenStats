'use client';

import { useState } from 'react';
import type { Offre } from '@/lib/tarifs';

/**
 * Collecte le strict nécessaire, puis redirige vers la page de paiement SasPay.
 *
 * On ne demande que le nom et l'adresse : l'adresse sert à livrer la clé de
 * licence et figure dans la clé elle-même, ce qui dissuade le partage : la
 * personne qui diffuse sa clé diffuse aussi son adresse.
 */
export default function FormulaireAchat({ offre }: { offre: Offre }) {
  const [ouvert, setOuvert] = useState(false);
  const [envoi, setEnvoi] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);

  async function acheter(evenement: React.FormEvent<HTMLFormElement>) {
    evenement.preventDefault();
    setErreur(null);
    setEnvoi(true);

    const donnees = new FormData(evenement.currentTarget);

    try {
      const reponse = await fetch('/api/paiement', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          offre: offre.type,
          nom: donnees.get('nom'),
          email: donnees.get('email'),
          telephone: donnees.get('telephone') || undefined,
        }),
      });

      const resultat = await reponse.json();
      if (!reponse.ok) {
        setErreur(resultat.erreur ?? "Le paiement n'a pas pu être créé.");
        setEnvoi(false);
        return;
      }

      window.location.href = resultat.urlPaiement;
    } catch {
      setErreur('Connexion impossible. Vérifiez votre réseau et réessayez.');
      setEnvoi(false);
    }
  }

  if (!ouvert) {
    return (
      <button
        type="button"
        onClick={() => setOuvert(true)}
        className={`mt-7 w-full rounded-md py-3 text-[15px] font-semibold transition-colors ${
          offre.miseEnAvant
            ? 'bg-accent text-white hover:bg-accent-fonce'
            : 'border border-trait text-encre hover:border-encre-3'
        }`}
      >
        Choisir {offre.nom}
      </button>
    );
  }

  return (
    <form onSubmit={acheter} className="mt-7 space-y-3">
      <div>
        <label htmlFor={`nom-${offre.type}`} className="text-[14px] font-semibold text-encre-2">
          Nom complet
        </label>
        <input
          id={`nom-${offre.type}`}
          name="nom"
          required
          autoComplete="name"
          className="mt-1 w-full min-h-[46px] rounded-md border border-encre-3/50 bg-panneau px-3 py-2 text-[16px] text-encre outline-none focus:border-accent"
        />
      </div>

      <div>
        <label htmlFor={`email-${offre.type}`} className="text-[14px] font-semibold text-encre-2">
          Adresse électronique
        </label>
        <input
          id={`email-${offre.type}`}
          name="email"
          type="email"
          required
          autoComplete="email"
          className="mt-1 w-full min-h-[46px] rounded-md border border-encre-3/50 bg-panneau px-3 py-2 text-[16px] text-encre outline-none focus:border-accent"
        />
        <p className="mt-1 text-[14px] text-encre-3">La clé de licence y sera envoyée.</p>
      </div>

      <div>
        <label htmlFor={`tel-${offre.type}`} className="text-[14px] font-semibold text-encre-2">
          Téléphone <span className="font-normal text-encre-3">(pour le mobile money)</span>
        </label>
        <input
          id={`tel-${offre.type}`}
          name="telephone"
          type="tel"
          autoComplete="tel"
          placeholder="+225 …"
          className="mt-1 w-full min-h-[46px] rounded-md border border-encre-3/50 bg-panneau px-3 py-2 text-[16px] text-encre outline-none focus:border-accent"
        />
      </div>

      {erreur && (
        <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-[14px] text-red-700">
          {erreur}
        </p>
      )}

      <button
        type="submit"
        disabled={envoi}
        className="bouton bouton-plein w-full disabled:opacity-60"
      >
        {envoi ? 'Redirection…' : 'Procéder au paiement'}
      </button>
    </form>
  );
}
