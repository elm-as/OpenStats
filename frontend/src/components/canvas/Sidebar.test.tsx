import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import Sidebar from './Sidebar';

describe('Palette de Flux', () => {
  it('ajoute un bloc sans le glisser, au doigt comme au clavier', () => {
    const onAdd = vi.fn();
    render(<Sidebar onAdd={onAdd} />);
    const bloc = screen.getByRole('button', { name: 'Source de données' });
    fireEvent.click(bloc);
    fireEvent.keyDown(bloc, { key: 'Enter' });
    expect(onAdd.mock.calls).toEqual([['dataset'], ['dataset']]);
  });

  it('se ferme sur demande quand elle recouvre le plan', () => {
    const onClose = vi.fn();
    render(<Sidebar onAdd={() => {}} isOpen onClose={onClose} />);
    fireEvent.click(screen.getByRole('button', { name: 'Fermer' }));
    expect(onClose).toHaveBeenCalledOnce();
  });
});
