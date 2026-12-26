import type { Metadata } from 'next';
import Link from 'next/link';

export const metadata: Metadata = {
  title: 'Documentation',
  description:
    "Installation, activation de licence, premiers pas et dépannage d'OpenStats.",
};

const SECTIONS = [
  {
    titre: 'Démarrer',
    pages: [
      {
        href: '/documentation/installation',
        titre: 'Installation',
        resume: 'Télécharger, installer et lancer OpenStats sur Windows.',
      },
      {
        href: '/documentation/activation',
        titre: 'Activer sa licence',
        resume: 'Coller sa clé, comprendre les postes et le fonctionnement hors ligne.',
      },
      {
        href: '/documentation/premiers-pas',
        titre: 'Première analyse',
        resume: "Importer un fichier et produire un premier résultat en dix minutes.",
      },
    ],
  },
  {
    titre: 'Résoudre un problème',
    pages: [
      {
        href: '/documentation/depannage',
        titre: 'Dépannage',
        resume: 'Les erreurs fréquentes et ce qu’elles signifient.',
      },
    ],
  },
];

export default function Documentation() {
  return (
    <>
      <section className="border-b border-trait">
        <div className="mx-auto max-w-6xl px-5 sm:px-6 pb-12 pt-10 lg:pt-16">
          <h1 className="text-[34px] font-semibold leading-[1.12] tracking-[-0.02em] sm:text-[46px]">
            Documentation
          </h1>
          <p className="mt-5 max-w-2xl text-[18px] leading-relaxed text-encre-2">
            La documentation des analyses elles-mêmes (hypothèses, formules, lecture des
            résultats) est intégrée à OpenStats, dans l&apos;onglet Guide. Les pages ci-dessous
            traitent de l&apos;installation et de la licence.
          </p>
        </div>
      </section>

      <section className="mx-auto max-w-4xl px-5 sm:px-6 py-14">
        {SECTIONS.map((section) => (
          <div key={section.titre} className="mb-12">
            <h2 className="text-[14px] font-semibold text-encre-3">
              {section.titre}
            </h2>
            <div className="mt-4 grid gap-3">
              {section.pages.map((page) => (
                <Link
                  key={page.href}
                  href={page.href}
                  className="group rounded-md border border-trait bg-panneau p-5 transition-colors hover:border-accent/40"
                >
                  <h3 className="text-[16px] font-semibold text-encre group-hover:text-accent">
                    {page.titre}
                  </h3>
                  <p className="mt-1 text-[15px] text-encre-3">{page.resume}</p>
                </Link>
              ))}
            </div>
          </div>
        ))}
      </section>
    </>
  );
}
