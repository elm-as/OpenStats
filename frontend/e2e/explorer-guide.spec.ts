import { test, expect } from '@playwright/test';
import {
  captureVisual,
  initSnapSession,
  trackRuntimeErrors,
  type ThemeMode,
} from './workspace-session';

const THEMES: readonly ThemeMode[] = ['light', 'dark'];

for (const theme of THEMES) {
  test.describe(`Explorateur FDR & Guide [${theme}]`, () => {
    test('explorateur (/explorer): cible, budget Rapide, déploiement & ReasoningTrace', async ({ page }) => {
      const tracker = trackRuntimeErrors(page);
      await initSnapSession(page, { theme, density: 'compact', datasetId: '74d95f9f' });
      await page.goto('/explorer?dataset=74d95f9f');

      const targetSelect = page.locator('main select').first();
      await expect(targetSelect).toBeVisible();
      await expect
        .poll(async () => targetSelect.locator('option').count(), { timeout: 15_000 })
        .toBeGreaterThan(1);

      const options = await targetSelect.locator('option').allTextContents();
      const target = options.find((o) => /revenu|score/i.test(o)) ?? options[1];
      await targetSelect.selectOption({ label: target });

      await page.locator('main button', { hasText: /^Rapide$/i }).first().click();
      await page.getByRole('button', { name: /^(Explorer|Relancer)$/ }).click();

      await expect(page.getByText(/hypothèse.*testée/i).first()).toBeVisible({ timeout: 60_000 });
      await expect(page.locator('article').first()).toBeVisible();
      await expect(page.locator('aside ol li').first()).toBeVisible();

      const firstFindingToggle = page.locator('article button').first();
      await firstFindingToggle.click();
      await expect(firstFindingToggle).toHaveAttribute('aria-expanded', 'true');
      await expect(page.locator('article dl').first()).toBeVisible();

      await captureVisual(page, `04-explorer-${theme}.png`, true);
      tracker.assertClean();
    });

    test('guide (/docs): filtre ANOVA, ouverture fiche et formules KaTeX', async ({ page }) => {
      const tracker = trackRuntimeErrors(page);
      await initSnapSession(page, { theme, density: 'compact' });
      await page.goto('/docs');

      const searchInput = page.locator('main input[placeholder*="Rechercher"]').first();
      await expect(searchInput).toBeVisible();
      await searchInput.fill('ANOVA');

      const anovaTrigger = page.locator('main button', { hasText: /ANOVA/i }).first();
      await expect(anovaTrigger).toBeVisible();
      await anovaTrigger.click();

      await expect(page.locator('.katex').first()).toBeVisible({ timeout: 15_000 });
      await captureVisual(page, `09-guide-${theme}.png`, true);
      tracker.assertClean();
    });
  });
}
