export interface VariableTypeMeta {
  label: string;
  shortLabel: string;
  color: string;
}

const TYPE_META_MAP: Record<string, VariableTypeMeta> = {
  continu: {
    label: 'Continu (mesure)',
    shortLabel: 'Continu',
    color: 'var(--ui-type-continuous)',
  },
  discret: {
    label: 'Discret (comptage)',
    shortLabel: 'Discret',
    color: 'var(--ui-type-discrete)',
  },
  catégoriel_nominal: {
    label: 'Catégoriel nominal',
    shortLabel: 'Catégoriel',
    color: 'var(--ui-type-categorical)',
  },
  binaire: {
    label: 'Binaire (2 états)',
    shortLabel: 'Binaire',
    color: 'var(--ui-type-binary)',
  },
  temporel: {
    label: 'Temporel (date / heure)',
    shortLabel: 'Temporel',
    color: 'var(--ui-type-temporal)',
  },
  identifiant: {
    label: 'Identifiant (exclu des analyses)',
    shortLabel: 'Identifiant',
    color: 'var(--ui-text-muted)',
  },
};

const FALLBACK_META: VariableTypeMeta = {
  label: 'Variable',
  shortLabel: 'Variable',
  color: 'var(--ui-text-muted)',
};

/**
 * Retourne les métadonnées d'affichage (libellé lisible et token couleur)
 * correspondant à une échelle statistique détectée.
 */
export function getVariableTypeMeta(statType?: string | null): VariableTypeMeta {
  if (!statType) return FALLBACK_META;
  return TYPE_META_MAP[statType] ?? FALLBACK_META;
}

interface Props {
  statType?: string | null;
  size?: number;
}

/**
 * Petit glyphe vectoriel minimaliste indiquant l'échelle statistique d'une colonne
 * sans recours aux pastilles ou bordures décoratives.
 */
export default function VariableTypeGlyph({ statType, size = 13 }: Props) {
  const meta = getVariableTypeMeta(statType);

  return (
    <span
      className="inline-flex items-center justify-center shrink-0"
      style={{ width: size, height: size, color: meta.color }}
      title={meta.label}
      aria-label={meta.label}
    >
      {statType === 'continu' && (
        <svg viewBox="0 0 14 14" width={size} height={size} fill="none" aria-hidden="true">
          <path
            d="M4.5 2.5v9M9.5 2.5v9M2 5.2h10M2 8.8h10"
            stroke="currentColor"
            strokeWidth="1.4"
            strokeLinecap="round"
          />
        </svg>
      )}
      {statType === 'discret' && (
        <svg viewBox="0 0 14 14" width={size} height={size} fill="currentColor" aria-hidden="true">
          <rect x="2" y="8" width="2.2" height="4" rx="0.6" />
          <rect x="5.9" y="4.5" width="2.2" height="7.5" rx="0.6" />
          <rect x="9.8" y="2.5" width="2.2" height="9.5" rx="0.6" />
        </svg>
      )}
      {statType === 'binaire' && (
        <svg viewBox="0 0 14 14" width={size} height={size} fill="none" aria-hidden="true">
          <circle cx="7" cy="7" r="4.8" stroke="currentColor" strokeWidth="1.35" />
          <path d="M7 2.2A4.8 4.8 0 0 1 7 11.8Z" fill="currentColor" />
        </svg>
      )}
      {statType === 'temporel' && (
        <svg viewBox="0 0 14 14" width={size} height={size} fill="none" aria-hidden="true">
          <rect x="2" y="3.2" width="10" height="8.5" rx="1.4" stroke="currentColor" strokeWidth="1.3" />
          <path d="M2 5.8h10M4.8 2v2.2M9.2 2v2.2" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
        </svg>
      )}
      {statType !== 'continu' && statType !== 'discret' && statType !== 'binaire' && statType !== 'temporel' && (
        <svg viewBox="0 0 14 14" width={size} height={size} fill="none" aria-hidden="true">
          <path
            d="M2.2 10.8 4.9 3.4h1.1l2.7 7.4M3.1 8.5h4.7M10.2 6.1a1.6 1.6 0 0 1 1.6 1.6v3.1m0-1.6a1.5 1.5 0 1 0 0 1.6"
            stroke="currentColor"
            strokeWidth="1.35"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      )}
    </span>
  );
}
