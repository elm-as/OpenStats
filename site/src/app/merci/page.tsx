import Link from 'next/link';
import { commandeParReference, licenceParCommande } from '@/lib/stockage';

/**
 * Page de retour après paiement.
 *
 * Elle lit l'état réel de la commande en base : le navigateur revient ici dès
 * que le client quitte la page de paiement, parfois avant que le webhook ait
 * confirmé. Annoncer la réussite sur la seule présence du paramètre d'URL
 * afficherait « merci de votre achat » à quelqu'un qui a abandonné en chemin.
 */
export const dynamic = 'force-dynamic';

export default async function Merci({
  searchParams,
}: {
  searchParams: Promise<{ commande?: string }>;
}) {
  const { commande: reference } = await searchParams;
  const commande = reference ? commandeParReference(reference) : undefined;
  const licence = reference ? licenceParCommande(reference) : undefined;

  if (!commande) {
    return (
      <section className="mx-auto max-w-2xl px-5 sm:px-6 py-24">
        <h1 className="text-2xl font-semibold text-encre">Commande introuvable</h1>
        <p className="mt-3 text-[16px] leading-relaxed text-encre-2">
          Nous ne retrouvons pas cette référence. Si vous avez été débité, écrivez-nous en
          indiquant votre adresse électronique : nous retrouverons le paiement.
        </p>
        <Link href="/tarifs" className="mt-4 inline-flex min-h-[44px] items-center text-[16px] text-accent hover:underline">
          Retour aux tarifs
        </Link>
      </section>
    );
  }

  if (commande.statut !== 'payee' || !licence) {
    return (
      <section className="mx-auto max-w-2xl px-5 sm:px-6 py-24">
        <h1 className="text-2xl font-semibold text-encre">Paiement en cours de confirmation</h1>
        <p className="mt-3 text-[16px] leading-relaxed text-encre-2">
          Votre commande <span className="font-mono text-accent">{commande.reference}</span> est
          enregistrée, mais la confirmation du prestataire ne nous est pas encore parvenue. Cela
          prend généralement quelques secondes, parfois quelques minutes en mobile money.
        </p>
        <p className="mt-3 text-[15px] text-encre-3">
          Rechargez cette page dans un instant. Votre clé apparaîtra ici dès la confirmation, et
          vous la retrouverez aussi dans votre espace client.
        </p>
        <Link href="/compte" className="mt-4 inline-flex min-h-[44px] items-center text-[16px] text-accent hover:underline">
          Aller à mon espace
        </Link>
      </section>
    );
  }

  return (
    <section className="mx-auto max-w-2xl px-5 sm:px-6 py-24">
      <p className="text-[15px] text-accent">
        Paiement confirmé
      </p>
      <h1 className="mt-4 text-3xl font-semibold tracking-tight text-encre">
        Merci, votre licence est prête.
      </h1>

      <div className="mt-8 rounded-lg border border-accent/40 bg-accent-doux p-6">
        <h2 className="text-[14px] font-semibold text-encre-2">
          Votre clé de licence
        </h2>
        <p className="mt-2 break-all font-mono text-[15px] leading-relaxed text-accent">
          {licence.cle}
        </p>
        <p className="mt-3 text-[14px] text-encre-3">
          Conservez-la. Elle contient votre adresse électronique : la diffuser revient à diffuser
          votre identité, et les activations sont limitées à {licence.postes} machines.
        </p>
      </div>

      <ol className="mt-8 space-y-4 text-[16px] leading-relaxed text-encre">
        <li>
          <span className="font-semibold text-encre">1. Téléchargez</span> le programme
          d&apos;installation depuis votre espace client.
        </li>
        <li>
          <span className="font-semibold text-encre">2. Installez</span>, puis lancez OpenStats.
        </li>
        <li>
          <span className="font-semibold text-encre">3. Collez votre clé</span> à la première
          ouverture. La machine est alors activée, et le logiciel fonctionne hors ligne ensuite.
        </li>
      </ol>

      <Link
        href="/compte"
        className="mt-9 bouton bouton-plein"
      >
        Accéder à mon espace
      </Link>
    </section>
  );
}
