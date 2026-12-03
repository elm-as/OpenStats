import { expect, type Locator, type Page } from '@playwright/test';

export async function assertNoBorderedTypeStatusPills(page: Page): Promise<void> {
  const offenders = await page.evaluate(() => {
    const isInteractive = (el: Element): boolean =>
      Boolean(el.closest('button, a, [role="button"], kbd, .katex, svg'));

    const maxBorder = (cs: CSSStyleDeclaration): number =>
      Math.max(
        parseFloat(cs.borderTopWidth || '0'),
        parseFloat(cs.borderRightWidth || '0'),
        parseFloat(cs.borderBottomWidth || '0'),
        parseFloat(cs.borderLeftWidth || '0'),
      );

    const hits: string[] = [];
    const tagged = document.querySelectorAll(
      '.badge, .ui-tag, .chip, [class*="badge"], [class*="tag"]',
    );
    for (const el of tagged) {
      if (isInteractive(el)) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) continue;
      const cs = getComputedStyle(el);
      const hasBg = cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent';
      if (maxBorder(cs) > 0 || parseFloat(cs.borderTopLeftRadius || '0') >= 999 || hasBg) {
        hits.push(`${el.tagName}.${el.className}("${(el.textContent ?? '').trim().slice(0, 30)}")`);
      }
    }

    const cellNodes = document.querySelectorAll('main table td span, main table td div');
    for (const el of cellNodes) {
      if (isInteractive(el) || el.closest('[role="progressbar"]')) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0 || rect.width > 260 || rect.height > 44) continue;
      if (rect.height <= 8 || (rect.width <= 12 && rect.height <= 12)) continue;
      const cs = getComputedStyle(el);
      const radius = parseFloat(cs.borderTopLeftRadius || '0');
      const hasPillBorder = maxBorder(cs) > 0 && radius >= 6;
      const hasFullPill = radius >= 999 && rect.height >= 12;
      if (hasPillBorder || hasFullPill) {
        hits.push(`${el.tagName}.${el.className}("${(el.textContent ?? '').trim().slice(0, 30)}")`);
      }
    }
    return [...new Set(hits)].slice(0, 15);
  });
  expect(offenders, `Bordered/pill type-status tags found: ${offenders.join(', ')}`).toEqual([]);
}

export async function assertNoSpacedUppercaseLabels(page: Page): Promise<void> {
  const offenders = await page.evaluate(() => {
    const hits: string[] = [];
    const nodes = document.querySelectorAll('header *, main *');
    for (const el of nodes) {
      if (el.closest('.katex, svg, code, pre') || el.tagName.toLowerCase() === 'svg') continue;
      const hasDirectText = [...el.childNodes].some(
        (n) => n.nodeType === 3 && (n.textContent ?? '').trim().length > 0,
      );
      if (!hasDirectText) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) continue;
      const text = (el.textContent ?? '').trim();
      if (text.length < 3) continue;
      const cs = getComputedStyle(el);
      const ls = parseFloat(cs.letterSpacing || '0');
      const fs = parseFloat(cs.fontSize || '14');
      const isUpperCss = cs.textTransform === 'uppercase';
      const isSpacedCaps = ls >= fs * 0.05 && /[A-ZÀ-Ÿ]{3,}/.test(text) && text === text.toUpperCase();
      if (isUpperCss || isSpacedCaps) {
        hits.push(`"${text.slice(0, 35)}" (transform=${cs.textTransform}, ls=${cs.letterSpacing})`);
      }
    }
    return [...new Set(hits)].slice(0, 15);
  });
  expect(offenders, `Spaced uppercase labels found: ${offenders.join(', ')}`).toEqual([]);
}

export async function assertNoBreadcrumbsOrDoubleHeaders(page: Page): Promise<void> {
  const breadcrumbCount = await page.locator(
    'main nav[aria-label*="Ariane" i], main [aria-label*="breadcrumb" i]',
  ).count();
  expect(breadcrumbCount, 'Unexpected breadcrumb navigation found').toBe(0);

  const wizardCrumb = await page.locator('main button', { hasText: /^Catalogue d'analyses$/ }).count();
  if (wizardCrumb > 0) {
    const chevrons = await page.locator('main button:has-text("Catalogue d\'analyses") + svg').count();
    expect(chevrons, 'Legacy WizardBreadcrumb trail detected').toBe(0);
  }
}

export async function assertVisibleFocusRing(page: Page, target?: Locator): Promise<void> {
  const locator = target ?? page.locator('button.ui-focusable, a.ui-focusable').first();
  await expect(locator).toBeVisible();

  const tabIndex = await locator.evaluate((el) => (el as HTMLElement).tabIndex);
  expect(tabIndex, 'Target element must be keyboard-reachable (tabIndex >= 0)').toBeGreaterThanOrEqual(0);

  const resting = await locator.evaluate((el) => {
    const htmlEl = el as HTMLElement;
    htmlEl.blur();
    const cs = getComputedStyle(htmlEl);
    return { outlineStyle: cs.outlineStyle, outlineWidth: parseFloat(cs.outlineWidth || '0'), boxShadow: cs.boxShadow };
  });

  await locator.evaluate((targetEl) => {
    const selector = 'a[href], button, input, select, textarea, [tabindex]';
    const tabbables = [...document.querySelectorAll(selector)].filter((node) => {
      const h = node as HTMLElement;
      return h.tabIndex >= 0 && !h.hasAttribute('disabled') && h.getClientRects().length > 0;
    });
    const idx = tabbables.indexOf(targetEl);
    if (idx > 0) (tabbables[idx - 1] as HTMLElement).focus();
    else if (document.activeElement instanceof HTMLElement) document.activeElement.blur();
  });

  await page.keyboard.press('Tab');
  const focused = await locator.evaluate((el) => {
    const cs = getComputedStyle(el);
    return {
      isActive: document.activeElement === el,
      outlineStyle: cs.outlineStyle,
      outlineWidth: parseFloat(cs.outlineWidth || '0'),
      boxShadow: cs.boxShadow,
    };
  });

  expect(focused.isActive, 'Target did not receive keyboard focus on Tab').toBe(true);
  const hasOutline = focused.outlineStyle !== 'none' && focused.outlineWidth >= 1;
  const hasNewShadow =
    focused.boxShadow !== 'none' && focused.boxShadow !== '' && focused.boxShadow !== resting.boxShadow;
  expect(
    hasOutline || hasNewShadow,
    `Expected visible :focus-visible ring (resting=${JSON.stringify(resting)}, focused=${JSON.stringify(focused)})`,
  ).toBe(true);
}

export async function assertTabularNums(page: Page, selector = 'main .ui-num, main .ui-td-num'): Promise<void> {
  const result = await page.evaluate((sel) => {
    const els = [...document.querySelectorAll(sel)];
    const bad: string[] = [];
    for (const el of els) {
      const rect = el.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) continue;
      const cs = getComputedStyle(el);
      const hasTab = cs.fontVariantNumeric.includes('tabular-nums') || cs.fontFeatureSettings.includes('tnum');
      if (!hasTab) bad.push(`"${(el.textContent ?? '').trim().slice(0, 20)}"`);
    }
    return { count: els.length, bad: bad.slice(0, 10) };
  }, selector);
  expect(result.count, `Expected numeric elements matching ${selector}`).toBeGreaterThan(0);
  expect(result.bad, `Non-tabular numbers found: ${result.bad.join(', ')}`).toEqual([]);
}

export async function assertNoCyberSlateLook(page: Page): Promise<void> {
  const issues = await page.evaluate(() => {
    const found: string[] = [];
    const theme = document.documentElement.dataset.theme;
    const bodyBg = getComputedStyle(document.body).backgroundColor;
    const match = bodyBg.match(/rgb\((\d+),\s*(\d+),\s*(\d+)\)/);
    if (match && theme === 'dark') {
      const [, r, g, b] = match.map(Number);
      if (b - r > 8) found.push(`Dark body background has blue/midnight cast: ${bodyBg}`);
    }
    const forbiddenRgb = new Set(['rgb(12, 15, 26)', 'rgb(6, 182, 212)', 'rgb(2, 6, 16)']);
    const classRegex = /\b(?:bg|text|border|from|via|to|ring|stroke|fill)-(?:indigo|violet|purple)(?:-\d+)?\b|\b(?:from|to|via|border|text|bg|ring|fill|stroke)-slate-950\b/;
    for (const el of document.querySelectorAll('main *, [role="dialog"] *')) {
      const cls = typeof el.className === 'string' ? el.className : '';
      if (classRegex.test(cls)) found.push(`Forbidden SaaS/cyber class: ${cls.slice(0, 60)}`);
      const cs = getComputedStyle(el);
      if (forbiddenRgb.has(cs.backgroundColor) || forbiddenRgb.has(cs.color) || forbiddenRgb.has(cs.borderTopColor)) {
        found.push(`Forbidden cyber color on ${el.tagName}`);
      }
    }
    return [...new Set(found)].slice(0, 10);
  });
  expect(issues, `Cyber/SaaS styling detected: ${issues.join(' | ')}`).toEqual([]);
}
