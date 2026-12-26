import type { Metadata } from 'next';
import Link from 'next/link';

export const metadata: Metadata = {
  title: 'Fonctionnalités',
  description:
    "Économétrie de panel, séries temporelles multivariées, apprentissage explicable, " +
    "canevas nodal et export de code : ce que fait OpenStats, en détail.",
};

const FAMILLES = [
  {
    titre: "Décrire et comparer",
    utilite: "Résumer un fichier, voir si deux groupes diffèrent vraiment, ou si deux variables vont ensemble.",
    analyses: [
      'Moyennes, dispersion, asymétrie, aplatissement, intervalles par bootstrap',
      'Corrélations de Pearson, Spearman et Kendall, avec significativité',
      'Comparaison de moyennes : t de Student, Welch, Mann-Whitney',
      "ANOVA et Kruskal-Wallis, suivies de post-hoc Tukey ou Games-Howell selon l'homogénéité des variances",
      "Indépendance : chi-carré, Fisher exact, V de Cramér",
      'Normalité (Shapiro-Wilk), stationnarité (ADF et KPSS croisés)',
      "Puissance statistique et effet minimal détectable",
      "Test d'équivalence (TOST) pour démontrer une absence d'effet",
    ],
  },
  {
    titre: "Économétrie",
    utilite: "Mesurer l'effet d'une variable toutes choses égales par ailleurs, et suivre les mêmes individus dans le temps.",
    analyses: [
      'Panel à effets fixes et aléatoires, arbitrés par le test de Hausman',
      'Variables instrumentales (2SLS) avec diagnostic d’instrument faible',
      'Différence de différences et appariement par score de propension',
      'Modèles de comptage : Poisson et binomiale négative, choisis par test de surdispersion',
      'Régression quantile : effets sur la médiane et sur les queues',
      "Diagnostics complets : Breusch-Pagan, Jarque-Bera, Ljung-Box, RESET, Durbin-Watson",
    ],
  },
  {
    titre: "Séries temporelles",
    utilite: "Lire une tendance, repérer une rupture, prévoir les prochains mois.",
    analyses: [
      'ARIMA, SARIMA, lissage exponentiel, Prophet',
      'VAR, VECM, ARDL, BVAR, VARMAX',
      'Cointégration de Johansen, causalité de Granger, réponses impulsionnelles',
      'GARCH(1,1) estimé par maximum de vraisemblance',
      'Décomposition saisonnière et test de rupture structurelle de Chow',
      'Validation par origine glissante : chaque modèle est comparé à une référence naïve',
    ],
  },
  {
    titre: "Apprentissage automatique",
    utilite: "Prédire une valeur ou une catégorie, puis comprendre ce qui a pesé dans la prédiction.",
    analyses: [
      'Quinze modèles supervisés mis en compétition par validation croisée',
      'Régression et classification, avec réglages exposés (profondeur, plis, séparation)',
      'Valeurs SHAP et importance des variables',
      'Clustering : k-moyennes, DBSCAN, mélanges gaussiens, classification hiérarchique',
      'ACP, AFC, ACM, projection t-SNE',
    ],
  },
  {
    titre: "Contrôle des résultats",
    utilite: "Savoir si un résultat tient, avant de l'écrire dans un mémoire ou un rapport.",
    analyses: [
      "Contrôle du taux de fausses découvertes sur l'ensemble d'une session d'exploration",
      'Sondes de robustesse : observations influentes, ruptures, hétérogénéité entre sous-groupes',
      "Boucle de correction : l'application détecte un problème, propose un remède, re-diagnostique",
      "Chaque violation d'hypothèse est accompagnée de sa conséquence et de son remède",
    ],
  },
  {
    titre: "Rapports et exports",
    utilite: "Rendre un travail lisible par quelqu'un qui n'a pas ouvert le logiciel.",
    analyses: [
      'Rapports PDF, Word et PowerPoint avec interprétation rédigée',
      'Export Excel avec formules vivantes',
      'Export du pipeline en script Python, script R ou carnet Jupyter',
      'Graphiques interactifs Plotly, personnalisables',
    ],
  },
];

export default function Fonctionnalites() {
  return (
    <>
      <section className="mx-auto max-w-6xl px-5 pb-12 pt-10 sm:px-6 lg:pt-16">
        <h1 className="text-[34px] font-semibold leading-[1.12] tracking-[-0.02em] sm:text-[46px]">
          Tout ce qu&apos;OpenStats sait faire
        </h1>
        <p className="mt-5 max-w-2xl text-[18px] leading-relaxed text-encre-2">
          Quarante-neuf types d&apos;analyses. Vous n&apos;avez pas à les connaître par leur nom : dans le logiciel, chacune est
          présentée par la question à laquelle elle répond.
        </p>
      </section>

      <div className="mx-auto max-w-6xl px-5 sm:px-6">
        {FAMILLES.map((famille) => (
          <section key={famille.titre} className="grid gap-5 border-t border-encre-3/40 py-10 lg:grid-cols-[1fr_1.8fr] lg:gap-14">
            <div>
              <h2 className="text-[23px] font-semibold leading-snug">{famille.titre}</h2>
              <p className="mt-2 text-[16px] leading-relaxed text-encre-2">{famille.utilite}</p>
            </div>
            <ul className="grid content-start sm:grid-cols-2 sm:gap-x-8">
              {famille.analyses.map((analyse) => (
                <li key={analyse} className="border-b border-trait py-3 text-[16px] leading-snug">{analyse}</li>
              ))}
            </ul>
          </section>
        ))}
      </div>

      <section className="mt-6 border-y border-trait bg-creux">
        <div className="mx-auto max-w-6xl px-5 py-14 sm:px-6">
          <h2 className="text-[28px] font-semibold tracking-tight">Ce qu&apos;OpenStats ne fait pas</h2>
          <p className="mt-4 max-w-3xl text-[17px] leading-relaxed text-encre-2">
            Ce n&apos;est pas un outil de tableau de bord en temps réel, et il ne se connecte pas à des entrepôts de données
            distants. Il ne remplace pas non plus un statisticien : il vous avertit quand un résultat ne tient pas, mais il ne
            décide pas à votre place de ce qu&apos;il faut chercher.
          </p>
          <p className="mt-4 max-w-3xl text-[17px] leading-relaxed text-encre-2">
            Le logiciel à installer existe pour Windows seulement. Sur Mac, Linux ou téléphone, c&apos;est la version en ligne
            qu&apos;il vous faut.
          </p>
          <Link href="/tarifs" className="bouton bouton-plein mt-8">Voir les prix</Link>
        </div>
      </section>
    </>
  );
}
