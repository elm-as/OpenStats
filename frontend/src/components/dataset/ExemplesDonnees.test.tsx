import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { Provider } from 'react-redux';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { store } from '../../store';
import { ToastProvider } from '../ui';
import AppShell from '../shell/AppShell';
import ExemplesDonnees from './ExemplesDonnees';

const EXEMPLE = {
  id: 'ex000001',
  name: "Exemple : clients d'une banque",
  shape: { rows: 2400, columns: 22 },
};

describe('ExemplesDonnees', () => {
  beforeEach(() => {
    let cree = false;
    vi.stubGlobal(
      'fetch',
      vi.fn().mockImplementation(async (input: RequestInfo | URL) => {
        const url = input instanceof Request ? input.url : String(input);
        let body: object = { status: 'ok', version: '1.0.0', bibliotheques_absentes: [] };
        if (url.includes('/exemples/clients')) {
          cree = true;
          body = { dataset_id: EXEMPLE.id };
        } else if (url.includes('/datasets')) {
          body = { datasets: cree ? [EXEMPLE] : [] };
        }
        return new Response(JSON.stringify(body), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        });
      }),
    );
  });

  afterEach(() => vi.unstubAllGlobals());

  it("rend l'exemple actif sans recharger la page", async () => {
    render(
      <Provider store={store}>
        <ToastProvider>
          <MemoryRouter initialEntries={['/']}>
            <Routes>
              <Route element={<AppShell />}>
                <Route path="/" element={<ExemplesDonnees />} />
                <Route path="/data/dictionnaire" element={<p>dictionnaire</p>} />
              </Route>
            </Routes>
          </MemoryRouter>
        </ToastProvider>
      </Provider>,
    );
    expect(await screen.findByText('Aucun jeu de données')).toBeTruthy();

    fireEvent.click(screen.getByText('Clients d’une banque'));

    expect(await screen.findByText('dictionnaire')).toBeTruthy();
    expect((await screen.findAllByText(EXEMPLE.name)).length).toBeGreaterThan(0);
    expect(screen.queryByText('Aucun jeu de données')).toBeNull();
  });
});
