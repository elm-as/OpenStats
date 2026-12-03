import { useCallback, useEffect, useRef, useState, type ReactNode, type RefObject } from 'react';
import { createPortal } from 'react-dom';
import { Check } from 'lucide-react';
import { useAnchoredPosition, type Anchor, type Placement } from './useAnchoredPosition';
import { useDismiss } from './useDismiss';

export type MenuEntry =
  | {
      kind: 'item';
      id: string;
      label: string;
      onSelect: () => void;
      shortcut?: string;
      icon?: ReactNode;
      disabled?: boolean;
      checked?: boolean;
      tone?: 'default' | 'danger';
    }
  | { kind: 'separator'; id: string }
  | { kind: 'label'; id: string; label: string };

export interface MenuProps {
  isOpen: boolean;
  onClose: () => void;
  anchor: Anchor;
  entries: readonly MenuEntry[];
  ariaLabel: string;
  placement?: Placement;
  triggerRef?: RefObject<HTMLElement>;
}

type SelectableEntry = Extract<MenuEntry, { kind: 'item' }>;

function isSelectable(entry: MenuEntry): entry is SelectableEntry {
  return entry.kind === 'item' && !entry.disabled;
}

/**
 * Menu déroulant ou contextuel (WAI-ARIA `menu`) : flèches haut/bas, Début/Fin,
 * saisie de la première lettre, Entrée/Espace pour valider, Échap pour fermer.
 */
export function Menu({ isOpen, onClose, anchor, entries, ariaLabel, placement = 'bottom-start', triggerRef }: MenuProps) {
  const surfaceRef = useRef<HTMLDivElement>(null);
  const itemRefs = useRef(new Map<string, HTMLButtonElement>());
  const position = useAnchoredPosition(surfaceRef, anchor, placement, isOpen);
  useDismiss(surfaceRef, isOpen, onClose, triggerRef);

  const selectable = entries.filter(isSelectable);

  useEffect(() => {
    if (!isOpen || !position) return;
    const first = entries.find(isSelectable);
    if (first) itemRefs.current.get(first.id)?.focus();
    // Dépendances volontairement réduites : on focalise à l'ouverture (position
    // devenue connue), pas à chaque recalcul de position au défilement.
  }, [isOpen, position === null]);

  const focusAt = (index: number) => {
    if (selectable.length === 0) return;
    const wrapped = (index + selectable.length) % selectable.length;
    itemRefs.current.get(selectable[wrapped].id)?.focus();
  };

  const handleKeyDown = (event: React.KeyboardEvent) => {
    const currentIndex = selectable.findIndex(entry => itemRefs.current.get(entry.id) === document.activeElement);
    const moves: Record<string, () => void> = {
      ArrowDown: () => focusAt(currentIndex + 1),
      ArrowUp: () => focusAt(currentIndex - 1),
      Home: () => focusAt(0),
      End: () => focusAt(selectable.length - 1),
    };
    if (moves[event.key]) {
      event.preventDefault();
      moves[event.key]();
      return;
    }
    if (event.key.length === 1 && /\S/.test(event.key)) {
      const letter = event.key.toLowerCase();
      const ordered = [...selectable.slice(currentIndex + 1), ...selectable.slice(0, currentIndex + 1)];
      const match = ordered.find(entry => entry.label.toLowerCase().startsWith(letter));
      if (match) itemRefs.current.get(match.id)?.focus();
    }
  };

  const activate = (entry: SelectableEntry) => {
    onClose();
    entry.onSelect();
  };

  if (!isOpen) return null;

  return createPortal(
    <div
      ref={surfaceRef}
      role="menu"
      aria-label={ariaLabel}
      className="ui-menu"
      onKeyDown={handleKeyDown}
      style={{ top: position?.top ?? 0, left: position?.left ?? 0, visibility: position ? 'visible' : 'hidden' }}
    >
      {entries.map(entry => {
        if (entry.kind === 'separator') return <div key={entry.id} role="separator" className="ui-menu-separator" />;
        if (entry.kind === 'label') return <div key={entry.id} className="ui-menu-label">{entry.label}</div>;
        const isCheckable = entry.checked !== undefined;
        return (
          <button
            key={entry.id}
            ref={element => {
              if (element) itemRefs.current.set(entry.id, element);
              else itemRefs.current.delete(entry.id);
            }}
            type="button"
            role={isCheckable ? 'menuitemcheckbox' : 'menuitem'}
            aria-checked={isCheckable ? entry.checked : undefined}
            aria-disabled={entry.disabled || undefined}
            disabled={entry.disabled}
            tabIndex={-1}
            className={`ui-menu-item${entry.tone === 'danger' ? ' is-danger' : ''}`}
            onClick={() => activate(entry)}
          >
            <span className="ui-menu-item-icon" aria-hidden="true">
              {isCheckable ? entry.checked && <Check size={14} /> : entry.icon}
            </span>
            <span className="ui-menu-item-label">{entry.label}</span>
            {entry.shortcut && <kbd className="ui-menu-item-shortcut">{entry.shortcut}</kbd>}
          </button>
        );
      })}
    </div>,
    document.body,
  );
}

/** État d'un menu contextuel ouvert à la position du clic droit. */
export function useContextMenu() {
  const [point, setPoint] = useState<{ x: number; y: number } | null>(null);
  const openAt = useCallback((event: React.MouseEvent) => {
    event.preventDefault();
    setPoint({ x: event.clientX, y: event.clientY });
  }, []);
  const close = useCallback(() => setPoint(null), []);
  return { isOpen: point !== null, anchor: point, openAt, close };
}
