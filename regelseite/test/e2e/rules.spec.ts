import { expect, test } from '@playwright/test';

const config = { modus: 'auto', band_mm_s: 50, vorschub_mm: 110, groesse: [{ name: 'Round parts', kiste: 1, form: 'rund' }], farbe: [] };

test('own rules can be switched on, extended and saved', async ({ page }) => {
  let stored: unknown = config;
  await page.route('**/api/regeln', async (route) => {
    if (route.request().method() === 'PUT') {
      stored = route.request().postDataJSON();
    }
    await route.fulfill({ json: stored });
  });
  await page.goto('/');
  await page.getByLabel('Who decides?').selectOption('My own rules');
  await page.getByRole('button', { name: 'Add rule' }).first().click();
  await page.getByLabel('Box for New rule').selectOption('Box 3');
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(page.getByText('Saved', { exact: true })).toBeVisible();
  expect(stored).toEqual({ ...config, modus: 'regeln', groesse: [...config.groesse, { name: 'New rule', kiste: 3 }] });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
});

test('an unknown address shows the not-found page with a way back', async ({ page }) => {
  await page.goto('/nowhere');
  await page.getByRole('link', { name: 'Back to the start' }).click();
  await expect(page).toHaveURL('/');
});
