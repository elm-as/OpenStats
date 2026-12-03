import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { Provider } from 'react-redux';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { store } from '../store';
import { ToastProvider } from '../components/ui';
import AppShell from '../components/shell/AppShell';
import SettingsPage from './SettingsPage';

function renderShellWithSettings() {
  return render(
    <Provider store={store}>
      <ToastProvider>
        <MemoryRouter initialEntries={['/settings']}>
          <Routes>
            <Route element={<AppShell />}>
              <Route path="/settings" element={<SettingsPage />} />
            </Route>
          </Routes>
        </MemoryRouter>
      </ToastProvider>
    </Provider>,
  );
}

describe('AppShell & SettingsPage preference synchronization', () => {
  beforeEach(() => {
    localStorage.setItem('theme', 'dark');
    localStorage.setItem('density', 'compact');
    document.documentElement.dataset.theme = 'dark';
    document.documentElement.dataset.density = 'compact';
    vi.stubGlobal(
      'fetch',
      vi.fn().mockImplementation(async (input: RequestInfo | URL) => {
        const url = String(input);
        const body = url.includes('/health')
          ? { status: 'ok', version: '1.0.0', bibliotheques_absentes: [] }
          : { datasets: [] };
        return new Response(JSON.stringify(body), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        });
      }),
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    localStorage.clear();
    delete document.documentElement.dataset.theme;
    delete document.documentElement.dataset.density;
  });

  it('updates SettingsPage SegmentedControl aria-pressed on Ctrl+Shift+T and Ctrl+Shift+D', async () => {
    renderShellWithSettings();

    const darkButton = screen.getByRole('button', { name: 'Sombre graphite' });
    const lightButton = screen.getByRole('button', { name: 'Clair papier' });
    const compactButton = screen.getByRole('button', { name: 'Compacte · 32 px' });
    const comfortableButton = screen.getByRole('button', { name: 'Confortable · 38 px' });

    expect(darkButton).toHaveAttribute('aria-pressed', 'true');
    expect(lightButton).toHaveAttribute('aria-pressed', 'false');
    expect(compactButton).toHaveAttribute('aria-pressed', 'true');
    expect(comfortableButton).toHaveAttribute('aria-pressed', 'false');

    fireEvent.keyDown(window, { key: 'T', ctrlKey: true, shiftKey: true });

    await waitFor(() => {
      expect(document.documentElement.dataset.theme).toBe('light');
      expect(lightButton).toHaveAttribute('aria-pressed', 'true');
      expect(darkButton).toHaveAttribute('aria-pressed', 'false');
    });

    fireEvent.keyDown(window, { key: 'D', ctrlKey: true, shiftKey: true });

    await waitFor(() => {
      expect(document.documentElement.dataset.density).toBe('comfortable');
      expect(comfortableButton).toHaveAttribute('aria-pressed', 'true');
      expect(compactButton).toHaveAttribute('aria-pressed', 'false');
    });
  });

  it('syncs SettingsPage SegmentedControl clicks back to AppShell ContextBar', async () => {
    renderShellWithSettings();

    fireEvent.click(screen.getByRole('button', { name: 'Clair papier' }));
    await waitFor(() => {
      expect(document.documentElement.dataset.theme).toBe('light');
      expect(screen.getByRole('button', { name: 'Passer au thème sombre' })).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole('button', { name: 'Confortable · 38 px' }));
    await waitFor(() => {
      expect(document.documentElement.dataset.density).toBe('comfortable');
      expect(screen.getByRole('button', { name: 'Densité des lignes : 38 px' })).toBeInTheDocument();
    });
  });
});
