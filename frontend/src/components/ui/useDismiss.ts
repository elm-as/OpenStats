import { useEffect, type RefObject } from 'react';

/**
 * Ferme une surface flottante sur Échap ou sur un clic hors d'elle (et hors de
 * son déclencheur, sinon le clic d'ouverture la refermerait aussitôt).
 */
export function useDismiss(
  surfaceRef: RefObject<HTMLElement>,
  isOpen: boolean,
  onDismiss: () => void,
  triggerRef?: RefObject<HTMLElement>,
) {
  useEffect(() => {
    if (!isOpen) return undefined;

    const handlePointerDown = (event: PointerEvent) => {
      const target = event.target as Node;
      if (surfaceRef.current?.contains(target)) return;
      if (triggerRef?.current?.contains(target)) return;
      onDismiss();
    };
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key !== 'Escape') return;
      event.stopPropagation();
      onDismiss();
    };

    document.addEventListener('pointerdown', handlePointerDown, true);
    document.addEventListener('keydown', handleKeyDown, true);
    return () => {
      document.removeEventListener('pointerdown', handlePointerDown, true);
      document.removeEventListener('keydown', handleKeyDown, true);
    };
  }, [surfaceRef, triggerRef, isOpen, onDismiss]);
}
