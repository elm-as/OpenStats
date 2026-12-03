import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { useState } from 'react';
import { Dialog, Menu, type MenuEntry } from './index';
import { computeAnchoredPosition } from './useAnchoredPosition';

describe('Dialog', () => {
  it('est un dialogue modal étiqueté, focalisé, et se ferme sur Échap', () => {
    const onClose = vi.fn();
    render(
      <Dialog isOpen onClose={onClose} title="Régression linéaire" description="Choisir les variables">
        <input aria-label="Dépendante" data-autofocus />
      </Dialog>,
    );
    const dialog = screen.getByRole('dialog', { name: 'Régression linéaire' });
    expect(dialog).toHaveAttribute('aria-modal', 'true');
    expect(dialog).toHaveAccessibleDescription('Choisir les variables');
    expect(screen.getByLabelText('Dépendante')).toHaveFocus();

    fireEvent.keyDown(dialog, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('rend le focus au déclencheur à la fermeture', () => {
    function Harness() {
      const [isOpen, setIsOpen] = useState(false);
      return (
        <>
          <button onClick={() => setIsOpen(true)}>Ouvrir</button>
          <Dialog isOpen={isOpen} onClose={() => setIsOpen(false)} title="Options" />
        </>
      );
    }
    render(<Harness />);
    const trigger = screen.getByRole('button', { name: 'Ouvrir' });
    trigger.focus();
    fireEvent.click(trigger);
    fireEvent.click(screen.getByRole('button', { name: 'Fermer' }));
    expect(trigger).toHaveFocus();
  });
});

describe('Menu', () => {
  const buildEntries = (onSelect: (id: string) => void): MenuEntry[] => [
    { kind: 'item', id: 'open', label: 'Ouvrir…', shortcut: 'Ctrl O', onSelect: () => onSelect('open') },
    { kind: 'item', id: 'save', label: 'Enregistrer', onSelect: () => onSelect('save'), disabled: true },
    { kind: 'separator', id: 'sep' },
    { kind: 'item', id: 'export', label: 'Exporter', onSelect: () => onSelect('export') },
  ];

  it('parcourt les éléments actifs aux flèches et valide avec Entrée', () => {
    const onSelect = vi.fn();
    const onClose = vi.fn();
    const anchor = document.createElement('button');
    document.body.appendChild(anchor);
    render(<Menu isOpen onClose={onClose} anchor={anchor} entries={buildEntries(onSelect)} ariaLabel="Fichier" />);

    const open = screen.getByRole('menuitem', { name: /Ouvrir/ });
    expect(open).toHaveFocus();

    fireEvent.keyDown(open, { key: 'ArrowDown' });
    const exportItem = screen.getByRole('menuitem', { name: 'Exporter' });
    expect(exportItem).toHaveFocus();

    fireEvent.click(exportItem);
    expect(onClose).toHaveBeenCalled();
    expect(onSelect).toHaveBeenCalledWith('export');
  });

  it('se ferme sur Échap', () => {
    const onClose = vi.fn();
    render(<Menu isOpen onClose={onClose} anchor={{ x: 10, y: 10 }} entries={buildEntries(vi.fn())} ariaLabel="Contexte" />);
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalled();
  });
});

describe('computeAnchoredPosition', () => {
  const viewport = { width: 1000, height: 800 };

  it('place sous l’ancre et retourne au-dessus quand la fenêtre déborde', () => {
    const below = computeAnchoredPosition({ x: 100, y: 100 }, { width: 200, height: 150 }, 'bottom-start', viewport);
    expect(below).toEqual({ top: 104, left: 100 });

    const flipped = computeAnchoredPosition({ x: 100, y: 750 }, { width: 200, height: 150 }, 'bottom-start', viewport);
    expect(flipped.top).toBe(750 - 150 - 4);
  });

  it('reste dans la fenêtre horizontalement', () => {
    const pos = computeAnchoredPosition({ x: 980, y: 100 }, { width: 200, height: 100 }, 'bottom-start', viewport);
    expect(pos.left).toBe(1000 - 200 - 6);
  });
});
