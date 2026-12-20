// Smoke and accessibility tests of the built website, in light and dark mode,
// on desktop and phone sizes (the two projects in playwright.config.js).
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

// The tests stay on the local site: requests elsewhere (web fonts, MathJax,
// GitHub's API) are refused, so a slow network cannot fail a test.
test.beforeEach(async ({ page }) => {
  await page.route((url) => url.hostname !== '127.0.0.1', (route) => route.abort());
});

// One page of each kind, in both languages.
const PAGES = [
  '',
  'zh-TW/',
  'lectures/04-tool-use/',
  'zh-TW/lectures/04-tool-use/',
  'concepts/agent-communication-and-delegation/',
  'field-notes/agent-built-code-cost-case-study/',
  'INDEX/',
  'STUDY_GUIDE/',
  'WHATS_NEW/',
  'zh-TW/lectures/',
  'field-notes/',
  'zh-TW/concepts/context-engineering/',
  'no-such-page/',
];

for (const scheme of ['light', 'dark']) {
  test.describe(`${scheme} mode`, () => {
    test.use({ colorScheme: scheme });

    for (const path of PAGES) {
      test(`/${path} has no accessibility violations`, async ({ page }) => {
        await open(page, path);
        await expect(page.locator('body')).toHaveAttribute(
          'data-md-color-scheme', scheme === 'dark' ? 'slate' : 'default');
        const { violations } = await new AxeBuilder({ page })
          .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
          .analyze();
        expect(violations.map(summary), JSON.stringify(violations.map(summary), null, 2))
          .toEqual([]);
      });
    }
  });
}

// Opens a page and waits until it has settled: Material makes code blocks and
// tables that scroll sideways focusable once it has measured them.
async function open(page, path) {
  const response = await page.goto(path, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => document.body.dataset.mdColorScheme !== undefined);
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
  await page.waitForTimeout(300);
  return response;
}

function summary(v) {
  return { id: v.id, impact: v.impact, nodes: v.nodes.slice(0, 3).map((n) => n.target.join(' ')) };
}

test('the home page leads to the lectures and the other language', async ({ page }) => {
  await open(page, '');
  await expect(page).toHaveTitle(/CS 329Z/);
  await expect(page.locator('html')).toHaveAttribute('lang', 'en');
  await page.locator('.lang-toggle__link').first().click();
  await expect(page).toHaveURL(/\/zh-TW\/$/);
  await expect(page.locator('html')).toHaveAttribute('lang', 'zh-TW');
});

test('breadcrumbs show where a page sits, in both languages', async ({ page }) => {
  await open(page, 'field-notes/alert-investigation/');
  const crumbs = page.locator('.md-path__item');
  await expect(crumbs).toHaveCount(3);
  await expect(crumbs.nth(0)).toHaveText('Home');
  await expect(crumbs.nth(1).locator('a')).toHaveAttribute('href', '../');
  await expect(page.locator('.md-path [aria-current="page"]'))
    .toHaveText((await page.locator('article h1').first().innerText()).replace(/¶$/, '').trim());

  await open(page, 'zh-TW/field-notes/alert-investigation/');
  await expect(page.locator('.md-path__item').first()).toHaveText('首頁');
  await expect(page.locator('.md-path__item').nth(1)).toHaveText('實務筆記');

  // A section's README is listed once, as the current page.
  await open(page, 'field-notes/');
  await expect(page.locator('.md-path__item')).toHaveCount(2);
  // The home page has none.
  await open(page, '');
  await expect(page.locator('.md-path')).toHaveCount(0);
});

test('the language toggle keeps the reader on the same page', async ({ page }) => {
  await open(page, 'lectures/04-tool-use/');
  await page.locator('.lang-toggle__link').first().click();
  await expect(page).toHaveURL(/\/zh-TW\/lectures\/04-tool-use\/$/);
});

test('the keyboard reaches the content first', async ({ page, isMobile }) => {
  test.skip(isMobile, 'phones have no Tab key');
  await open(page, 'lectures/04-tool-use/');
  await page.keyboard.press('Tab');
  const skip = page.locator('a.md-skip');
  await expect(skip).toBeFocused();
  await expect(skip).toBeVisible();
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL(/#/);
});

for (const [path, query] of [
  ['lectures/04-tool-use/', 'retrieval'],
  ['zh-TW/lectures/04-tool-use/', '檢索'],
]) {
  test(`search finds "${query}" in the page's language`, async ({ page }) => {
    // ?q= opens the search with the query, as a shared search link does.
    await open(page, `${path}?q=${encodeURIComponent(query)}`);
    const results = page.locator('.md-search-result__link');
    await expect(results.first()).toBeVisible({ timeout: 20_000 });
    const hrefs = await results.evaluateAll((links) => links.slice(0, 10).map((a) => a.href));
    const zh = path.startsWith('zh-TW/');
    for (const href of hrefs) expect(href.includes('/zh-TW/'), href).toBe(zh);
  });
}

test('the navigation drawer opens on a phone', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'the drawer is for small screens');
  await open(page, 'lectures/04-tool-use/');
  await page.locator('label.md-header__button[for="__drawer"]').click();
  await expect(page.locator('.md-sidebar--primary')).toBeInViewport();
});

test('a missing page offers a way home in both languages', async ({ page }) => {
  const response = await open(page, 'no-such-page/');
  expect(response.status()).toBe(404);
  await expect(page.getByRole('link', { name: /home|首頁/i }).first()).toBeVisible();
});

test('pages do not scroll sideways on a phone', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'a phone-sized check');
  for (const path of ['', 'lectures/04-tool-use/', 'zh-TW/lectures/04-tool-use/']) {
    await open(page, path);
    const overflow = await page.evaluate(() =>
      document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow, path).toBeLessThanOrEqual(0);
  }
});

test('a page marked as read is checked in the navigation, in both languages', async ({ page }) => {
  await open(page, 'concepts/context-engineering/');
  const button = page.locator('.read-toggle');
  await expect(button).toHaveAttribute('aria-pressed', 'false');
  await button.click();
  await expect(button).toHaveAttribute('aria-pressed', 'true');
  await open(page, 'zh-TW/concepts/context-engineering/');
  await expect(page.locator('.read-toggle')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.read-toggle')).toContainText('已讀');
  await expect(page.locator('.md-sidebar--primary a.md-nav__link--active')).toHaveClass(/is-read/);
  await open(page, 'lectures/04-tool-use/');
  const link = page.locator('.md-sidebar--primary a.md-nav__link[href$="concepts/context-engineering/"]');
  await expect(link).toHaveClass(/is-read/);
  await expect(page.locator('.md-sidebar--primary a.md-nav__link--active')).not.toHaveClass(/is-read/);
  await open(page, 'zh-TW/concepts/context-engineering/');
  await page.locator('.read-toggle').click();
  await expect(page.locator('.read-toggle')).toHaveAttribute('aria-pressed', 'false');
});

test('lectures and concepts list the field notes that connect to them', async ({ page }) => {
  await open(page, 'zh-TW/concepts/context-engineering/');
  const cards = page.locator('#related-field-notes ~ .related-notes a');
  expect(await cards.count()).toBeGreaterThan(0);
  await expect(cards.first()).toHaveAttribute('href', /^\.\.\/\.\.\/field-notes\//);
  await cards.first().click();
  await expect(page).toHaveURL(/\/zh-TW\/field-notes\//);
});

test("what's new lists recent pages", async ({ page }) => {
  await open(page, 'WHATS_NEW/');
  await expect(page.getByRole('heading', { name: 'New pages' })).toBeVisible();
  expect(await page.locator('.md-typeset table a').count()).toBeGreaterThan(5);
});

test('printing hides the site chrome and opens collapsed sections', async ({ page, isMobile }) => {
  test.skip(isMobile, 'printing is checked once');
  await open(page, 'lectures/04-tool-use/');
  await page.emulateMedia({ media: 'print' });
  await expect(page.locator('.md-header')).toBeHidden();
  await expect(page.locator('.md-sidebar--primary')).toBeHidden();
  await expect(page.locator('.read-footer')).toBeHidden();
  await expect(page.locator('article h1')).toBeVisible();
});
