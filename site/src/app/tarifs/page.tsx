import type { Metadata } from 'next';
import Link from 'next/link';
import {
  FORMULES_EN_LIGNE,
  OFFRES,
  TARIF_DE_LANCEMENT,
  dureePass,
  formaterXOF,
  prixParMois,
  prixParPoste,
  prixUSD,
} from '@/lib/tarifs';
import FormulaireAchat from '@/components/FormulaireAchat';
import { APP_URL, DATE_OUVERTURE } from '@/lib/acces';

export const metadata: Metadata = {
  title: 'Tarifs',
  description:
    'OpenStats en ligne (gratuit, Étudiant 2 500 FCFA par mois, Pro 6 000 FCFA par mois) ou ' +
    'sur votre machine (licence perpétuelle). Paiement par mobile money ou carte, en francs CFA.',
};

const CHOIX = [
  {
    ancre: '#en-ligne',
    titre: 'En ligne',
    resume: 'Dans le navigateur, rien à installer.',
    points: [
      'Sur ordinateur, tablette ou téléphone, y compris Mac et Linux',
      'Les calculs lourds tournent sur nos serveurs',
      'Formule gratuite, puis passes prépayés à partir de 2 500 FCFA',
      'Vos fichiers sont hébergés chez nous, visibles par vous seul',
    ],
  },
  {
    ancre: '#sur-votre-machine',
    titre: 'Sur votre machine',
    resume: 'Le logiciel installé, pour toujours.',
    points: [
      'Licence perpétuelle, paiement unique à partir de 25 000 FCFA',
      'Vos données ne quittent jamais votre ordinateur',
      'Fonctionne sans connexion entre deux validations',
      'Pour Windows',
    ],
  },
];

const QUESTIONS_EN_LIGNE = [
  {
    question: 'Un pass se renouvelle-t-il tout seul ?',
    reponse:
      "Non. Vous payez d'avance une durée, et le pass s'arrête seul à la fin : rien n'est " +
      "prélevé sans votre accord. Un nouveau pass s'ajoute à la suite des jours qui restent.",
  },
  {
    question: 'Que deviennent mes projets à la fin du pass ?',
    reponse:
      'Ils restent sur votre compte. Celui-ci repasse en formule Découverte, avec ses limites, ' +
      'et vous retrouvez tout dès que vous reprenez un pass.',
  },
  {
    question: 'Qui peut voir mes données ?',
    reponse:
      "Vous seul. Chaque compte est isolé des autres, et vous pouvez à tout moment télécharger " +
      "toutes vos données ou supprimer votre compte depuis les réglages. Les détails sont dans " +
      'la politique de confidentialité.',
  },
  {
    question: 'Que compte une « minute de calcul » ?',
    reponse:
      "Le temps pendant lequel nos serveurs travaillent pour vous : une analyse, un modèle, un " +
      "rapport. Ouvrir un projet, regarder ses données ou renommer ne compte pas. Le compteur " +
      'repart à zéro le 1er de chaque mois.',
  },
];

const QUESTIONS = [
  {
    question: 'Que se passe-t-il au bout des douze mois ?',
    reponse:
      "Rien ne s'arrête. Votre version continue de fonctionner indéfiniment : c'est une licence " +
      "perpétuelle. Vous cessez simplement de recevoir les nouvelles versions, jusqu'à ce que " +
      'vous renouvelez la maintenance si vous le souhaitez.',
  },
  {
    question: 'Puis-je installer le logiciel sur mon portable et mon poste fixe ?',
    reponse:
      "Oui. La licence Solo autorise deux machines activées en même temps. Vous pouvez libérer " +
      'un poste depuis votre espace client pour le remplacer par un autre, par exemple après un ' +
      'changement de matériel.',
  },
  {
    question: 'Ai-je besoin d’une connexion permanente ?',
    reponse:
      "Non. Une connexion est nécessaire pour activer un poste, puis environ une fois toutes les " +
      'trois semaines pour revalider. Entre-temps, le logiciel fonctionne sans réseau, et vos ' +
      'données ne sortent jamais de votre machine.',
  },
  {
    question: 'Pourquoi le prix est-il en francs CFA ?',
    reponse:
      "Parce que c'est la devise réellement encaissée. Si vous payez par carte depuis " +
      "l'étranger, votre banque convertit au taux du jour : le montant en dollars affiché est " +
      'donc un repère, pas un prix ferme.',
  },
  {
    question: 'Les prix vont-ils augmenter ?',
    reponse:
      "Probablement, oui. Ce sont des tarifs de lancement : OpenStats n'a pas encore " +
      "d'historique de versions publiées ni de références clients, et les premiers acheteurs " +
      'en tiennent compte. Comme la licence est perpétuelle, une hausse ultérieure ne change ' +
      'rien à ce que vous avez acheté : vous gardez votre version et vos mises à jour.',
  },
  {
    question: 'Proposez-vous un tarif académique ?',
    reponse:
      "Oui, pour les universités, laboratoires et étudiants, sur présentation d'un justificatif. " +
      'Écrivez-nous avant l’achat.',
  },
];

export default function Tarifs() {
  return (
    <>
      <section className="border-b border-trait">
        <div className="mx-auto max-w-6xl px-5 sm:px-6 pb-12 pt-10 lg:pt-16">
          <h1 className="text-[34px] font-semibold leading-[1.12] tracking-[-0.02em] sm:text-[46px]">
            Deux façons d&apos;utiliser OpenStats
          </h1>
          <p className="mt-5 max-w-2xl text-[18px] leading-relaxed text-encre-2">
            Le même logiciel, avec les mêmes analyses. En ligne, vous ne payez que les mois où
            vous en avez besoin. Sur votre machine, vous achetez une version et vous la gardez.
            Les prix sont en francs CFA, la devise réellement débitée.
          </p>
          <div className="mt-10 grid gap-5 md:grid-cols-2">
            {CHOIX.map(choix => (
              <a
                key={choix.ancre}
                href={choix.ancre}
                className="group rounded-lg border border-trait bg-panneau p-6 transition-colors hover:border-accent/40"
              >
                <h2 className="text-xl font-semibold text-encre">{choix.titre}</h2>
                <p className="mt-1 text-[15px] text-encre-3">{choix.resume}</p>
                <ul className="mt-4 space-y-2">
                  {choix.points.map(point => (
                    <li key={point} className="flex gap-2.5 text-[15px] leading-relaxed text-encre">
                      <span aria-hidden className="text-accent">•</span>
                      <span>{point}</span>
                    </li>
                  ))}
                </ul>
                <span className="mt-5 inline-block text-[15px] font-semibold text-accent group-hover:underline">
                  Voir les prix
                </span>
              </a>
            ))}
          </div>
          {TARIF_DE_LANCEMENT && (
            <p className="mt-8 max-w-2xl rounded-md border border-accent/40 bg-accent-doux px-4 py-3 text-[15px] leading-relaxed text-encre">
              <strong className="font-semibold text-accent">Tarifs de lancement.</strong>{' '}
              OpenStats est récent : pas encore d&apos;historique de versions publiées, pas encore
              de références clients. Ces prix en tiennent compte et augmenteront. Une licence
              achetée reste perpétuelle, et un pass en cours garde son prix.
            </p>
          )}
        </div>
      </section>

      <section id="en-ligne" className="mx-auto max-w-6xl scroll-mt-20 px-5 sm:px-6 pt-16">
        <h2 className="text-2xl font-semibold tracking-tight text-encre">En ligne</h2>
        <p className="mt-2 max-w-2xl text-[16px] leading-relaxed text-encre-2">
          Passes payés d&apos;avance par mobile money ou carte, sans engagement : ils s&apos;arrêtent
          seuls à la fin.
        </p>
        <div className="mt-8 grid gap-6 lg:grid-cols-3">
          {FORMULES_EN_LIGNE.map(f => (
            <article
              key={f.cle}
              className={`flex flex-col rounded-lg border p-7 ${
                f.miseEnAvant ? 'border-accent/40 bg-accent-doux' : 'border-trait bg-panneau'
              }`}
            >
              {f.miseEnAvant && (
                <p className="mb-3 text-[15px] font-medium text-accent">Pour le mémoire</p>
              )}
              <h3 className="text-lg font-semibold text-encre">{f.nom}</h3>
              <p className="mt-1.5 text-[15px] text-encre-3">{f.pourQui}</p>
              <div className="mt-6">
                {f.passes.length === 0 ? (
                  <p className="text-3xl font-semibold tracking-tight text-encre">Gratuit</p>
                ) : (
                  <>
                    <p className="text-3xl font-semibold tracking-tight text-encre">
                      {formaterXOF(f.passes[0].prixXOF)}
                      <span className="text-base font-semibold text-encre-3"> par mois</span>
                    </p>
                    <ul className="mt-2 space-y-0.5 text-[14px] text-encre-3">
                      {f.passes.slice(1).map(p => (
                        <li key={p.mois}>
                          {formaterXOF(p.prixXOF)} les {dureePass(p.mois)}, soit {formaterXOF(prixParMois(p))} par mois
                        </li>
                      ))}
                    </ul>
                  </>
                )}
              </div>
              <ul className="mt-6 flex-1 space-y-2.5">
                {f.inclus.map(ligne => (
                  <li key={ligne} className="flex gap-2.5 text-[15px] leading-relaxed text-encre">
                    <span aria-hidden className="text-accent">•</span>
                    <span>{ligne}</span>
                  </li>
                ))}
              </ul>
              {APP_URL ? (
                <a
                  href={`${APP_URL}/connexion`}
                  className={`bouton mt-7 ${f.miseEnAvant ? 'bouton-plein' : 'bouton-trait'}`}
                >
                  {f.passes.length === 0 ? 'Créer un compte gratuit' : 'Commencer gratuitement'}
                </a>
              ) : (
                <p className="mt-7 rounded-md border border-trait px-4 py-2.5 text-center text-[15px] text-encre-2">
                  Ouverture le {DATE_OUVERTURE}
                </p>
              )}
            </article>
          ))}
        </div>
        <p className="mt-6 text-[14px] text-encre-3">
          Les passes s&apos;achètent dans l&apos;application, depuis les réglages du compte. Voir aussi la{' '}
          <Link href="/confidentialite" className="text-accent hover:underline">
            politique de confidentialité
          </Link>
          .
        </p>
      </section>

      <section id="sur-votre-machine" className="mx-auto max-w-6xl scroll-mt-20 px-5 sm:px-6 pt-20">
        <h2 className="text-2xl font-semibold tracking-tight text-encre">Sur votre machine</h2>
        <p className="mt-2 max-w-2xl text-[16px] leading-relaxed text-encre-2">
          Un achat, pas un abonnement : vous gardez votre version. Le montant en dollars est
          indicatif pour les paiements par carte depuis l&apos;étranger.
        </p>
      </section>

      <section className="mx-auto max-w-6xl px-5 sm:px-6 pb-16 pt-8">
        <div className="grid gap-6 lg:grid-cols-3">
          {OFFRES.map((offre) => (
            <article
              key={offre.type}
              className={`flex flex-col rounded-lg border p-7 ${
                offre.miseEnAvant
                  ? 'border-accent/40 bg-accent-doux'
                  : 'border-trait bg-panneau'
              }`}
            >
              {offre.miseEnAvant && (
                <p className="mb-3 text-[15px] font-medium text-accent">Pour travailler seul</p>
              )}

              <h3 className="text-lg font-semibold text-encre">{offre.nom}</h3>
              <p className="mt-1.5 text-[15px] text-encre-3">{offre.resume}</p>

              <div className="mt-6">
                <p className="text-3xl font-semibold tracking-tight text-encre">
                  {formaterXOF(offre.prixXOF)}
                </p>
                <p className="mt-1 text-[15px] text-encre-3">
                  ≈ ${prixUSD(offre.prixXOF)} · paiement unique
                </p>
                <p className="mt-1 text-[15px] text-encre-3">
                  soit {formaterXOF(prixParPoste(offre))} par poste
                </p>
              </div>

              <ul className="mt-6 flex-1 space-y-2.5">
                {offre.inclus.map((ligne) => (
                  <li key={ligne} className="flex gap-2.5 text-[15px] leading-relaxed text-encre">
                    <span aria-hidden className="text-accent">•</span>
                    <span>{ligne}</span>
                  </li>
                ))}
              </ul>

              <FormulaireAchat offre={offre} />
            </article>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-3xl px-5 sm:px-6 pb-20">
        <h2 className="text-2xl font-semibold tracking-tight text-encre">Questions fréquentes</h2>
        <h3 className="mt-8 text-[15px] font-semibold text-encre-3">En ligne</h3>
        <div className="mt-4 space-y-6">
          {QUESTIONS_EN_LIGNE.map(item => (
            <div key={item.question} className="border-b border-trait pb-6">
              <h4 className="text-[17px] font-semibold text-encre">{item.question}</h4>
              <p className="mt-2 text-[15px] leading-relaxed text-encre-2">{item.reponse}</p>
            </div>
          ))}
        </div>
        <h3 className="mt-10 text-[15px] font-semibold text-encre-3">Sur votre machine</h3>
        <div className="mt-4 space-y-6">
          {QUESTIONS.map((item) => (
            <div key={item.question} className="border-b border-trait pb-6">
              <h4 className="text-[17px] font-semibold text-encre">{item.question}</h4>
              <p className="mt-2 text-[15px] leading-relaxed text-encre-2">{item.reponse}</p>
            </div>
          ))}
        </div>
      </section>
    </>
  );
}
