import { useState } from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { RoleSlot } from './RolePicker';

function Banc({ multiple }: { multiple: boolean }) {
  const [choix, setChoix] = useState<string[]>([]);
  return <RoleSlot label="Séries" options={['ventes', 'trafic', 'prix']} selected={choix} multiple={multiple} onChange={setChoix} />;
}

describe('RoleSlot', () => {
  it('garde la liste ouverte tant qu’on ajoute des variables', () => {
    render(<Banc multiple />);
    fireEvent.click(screen.getByRole('button', { name: 'ventes' }));
    fireEvent.click(screen.getByRole('button', { name: 'trafic' }));
    expect(screen.getByRole('button', { name: 'Retirer ventes' })).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Retirer trafic' })).toBeTruthy();
  });

  it('se replie dès qu’une variable unique est choisie', () => {
    render(<Banc multiple={false} />);
    fireEvent.click(screen.getByRole('button', { name: 'ventes' }));
    expect(screen.queryByRole('button', { name: 'trafic' })).toBeNull();
  });
});
