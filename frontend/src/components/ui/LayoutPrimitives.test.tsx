import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { Checkbox, Field, Input, SplitPane, Toolbar, VirtualTable } from './index';
import { clampPaneSize } from './SplitPane';
import { computeVirtualWindow } from './useVirtualRows';

describe('SplitPane', () => {
  const renderPane = (props: Partial<React.ComponentProps<typeof SplitPane>> = {}) => {
    const onSizeChange = vi.fn();
    const onCollapsedChange = vi.fn();
    render(
      <SplitPane
        direction="row"
        size={260}
        minSize={180}
        maxSize={400}
        onSizeChange={onSizeChange}
        onCollapsedChange={onCollapsedChange}
        label="Variables"
        start={<div>gauche</div>}
        end={<div>centre</div>}
        {...props}
      />,
    );
    return { onSizeChange, onCollapsedChange, handle: screen.getByRole('separator', { name: /Variables/ }) };
  };

  it('redimensionne au clavier dans les bornes', () => {
    const { onSizeChange, handle } = renderPane();
    expect(handle).toHaveAttribute('aria-valuenow', '260');
    fireEvent.keyDown(handle, { key: 'ArrowRight' });
    expect(onSizeChange).toHaveBeenLastCalledWith(276);
    fireEvent.keyDown(handle, { key: 'Home' });
    expect(onSizeChange).toHaveBeenLastCalledWith(180);
  });

  it('inverse le sens pour un panneau de fin et replie sur Entrée', () => {
    const { onSizeChange, onCollapsedChange, handle } = renderPane({ sizedPane: 'end' });
    fireEvent.keyDown(handle, { key: 'ArrowRight' });
    expect(onSizeChange).toHaveBeenLastCalledWith(244);
    fireEvent.keyDown(handle, { key: 'Enter' });
    expect(onCollapsedChange).toHaveBeenCalledWith(true);
  });

  it('borne les tailles', () => {
    expect(clampPaneSize(50, 100, 300)).toBe(100);
    expect(clampPaneSize(500, 100, 300)).toBe(300);
  });
});

describe('VirtualTable', () => {
  const rows = Array.from({ length: 5000 }, (_, i) => ({ id: i, revenu: 1000 + i }));

  it('ne rend qu’une fenêtre de lignes', () => {
    render(
      <VirtualTable
        rows={rows}
        ariaLabel="Données"
        getRowKey={row => String(row.id)}
        showRowNumbers
        columns={[{ id: 'revenu', header: 'revenu', isNumeric: true, renderCell: row => row.revenu }]}
      />,
    );
    const grid = screen.getByRole('grid', { name: 'Données' });
    expect(grid).toHaveAttribute('aria-rowcount', '5001');
    expect(screen.getAllByRole('row').length).toBeLessThan(80);
  });

  it('calcule la fenêtre avec débordement', () => {
    expect(computeVirtualWindow(1000, 30, 3000, 600, 5)).toEqual({
      startIndex: 95,
      endIndex: 125,
      offsetTop: 2850,
      totalHeight: 30000,
    });
  });
});

describe('Contrôles de formulaire', () => {
  it('relie libellé, aide et erreur au contrôle', () => {
    render(
      <Field label="Seuil α" hint="Entre 0 et 1" error="Valeur hors bornes">
        {ids => <Input numeric {...ids} defaultValue="1,5" />}
      </Field>,
    );
    const input = screen.getByLabelText('Seuil α');
    expect(input).toHaveAttribute('aria-invalid', 'true');
    expect(input).toHaveAccessibleDescription('Valeur hors bornes');
  });

  it('expose l’état mixte de la case à cocher', () => {
    const onChange = vi.fn();
    render(<Checkbox checked={false} indeterminate onChange={onChange} label="Toutes les variables" />);
    const box = screen.getByRole('checkbox', { name: 'Toutes les variables' }) as HTMLInputElement;
    expect(box.indeterminate).toBe(true);
    fireEvent.click(box);
    expect(onChange).toHaveBeenCalledWith(true);
  });

  it('déplace le focus de la barre d’outils aux flèches', () => {
    render(
      <Toolbar ariaLabel="Actions">
        <button>Exécuter</button>
        <button>Coller</button>
      </Toolbar>,
    );
    const run = screen.getByRole('button', { name: 'Exécuter' });
    run.focus();
    fireEvent.keyDown(run, { key: 'ArrowRight' });
    expect(screen.getByRole('button', { name: 'Coller' })).toHaveFocus();
    fireEvent.keyDown(document.activeElement as Element, { key: 'ArrowRight' });
    expect(run).toHaveFocus();
  });
});
