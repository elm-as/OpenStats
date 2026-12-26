import type { TestResult } from '../../../types';

const HASARD_ECARTE = 'Le hasard seul donnerait rarement un tel résultat.';
const HASARD_POSSIBLE = 'Le hasard peut suffire à l’expliquer.';

/** Ce que vaut l'écart en taille : sur un grand fichier, un écart minuscule est vite « significatif ». */
const TAILLE: Record<string, string> = {
  négligeable: 'L’effet est toutefois minuscule : à ne pas surinterpréter.',
  faible: 'L’effet reste faible.',
  modéré: 'L’effet est modéré.',
  grand: 'L’effet est important.',
  fort: 'L’effet est important.',
};

const nombre = (valeur: number) => valeur.toLocaleString('fr-FR', { maximumFractionDigits: Math.abs(valeur) < 10 ? 2 : 1 });

function compareGroups(result: TestResult): string {
  // Un test sur les rangs ne compare pas des moyennes : on cite alors les médianes.
  const surRangs = result.normality_assumed === false;
  const groupes = (result.groups ?? [])
    .map(g => ({ nom: g.group, valeur: surRangs ? g.median ?? g.mean : g.mean }))
    .filter(g => Number.isFinite(g.valeur))
    .sort((a, b) => b.valeur - a.valeur);
  if (groupes.length < 2) return '';
  const [haut, bas] = [groupes[0], groupes[groupes.length - 1]];
  const mesure = surRangs ? 'Médiane' : 'Moyenne';
  const constat = `${mesure} de ${nombre(haut.valeur)} pour «\u00a0${haut.nom}\u00a0», contre ${nombre(bas.valeur)} pour «\u00a0${bas.nom}\u00a0».`;
  return groupes.length > 2 && result.significant ? `${constat} Au moins un groupe se distingue des autres.` : constat;
}

function describeLink(key: string, result: TestResult): string {
  if (key === 'test_independence') {
    return result.significant ? 'La répartition de l’une change avec l’autre.' : 'Les répartitions observées sont proches.';
  }
  const r = Number(result.effect_size?.r ?? result.statistic);
  if (!result.significant || !Number.isFinite(r)) return '';
  return `Quand l’une augmente, l’autre a tendance à ${r > 0 ? 'augmenter' : 'diminuer'}.`;
}

/** Le résultat d'un test en langage courant : ce qu'on voit, si le hasard suffit, et si c'est grand. */
export function verdictSentence(key: string, result: TestResult): string {
  const constat = key === 'test_compare_means' ? compareGroups(result) : describeLink(key, result);
  const taille = result.significant ? TAILLE[String(result.effect_size?.interpretation ?? '')] ?? '' : '';
  return [constat, result.significant ? HASARD_ECARTE : HASARD_POSSIBLE, taille].filter(Boolean).join(' ');
}
