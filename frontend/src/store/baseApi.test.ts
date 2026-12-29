import { configureStore } from '@reduxjs/toolkit';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { baseApi } from './baseApi';
import './api';

const magasin = () => configureStore({ reducer: { [baseApi.reducerPath]: baseApi.reducer }, middleware: d => d().concat(baseApi.middleware) });
const entrainer = () => (baseApi.endpoints as any).trainModels.initiate({ id: 'x', target_column: 'prix' });

afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

describe('Requêtes vers le moteur', () => {
  it('laisse un entraînement dépasser deux minutes', async () => {
    vi.useFakeTimers();
    vi.stubGlobal('fetch', vi.fn((r: Request) => new Promise((resolve, reject) => {
      r.signal.addEventListener('abort', () => reject(r.signal.reason));
      setTimeout(() => resolve(new Response('{"ranking":[]}', { headers: { 'Content-Type': 'application/json' } })), 300_000);
    })));
    const attente = magasin().dispatch(entrainer());
    await vi.advanceTimersByTimeAsync(301_000);
    expect((await attente).data).toEqual({ ranking: [] });
  });
});
