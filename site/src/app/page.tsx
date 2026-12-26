import Image from 'next/image';
import Link from 'next/link';
import DemoVerdict from '@/components/DemoVerdict';
import { APP_URL, DATE_OUVERTURE } from '@/lib/acces';
import { FORMULES_EN_LIGNE, OFFRES, formaterXOF } from '@/lib/tarifs';

const ETAPES = [
  {
    titre: 'Déposez votre fichier',
    texte:
      'Excel, CSV, SPSS ou Stata. Les virgules, les accents et les montants écrits « 1 250 000 » dans un CSV ' +
      'sont compris. OpenStats reconnaît le type de chaque colonne, et vous le corrigez si besoin.',
    image: 'donnees',
    alt: 'Le tableur d’OpenStats : les lignes du fichier, et la distribution de chaque colonne au-dessus.',
  },
  {
    titre: 'Posez votre question',
    texte:
      'Comparer deux groupes, chercher un lien, prédire une valeur : vous partez de ce que vous voulez savoir. ' +
      'Le bon test est choisi pour vous, et la réponse s’écrit d’abord en français, avec les chiffres en dessous.',
    image: 'resultat',
    alt: 'Le résultat d’une comparaison de moyennes dans OpenStats : une phrase de conclusion, puis les chiffres du test.',
  },
  {
    titre: 'Repartez avec le rapport',
    texte:
      'Tableaux numérotés, figures, méthode et interprétation : le rapport se compose à mesure que vous analysez. ' +
      'Exportez-le en PDF ou en Word, avec le script Python ou R qui refait vos résultats.',
    image: 'rapport',
    alt: 'L’aperçu du rapport dans OpenStats, avec ses tableaux et ses figures.',
  },
] as const;

const QUESTIONS = [
  { question: 'Les filles réussissent-elles mieux que les garçons ?', methode: 'Comparaison de moyennes' },
  { question: 'Le choix de la filière dépend-il de la ville ?', methode: 'Test d’indépendance (khi-deux)' },
  { question: 'Qu’est-ce qui fait monter le revenu d’un ménage ?', methode: 'Régression' },
  { question: 'Combien vendrai-je le mois prochain ?', methode: 'Prévision (ARIMA)' },
  { question: 'Quels clients risquent de partir ?', methode: 'Classification' },
  { question: 'Mon questionnaire fait-il apparaître des profils ?', methode: 'ACM et regroupement' },
] as const;

const ENGAGEMENTS = [
  {
    titre: 'Un résultat fragile est annoncé comme tel',
    texte: 'Les conditions de chaque test sont vérifiées. Quand elles ne tiennent pas, OpenStats le dit et propose une autre méthode.',
  },
  {
    titre: 'Vos données restent les vôtres',
    texte: 'En ligne, vous seul voyez vos projets, et vous pouvez tout télécharger ou tout effacer. Sur votre ordinateur, vos fichiers ne sortent pas.',
  },
  {
    titre: 'Rien n’est enfermé',
    texte: 'Chaque analyse s’exporte en Python, en R ou en carnet Jupyter. Votre directeur de mémoire peut tout vérifier.',
  },
] as const;

export default function Accueil() {
  const etudiant = FORMULES_EN_LIGNE.find((f) => f.cle === 'etudiant');
  const solo = OFFRES[0];

  return (
    <>
      <section className="mx-auto grid max-w-6xl items-center gap-10 px-5 pb-16 pt-10 sm:px-6 lg:grid-cols-[1.05fr_1fr] lg:gap-14 lg:pb-24 lg:pt-16">
        <div>
          <h1 className="text-[38px] font-semibold leading-[1.08] tracking-[-0.02em] sm:text-[52px]">
            Vos données <span className="whitespace-nowrap">disent-elles</span> vraiment&nbsp;ça&nbsp;?
          </h1>
          <p className="mt-6 max-w-xl text-[18px] leading-relaxed text-encre-2">
            OpenStats analyse vos enquêtes, vos notes ou vos ventes, choisit le bon test et vous répond en français.
            Y compris quand la réponse est «&nbsp;on ne peut pas encore le dire&nbsp;».
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            {APP_URL ? (
              <a href={`${APP_URL}/`} className="bouton bouton-plein">Essayer gratuitement</a>
            ) : (
              <Link href="/tarifs" className="bouton bouton-plein">Voir les prix</Link>
            )}
            <Link href="/fonctionnalites" className="bouton bouton-trait">Voir toutes les analyses</Link>
          </div>
          <p className="mt-5 text-[15px] text-encre-3">
            {APP_URL
              ? 'Gratuit pour commencer, sans carte bancaire. Fonctionne aussi sur téléphone.'
              : `La version en ligne ouvre le ${DATE_OUVERTURE}, avec une formule gratuite.`}
          </p>
        </div>
        <div>
          <DemoVerdict />
          <p className="mt-3 text-[14px] text-encre-3">
            Déplacez le curseur : le test est calculé dans cette page. Notes fictives.
          </p>
        </div>
      </section>

      <section className="border-y border-trait bg-creux">
        <div className="mx-auto max-w-6xl px-5 py-16 sm:px-6 lg:py-20">
          <h2 className="text-[28px] font-semibold tracking-tight sm:text-[34px]">Du fichier au rapport, en trois temps</h2>
          <ol className="mt-10 space-y-14 lg:space-y-20">
            {ETAPES.map((etape, i) => (
              <li key={etape.titre} className="grid items-center gap-6 lg:grid-cols-[1fr_1.7fr] lg:gap-12">
                <div>
                  <h3 className="flex gap-3 text-[22px] font-semibold leading-snug">
                    <span className="font-mono font-medium text-accent">{i + 1}</span>
                    {etape.titre}
                  </h3>
                  <p className="mt-3 text-[18px] leading-relaxed text-encre-2">{etape.texte}</p>
                </div>
                <div className="overflow-hidden rounded-lg border border-trait">
                  <Image
                    src={`/captures/${etape.image}-telephone.jpg`}
                    alt={etape.alt}
                    width={780}
                    height={1000}
                    sizes="100vw"
                    className="mx-auto h-auto w-full max-w-[420px] sm:hidden"
                  />
                  <Image
                    src={`/captures/${etape.image}.jpg`}
                    alt={etape.alt}
                    width={1120}
                    height={674}
                    sizes="(min-width: 1024px) 680px, 100vw"
                    className="hidden h-auto w-full sm:block"
                  />
                </div>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-5 py-16 sm:px-6 lg:py-20">
        <h2 className="text-[28px] font-semibold tracking-tight sm:text-[34px]">Partez de votre question, pas du nom du test</h2>
        <dl className="mt-8 border-t border-encre">
          {QUESTIONS.map((ligne) => (
            <div key={ligne.question} className="grid gap-1 border-b border-trait py-4 sm:grid-cols-[1.6fr_1fr] sm:gap-6">
              <dt className="text-[18px] font-medium">{ligne.question}</dt>
              <dd className="text-[16px] text-encre-2 sm:text-right">{ligne.methode}</dd>
            </div>
          ))}
        </dl>
        <Link href="/fonctionnalites" className="mt-6 inline-flex min-h-[44px] items-center text-[16px] font-medium text-accent underline underline-offset-4">
          Voir toutes les analyses
        </Link>
      </section>

      <section className="mx-auto max-w-6xl px-5 pb-16 sm:px-6 lg:pb-20">
        <div className="grid gap-8 border-t border-trait pt-10 md:grid-cols-3">
          {ENGAGEMENTS.map((e) => (
            <div key={e.titre}>
              <h2 className="text-[19px] font-semibold leading-snug">{e.titre}</h2>
              <p className="mt-2 text-[16px] leading-relaxed text-encre-2">{e.texte}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-5 sm:px-6">
        <h2 className="text-[28px] font-semibold tracking-tight sm:text-[34px]">En ligne ou sur votre ordinateur</h2>
        <div className="mt-8 grid gap-5 md:grid-cols-2">
          <Link href="/tarifs#en-ligne" className="group rounded-lg border border-trait bg-panneau p-6 transition-colors hover:border-accent">
            <h3 className="text-[20px] font-semibold">En ligne</h3>
            <p className="mt-2 text-[16px] leading-relaxed text-encre-2">
              Dans le navigateur, sur ordinateur, tablette ou téléphone. Gratuit pour commencer
              {etudiant ? `, puis ${formaterXOF(etudiant.passes[0].prixXOF)} par mois pour un étudiant` : ''}. Sans abonnement :
              vous payez les mois dont vous avez besoin.
            </p>
            <span className="mt-4 inline-block text-[16px] font-medium text-accent group-hover:underline">Voir les formules en ligne</span>
          </Link>
          <Link href="/tarifs#sur-votre-machine" className="group rounded-lg border border-trait bg-panneau p-6 transition-colors hover:border-accent">
            <h3 className="text-[20px] font-semibold">Sur votre ordinateur</h3>
            <p className="mt-2 text-[16px] leading-relaxed text-encre-2">
              Pour Windows, dès {formaterXOF(solo.prixXOF)} payés une seule fois. Vous gardez votre version, et vous travaillez
              sans connexion entre deux vérifications de licence, toutes les trois semaines environ.
            </p>
            <span className="mt-4 inline-block text-[16px] font-medium text-accent group-hover:underline">Voir les licences</span>
          </Link>
        </div>
        <p className="mt-5 text-[15px] text-encre-3">Paiement par Orange Money, MTN, Moov, Wave ou carte bancaire.</p>
      </section>
    </>
  );
}
