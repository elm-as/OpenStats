import { Link } from 'react-router-dom';
import { BookOpen, CheckCircle2, Info } from 'lucide-react';
import type { AnalysisCapability } from '../../types';
import { ANALYSES_DATA, type AnalysisDoc } from '../../docs/analysesData';

interface Props {
  analysis: AnalysisCapability;
}

const KEY_TO_DOC_TERMS: Record<string, string[]> = {
  timeseries: ['arima', 'séries temporelles', 'holt'],
  timeseries_multivariate: ['var', 'cointégration', 'granger'],
  test_stationarity: ['stationnarité', 'adf', 'kpss'],
  test_compare_means: ['student', 'mann-whitney', 'welch', 'anova'],
  test_correlation: ['pearson', 'spearman', 'corrélation'],
  test_independence: ['chi', 'indépendance'],
  modeling_regression: ['régression', 'ols'],
  modeling_classification: ['logistique', 'classification'],
  vif: ['vif', 'multicolinéarité'],
  pca: ['acp'],
  panel: ['panel'],
  survival: ['survie', 'kaplan', 'cox'],
  causal: ['causale', 'psm'],
  quantile_regression: ['quantile'],
};

function findMatchingDoc(analysis: AnalysisCapability): AnalysisDoc | null {
  const terms = KEY_TO_DOC_TERMS[analysis.key] ?? [analysis.label.toLowerCase().split('(')[0].trim()];
  for (const doc of ANALYSES_DATA) {
    const haystack = `${doc.id} ${doc.title} ${doc.summary}`.toLowerCase();
    if (terms.some(term => haystack.includes(term))) {
      return doc;
    }
  }
  return null;
}

function buildFallbackAssumptions(analysis: AnalysisCapability): string[] {
  if (analysis.key.includes('timeseries') || analysis.key.includes('stationarity')) {
    return [
      'Axe temporel ordonné sans doublons de dates et à fréquence régulière.',
      'Vérifier la stationnarité (ADF / KPSS) avant de fixer l’ordre d’intégration d.',
      'Série suffisamment longue pour estimer tendance et saisonnalité.',
    ];
  }
  if (analysis.key.startsWith('modeling_')) {
    return [
      'Variable cible complète (sans valeurs manquantes sur l’échantillon d’entraînement).',
      'Prédicteurs vérifiés contre la multicolinéarité sévère (VIF > 10).',
      'Découpage train/test cohérent avec la structure temporelle ou transversale.',
    ];
  }
  return [
    'Échelles statistiques vérifiées dans le poste Typage & Nettoyage.',
    'Valeurs aberrantes et valeurs manquantes examinées avant interprétation.',
    'Taille d’échantillon suffisante pour assurer la puissance du test.',
  ];
}

/**
 * Volet d'aide contextuelle affiché à droite du formulaire de configuration
 * (hypothèses statistiques, prérequis de colonnes et lien vers le guide).
 */
export default function WizardContextualHelp({ analysis }: Props) {
  const doc = findMatchingDoc(analysis);
  const assumptions = doc?.assumptions?.length ? doc.assumptions.slice(0, 4) : buildFallbackAssumptions(analysis);
  const requiredFields = (analysis.config_fields ?? []).filter(f => !f.optional);

  return (
    <aside
      data-testid="contextual-help"
      aria-label="Aide contextuelle, hypothèses et prérequis"
      className="ui-panel p-4 space-y-4"
      style={{ background: 'var(--ui-bg-sunken)' }}
    >
      <div className="flex items-center justify-between gap-2 pb-2" style={{ borderBottom: '1px solid var(--ui-border)' }}>
        <span className="inline-flex items-center gap-1.5 font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-sm)' }}>
          <Info className="w-3.5 h-3.5" style={{ color: 'var(--ui-accent)' }} />
          <span>Hypothèses &amp; prérequis</span>
        </span>
        <Link
          to="/guide"
          className="ui-focusable inline-flex items-center gap-1 ui-t-accent hover:underline"
          style={{ fontSize: 'var(--ui-fs-xs)' }}
        >
          <BookOpen className="w-3 h-3" />
          <span>Guide</span>
        </Link>
      </div>

      {analysis.description && (
        <p style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-secondary)', lineHeight: 1.55 }}>
          {analysis.description}
        </p>
      )}

      <div className="space-y-1.5">
        <h3 className="ui-label">Prérequis</h3>
        <p style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-muted)', lineHeight: 1.5 }}>
          {analysis.requires || 'Jeu de données typé et exempt de colonnes constantes.'}
        </p>
        {requiredFields.length > 0 && (
          <ul className="space-y-1 pt-1">
            {requiredFields.map(field => (
              <li
                key={field.key}
                className="flex items-center justify-between gap-2"
                style={{ fontSize: 'var(--ui-fs-xs)' }}
              >
                <span style={{ color: 'var(--ui-text-secondary)' }}>{field.label}</span>
                <span className="ui-mono ui-num ui-t-faint">
                  {field.options.length} opt.
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="space-y-2 pt-2" style={{ borderTop: '1px solid var(--ui-border)' }}>
        <h3 className="ui-label">Hypothèses à vérifier</h3>
        <ul className="space-y-1.5">
          {assumptions.map((item, idx) => (
            <li
              key={idx}
              className="flex items-start gap-2"
              style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-secondary)', lineHeight: 1.5 }}
            >
              <CheckCircle2 className="w-3.5 h-3.5 shrink-0 mt-0.5" style={{ color: 'var(--ui-accent)' }} />
              <span>{item}</span>
            </li>
          ))}
        </ul>
      </div>
    </aside>
  );
}
