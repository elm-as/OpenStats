import { useLayoutEffect, useState, type RefObject } from 'react';

export type Placement = 'bottom-start' | 'bottom-end' | 'top-start' | 'right-start';

/** Point d'ancrage : un élément (menu déroulant) ou une position écran (menu contextuel). */
export type Anchor = HTMLElement | { x: number; y: number } | null;

export interface AnchoredPosition {
  top: number;
  left: number;
}

const VIEWPORT_MARGIN = 6;
const ANCHOR_GAP = 4;

function readAnchorRect(anchor: Exclude<Anchor, null>) {
  if (anchor instanceof HTMLElement) return anchor.getBoundingClientRect();
  return { top: anchor.y, bottom: anchor.y, left: anchor.x, right: anchor.x, width: 0, height: 0 };
}

/**
 * Calcule la position fixe d'une surface flottante contre son ancre, en la
 * retournant (haut/bas, gauche/droite) quand elle déborderait de la fenêtre.
 */
export function computeAnchoredPosition(
  anchor: Exclude<Anchor, null>,
  floating: { width: number; height: number },
  placement: Placement,
  viewport = { width: window.innerWidth, height: window.innerHeight },
): AnchoredPosition {
  const rect = readAnchorRect(anchor);
  let top: number;
  let left: number;

  if (placement === 'right-start') {
    left = rect.right + ANCHOR_GAP;
    top = rect.top;
    if (left + floating.width > viewport.width - VIEWPORT_MARGIN) left = rect.left - floating.width - ANCHOR_GAP;
  } else {
    const wantsTop = placement.startsWith('top');
    top = wantsTop ? rect.top - floating.height - ANCHOR_GAP : rect.bottom + ANCHOR_GAP;
    const overflowsBottom = top + floating.height > viewport.height - VIEWPORT_MARGIN;
    const overflowsTop = top < VIEWPORT_MARGIN;
    if (!wantsTop && overflowsBottom) top = rect.top - floating.height - ANCHOR_GAP;
    if (wantsTop && overflowsTop) top = rect.bottom + ANCHOR_GAP;
    left = placement.endsWith('end') ? rect.right - floating.width : rect.left;
  }

  const maxLeft = viewport.width - floating.width - VIEWPORT_MARGIN;
  const maxTop = viewport.height - floating.height - VIEWPORT_MARGIN;
  return {
    top: Math.max(VIEWPORT_MARGIN, Math.min(top, maxTop)),
    left: Math.max(VIEWPORT_MARGIN, Math.min(left, maxLeft)),
  };
}

/** Repositionne `floatingRef` contre `anchor` à l'ouverture et au redimensionnement. */
export function useAnchoredPosition(
  floatingRef: RefObject<HTMLElement>,
  anchor: Anchor,
  placement: Placement,
  isOpen: boolean,
): AnchoredPosition | null {
  const [position, setPosition] = useState<AnchoredPosition | null>(null);

  useLayoutEffect(() => {
    const floating = floatingRef.current;
    if (!isOpen || !anchor || !floating) {
      setPosition(null);
      return undefined;
    }
    const update = () => {
      const { width, height } = floating.getBoundingClientRect();
      setPosition(computeAnchoredPosition(anchor, { width, height }, placement));
    };
    update();
    window.addEventListener('resize', update);
    window.addEventListener('scroll', update, true);
    return () => {
      window.removeEventListener('resize', update);
      window.removeEventListener('scroll', update, true);
    };
  }, [floatingRef, anchor, placement, isOpen]);

  return position;
}
