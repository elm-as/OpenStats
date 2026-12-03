import { test, expect, type Page } from '@playwright/test';
import { initSnapSession, type ThemeMode } from './workspace-session';
import {
  assertNoBorderedTypeStatusPills,
  assertNoBreadcrumbsOrDoubleHeaders,
  assertNoCyberSlateLook,
  assertNoSpacedUppercaseLabels,
  assertTabularNums,
  assertVisibleFocusRing,
} from './presentation-assertions';

const THEMES: readonly ThemeMode[] = ['light', 'dark'];

async function verifyShellAndData(page: Page, theme: ThemeMode): Promise<void> {
  await initSnapSession(page, { theme, density: 'compact', datasetId: '74d95f9f' });
  await page.goto('/');
  await expect(page.locator('table.ui-table tbody tr').first()).toBeVisible();

  await assertNoCyberSlateLook(page);
  await assertNoBorderedTypeStatusPills(page);
  await assertNoSpacedUppercaseLabels(page);
  await assertNoBreadcrumbsOrDoubleHeaders(page);
  await assertTabularNums(page);
  await assertVisibleFocusRing(page, page.locator('header button.ui-focusable').first());

  const stepperText = await page.locator('nav, header').allInnerTexts();
  const combined = stepperText.join(' ');
  expect(combined).toMatch(/Données/i);
  expect(combined).toMatch(/Nettoyage/i);
  expect(combined).toMatch(/Explorer/i);
  expect(combined).toMatch(/Modéliser/i);
}

async function countValidDistributionSparklines(page: Page): Promise<number> {
  return page.locator('main table tbody tr td:last-child svg').evaluateAll((svgs) =>
    svgs.filter((svg) => {
      const rect = svg.getBoundingClientRect();
      const hasPrimitives = Boolean(svg.querySelector('path, polyline, rect, circle'));
      return rect.width >= 36 && hasPrimitives;
    }).length,
  );
}

async function countThinNullityBars(page: Page): Promise<number> {
  return page.locator('main table tbody tr td:nth-child(4)').evaluateAll((cells) =>
    cells.filter((cell) =>
      [...cell.querySelectorAll('div, span')].some((el) => {
        const rect = el.getBoundingClientRect();
        const bg = getComputedStyle(el).backgroundColor;
        const hasFill = bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent';
        return rect.width >= 20 && rect.height > 0 && rect.height <= 8 && hasFill;
      }),
    ).length,
  );
}

async function verifyProfileAndEmptyWorkflow(page: Page, theme: ThemeMode): Promise<void> {
  await initSnapSession(page, { theme, density: 'compact' });
  await page.goto('/workflow');
  await expect(page.locator('main button', { hasText: /openstats_clients/i }).first()).toBeVisible();

  await page.goto('/workflow/74d95f9f/profile');
  await expect(page.locator('main table tbody tr').first()).toBeVisible();

  await assertNoBorderedTypeStatusPills(page);
  await assertNoSpacedUppercaseLabels(page);
  await assertNoCyberSlateLook(page);

  const validSparklines = await countValidDistributionSparklines(page);
  expect(validSparklines, 'Expected real SVG sparklines (width >= 36) in Distribution column').toBeGreaterThan(0);

  const nullityBars = await countThinNullityBars(page);
  expect(nullityBars, 'Expected thin horizontal nullity bar (height <= 8px) in Nullity cells').toBeGreaterThan(0);
}

async function hasVerticalTimelineRail(page: Page): Promise<boolean> {
  return page.locator('main aside ol').evaluate((ol) => {
    const olStyle = getComputedStyle(ol);
    const olBefore = getComputedStyle(ol, '::before');
    if (parseFloat(olStyle.borderLeftWidth || '0') > 0) return true;
    if (parseFloat(olBefore.width || '0') > 0 && parseFloat(olBefore.height || '0') >= 16) return true;

    for (const li of ol.querySelectorAll('li')) {
      const liStyle = getComputedStyle(li);
      const liBefore = getComputedStyle(li, '::before');
      if (parseFloat(liStyle.borderLeftWidth || '0') > 0 || parseFloat(liBefore.height || '0') >= 16) return true;
      const line = [...li.querySelectorAll('span, div')].find((el) => {
        const r = el.getBoundingClientRect();
        const bg = getComputedStyle(el).backgroundColor;
        return r.width > 0 && r.width <= 4 && r.height >= 16 && bg !== 'rgba(0, 0, 0, 0)';
      });
      if (line) return true;
    }
    return false;
  });
}

async function verifyExplorerFdr(page: Page, theme: ThemeMode): Promise<void> {
  await initSnapSession(page, { theme, density: 'compact', datasetId: '74d95f9f' });
  await page.goto('/explorer?dataset=74d95f9f');

  const select = page.locator('main select').first();
  await expect.poll(async () => select.locator('option').count()).toBeGreaterThan(1);
  const opts = await select.locator('option').allTextContents();
  await select.selectOption({ label: opts.find((o) => /revenu/i.test(o)) ?? opts[1] });
  await page.locator('main button', { hasText: /^Rapide$/i }).first().click();
  await page.getByRole('button', { name: /^(Explorer|Relancer)$/ }).click();
  await expect(page.locator('main article').first()).toBeVisible({ timeout: 60_000 });

  await assertNoBorderedTypeStatusPills(page);
  await assertNoSpacedUppercaseLabels(page);
  await assertTabularNums(page);
  expect(await hasVerticalTimelineRail(page), 'Expected vertical timeline rail in ReasoningTrace').toBe(true);

  const firstArticle = page.locator('main article').first();
  await firstArticle.locator('button').first().click();
  const hasMiniChart = await firstArticle.locator('svg').evaluateAll((svgs) =>
    svgs.some((s) => s.getBoundingClientRect().width >= 80 && s.getBoundingClientRect().height >= 36),
  );
  expect(hasMiniChart, 'Expected inline SVG mini-chart (>= 80x36) in expanded finding').toBe(true);

  const hasEffectBar = await firstArticle.evaluate((art) =>
    [...art.querySelectorAll('div, span')].some((el) => {
      const r = el.getBoundingClientRect();
      const bg = getComputedStyle(el).backgroundColor;
      return r.width >= 12 && r.height >= 2 && r.height <= 12 && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent';
    }),
  );
  expect(hasEffectBar, 'Expected effect-size bar inside finding').toBe(true);
}

for (const theme of THEMES) {
  test(`Tier 3 [${theme}] R2/R3 Shell & Données (/)`, async ({ page }) => {
    await verifyShellAndData(page, theme);
  });

  test(`Tier 3 [${theme}] R4 Typage & Nettoyage (/workflow)`, async ({ page }) => {
    await verifyProfileAndEmptyWorkflow(page, theme);
  });

  test(`Tier 3 [${theme}] R4 Guide (/docs)`, async ({ page }) => {
    await initSnapSession(page, { theme, density: 'compact' });
    await page.goto('/docs');
    await expect(page.locator('main input[placeholder*="Rechercher"]').first()).toBeVisible();
    await expect(page.locator('main .katex').first()).toBeVisible();
    await assertNoCyberSlateLook(page);
    await assertNoBorderedTypeStatusPills(page);
    await assertNoSpacedUppercaseLabels(page);
  });

  test(`Tier 3 [${theme}] R4 Explorateur FDR (/explorer)`, async ({ page }) => {
    await verifyExplorerFdr(page, theme);
  });
}
