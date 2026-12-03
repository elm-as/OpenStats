import type { useNavigate } from 'react-router-dom';
import {
  Package,
  Download,
  Network,
  ArrowRight,
  TrendingUp,
  BrainCircuit,
  BarChart3,
  Brush,
  Layers,
  Dices,
} from 'lucide-react';
import type { MarketplaceItemSummary, MarketplaceItemDetail } from '../../types';
import { StatusDot } from '../ui/StatusDot';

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
 * Carte sobre de recette ou extension : sans carré coloré décoratif ni pastille bordée.
 */
export function MarketplaceCard({ item, isSelected, onSelect, navigate }: MarketplaceCardProps) {
  const IconComponent = ICON_MAP[item.icon] || Package;
  const nodeCount = item.payload?.nodes?.length ?? null;

  const openInCanvas = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (!item.payload?.nodes) return;
    const encoded = encodeURIComponent(JSON.stringify(item.payload));
    navigate(`/canvas?template=${encoded}`);
  };

  return (
    <article
      className="ui-panel p-4 flex flex-col cursor-pointer transition-colors duration-150 hover:border-[var(--ui-border-strong)]"
      style={{ borderLeft: isSelected ? '2px solid var(--ui-accent)' : undefined }}
      onClick={onSelect}
    >
      <div className="flex items-start gap-2.5 mb-2">
        <IconComponent className="w-4 h-4 mt-0.5 shrink-0 ui-t-accent" aria-hidden="true" />
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2">
            <h3 className="font-semibold ui-t truncate" style={{ fontSize: 'var(--ui-fs-base)' }}>
              {item.name}
            </h3>
            {item.featured && <StatusDot tone="warning" label="Vedette" className="shrink-0" />}
          </div>
          <div className="flex items-center gap-2 mt-0.5 ui-t-muted ui-num" style={{ fontSize: 'var(--ui-fs-xs)' }}>
            <span>{item.author}</span>
            <span className="ui-t-faint">·</span>
            <span className="ui-mono">v{item.version}</span>
            {nodeCount !== null && (
              <>
                <span className="ui-t-faint">·</span>
                <span className="ui-t-muted">{nodeCount} bloc{nodeCount > 1 ? 's' : ''}</span>
              </>
            )}
          </div>
        </div>
      </div>

      <p className="ui-t-muted leading-snug line-clamp-2 mb-3" style={{ fontSize: 'var(--ui-fs-xs)' }}>
        {item.description}
      </p>

      <div className="flex items-center justify-between gap-2 mb-3 mt-auto">
        <div className="flex items-center gap-2 flex-wrap min-w-0">
          <StatusDot tone="accent" label={item.item_type} />
          {item.tags && item.tags.length > 0 && (
            <span className="ui-mono ui-t-muted truncate">
              {item.tags.slice(0, 3).join(' · ')}
            </span>
          )}
        </div>
        <span className="ui-t-muted flex items-center gap-1 shrink-0 ui-num" style={{ fontSize: 'var(--ui-fs-xs)' }}>
          <Download className="w-3 h-3 ui-t-faint" aria-hidden="true" />
          {item.downloads}
        </span>
      </div>

      <div className="pt-2.5" style={{ borderTop: '1px solid var(--ui-border)' }}>
        <button
          type="button"
          onClick={openInCanvas}
          disabled={!item.payload?.nodes}
          className="w-full ui-btn ui-btn-primary ui-focusable justify-center"
        >
          <Network className="w-3.5 h-3.5" aria-hidden="true" />
          Ouvrir dans Canvas
          <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
        </button>
      </div>

      {isSelected && item.payload?.nodes && item.payload.nodes.length > 0 && (
        <div className="mt-2.5 pt-2.5" style={{ borderTop: '1px solid var(--ui-border)' }}>
          <span className="ui-mono ui-t-muted break-words">
            Blocs : {item.payload.nodes.map((n) => n.type).join(' · ')}
          </span>
        </div>
      )}
    </article>
  );
}
