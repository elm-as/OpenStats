import Link from 'next/link';

/**
 * Gabarit commun aux pages de documentation.
 *
 * Il évite de recopier l'en-tête et le fil d'Ariane dans chaque page : une
 * modification de mise en page se fait ici, pas dans dix fichiers.
 */
export default function PageDoc({
  titre,
  chapeau,
  retour = true,
  children,
}: {
  titre: string;
  chapeau: string;
  /** Lien vers le sommaire de la documentation. Absent des pages légales. */
  retour?: boolean;
  children: React.ReactNode;
}) {
  return (
    <>
      <section className="border-b border-trait">
        <div className="mx-auto max-w-3xl px-5 sm:px-6 pb-10 pt-8 lg:pt-12">
          {retour && (
            <Link href="/documentation" className="inline-flex min-h-[44px] items-center text-[16px] text-accent hover:underline">
              ← Documentation
            </Link>
          )}
          <h1 className="mt-2 text-[30px] leading-tight sm:text-[36px] font-semibold tracking-tight text-encre">{titre}</h1>
          <p className="mt-3 text-[16px] leading-relaxed text-encre-2">{chapeau}</p>
        </div>
      </section>

      <article className="mx-auto max-w-3xl px-5 sm:px-6 py-12 [&_h2]:mt-10 [&_h2]:text-[17px] [&_h2]:font-semibold [&_h2]:text-encre [&_h3]:mt-7 [&_h3]:text-[16px] [&_h3]:font-semibold [&_h3]:text-accent [&_li]:text-[16px] [&_li]:leading-relaxed [&_li]:text-encre [&_ol]:mt-3 [&_ol]:list-decimal [&_ol]:space-y-2 [&_ol]:pl-5 [&_p]:mt-3 [&_p]:text-[16px] [&_p]:leading-relaxed [&_p]:text-encre [&_ul]:mt-3 [&_ul]:list-disc [&_ul]:space-y-2 [&_ul]:pl-5">
        {children}
      </article>
    </>
  );
}
