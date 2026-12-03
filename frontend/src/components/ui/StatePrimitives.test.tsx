import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import {
  SegmentedControl,
  StatusDot,
  SuccessState,
  ErrorState,
  EmptyState,
  Badge,
  StatusBadge,
} from './index';

describe('M1 UI state and control primitives', () => {
  it('toggles SegmentedControl options and updates aria-pressed', () => {
    const onChange = vi.fn();
    render(
      <SegmentedControl
        value="compact"
        onChange={onChange}
        ariaLabel="Densité"
        options={[
          { value: 'compact', label: '32 px' },
          { value: 'comfortable', label: '38 px' },
        ]}
      />,
    );

    const compactBtn = screen.getByRole('button', { name: '32 px' });
    const comfortableBtn = screen.getByRole('button', { name: '38 px' });

    expect(compactBtn).toHaveAttribute('aria-pressed', 'true');
    expect(comfortableBtn).toHaveAttribute('aria-pressed', 'false');

    fireEvent.click(comfortableBtn);
    expect(onChange).toHaveBeenCalledWith('comfortable');
  });

  it('renders SuccessState, ErrorState (with retry & error extraction), and EmptyState', () => {
    const onRetry = vi.fn();
    render(
      <div>
        <SuccessState title="Catalogue prêt" description="Import terminé." />
        <ErrorState
          title="Erreur réseau"
          error={{ data: { detail: 'Serveur arrêté' } }}
          onRetry={onRetry}
        />
        <EmptyState title="Aucune donnée" description="Importez un CSV." />
      </div>,
    );

    expect(screen.getByRole('status')).toHaveTextContent('Catalogue prêt');
    const alert = screen.getByRole('alert');
    expect(alert).toHaveTextContent('Erreur réseau');
    expect(alert).toHaveTextContent('Serveur arrêté');

    fireEvent.click(screen.getByRole('button', { name: 'Réessayer' }));
    expect(onRetry).toHaveBeenCalledTimes(1);
    expect(screen.getByText('Aucune donnée')).toBeInTheDocument();
  });

  it('renders StatusDot, Badge, and StatusBadge without throwing', () => {
    render(
      <div>
        <StatusDot tone="success" label="Opérationnel" />
        <Badge variant="info" dot>AIC</Badge>
        <StatusBadge status="running" />
      </div>,
    );

    expect(screen.getByText('Opérationnel')).toBeInTheDocument();
    expect(screen.getByText('AIC')).toBeInTheDocument();
    expect(screen.getByText('En cours')).toBeInTheDocument();
  });
});
