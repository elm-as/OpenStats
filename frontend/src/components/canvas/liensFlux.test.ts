import { describe, expect, it } from 'vitest';
import type { Edge } from '@xyflow/react';
import { completerLien } from './liensFlux';

describe('completerLien', () => {
  it('donne un identifiant différent à chaque lien de gabarit', () => {
    const gabarit = [
      { source: 'src', target: 'clean' }, { source: 'clean', target: 'classify' }, { source: 'classify', target: 'vis' },
    ] as Edge[];
    const ids = gabarit.map(completerLien).map(lien => lien.id);
    expect(new Set(ids).size).toBe(3);
    expect(ids.every(Boolean)).toBe(true);
  });

  it("garde l'identifiant et les ports déjà présents", () => {
    const lien = { id: 'e1', source: 'a', target: 'b', sourceHandle: 'df', targetHandle: 'x' } as Edge;
    expect(completerLien(lien)).toEqual(lien);
  });
});
