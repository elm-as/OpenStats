import { useRef, type ReactNode } from 'react';

export interface SplitPaneProps {
  /** `row` : panneaux côte à côte ; `column` : empilés. */
  direction: 'row' | 'column';
  /** Taille en px du panneau dimensionné. */
  size: number;
  onSizeChange: (size: number) => void;
  /** Panneau dimensionné : le premier (`start`) ou le dernier (`end`). */
  sizedPane?: 'start' | 'end';
  minSize?: number;
  maxSize?: number;
  isCollapsed?: boolean;
  onCollapsedChange?: (isCollapsed: boolean) => void;
  /** Nom du panneau dimensionné, lu par les lecteurs d'écran (« Variables »…). */
  label: string;
  start: ReactNode;
  end: ReactNode;
}

const KEYBOARD_STEP = 16;

/** Borne une taille de panneau entre ses limites. */
export function clampPaneSize(size: number, minSize: number, maxSize: number) {
  return Math.round(Math.min(maxSize, Math.max(minSize, size)));
}

/**
 * Deux panneaux séparés par une poignée redimensionnable (souris, flèches,
 * Début/Fin) ; double-clic ou Entrée replie le panneau dimensionné.
 */
export function SplitPane({
  direction,
  size,
  onSizeChange,
  sizedPane = 'start',
  minSize = 120,
  maxSize = 800,
  isCollapsed = false,
  onCollapsedChange,
  label,
  start,
  end,
}: SplitPaneProps) {
  const dragOrigin = useRef<{ pointer: number; size: number } | null>(null);
  const isRow = direction === 'row';
  // Agrandir le panneau de fin revient à tirer la poignée vers le début.
  const growthSign = sizedPane === 'start' ? 1 : -1;

  const handlePointerDown = (event: React.PointerEvent<HTMLDivElement>) => {
    if (isCollapsed) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    dragOrigin.current = { pointer: isRow ? event.clientX : event.clientY, size };
  };

  const handlePointerMove = (event: React.PointerEvent<HTMLDivElement>) => {
    const origin = dragOrigin.current;
    if (!origin) return;
    const delta = (isRow ? event.clientX : event.clientY) - origin.pointer;
    onSizeChange(clampPaneSize(origin.size + delta * growthSign, minSize, maxSize));
  };

  const handlePointerUp = () => {
    dragOrigin.current = null;
  };

  const toggleCollapsed = () => onCollapsedChange?.(!isCollapsed);

  const handleKeyDown = (event: React.KeyboardEvent) => {
    const shrinkKey = isRow ? 'ArrowLeft' : 'ArrowUp';
    const growKey = isRow ? 'ArrowRight' : 'ArrowDown';
    const resize: Record<string, number> = {
      [shrinkKey]: size - KEYBOARD_STEP * growthSign,
      [growKey]: size + KEYBOARD_STEP * growthSign,
      Home: minSize,
      End: maxSize,
    };
    if (event.key === 'Enter') {
      event.preventDefault();
      toggleCollapsed();
    } else if (event.key in resize && !isCollapsed) {
      event.preventDefault();
      onSizeChange(clampPaneSize(resize[event.key], minSize, maxSize));
    }
  };

  const sizedStyle = { flex: `0 0 ${isCollapsed ? 0 : size}px`, overflow: 'hidden' } as const;
  const fluidStyle = { flex: '1 1 0', minWidth: 0, minHeight: 0 } as const;

  return (
    <div className={`ui-split ui-split-${direction}`}>
      <div className="ui-split-pane" style={sizedPane === 'start' ? sizedStyle : fluidStyle} hidden={sizedPane === 'start' && isCollapsed}>
        {start}
      </div>
      <div
        role="separator"
        tabIndex={0}
        aria-label={`Redimensionner : ${label}`}
        aria-orientation={isRow ? 'vertical' : 'horizontal'}
        aria-valuenow={isCollapsed ? 0 : size}
        aria-valuemin={minSize}
        aria-valuemax={maxSize}
        className="ui-split-handle"
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onDoubleClick={toggleCollapsed}
        onKeyDown={handleKeyDown}
      />
      <div className="ui-split-pane" style={sizedPane === 'end' ? sizedStyle : fluidStyle} hidden={sizedPane === 'end' && isCollapsed}>
        {end}
      </div>
    </div>
  );
}
