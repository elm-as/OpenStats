import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { Provider } from 'react-redux';
import { store } from '../../store';
import { setAuthToken } from '../../lib/apiBase';
import FileUpload from './FileUpload';

vi.mock('../../lib/saas', async original => ({
  ...(await original<typeof import('../../lib/saas')>()),
  SAAS_MODE: true,
}));

describe('FileUpload en ligne', () => {
  beforeEach(() => {
    setAuthToken(null);
    vi.stubGlobal('fetch', vi.fn().mockImplementation(async () =>
      new Response(JSON.stringify({ code: 'auth_required' }), {
        status: 401,
        headers: { 'Content-Type': 'application/json' },
      })));
  });

  afterEach(() => vi.unstubAllGlobals());

  it('annonce au visiteur la taille de la formule gratuite', async () => {
    render(<Provider store={store}><FileUpload onUploaded={() => {}} /></Provider>);
    expect(await screen.findByText(/Jusqu’à 5 Mo \(formule Découverte\)/)).toBeTruthy();
  });
});
