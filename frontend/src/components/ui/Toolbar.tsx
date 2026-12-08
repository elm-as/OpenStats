import { useRef, type ReactNode } from 'react';
import { listFocusableElements } from './useFocusTrap';

export interface ToolbarProps {
  ariaLabel: string;
  children: ReactNode;
  className?: string;
}

/**
 * Barre d'outils WAI-ARIA : un seul arrêt de tabulation, les flèches
 * gauche/droite (et Début/Fin) parcourent les boutons qu'elle contient.
 */
export function Toolbar({ ariaLabel, children, className = '' }: ToolbarProps) {
  const toolbarRef = useRef<HTMLDivElement>(null);

  const handleKeyDown = (event: React.KeyboardEvent) => {
    const toolbar = toolbarRef.current;
    if (!toolbar || !['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    const items = listFocusableElements(toolbar);
    if (items.length === 0) return;
    event.preventDefault();
    const current = items.indexOf(document.activeElement as HTMLElement);
    const targetIndex = {
      ArrowLeft: (current - 1 + items.length) % items.length,
      ArrowRight: (current + 1) % items.length,
      Home: 0,
      End: items.length - 1,
    }[event.key as 'ArrowLeft' | 'ArrowRight' | 'Home' | 'End'];
    items[targetIndex].focus();
  };

  return (
    <div ref={toolbarRef} role="toolbar" aria-label={ariaLabel} className={`ui-toolbar ${className}`} onKeyDown={handleKeyDown}>
      {children}
    </div>
  );
}

export function ToolbarSeparator() {
  return <span role="separator" aria-orientation="vertical" className="ui-toolbar-separator" />;
}
