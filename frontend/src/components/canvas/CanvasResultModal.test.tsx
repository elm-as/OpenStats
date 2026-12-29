import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import CanvasResultModal from './CanvasResultModal';

vi.mock('./CodeViewerModal', () => ({ default: () => null }));

const JOURNAL = {
  column: 'revenu', new_column: 'revenu_log', transform: 'log', label: 'Logarithme', meta: {},
  before: { mean: 10 }, after: { mean: 1 }, success: true,
};

function ouvrir(props: Partial<React.ComponentProps<typeof CanvasResultModal>>) {
  return render(
    <CanvasResultModal isOpen onClose={() => {}} nodeTitle="Bloc" nodeType="transform" resultData={null} {...props} />,
  );
}

describe('Résultats du Flux', () => {
  afterEach(cleanup);

  it('écrit chaque transformation en une phrase, réussie ou non', () => {
    ouvrir({
      resultData: {
        logs: [JOURNAL, { column: 'age', transform: 'log', success: false, error: 'valeurs négatives' }],
        shape: { rows: 5, columns: 3 },
      },
    });
    expect(screen.getByText('revenu : Logarithme (revenu_log)')).toBeTruthy();
    expect(screen.getByText('age : log, échec (valeurs négatives)')).toBeTruthy();
  });

  it('déplie les coefficients de chaque quantile', () => {
    const { container } = ouvrir({
      nodeType: 'quantileRegression',
      resultData: { par_quantile: [{ quantile: 0.25, coefficients: [{ variable: 'age', coefficient: 1.5 }] }] },
    });
    expect(container.textContent).not.toContain('[object Object]');
    expect(screen.getByText('age')).toBeTruthy();
    expect(screen.getByText('0.25')).toBeTruthy();
  });

  it("isole un résultat impossible à afficher : l'autre bloc reste lisible", () => {
    const silence = vi.spyOn(console, 'error').mockImplementation(() => {});
    ouvrir({
      nodeType: 'global',
      nodes: [{ id: 'a', type: 'computeVariable' }, { id: 'b', type: 'transform' }],
      pipelineResults: {
        a: { status: 'success', result: { column: { objet: 'inattendu' }, message: { objet: 'inattendu' } } },
        b: { status: 'success', result: { logs: [JOURNAL] } },
      },
    });
    expect(screen.getByRole('alert').textContent).toContain('ne peut pas être affiché');
    expect(screen.getByText('revenu : Logarithme (revenu_log)')).toBeTruthy();
    silence.mockRestore();
  });
});
