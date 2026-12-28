import { expect, test, type Page } from '@playwright/test';

/**
 * Toutes les pages, du petit téléphone au grand écran : rien ne dépasse, la
 * navigation reste atteignable. Puis les graphiques et la panne du serveur.
 */
const API = process.env.PLAYWRIGHT_API_URL ?? 'http://127.0.0.1:5000/api/v1';
const CLIENT = 'e2etail1';
const ECRANS = ['/', '/data/dictionnaire', '/data/nettoyer', '/import', '/projets', '/analyze', '/auto', '/flow', '/report', '/guide', '/settings'];
const TAILLES = [
  [320, 568], [360, 800], [375, 812], [390, 844], [414, 896], [430, 932], [480, 854], [844, 390],
  [768, 1024], [820, 1180], [1024, 768], [1280, 720], [1366, 768], [1440, 900], [1600, 900], [1920, 1080], [2560, 1440],
] as const;

let jeu = '';

test.beforeAll(async ({ request }) => {
  const rep = await request.post(`${API}/exemples/clients`, { headers: { 'X-Client-Id': CLIENT } });
  jeu = (await rep.json()).dataset_id;
  expect(jeu).toBeTruthy();
});

async function preparer(page: Page) {
  await page.addInitScript(([client, id]) => {
    localStorage.setItem('openstats_anon_id', client);
    localStorage.setItem('openstats_active_dataset', id);
  }, [CLIENT, jeu]);
}

for (const [largeur, hauteur] of TAILLES) {
  test(`aucun débordement en ${largeur}×${hauteur}`, async ({ page }) => {
    await page.setViewportSize({ width: largeur, height: hauteur });
    await preparer(page);
    for (const ecran of ECRANS) {
      await page.goto(`${ecran}?dataset=${jeu}`);
      await expect(page.locator('main h1').first(), ecran).toBeVisible();
      const depassement = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(depassement, `${ecran} dépasse en largeur`).toBeLessThanOrEqual(0);
    }
    await expect(page.getByRole('link', { name: /Réglages/ }).first()).toBeInViewport();
  });
}

test('un graphique se dessine à partir des colonnes', async ({ page }) => {
  await preparer(page);
  await page.goto(`/analyze?dataset=${jeu}`);
  await page.getByText('Créer un graphique', { exact: true }).first().click();
  await page.getByRole('radio', { name: 'Histogramme' }).click();
  await page.getByRole('button', { name: /revenu_annuel/ }).first().click();
  await expect(page.locator('.js-plotly-plot .barlayer path').first()).toBeAttached();
});

test('un gabarit ouvert dans le Flux montre tous ses liens', async ({ page }) => {
  await preparer(page);
  await page.goto('/flow/gabarits');
  await page.locator('.ui-panel, article, li').filter({ hasText: 'Prédire une catégorie' }).last().getByRole('button').last().click();
  const liens = page.locator('.react-flow__edge-path');
  await expect(liens).toHaveCount(3);
  const traces = await liens.evaluateAll(l => l.map(e => e.getAttribute('d')));
  expect(new Set(traces).size).toBe(3);
});

test('serveur injoignable : un message clair et un bouton, pas la page d’import', async ({ page }) => {
  await page.route('**/api/v1/**', route => route.abort());
  await page.goto('/');
  await expect(page.getByText('Impossible de lire vos jeux de données')).toBeVisible();
  await expect(page.getByText(/OpenStats ne répond pas/)).toBeVisible();
  await expect(page.getByRole('button', { name: 'Réessayer' })).toBeVisible();
});
