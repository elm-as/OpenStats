import { useId, useRef, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { X } from 'lucide-react';
import { useFocusTrap } from './useFocusTrap';

export interface DialogProps {
  isOpen: boolean;
  onClose: () => void;
  title: ReactNode;
  description?: ReactNode;
  /** Largeur en px ; par défaut le token `--ui-dialog-w`. */
  width?: number;
  /** Faux pour les dialogues dont la fermeture doit passer par un bouton explicite. */
  closeOnBackdrop?: boolean;
  footer?: ReactNode;
  children?: ReactNode;
}

/**
 * Dialogue modal accessible : rendu en portail, focus piégé puis restitué,
 * fermeture sur Échap et (optionnellement) clic sur le fond.
 */
export function Dialog({
  isOpen,
  onClose,
  title,
  description,
  width,
  closeOnBackdrop = true,
  footer,
  children,
}: DialogProps) {
  const surfaceRef = useRef<HTMLDivElement>(null);
  const titleId = useId();
  const descriptionId = useId();
  useFocusTrap(surfaceRef, isOpen);

  if (!isOpen) return null;

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if (event.key !== 'Escape') return;
    event.stopPropagation();
    onClose();
  };

  return createPortal(
    <div
      className="ui-dialog-backdrop"
      onMouseDown={event => {
        if (closeOnBackdrop && event.target === event.currentTarget) onClose();
      }}
    >
      <div
        ref={surfaceRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        aria-describedby={description ? descriptionId : undefined}
        tabIndex={-1}
        className="ui-dialog"
        style={width ? { width } : undefined}
        onKeyDown={handleKeyDown}
      >
        <header className="ui-dialog-header">
          <div className="min-w-0">
            <h2 id={titleId} className="ui-dialog-title">{title}</h2>
            {description && <p id={descriptionId} className="ui-dialog-description">{description}</p>}
          </div>
          <button type="button" className="ui-icon-btn" aria-label="Fermer" onClick={onClose}>
            <X size={16} aria-hidden="true" />
          </button>
        </header>
        <div className="ui-dialog-body ui-scroll">{children}</div>
        {footer && <footer className="ui-dialog-footer">{footer}</footer>}
      </div>
    </div>,
    document.body,
  );
}
