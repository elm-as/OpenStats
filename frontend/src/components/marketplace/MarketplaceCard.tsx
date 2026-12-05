import type { useNavigate } from 'react-router-dom';
import {
  Package,
  ArrowRight,
  TrendingUp,
  BrainCircuit,
  BarChart3,
  Brush,
  Layers,
  Dices,
} from 'lucide-react';
import type { MarketplaceItemSummary, MarketplaceItemDetail } from '../../types';

const ICON_MAP: Record<string, React.FC<{ className?: string; style?: React.CSSProperties }>> = {
  'bar-chart-3': BarChart3,
  'brain-circuit': BrainCircuit,
  'trending-up': TrendingUp,
  brush: Brush,
  layers: Layers,
  dices: Dices,
};

export interface MarketplaceCardProps {
  item: MarketplaceItemSummary & { payload?: MarketplaceItemDetail['payload'] };
  isSelected: boolean;
  onSelect: () => void;
  navigate: ReturnType<typeof useNavigate>;
}

/**
 * Carte de gabarit : nom, une phrase, nombre de blocs. Le détail des blocs
 * n'apparaît que sur la carte sélectionnée.
 */
export function MarketplaceCard({ item, isSelected, onSelect, navigate }: MarketplaceCardProps) {
  const IconComponent = ICON_MAP[item.icon] || Package;
  const nodeCount = item.payload?.nodes?.length ?? null;

  const openInCanvas = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (!item.payload?.nodes) return;
    const encoded = encodeURIComponent(JSON.stringify(item.payload));
    navigate(`/flow?template=${encoded}`);
  };

  const isPipeline = Boolean(item.payload?.nodes);

  return (
    <article
      className="ui-panel p-5 flex flex-col gap-3 cursor-pointer transition-colors duration-150 hover:border-[var(--ui-border-strong)]"
      style={{ boxShadow: isSelected ? 'inset 2px 0 0 var(--ui-accent)' : undefined }}
      onClick={onSelect}
    >
      <div className="flex items-start gap-3">
        <IconComponent className="w-4 h-4 mt-1 shrink-0 ui-t-accent" aria-hidden="true" />
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-md)' }}>{item.name}</h3>
          <p className="ui-t-muted mt-1 line-clamp-2" style={{ fontSize: 'var(--ui-fs-sm)', lineHeight: 1.5 }}>
            {item.description}
          </p>
        </div>
      </div>

      <div className="flex items-center justify-between gap-3 mt-auto pt-1">
        <span className="ui-t-muted ui-num" style={{ fontSize: 'var(--ui-fs-xs)' }}>
          {isPipeline ? `${nodeCount} bloc${(nodeCount ?? 0) > 1 ? 's' : ''}` : 'Extension'}
          {item.featured && ' · recommandé'}
        </span>
        {isPipeline && (
          <button type="button" onClick={openInCanvas} className="ui-btn ui-focusable">
            Ouvrir dans l’éditeur
            <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
          </button>
        )}
      </div>

      {isSelected && isPipeline && (
        <p className="ui-mono ui-t-muted break-words pt-3" style={{ fontSize: 'var(--ui-fs-xs)', borderTop: '1px solid var(--ui-border)' }}>
          {item.payload!.nodes!.map(n => n.type).join(' → ')}
        </p>
      )}
    </article>
  );
}
