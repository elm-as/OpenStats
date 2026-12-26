'use client';

import { useState } from 'react';

interface Machine {
  empreinte: string;
  identifiantCourt: string;
  nomMachine: string;
  activeeLe: number;
  vueLe: number;
}

interface EtatLicence {
  offre: string;
  email: string;
  postes: number;
  postesUtilises: number;
  revoquee: boolean;
  emiseLe: number;
  machines: Machine[];
}

const NOMS_OFFRES: Record<string, string> = {
  solo: 'Solo',
  equipe: 'Équipe',
  site: 'Établissement',
};

function dateLisible(secondes: number): string {
  return new Date(secondes * 1000).toLocaleDateString('fr-FR', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  });
}

export default function EspaceClient() {
  const [cle, setCle] = useState('');
  const [etat, setEtat] = useState<EtatLicence | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const [chargement, setChargement] = useState(false);

  async function interroger(action?: 'liberer', empreinte?: string) {
    setErreur(null);
    setChargement(true);
    try {
      const reponse = await fetch('/api/compte', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cle: cle.trim(), action, empreinte }),
      });
      const resultat = await reponse.json();
      if (!reponse.ok) {
        setErreur(resultat.erreur ?? 'Licence introuvable.');
        setEtat(null);
      } else {
        setEtat(resultat as EtatLicence);
      }
    } catch {
      setErreur('Connexion impossible. Vérifiez votre réseau.');
    } finally {
      setChargement(false);
    }
  }

  return (
    <div className="space-y-8">
      <form
        onSubmit={(evenement) => {
          evenement.preventDefault();
          void interroger();
        }}
        className="rounded-lg border border-trait bg-panneau p-6"
      >
        <label htmlFor="cle" className="text-[14px] font-semibold text-encre-2">
          Clé de licence
        </label>
        <textarea
          id="cle"
          value={cle}
          onChange={(evenement) => setCle(evenement.target.value)}
          rows={3}
          placeholder="OS3-…"
          className="mt-2 w-full resize-none min-h-[46px] rounded-md border border-encre-3/50 bg-panneau px-3 py-2 text-[16px] text-encre outline-none focus:border-accent"
        />
        <button
          type="submit"
          disabled={chargement || cle.trim().length < 10}
          className="mt-3 bouton bouton-plein disabled:opacity-50"
        >
          {chargement ? 'Vérification…' : 'Afficher ma licence'}
        </button>

        {erreur && (
          <p role="alert" className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-[14px] text-red-700">
            {erreur}
          </p>
        )}
      </form>

      {etat && (
        <>
          <div className="rounded-lg border border-trait bg-panneau p-6">
            <div className="flex flex-wrap items-baseline justify-between gap-3">
              <h2 className="text-[17px] font-semibold text-encre">
                Licence {NOMS_OFFRES[etat.offre] ?? etat.offre}
              </h2>
              <span className="text-[15px] text-encre-3">
                {etat.postesUtilises} / {etat.postes} postes utilisés
              </span>
            </div>
            <p className="mt-2 text-[15px] text-encre-3">
              Émise le {dateLisible(etat.emiseLe)} pour {etat.email}.
            </p>
            {etat.revoquee && (
              <p className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-[14px] text-red-700">
                Cette licence a été révoquée. Contactez le support.
              </p>
            )}
          </div>

          <div className="rounded-lg border border-trait bg-panneau p-6">
            <h2 className="text-[17px] font-semibold text-encre">Machines activées</h2>

            {etat.machines.length === 0 ? (
              <p className="mt-3 text-[15px] text-encre-3">
                Aucune machine activée pour le moment. Lancez OpenStats et collez votre clé.
              </p>
            ) : (
              <ul className="mt-4 divide-y divide-trait">
                {etat.machines.map((machine) => (
                  <li key={machine.empreinte} className="flex items-center justify-between gap-4 py-3">
                    <div className="min-w-0">
                      <p className="truncate text-[15px] font-medium text-encre">
                        {machine.nomMachine}
                      </p>
                      <p className="mt-0.5 text-[15px] text-encre-3">
                        {machine.identifiantCourt} · activée le {dateLisible(machine.activeeLe)}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => void interroger('liberer', machine.empreinte)}
                      disabled={chargement}
                      className="shrink-0 rounded-lg border border-trait px-3 py-1.5 text-[14px] font-semibold text-encre transition-colors hover:border-red-500/40 hover:text-red-700 disabled:opacity-50"
                    >
                      Libérer
                    </button>
                  </li>
                ))}
              </ul>
            )}

            <p className="mt-4 text-[14px] leading-relaxed text-encre-3">
              Libérer une machine rend son poste disponible immédiatement. Le logiciel installé
              dessus demandera une nouvelle activation à son prochain démarrage.
            </p>
          </div>

          <div className="rounded-lg border border-accent/40 bg-accent-doux p-6">
            <h2 className="text-[17px] font-semibold text-encre">Télécharger OpenStats</h2>
            <p className="mt-2 text-[15px] text-encre-2">
              Programme d&apos;installation Windows, version 1.3.0.
            </p>
            <a
              href={`/api/telechargement?cle=${encodeURIComponent(cle.trim())}`}
              className="mt-4 bouton bouton-plein"
            >
              Télécharger
            </a>
          </div>
        </>
      )}
    </div>
  );
}
