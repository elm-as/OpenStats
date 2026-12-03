import { useState } from 'react';
import {
  ChevronRight, TrendingUp, GitBranch, Layers, Activity, AlertTriangle,
  Gauge, Waves, Sigma, Split, Copy, Check, Info,
} from 'lucide-react';
import { factLabel, type Finding } from './explorerTypes';
import { StatusDot, type StatusTone } from '../ui';
import { HelpTip } from '../ui/Tooltip';
import FindingMiniChart from './FindingMiniChart';

const KIND_ICONS: Record<string, typeof TrendingUp> = {
  association_lineaire: TrendingUp,
  association_non_lineaire: Waves,
  redondance: Layers,
  difference_groupes: Split,
  lien_categoriel: GitBranch,
  asymetrie: Activity,
  non_normalite: Activity,
  valeurs_extremes: AlertTriangle,
  desequilibre_classes: Gauge,
  interaction: GitBranch,
  relation_conditionnelle: Split,
  non_stationnarite: Waves,
  tendance: TrendingUp,
  causalite_granger: GitBranch,
  pouvoir_predictif: Sigma,
  pouvoir_predictif_nul: Info,
  variable_dominante: Gauge,
  heteroscedasticite: Waves,
  multicolinearite: Layers,
  axes_de_variance: Layers,
  doublons: Copy,
  lacunes: AlertTriangle,
  colonnes_constantes: Info,
};

const EFFECT_STYLE: Record<string, { tone: StatusTone; color: string }> = {
  fort: { tone: 'success', color: 'var(--ui-success)' },
  modéré: { tone: 'accent', color: 'var(--ui-accent)' },
  faible: { tone: 'warning', color: 'var(--ui-warning)' },
  négligeable: { tone: 'neutral', color: 'var(--ui-text-faint)' },
};

function getFdrMeta(finding: Finding): { tone: StatusTone; text: string; title: string } {
  if (finding.survives_fdr === null) {
    return {
      tone: 'neutral',
      text: 'Descriptif',
      title: 'Mesure descriptive : pas de test d’hypothèse, donc pas de correction FDR.',
    };
  }
  if (finding.survives_fdr) {
    return {
      tone: 'success',
      text: 'Confirmé',
      title: `Survit à la correction de Benjamini-Hochberg (q = ${finding.q_value})`,
    };
  }
  return {
    tone: 'warning',
    text: 'Non confirmé',
    title: `Ne survit pas à la correction pour tests multiples (q = ${finding.q_value})`,
  };
}

function formatPValue(p: number): string {
  if (p < 0.0001) return '< 0,0001';
  if (p < 0.001) return p.toExponential(1);
  return p.toFixed(3);
}

/**
 * Ligne dépliable d'une découverte statistique (Explorateur FDR).
 * Affiche rang, intensité en barre fine, p-value tabulaire et mini-graphe inline à l'ouverture.
 */
export default function FindingCard({ finding, rank }: { finding: Finding; rank: number }) {
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState(false);

  const effect = EFFECT_STYLE[finding.effect_label] ?? EFFECT_STYLE['négligeable'];
  const Icon = KIND_ICONS[finding.kind] ?? Sigma;
  const fdr = getFdrMeta(finding);

  const copySummary = async (event: React.MouseEvent) => {
    event.stopPropagation();
    const lines = [
      finding.headline,
      finding.detail,
      `${finding.effect_metric} = ${finding.effect_size.toFixed(4)} · n = ${finding.n}`
        + (finding.p_value !== null ? ` · p = ${formatPValue(finding.p_value)}` : '')
        + (finding.q_value !== null ? ` · q = ${finding.q_value}` : ''),
    ];
    try {
      await navigator.clipboard.writeText(lines.join('\n'));
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    } catch {
      /* presse-papiers indisponible */
    }
  };

  return (
    <article
      className="ui-panel overflow-hidden transition-colors"
      style={{ opacity: finding.survives_fdr === false ? 0.74 : 1 }}
    >
      <button
        type="button"
        onClick={() => setOpen(o => !o)}
        className="ui-focusable w-full flex items-center gap-2.5 text-left transition-colors hover:bg-[var(--ui-bg-hover)]"
        style={{ padding: '7px var(--ui-pad-x)', minHeight: 38 }}
        aria-expanded={open}
      >
        <ChevronRight
          className="w-3.5 h-3.5 shrink-0"
          style={{
            color: 'var(--ui-text-faint)',
            transform: open ? 'rotate(90deg)' : undefined,
            transition: 'transform var(--ui-dur-fast) var(--ui-ease)',
          }}
        />
        <span className="ui-mono ui-num shrink-0 ui-t-faint" style={{ width: 18 }}>
          {rank}
        </span>
        <Icon className="w-3.5 h-3.5 shrink-0" style={{ color: 'var(--ui-accent)' }} />

        <span
          className="flex-1 min-w-0 truncate"
          style={{ fontSize: 'var(--ui-fs-sm)', fontWeight: 600, color: 'var(--ui-text)' }}
          title={finding.headline}
        >
          {finding.headline}
        </span>

        <span className="ui-mono ui-num shrink-0 ui-t-muted hidden md:inline">
          n={finding.n.toLocaleString('fr-FR')}
          {finding.p_value !== null && <> · p={formatPValue(finding.p_value)}</>}
        </span>

        <StatusDot tone={effect.tone} label={finding.effect_label} className="shrink-0" />
        <StatusDot tone={fdr.tone} label={fdr.text} title={fdr.title} className="shrink-0 hidden lg:inline-flex" />
      </button>

      <div style={{ height: 3, background: 'var(--ui-bg-raised)' }}>
        <div
          style={{
            height: '100%',
            width: `${Math.max(4, Math.round(finding.magnitude * 100))}%`,
            background: effect.color,
            transition: 'width var(--ui-dur-base) var(--ui-ease)',
          }}
        />
      </div>

      {open && (
        <div style={{ padding: 'var(--ui-gap-2) var(--ui-pad-x) var(--ui-gap-3) 34px' }}>
          <p className="ui-t-secondary" style={{ fontSize: 'var(--ui-fs-sm)', lineHeight: 1.6 }}>
            {finding.detail}
          </p>

          <FindingMiniChart finding={finding} toneColor={effect.color} />

          <dl
            className="grid mt-3"
            style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(124px, 1fr))', gap: 'var(--ui-gap-2)' }}
          >
            <Metric label={finding.effect_metric} value={finding.effect_size.toFixed(4)} />
            <Metric label="Observations" value={finding.n.toLocaleString('fr-FR')} />
            {finding.p_value !== null && <Metric label="p-value" value={formatPValue(finding.p_value)} />}
            {finding.q_value !== null && (
              <Metric
                label="q-value (FDR)"
                value={String(finding.q_value)}
                hint="Probabilité ajustée (Benjamini-Hochberg) sur l'ensemble des tests exécutés."
              />
            )}
          </dl>

          <div className="flex items-center justify-between gap-3 flex-wrap mt-3 pt-2" style={{ borderTop: '1px solid var(--ui-border)' }}>
            <div className="flex items-center flex-wrap gap-2">
              {finding.variables.map(variable => (
                <span key={variable} className="ui-mono" style={{ color: 'var(--ui-text-secondary)' }}>
                  {variable}
                </span>
              ))}
              {finding.establishes.length > 0 && (
                <span style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-faint)' }}>
                  · Ouvre : {finding.establishes.map(factLabel).join(', ')}
                </span>
              )}
            </div>

            <button type="button" onClick={copySummary} className="ui-btn ui-btn-ghost ui-focusable">
              {copied ? <Check className="w-3.5 h-3.5" style={{ color: 'var(--ui-success)' }} /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copied ? 'Copié' : 'Copier le résultat'}</span>
            </button>
          </div>
        </div>
      )}
    </article>
  );
}

function Metric({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <div>
      <dt className="ui-label flex items-center gap-1">
        <span>{label}</span>
        {hint && <HelpTip label={label} content={hint} />}
      </dt>
      <dd className="ui-mono ui-num mt-0.5" style={{ fontSize: 'var(--ui-fs-base)', fontWeight: 600, color: 'var(--ui-text)' }}>
        {value}
      </dd>
    </div>
  );
}
