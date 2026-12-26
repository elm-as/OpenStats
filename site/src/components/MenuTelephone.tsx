'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useEffect, useState } from 'react';

interface Lien {
  href: string;
  libelle: string;
}

/** Menu des petits écrans : un bouton, puis les mêmes liens que sur ordinateur. */
export default function MenuTelephone({ liens }: { liens: readonly Lien[] }) {
  const [ouvert, setOuvert] = useState(false);
  const chemin = usePathname();

  useEffect(() => setOuvert(false), [chemin]);

  useEffect(() => {
    if (!ouvert) return undefined;
    const fermer = (e: KeyboardEvent) => { if (e.key === 'Escape') setOuvert(false); };
    window.addEventListener('keydown', fermer);
    return () => window.removeEventListener('keydown', fermer);
  }, [ouvert]);

  return (
    <div className="ml-auto sm:ml-0 md:hidden">
      <button
        type="button"
        onClick={() => setOuvert((o) => !o)}
        aria-expanded={ouvert}
        aria-controls="menu-telephone"
        className="min-h-[44px] rounded-md border border-trait bg-panneau px-4 text-[16px] font-medium text-encre"
      >
        {ouvert ? 'Fermer' : 'Menu'}
      </button>
      {ouvert && (
        <ul id="menu-telephone" className="absolute inset-x-0 top-full border-b border-trait bg-papier px-5 py-2 shadow-lg">
          {liens.map((lien) => (
            <li key={lien.href} className="border-b border-trait last:border-0">
              <Link
                href={lien.href}
                aria-current={chemin === lien.href ? 'page' : undefined}
                onClick={() => setOuvert(false)}
                className="flex min-h-[52px] items-center text-[17px] font-medium text-encre aria-[current=page]:text-accent"
              >
                {lien.libelle}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
