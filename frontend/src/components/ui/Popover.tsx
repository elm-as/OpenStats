import { useRef, type ReactNode, type RefObject } from 'react';
import { createPortal } from 'react-dom';
import { useAnchoredPosition, type Anchor, type Placement } from './useAnchoredPosition';
import { useDismiss } from './useDismiss';

export interface PopoverProps {
  isOpen: boolean;
  onClose: () => void;
  anchor: Anchor;
  placement?: Placement;
  /** Déclencheur à ignorer pour la fermeture au clic extérieur. */
  triggerRef?: RefObject<HTMLElement>;
  ariaLabel?: string;
  className?: string;
  children: ReactNode;
}

/** Surface flottante non modale ancrée à un élément ou à un point de l'écran. */
export function Popover({
  isOpen,
  onClose,
  anchor,
  placement = 'bottom-start',
  triggerRef,
  ariaLabel,
  className = '',
  children,
}: PopoverProps) {
  const surfaceRef = useRef<HTMLDivElement>(null);
  const position = useAnchoredPosition(surfaceRef, anchor, placement, isOpen);
  useDismiss(surfaceRef, isOpen, onClose, triggerRef);

  if (!isOpen) return null;

  return createPortal(
    <div
      ref={surfaceRef}
      role="dialog"
      aria-label={ariaLabel}
      className={`ui-popover ${className}`}
      style={{
        top: position?.top ?? 0,
        left: position?.left ?? 0,
        visibility: position ? 'visible' : 'hidden',
      }}
    >
      {children}
    </div>,
    document.body,
  );
}
