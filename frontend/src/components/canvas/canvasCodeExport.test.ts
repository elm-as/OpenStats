import { describe, expect, it } from 'vitest';
import { amontDuBloc, jeuDuFlux, resultatsPourScript } from './canvasCodeExport';

describe('Script du Flux', () => {
  it('envoie le modèle retenu, pas les prévisions ni les blocs en échec', () => {
    const envoi = resultatsPourScript({
      m: { status: 'success', result: { task_type: 'regression', ranking: [{ model_key: 'ridge' }, { model_key: 'svr' }], predictions: [1, 2] } },
      x: { status: 'error', result: { k: 3 } },
      v: { status: 'success', result: [{ vif: 1 }] },
    });
    expect(envoi).toEqual({ m: { status: 'success', result: { task_type: 'regression', ranking: [{ model_key: 'ridge' }] } } });
    expect(resultatsPourScript(null)).toBeUndefined();
  });

  it("garde le bloc et son amont, sans les autres branches", () => {
    const nodes = ['s', 'c', 'm', 'autre'].map(id => ({ id }));
    const edges = [['s', 'c'], ['c', 'm'], ['s', 'autre']].map(([source, target]) => ({ source, target }));
    expect(amontDuBloc('m', nodes, edges).nodes.map(n => n.id)).toEqual(['s', 'c', 'm']);
    expect(amontDuBloc('m', nodes, edges).edges).toHaveLength(2);
  });

  it("identifie le jeu importé, pas une adresse web", () => {
    expect(jeuDuFlux([{ id: 's', type: 'dataset', data: { file: 'abc', fileName: 'v.csv' } }]))
      .toEqual({ dataset_name: 'v.csv', dataset_id: 'abc' });
    expect(jeuDuFlux([{ id: 's', type: 'dataset', data: { file: 'http://x', importMode: 'url' } }]).dataset_id).toBeUndefined();
  });
});
