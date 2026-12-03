import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import WorkflowStepper, { resolveActiveWorkflowStep } from './WorkflowStepper';
import DesktopRibbon from './DesktopRibbon';

describe('WorkflowStepper', () => {
  it('resolves workflow steps accurately across primary and auxiliary routes', () => {
    expect(resolveActiveWorkflowStep('/', '')).toBe(0);
    expect(resolveActiveWorkflowStep('/workflow/ds1/profile', '')).toBe(1);
    expect(resolveActiveWorkflowStep('/analyzer', '?tab=prep')).toBe(1);
    expect(resolveActiveWorkflowStep('/analyzer', '?foo=1&notab=prep')).toBe(3);
    expect(resolveActiveWorkflowStep('/analyzer', '?tab=preparation')).toBe(3);
    expect(resolveActiveWorkflowStep('/explorer', '')).toBe(2);
    expect(resolveActiveWorkflowStep('/analyzer', '')).toBe(3);
    expect(resolveActiveWorkflowStep('/canvas', '')).toBe(3);
    expect(resolveActiveWorkflowStep('/docs', '')).toBe(-1);
    expect(resolveActiveWorkflowStep('/settings', '')).toBe(-1);
    expect(resolveActiveWorkflowStep('/marketplace', '')).toBe(-1);
  });

  it('renders all 4 analytical stages with active step and dataset-aware links', () => {
    render(
      <MemoryRouter initialEntries={['/explorer?dataset=ds_01']}>
        <WorkflowStepper
          activeDatasetId="ds_01"
          buildHref={path => `${path}?dataset=ds_01`}
        />
      </MemoryRouter>,
    );

    const explorerLink = screen.getByRole('link', { name: 'Explorer' });
    expect(explorerLink).toHaveAttribute('aria-current', 'step');
    expect(screen.getByRole('link', { name: 'Nettoyage' })).toHaveAttribute(
      'href',
      '/workflow/ds_01/profile?dataset=ds_01',
    );
    expect(screen.getByRole('link', { name: 'Données' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Modéliser' })).toBeInTheDocument();
  });

  it('aligns DesktopRibbon active tab with exact URLSearchParams tab parsing', () => {
    const first = render(
      <MemoryRouter initialEntries={['/analyzer?tab=prep']}>
        <DesktopRibbon activeDatasetId={null} buildHref={p => p} />
      </MemoryRouter>,
    );
    expect(screen.getByRole('link', { name: /Typage & Nettoyage/ })).toHaveAttribute('aria-current', 'page');
    expect(screen.getByRole('link', { name: /Tests, Séries & Modèles/ })).not.toHaveAttribute('aria-current', 'page');
    first.unmount();

    render(
      <MemoryRouter initialEntries={['/analyzer?foo=1&notab=prep']}>
        <DesktopRibbon activeDatasetId={null} buildHref={p => p} />
      </MemoryRouter>,
    );
    expect(screen.getByRole('link', { name: /Méthodologie/ })).toHaveAttribute('aria-current', 'page');
    expect(screen.getByRole('link', { name: /Tests, Séries & Modèles/ })).not.toHaveAttribute('aria-current', 'page');
    expect(screen.getByRole('link', { name: /Typage & Nettoyage/ })).not.toHaveAttribute('aria-current', 'page');
  });
});
