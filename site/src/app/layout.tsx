import type { Metadata, Viewport } from 'next';
import Image from 'next/image';
import Link from 'next/link';
import MenuTelephone from '@/components/MenuTelephone';
import { APP_URL } from '@/lib/acces';
import './globals.css';

export const metadata: Metadata = {
  title: {
    default: 'OpenStats : vos données, analysées et expliquées en français',
    template: '%s | OpenStats',
  },
  description:
    "Logiciel d'analyse statistique en français, en ligne ou sur Windows. Importez un fichier Excel ou CSV, " +
    'OpenStats choisit le bon test, explique le résultat et rédige le rapport.',
  keywords: [
    'analyse statistique',
    'logiciel statistique en français',
    'analyse de données mémoire',
    'test de Student en ligne',
    'économétrie',
    'séries temporelles',
    'alternative SPSS',
    'alternative Stata',
  ],
  openGraph: { type: 'website', locale: 'fr_FR', siteName: 'OpenStats' },
};

export const viewport: Viewport = { themeColor: '#fcfbf8' };

const LIENS = [
  { href: '/fonctionnalites', libelle: 'Fonctionnalités' },
  { href: '/tarifs', libelle: 'Tarifs' },
  { href: '/documentation', libelle: 'Documentation' },
  { href: '/compte', libelle: 'Mes licences' },
] as const;

const PIED = [
  { titre: 'OpenStats', liens: [LIENS[0], LIENS[1], LIENS[2]] },
  {
    titre: 'Aide',
    liens: [
      { href: '/documentation/installation', libelle: 'Installation' },
      { href: '/documentation/depannage', libelle: 'Dépannage' },
      { href: '/compte', libelle: 'Gérer mes licences' },
    ],
  },
  {
    titre: 'Vos droits',
    liens: [
      { href: '/confidentialite', libelle: 'Confidentialité' },
      { href: '/mentions-legales', libelle: 'Mentions légales' },
    ],
  },
] as const;

function Marque() {
  return (
    <Link href="/" className="flex min-h-[44px] items-center gap-2.5">
      <Image src="/logo-openstats.png" alt="" width={32} height={32} className="h-8 w-8" />
      <span className="text-[18px] font-semibold tracking-tight">OpenStats</span>
    </Link>
  );
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr">
      <body className="antialiased">
        <a
          href="#contenu"
          className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-[60] focus:rounded-md focus:bg-accent focus:px-4 focus:py-3 focus:text-white"
        >
          Aller au contenu
        </a>

        <header className="sticky top-0 z-50 border-b border-trait bg-papier">
          <nav className="relative mx-auto flex max-w-6xl items-center gap-3 px-5 py-2.5 sm:px-6" aria-label="Navigation principale">
            <Marque />
            <div className="ml-auto hidden items-center gap-1 md:flex">
              {LIENS.map((lien) => (
                <Link
                  key={lien.href}
                  href={lien.href}
                  className="flex min-h-[44px] items-center rounded-md px-3 text-[16px] text-encre-2 transition-colors hover:text-encre"
                >
                  {lien.libelle}
                </Link>
              ))}
            </div>
            <a
              href={APP_URL ? `${APP_URL}/` : '/tarifs'}
              className="bouton bouton-plein ml-auto !hidden whitespace-nowrap !min-h-[44px] !px-4 sm:!inline-flex md:ml-2"
            >
              {APP_URL ? 'Ouvrir OpenStats' : 'Voir les prix'}
            </a>
            <MenuTelephone liens={APP_URL ? [{ href: `${APP_URL}/`, libelle: 'Ouvrir OpenStats' }, ...LIENS] : LIENS} />
          </nav>
        </header>

        <main id="contenu">{children}</main>

        <footer className="mt-20 border-t border-trait bg-creux">
          <div className="mx-auto grid max-w-6xl gap-10 px-5 py-12 sm:grid-cols-3 sm:px-6 lg:grid-cols-[1.6fr_1fr_1fr_1fr]">
            <div className="sm:col-span-3 lg:col-span-1">
              <Marque />
              <p className="mt-2 max-w-sm text-[15px] leading-relaxed text-encre-2">
                L&apos;analyse statistique en français, en ligne ou sur votre ordinateur.
              </p>
            </div>
            {PIED.map((colonne) => (
              <div key={colonne.titre}>
                <h2 className="text-[15px] font-semibold">{colonne.titre}</h2>
                <ul className="mt-1.5">
                  {colonne.liens.map((lien) => (
                    <li key={lien.href}>
                      <Link href={lien.href} className="inline-flex min-h-[40px] items-center text-[15px] text-encre-2 hover:text-encre hover:underline">
                        {lien.libelle}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
          <p className="mx-auto max-w-6xl border-t border-trait px-5 py-5 text-[14px] text-encre-3 sm:px-6">
            © {new Date().getFullYear()} OpenStats
          </p>
        </footer>
      </body>
    </html>
  );
}
