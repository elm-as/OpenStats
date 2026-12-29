import { afterEach, describe, expect, it, vi } from 'vitest';
import { retourAccueil } from './accueil';

function simulerAdresse(protocol: string) {
  const adresse = { protocol, hash: '#/flow', reload: vi.fn(), assign: vi.fn() };
  vi.stubGlobal('window', { location: adresse });
  return adresse;
}

describe('retourAccueil', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('reste dans la page de la version bureau', () => {
    const adresse = simulerAdresse('file:');
    retourAccueil();
    expect(adresse.hash).toBe('#/');
    expect(adresse.reload).toHaveBeenCalledOnce();
    expect(adresse.assign).not.toHaveBeenCalled();
  });

  it('va à la racine du site en ligne', () => {
    const adresse = simulerAdresse('https:');
    retourAccueil();
    expect(adresse.assign).toHaveBeenCalledWith('/');
  });
});
