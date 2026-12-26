'use client';

import { useId, useMemo, useState } from 'react';
import { comparerMoyennes } from '@/lib/test-welch';

/** Notes fictives de deux classes, dans l'ordre où les élèves sont interrogés. */
const CLASSE_A = [13, 13.5, 10, 8, 10, 12, 11.5, 12.5, 12.5, 8.5, 10, 10, 5, 11.5, 13, 7.5, 13.5, 5.5, 14.5, 11.5, 7.5, 12.5, 14.5, 15, 10, 6.5, 14.5, 12, 10.5, 12.5, 9.5, 11.5, 4, 9, 13.5, 11.5, 14, 8, 5.5, 11, 13.5, 11, 6, 9, 13.5, 10, 8.5, 13.5, 10, 15.5, 9, 7.5, 12.5, 13, 8, 10.5, 12.5, 10, 7, 16.5];
const CLASSE_B = [11.5, 13, 6, 13.5, 17, 10, 15, 14, 11.5, 11, 18, 8, 10.5, 10.5, 8.5, 15.5, 13, 13.5, 13, 13, 16.5, 12, 13.5, 10, 10.5, 13, 15.5, 14, 14, 14, 15.5, 12.5, 4.5, 11, 12, 12, 8, 9.5, 7.5, 12.5, 11.5, 10, 15, 8, 18, 17, 14.5, 10, 9.5, 12.5, 19.5, 16, 12, 10.5, 14.5, 12, 18, 15.5, 11.5, 10];

const SEUIL = 0.05;
const nombre = (v: number, chiffres = 1) => v.toLocaleString('fr-FR', { minimumFractionDigits: chiffres, maximumFractionDigits: chiffres });
const abscisse = (note: number) => 20 + note * 22;

/** Empile les notes égales, comme un nuage de points rangé. */
function empiler(notes: readonly number[]): { note: number; rang: number }[] {
  const vus = new Map<number, number>();
  return notes.map((note) => {
    const rang = vus.get(note) ?? 0;
    vus.set(note, rang + 1);
    return { note, rang };
  });
}

function Rangee({ nom, notes, moyenne, base, couleur }: { nom: string; notes: readonly number[]; moyenne: number; base: number; couleur: string }) {
  return (
    <g>
      <text x={20} y={base - 66} className="fill-encre-2 text-[21px] font-medium sm:text-[15px]">{nom}</text>
      <line x1={20} x2={460} y1={base} y2={base} className="stroke-trait" />
      {empiler(notes).map(({ note, rang }, i) => (
        <circle key={i} cx={abscisse(note)} cy={base - 6 - rang * 9} r={4} fill={couleur} opacity={0.75} />
      ))}
      <line x1={abscisse(moyenne)} x2={abscisse(moyenne)} y1={base - 56} y2={base + 7} stroke="#1b1f24" strokeWidth={2.5} />
      <text x={abscisse(moyenne)} y={base + 25} textAnchor="middle" className="fill-encre text-[20px] font-semibold sm:text-[14px]">{nombre(moyenne)}</text>
    </g>
  );
}

/**
 * Démonstration de l'accueil : la même question posée à plus ou moins d'élèves.
 * Le verdict est calculé sur place, avec le test qu'emploie le logiciel.
 */
export default function DemoVerdict() {
  const [effectif, setEffectif] = useState(10);
  const id = useId();
  const { a, b, resultat } = useMemo(() => {
    const [x, y] = [CLASSE_A.slice(0, effectif), CLASSE_B.slice(0, effectif)];
    return { a: x, b: y, resultat: comparerMoyennes(x, y) };
  }, [effectif]);
  const net = resultat.p < SEUIL;

  return (
    <figure className="overflow-hidden rounded-lg border border-trait bg-panneau">
      <figcaption className="border-b border-trait bg-creux px-5 py-3 text-[15px] text-encre-2">
        La classe B est-elle meilleure en maths ?
      </figcaption>

      <svg
        viewBox="0 0 480 240"
        className="block w-full px-1 pt-3"
        role="img"
        aria-label={`Notes de ${effectif} élèves par classe. Moyenne de la classe A : ${nombre(resultat.moyenneA)}. Moyenne de la classe B : ${nombre(resultat.moyenneB)}.`}
      >
        <Rangee nom="Classe A" notes={a} moyenne={resultat.moyenneA} base={86} couleur="#0072b2" />
        <Rangee nom="Classe B" notes={b} moyenne={resultat.moyenneB} base={198} couleur="#c97f00" />
      </svg>

      <div className="border-t border-trait px-5 py-4">
        <label htmlFor={id} className="flex items-baseline justify-between gap-3 text-[15px] text-encre-2">
          <span>Élèves interrogés par classe</span>
          <strong className="font-mono text-[18px] font-medium text-encre">{effectif}</strong>
        </label>
        <input
          id={id}
          type="range"
          min={5}
          max={60}
          step={5}
          value={effectif}
          onChange={(e) => setEffectif(Number(e.target.value))}
          className="mt-1 h-10 w-full cursor-pointer"
        />
      </div>

      <div className="flex min-h-[132px] gap-4 border-t border-trait px-5 py-5" role="status">
        <span
          aria-hidden="true"
          className={`mt-1 h-7 w-7 shrink-0 rounded-[3px] border-2 ${net ? 'border-encre bg-encre' : 'border-dashed border-encre-3'}`}
        />
        <div>
          <p className="text-[20px] font-semibold leading-snug">{net ? 'Oui, l’écart est net' : 'On ne peut pas encore le dire'}</p>
          <p className="mt-1 text-[16px] leading-relaxed text-encre-2">
            {net
              ? `${nombre(resultat.ecart)} point${resultat.ecart >= 2 ? 's' : ''} de plus pour la classe B. Le hasard seul donnerait rarement un tel écart`
              : `${nombre(resultat.ecart)} point${resultat.ecart >= 2 ? 's' : ''} d’écart, mais avec ${effectif} élèves par classe, le hasard peut suffire à l’expliquer`}{' '}
            <span className="whitespace-nowrap">({resultat.p < 0.001 ? 'p < 0,001' : `p = ${nombre(resultat.p, resultat.p < 0.1 ? 3 : 2)}`}).</span>
          </p>
        </div>
      </div>
    </figure>
  );
}
