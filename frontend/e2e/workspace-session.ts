import fs from 'node:fs';
import path from 'node:path';
import type { Page, Response } from '@playwright/test';

export const CAPTURES_DIR = 'c:\\Users\\elmas\\Desktop\\Projets\\Stats\\captures\\final-redesign';
export const CLIENT_ID = 'snap0001';

export type ThemeMode = 'light' | 'dark';
export type DensityMode = 'compact' | 'comfortable';

export interface SnapSessionOptions {
  theme?: ThemeMode;
  density?: DensityMode;
  datasetId?: string;
}

export interface RuntimeTracker {
  assertClean: (allow5xx?: (url: string) => boolean) => void;
  reset: () => void;
  getConsoleErrors: () => string[];
  getPageErrors: () => string[];
  getServerErrors: () => string[];
}

export async function initSnapSession(page: Page, opts: SnapSessionOptions = {}): Promise<void> {
  const theme = opts.theme ?? 'light';
  const density = opts.density ?? 'compact';
  const datasetId = opts.datasetId;

  await page.addInitScript(
    ({ anonId, mode, rowDensity, activeId }) => {
      localStorage.setItem('openstats_anon_id', anonId);
      localStorage.setItem('theme', mode);
      localStorage.setItem('density', rowDensity);
      if (activeId) {
        localStorage.setItem('openstats_active_dataset', activeId);
      } else {
        localStorage.removeItem('openstats_active_dataset');
      }
    },
    { anonId: CLIENT_ID, mode: theme, rowDensity: density, activeId: datasetId ?? '' },
  );
}

export function trackRuntimeErrors(page: Page): RuntimeTracker {
  const consoleErrors: string[] = [];
  const pageErrors: string[] = [];
  const serverErrors: Array<{ status: number; url: string }> = [];

  page.on('console', (msg) => {
    if (msg.type() !== 'error') return;
    consoleErrors.push(msg.text().slice(0, 220));
  });

  page.on('pageerror', (err) => {
    pageErrors.push(err.message.slice(0, 220));
  });

  page.on('response', (res: Response) => {
    if (res.status() >= 500) {
      serverErrors.push({ status: res.status(), url: res.url() });
    }
  });

  return {
    reset: () => {
      consoleErrors.length = 0;
      pageErrors.length = 0;
      serverErrors.length = 0;
    },
    getConsoleErrors: () => [...consoleErrors],
    getPageErrors: () => [...pageErrors],
    getServerErrors: () => serverErrors.map((e) => `HTTP ${e.status} ${e.url}`),
    assertClean: (allow5xx?: (url: string) => boolean) => {
      const unexpected5xx = serverErrors.filter((e) => !(allow5xx && allow5xx(e.url)));
      const onlyExpected5xx = Boolean(allow5xx) && serverErrors.length > 0 && unexpected5xx.length === 0;
      const activeConsole = onlyExpected5xx
        ? consoleErrors.filter((txt) => !txt.includes('status of 500'))
        : consoleErrors;

      const problems: string[] = [];
      if (activeConsole.length > 0) problems.push(`Console errors: ${activeConsole.join(' | ')}`);
      if (pageErrors.length > 0) problems.push(`Page errors: ${pageErrors.join(' | ')}`);
      if (unexpected5xx.length > 0) {
        problems.push(`Unexpected 5xx: ${unexpected5xx.map((e) => `${e.status} ${e.url}`).join(' | ')}`);
      }
      if (problems.length > 0) throw new Error(problems.join('\n'));
    },
  };
}

export async function captureVisual(
  page: Page,
  filename: string,
  fullPage = false,
): Promise<string> {
  fs.mkdirSync(CAPTURES_DIR, { recursive: true });
  await page.evaluate(() => document.fonts?.ready);
  await page.waitForTimeout(250);
  const outPath = path.join(CAPTURES_DIR, filename);
  await page.screenshot({ path: outPath, fullPage });
  return outPath;
}
