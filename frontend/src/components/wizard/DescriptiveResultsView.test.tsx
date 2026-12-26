import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import type { DescriptiveStats } from '../../types';
import { DescriptiveResults } from './DescriptiveResultsView';

vi.mock('../viz/PlotlyBase', () => ({ PlotlyChart: () => null, DEFAULT_CONFIG: {} }));

const stats = (null_rate: number) =>
  ({ note: { type: 'numeric', mean: 12, median: 12, std: 2, skewness: 0, kurtosis: 0, null_rate } }) as unknown as DescriptiveStats;

describe('Descriptives numériques', () => {
  it('ne montre pas un graphique vide quand aucune valeur ne manque', () => {
    render(<DescriptiveResults stats={stats(0)} type="descriptive_numeric" />);
    expect(screen.getByText('aucune valeur manquante')).toBeTruthy();
    expect(screen.queryByText('Taux de nullité')).toBeNull();
  });

  it('montre le graphique dès qu’il manque des valeurs', () => {
    render(<DescriptiveResults stats={stats(0.2)} type="descriptive_numeric" />);
    expect(screen.getByText('Taux de nullité')).toBeTruthy();
  });
});
