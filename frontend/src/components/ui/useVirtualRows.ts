import { useCallback, useLayoutEffect, useState, type RefObject } from 'react';

export interface VirtualWindow {
  /** Premier indice de ligne rendu (inclus). */
  startIndex: number;
  /** Dernier indice de ligne rendu (exclu). */
  endIndex: number;
  /** Décalage vertical en px de la première ligne rendue. */
  offsetTop: number;
  totalHeight: number;
}

/**
 * Calcule la fenêtre de lignes à rendre pour une liste de hauteur fixe.
 * `overscan` lignes supplémentaires de part et d'autre évitent le blanc au défilement.
 */
export function computeVirtualWindow(
  rowCount: number,
  rowHeight: number,
  scrollTop: number,
  viewportHeight: number,
  overscan = 8,
): VirtualWindow {
  const firstVisible = Math.floor(scrollTop / rowHeight);
  const visibleCount = Math.ceil(viewportHeight / rowHeight);
  const startIndex = Math.max(0, firstVisible - overscan);
  const endIndex = Math.min(rowCount, firstVisible + visibleCount + overscan);
  return { startIndex, endIndex, offsetTop: startIndex * rowHeight, totalHeight: rowCount * rowHeight };
}

/** Suit le défilement et la hauteur de `scrollRef` pour fenêtrer `rowCount` lignes. */
export function useVirtualRows(scrollRef: RefObject<HTMLElement>, rowCount: number, rowHeight: number) {
  const [viewport, setViewport] = useState({ scrollTop: 0, height: 0 });

  const measure = useCallback(() => {
    const element = scrollRef.current;
    if (element) setViewport({ scrollTop: element.scrollTop, height: element.clientHeight });
  }, [scrollRef]);

  useLayoutEffect(() => {
    const element = scrollRef.current;
    if (!element) return undefined;
    measure();
    element.addEventListener('scroll', measure, { passive: true });
    const observer = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(measure);
    observer?.observe(element);
    return () => {
      element.removeEventListener('scroll', measure);
      observer?.disconnect();
    };
  }, [scrollRef, measure]);

  // jsdom ne mesure rien (hauteur 0) : on rend alors un premier écran raisonnable.
  const height = viewport.height || rowHeight * 40;
  return computeVirtualWindow(rowCount, rowHeight, viewport.scrollTop, height);
}
