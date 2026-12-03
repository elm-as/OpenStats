import { test, expect } from '@playwright/test';
import {
  captureVisual,
  initSnapSession,
  trackRuntimeErrors,
  type ThemeMode,
} from './workspace-session';

const THEMES: readonly ThemeMode[] = ['light', 'dark'];

for (const theme of THEMES) {
  test.describe(`Données & Nettoyage [${theme}]`, () => {
    test('tableur (/): sélection colonne, densité 32/38px et capture', async ({ page }) => {
      const tracker = trackRuntimeErrors(page);
      await initSnapSession(page, { theme, density: 'compact', datasetId: '74d95f9f' });
      await page.goto('/');

      await expect(page.locator('main h1')).toContainText('openstats_clients');
      const rows = page.locator('table.ui-table tbody tr');
      await expect(rows.first()).toBeVisible();

      await page.locator('table.ui-table thead th[scope="col"]').nth(2).click();
      await expect(page.locator('main aside dl dt').first()).toBeVisible();

      const compactBox = await rows.first().boundingBox();
      expect(compactBox?.height ?? 0).toBeGreaterThanOrEqual(30);
      expect(compactBox?.height ?? 0).toBeLessThanOrEqual(34);

      const densityBtn = page.getByRole('button', { name: /Densité des lignes|Changer la densité/i });
      await densityBtn.click();
      await expect(page.locator('html')).toHaveAttribute('data-density', 'comfortable');
      const comfyBox = await rows.first().boundingBox();
      expect(comfyBox?.height ?? 0).toBeGreaterThanOrEqual(36);
      expect(comfyBox?.height ?? 0).toBeLessThanOrEqual(40);

      await densityBtn.click();
      await expect(page.locator('html')).toHaveAttribute('data-density', 'compact');

      await captureVisual(page, `01-donnees-${theme}.png`);
      tracker.assertClean();
    });

    test('états skeleton différé et erreur HTTP 500 avec reprise (/)', async ({ page }) => {
      const tracker = trackRuntimeErrors(page);
      let mode: 'delay' | 'error' | 'pass' = 'delay';

      await page.route('**/api/v1/datasets/**/preview*', async (route) => {
        if (mode === 'delay') {
          await new Promise((r) => setTimeout(r, 1800));
          await route.continue();
          return;
        }
        if (mode === 'error') {
          await route.fulfill({
            status: 500,
            contentType: 'application/json',
            body: JSON.stringify({ error: 'Erreur simulée pour test E2E' }),
          });
          return;
        }
        await route.continue();
      });

      await initSnapSession(page, { theme, density: 'compact', datasetId: '74d95f9f' });
      const navPromise = page.goto('/');

      const skeleton = page.locator('.ui-skeleton').first();
      await expect(skeleton).toBeVisible({ timeout: 10_000 });
      await captureVisual(page, `11-state-skeleton-${theme}.png`);
      await navPromise;

      mode = 'error';
      await page.locator('main aside button', { hasText: 'openstats_series' }).first().click();
      await expect(page.locator('main').getByText('Impossible de charger l’aperçu du tableur')).toBeVisible();
      const retryBtn = page.locator('main').getByRole('button', { name: 'Réessayer' });
      await expect(retryBtn).toBeVisible();
      await captureVisual(page, `12-state-error-${theme}.png`);

      mode = 'pass';
      await retryBtn.click();
      await expect(page.locator('table.ui-table tbody tr').first()).toBeVisible();
      tracker.assertClean((url) => url.includes('/preview'));
    });

    test('workflow (/workflow): état vide, profilage, nettoyage et état erreur secondaire', async ({ page }) => {
      const tracker = trackRuntimeErrors(page);
      await initSnapSession(page, { theme, density: 'compact' });

      await page.goto('/workflow');
      const main = page.locator('main');
      await expect(main.getByRole('heading', { name: /Ouvrir un jeu de données/i })).toBeVisible();
      await expect(main.locator('input[type="file"]')).toBeAttached();
      await expect(main.getByText('CSV').first()).toBeVisible();
      await expect(main.getByText('PARQUET').first()).toBeVisible();
      await captureVisual(page, `02-workflow-empty-${theme}.png`);

      let delayProfile = true;
      await page.route('**/api/v1/datasets/74d95f9f', async (route) => {
        if (delayProfile && route.request().method() === 'GET') {
          await new Promise((r) => setTimeout(r, 900));
        }
        await route.continue().catch(() => {});
      });
      const profileNav = page.goto('/workflow/74d95f9f/profile');
      await expect(main.locator('.ui-skeleton, :text("Chargement du profil")').first()).toBeVisible({ timeout: 5_000 });
      await profileNav;
      delayProfile = false;

      await expect(main.locator('table tbody tr').first()).toBeVisible();
      await captureVisual(page, `03-workflow-profile-${theme}.png`, true);

      await main.getByRole('tab', { name: /Nettoyage/i }).click();
      await expect(page).toHaveURL(/\/workflow\/74d95f9f\/clean/);
      await expect(main.getByRole('button', { name: /Lancer le nettoyage automatique/i })).toBeVisible();
      await expect(main.locator('select[title="Valeurs manquantes"]')).toBeVisible();
      await expect(main.getByRole('button', { name: /Appliquer la configuration/i })).toBeVisible();

      // État d'erreur sur écran secondaire (/explorer capabilities 500)
      await page.route('**/api/v1/datasets/*/explore/capabilities*', (route) =>
        route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ error: 'Erreur capacités' }) }),
      );
      await page.goto('/explorer?dataset=74d95f9f');
      await expect(main.getByText(/HTTP 500|Chargement impossible|Erreur/i).first()).toBeVisible({ timeout: 20_000 });
      tracker.assertClean((url) => url.includes('/explore/capabilities'));
    });
  });
}
