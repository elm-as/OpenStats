import { test, expect } from '@playwright/test';
import {
  captureVisual,
  initSnapSession,
  trackRuntimeErrors,
  type ThemeMode,
} from './workspace-session';

const THEMES: readonly ThemeMode[] = ['light', 'dark'];

for (const theme of THEMES) {
  test.describe(`Tests, Séries, Méthodologie & Résultats [${theme}]`, () => {
    test('méthodologie & studio (/analyzer): stationnarité sur openstats_series', async ({ page }) => {
      const tracker = trackRuntimeErrors(page);
      await initSnapSession(page, { theme, density: 'compact', datasetId: 'ae41bcc3' });

      await page.goto('/analyzer?dataset=ae41bcc3');
      const main = page.locator('main');
      await expect(main.getByText(/Méthodologie itérative|Analyse méthodique/i).first()).toBeVisible();
      await expect(main.getByRole('button', { name: /Lancer l’analyse|Lancer l'analyse/i })).toBeVisible();
      await captureVisual(page, `05-methodology-${theme}.png`);

      await page.goto('/analyzer?tab=studio&dataset=ae41bcc3');
      await main.getByRole('button', { name: /Voir toutes les analyses/i }).click();
      await main.locator('button', { hasText: /Stationnarité/i }).first().click();

      const runBtn = main.getByRole('button', { name: /Exécuter l'analyse/i });
      await expect(runBtn).toBeVisible();
      await captureVisual(page, `06-analyzer-configure-${theme}.png`);

      const seriesSelect = main.locator('select').first();
      await seriesSelect.selectOption('cours_actif');
      await runBtn.click();

      await expect(main.locator('table.ui-table').first()).toBeVisible({ timeout: 45_000 });
      tracker.assertClean();
    });

    test('pipeline auto → résultats (/analyzer/results): onglets & export', async ({ page }) => {
      const tracker = trackRuntimeErrors(page);
      await initSnapSession(page, { theme, density: 'compact', datasetId: '74d95f9f' });

      await page.goto('/analyzer?tab=overview&dataset=74d95f9f');
      const main = page.locator('main');
      const genBtn = main.getByRole('button', { name: /Générer le Pipeline Personnalisé/i });
      await expect(genBtn).toBeVisible({ timeout: 20_000 });
      await genBtn.click();

      const execBtn = main.getByRole('button', { name: /Lancer l'Exécution|Exécuter le Pipeline/i });
      await expect(execBtn).toBeVisible({ timeout: 30_000 });
      await execBtn.click();

      await expect(page).toHaveURL(/\/analyzer\/results/, { timeout: 60_000 });
      await expect(main.getByRole('tablist')).toBeVisible();
      await expect(main.locator('table').first()).toBeVisible();
      await expect(main.getByText(/Statistiques/i).first()).toBeVisible();
      await captureVisual(page, `07-analyzer-results-${theme}.png`, true);

      const reportBtn = main.locator('button, [role="tab"]', { hasText: /Rapport/i }).first();
      await reportBtn.click();
      await expect(
        main.locator('button', { hasText: /PDF|DOCX|Exporter|Télécharger/i }).first(),
      ).toBeVisible();
      tracker.assertClean();
    });
  });
}
