/**
 * Test de Welch (comparaison de deux moyennes, variances libres), pour la
 * démonstration de l'accueil : le verdict affiché est calculé, pas écrit d'avance.
 */

export interface Comparaison {
  moyenneA: number;
  moyenneB: number;
  ecart: number;
  p: number;
}

const moyenne = (x: readonly number[]) => x.reduce((s, v) => s + v, 0) / x.length;

function variance(x: readonly number[]): number {
  const m = moyenne(x);
  return x.reduce((s, v) => s + (v - m) ** 2, 0) / (x.length - 1);
}

/** Logarithme de la fonction gamma (approximation de Lanczos). */
function logGamma(z: number): number {
  const c = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, 0.001208650973866179, -0.000005395239384953];
  const t = z + 5.5 - (z + 0.5) * Math.log(z + 5.5);
  const serie = c.reduce((s, k, i) => s + k / (z + 1 + i), 1.000000000190015);
  return -t + Math.log((2.5066282746310005 * serie) / z);
}

/** Bêta incomplète régularisée, par fraction continue. */
function betaIncomplete(x: number, a: number, b: number): number {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  if (x > (a + 1) / (a + b + 2)) return 1 - betaIncomplete(1 - x, b, a);
  const devant = Math.exp(logGamma(a + b) - logGamma(a) - logGamma(b) + a * Math.log(x) + b * Math.log(1 - x));
  let c = 1;
  let d = 1 / (1 - ((a + b) * x) / (a + 1));
  let h = d;
  for (let m = 1; m <= 200; m += 1) {
    const pair = (m * (b - m) * x) / ((a + 2 * m - 1) * (a + 2 * m));
    d = 1 / (1 + pair * d);
    c = 1 + pair / c;
    h *= d * c;
    const impair = (-(a + m) * (a + b + m) * x) / ((a + 2 * m) * (a + 2 * m + 1));
    d = 1 / (1 + impair * d);
    c = 1 + impair / c;
    h *= d * c;
    if (Math.abs(d * c - 1) < 1e-10) break;
  }
  return (devant * h) / a;
}

export function comparerMoyennes(a: readonly number[], b: readonly number[]): Comparaison {
  const [ma, mb] = [moyenne(a), moyenne(b)];
  const [ea, eb] = [variance(a) / a.length, variance(b) / b.length];
  const t = (mb - ma) / Math.sqrt(ea + eb);
  const ddl = (ea + eb) ** 2 / (ea ** 2 / (a.length - 1) + eb ** 2 / (b.length - 1));
  return { moyenneA: ma, moyenneB: mb, ecart: mb - ma, p: betaIncomplete(ddl / (ddl + t * t), ddl / 2, 0.5) };
}
