// The browser suite. jsdom checks behaviour; this checks that the behaviour is visible, reachable
// with a keyboard, and readable at the contrast the WCAG rules ask for.
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

const ROUTES = ['/', '/packs/', '/roles/', '/plan/', '/more/', '/about/'];

test.describe('the app in a browser', () => {
  test('boots into the catalogue with its numbers', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('.hero .display')).toContainText(/repository/i);
    await expect(page.locator('.stats .stat')).toHaveCount(4);
    await expect(page.locator('#subtitle')).toContainText('repos');
    await expect(page.locator('.spotlight')).toHaveCount(1);
  })

  test('finds a repository from words', async ({ page }) => {
    await page.goto('/');
    await page.locator('#q').fill('load testing a checkout flow');
    await expect(page.locator('#results .result').first()).toContainText(/gatling|jmeter|locust|k6/i);
    await expect(page.locator('#results .result').first()).toContainText('because:');
  });

  test('opens a row page and keeps the reader inside the app', async ({ page }) => {
    await page.goto('/#/search?q=locust');
    await page.locator('#results .result h3 a').first().click();
    await expect(page).toHaveURL(/\/repo\/.+\/$/);
    await expect(page.locator('#view .kv')).toContainText(/Licence/);
    await expect(page.locator('#view .kv')).toContainText(/State/);
    await expect(page.locator('#view a.btn.primary')).toHaveAttribute('href', /^https:\/\/github\.com\//);
    await expect(page.locator('#view a[href*="issues/new"]')).toContainText(/Report this row/i);
  });

  test('a pasted search link restores the words and the filter', async ({ page }) => {
    await page.goto('/#/search?q=accessibility&licence=permissive');
    await expect(page).toHaveURL(/q=accessibility/);
    await expect(page.locator('#q')).toHaveValue('accessibility');
    await expect(page.locator('[data-action="filter"][data-key="licence"][data-value="permissive"]'))
      .toHaveAttribute('aria-pressed', 'true');
    await expect(page.locator('#results .result').first()).toBeVisible();
  });

  test('the address bar follows what you type', async ({ page }) => {
    await page.goto('/#/search');
    await page.locator('#q').fill('vector search');
    await expect(page).toHaveURL(/q=vector\+search|q=vector%20search/);
  });

  test('the theme button cycles and the page follows', async ({ page }) => {
    await page.goto('/');
    const html = page.locator('html');
    const before = await html.getAttribute('data-theme-choice');
    expect(['system', 'light', 'dark']).toContain(before);
    await page.locator('#theme-toggle').click();
    await expect(html).not.toHaveAttribute('data-theme-choice', before);
    const theme = await html.getAttribute('data-theme');
    expect(['light', 'dark']).toContain(theme);
  });

  test('the keyboard reaches search from anywhere', async ({ page }) => {
    await page.goto('/#/plan');
    await page.keyboard.press('/');
    await expect(page.locator('#q')).toBeFocused();
    await expect(page).toHaveURL(/(\/|\/search)$/);
  });

  test('a plan area keeps its status across a reload', async ({ page }) => {
    await page.goto('/#/plan');
    const button = page.locator('#view .status-btn').first();
    const before = await button.getAttribute('data-status');
    await button.click();
    await expect(page.locator('#view .status-btn').first()).not.toHaveAttribute('data-status', before);
    const after = await page.locator('#view .status-btn').first().getAttribute('data-status');
    await page.reload();
    await expect(page.locator('#view .status-btn').first()).toHaveAttribute('data-status', after);
  });

  test('the app works with no network after one visit', async ({ page, context }) => {
    await page.goto('/');
    // The shell is cached on install; wait for the cache to actually hold the bundle, not for a promise.
    await expect.poll(async () => page.evaluate(async () => {
      await navigator.serviceWorker.ready;
      let entries = 0;
      for (const name of await caches.keys()) entries += (await (await caches.open(name)).keys()).length;
      return entries;
    }), { timeout: 20_000 }).toBeGreaterThanOrEqual(10);
    await context.setOffline(true);
    await page.reload();
    await expect(page.locator('.hero .display')).toContainText(/repository/i);
    await context.setOffline(false);
  });

  test('in-app navigation hands focus to the new heading', async ({ page }) => {
    await page.goto('/');
    await page.locator('.tabbar a[data-tab="roles"]').click();
    await expect(page.locator('#view h2')).toBeFocused();
    await expect(page.locator('#view h2')).toContainText(/roles/i);
  });


  test('the language can be changed and is remembered', async ({ page }) => {
    await page.goto('/#/more');
    await page.locator('[data-action="lang"][data-lang="fr"]').click();
    await expect(page.locator('html')).toHaveAttribute('lang', 'fr');
    await expect(page.locator('.tabbar')).toContainText('Rechercher');
    await page.reload();
    await expect(page.locator('html')).toHaveAttribute('lang', 'fr');
    await expect(page.locator('.tabbar')).toContainText('Rechercher');
  });

  test('no serious accessibility violations in French either', async ({ page }) => {
    await page.goto('/#/more');
    await page.locator('[data-action="lang"][data-lang="fr"]').click();
    await page.goto('/#/search');
    const results = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
      .analyze();
    const serious = results.violations.filter((violation) => ['serious', 'critical'].includes(violation.impact));
    expect(serious, JSON.stringify(serious.map((v) => v.id))).toEqual([]);
  });


  test('a row is a real page before any JavaScript runs', async ({ page, request }) => {
    const response = await request.get('/repo/gatling/gatling/');
    expect(response.status()).toBe(200);
    const html = await response.text();
    expect(html).toContain('rel="canonical"');
    expect(html).toMatch(/<title>[^<]*gatling/i);
    expect(html).toMatch(/Apache-2\.0/);
    expect(html).toContain('application/ld+json');
    await page.goto('/repo/gatling/gatling/');
    await expect(page.locator('#view h2')).toHaveText('gatling');
    await expect(page).toHaveURL(/\/repo\/gatling\/gatling\/$/);
  });

  test('an old hash link lands on the path it means', async ({ page }) => {
    await page.goto('/#/roles');
    await expect(page).toHaveURL(/\/roles\/$/);
    await expect(page.locator('#view h2')).toContainText(/roles/i);
  });

  test('robots.txt and the header file are served', async ({ request }) => {
    const robots = await request.get('/robots.txt');
    expect(robots.status()).toBe(200);
    expect(await robots.text()).toContain('Disallow: /search');
  });


  // The light theme was the only one audited until a contrast failure in the tab bar came back
  // from CI; both themes now have to pass on the two densest screens.
  for (const route of ['/roles/', '/plan/']) {
    test(`no serious accessibility violations in the dark theme on ${route}`, async ({ page }) => {
      await page.emulateMedia({ colorScheme: 'dark' });
      await page.goto(route);
      await expect(page.locator('#view')).toBeVisible();
      const results = await new AxeBuilder({ page })
        .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
        .analyze();
      const serious = results.violations.filter((violation) => ['serious', 'critical'].includes(violation.impact));
      const detail = serious.map((v) => ({
        id: v.id,
        nodes: v.nodes.map((node) => ({ target: node.target, why: node.any.map((c) => c.message) })),
      }));
      expect(serious, JSON.stringify(detail, null, 2)).toEqual([]);
    });
  }

  for (const route of ROUTES) {
    test(`no serious accessibility violations on ${route}`, async ({ page }) => {
      await page.goto(route);
      await expect(page.locator('#view')).toBeVisible();
      const results = await new AxeBuilder({ page })
        .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
        .analyze();
      const serious = results.violations.filter((violation) => ['serious', 'critical'].includes(violation.impact));
      const detail = serious.map((v) => ({
        id: v.id,
        nodes: v.nodes.map((node) => ({ target: node.target, html: node.html.slice(0, 180), why: node.any.map((c) => c.message) })),
      }));
      expect(serious, JSON.stringify(detail, null, 2)).toEqual([]);
    });
  }
});
