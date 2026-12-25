import { expect, test } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

const chapters = '.hud__chapter-btn';
const app = '.app';
const hero = '**/models/businessman.glb.txt';
const heroFallback = '**/models/shyam_avatar.glb';
const lite = '.lite';

async function enter(page, tier) {
  await page.goto(`./?tier=${tier}`);
  await page.getByRole('button', { name: 'Enter My World' }).click();
  await expect(page.locator(app)).toHaveAttribute('data-entered', 'true');
}

test('seven chapters, rapid selection, and every project drawer', async ({ page }) => {
  test.setTimeout(150_000);
  await page.setViewportSize({ width: 1024, height: 650 });
  await enter(page, 'balanced');
  for (const index of [1, 2, 3, 4, 5, 6, 0]) {
    await page.locator(chapters).nth(index).click();
    await expect(page.locator(app)).toHaveAttribute('data-chapter', String(index));
  }
  await page.locator(chapters).nth(1).click();
  await page.locator(chapters).nth(6).click();
  await expect(page.locator(app)).toHaveAttribute('data-chapter', '6');
  const button = page.getByRole('button', { name: 'Projects', exact: true });
  for (const name of ['AI MediBridge', 'Civic Lens AI', 'DigiMARG', 'NamasteStay']) {
    await button.click();
    await page.locator('#portfolio-shortcuts').getByRole('button', { name: new RegExp(name) }).click();
    await expect(page.getByRole('dialog', { name })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Close details' })).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(button).toBeFocused();
  }
  const caseFile = page.getByRole('button', { name: /Case File/ });
  await caseFile.click();
  await page.keyboard.press('Escape');
  await expect(caseFile).toBeFocused();
});

test('responsive navigation, fast access, and keyboard disclosure', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('./?tier=low');
  await page.getByRole('button', { name: /Direct to Projects/ }).click();
  await expect(page.locator(app)).toHaveAttribute('data-chapter', '2');
  for (const width of [320, 375, 390, 430, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 844 });
    const bounds = await page.locator('.hud__actions .chip').evaluateAll((controls) =>
      controls.map((control) => control.getBoundingClientRect().right));
    expect(Math.max(...bounds)).toBeLessThan(width);
  }
  for (const width of [360, 390, 430]) {
    await page.setViewportSize({ width, height: 844 });
    const boxes = await page.locator('.hud__top .brand, .hud__actions .chip, .mobile-nav').evaluateAll((els) =>
      els.map((el) => { const r = el.getBoundingClientRect(); return { left: r.left, right: r.right }; }));
    for (const box of boxes) {
      expect(box.left).toBeGreaterThanOrEqual(0);
      expect(box.right).toBeLessThanOrEqual(width);
    }
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow).toBeLessThanOrEqual(0);
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.locator('.mobile-nav')).toBeVisible();
  await expect(page.locator('.hud__hint-touch')).toBeVisible();
  await expect(page.locator('.hud__hint-desktop')).toBeHidden();
  await expect.poll(async () => page.locator('.tag').evaluateAll((tags) =>
    tags.filter((tag) => Number(getComputedStyle(tag).opacity) > 0.3)
      .every((tag) => { const r = tag.getBoundingClientRect(); return r.left >= 0 && r.right <= window.innerWidth; })))
    .toBe(true);
  await page.getByRole('button', { name: 'Next chapter' }).click();
  await expect(page.locator(app)).toHaveAttribute('data-chapter', '3');
  await page.getByRole('button', { name: 'Previous chapter' }).click();
  await expect(page.locator(app)).toHaveAttribute('data-chapter', '2');
  // Controller: big hold-to-travel buttons inside the phone viewport.
  const controller = page.locator('.controller');
  await expect(controller).toBeVisible();
  const cBox = await controller.boundingBox();
  expect(cBox.x).toBeGreaterThanOrEqual(0);
  expect(cBox.x + cBox.width).toBeLessThanOrEqual(390);
  expect(cBox.y + cBox.height).toBeLessThanOrEqual(844);
  const fwd = page.getByRole('button', { name: 'Hold to travel forward' });
  const back = page.getByRole('button', { name: 'Hold to travel back' });
  const fwdBox = await fwd.boundingBox();
  expect(fwdBox.width).toBeGreaterThanOrEqual(56);
  expect(fwdBox.height).toBeGreaterThanOrEqual(56);
  const y0 = await page.evaluate(() => window.scrollY);
  await fwd.dispatchEvent('pointerdown');
  await page.waitForTimeout(900);
  await fwd.dispatchEvent('pointerup');
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBeGreaterThan(y0 + 100);
  const y1 = await page.evaluate(() => window.scrollY);
  await back.dispatchEvent('pointerdown');
  await page.waitForTimeout(900);
  await back.dispatchEvent('pointerup');
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBeLessThan(y1 - 100);
  await page.getByRole('button', { name: 'Next chapter' }).click();
  await expect(page.locator(app)).toHaveAttribute('data-chapter', '3');
  await page.getByRole('button', { name: 'Previous chapter' }).click();
  await expect(page.locator(app)).toHaveAttribute('data-chapter', '2');
  const button = page.getByRole('button', { name: 'Projects', exact: true });
  await button.focus();
  await page.keyboard.press('Enter');
  await page.keyboard.press('Tab');
  await expect(page.locator('#portfolio-shortcuts').getByRole('button', { name: /AI MediBridge/ })).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(button).toBeFocused();
  await expect(button).toHaveAttribute('aria-expanded', 'false');
  await expect(page.locator(app)).toHaveAttribute('data-chapter', '2');
  await page.getByRole('button', { name: /Skip/ }).click();
  await expect(page.locator(app)).toHaveAttribute('data-chapter', '3');
  const { violations } = await new AxeBuilder({ page }).include('.hud__top')
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
  expect(violations).toEqual([]);
});

test('waiting for the avatar keeps entry disabled and Lite available', async ({ page }) => {
  await page.route(hero, () => {});
  await page.goto('./?tier=low', { waitUntil: 'domcontentloaded' });
  await expect(page.locator('.enter--primary')).toBeDisabled();
  await page.getByRole('button', { name: 'Open Lite portfolio' }).click();
  await expect(page.locator(lite)).toBeVisible();
});

test('asset failure and WebGL context loss fall back to Lite', async ({ page }) => {
  await page.route(hero, (route) => route.abort());
  await page.route(heroFallback, (route) => route.abort());
  await page.goto('./?tier=low', { waitUntil: 'domcontentloaded' });
  await expect(page.getByText(/The 3D scene could not continue/)).toBeVisible();
  await page.unroute(hero);
  await page.unroute(heroFallback);
  await enter(page, 'low');
  await page.locator('canvas').dispatchEvent('webglcontextlost', { cancelable: true });
  await expect(page.getByText(/The 3D scene could not continue/)).toBeVisible();
});

test('unsupported WebGL exposes the portfolio and reduced motion stays in Lite', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('./');
  await expect(page.getByText(/prefers reduced motion/)).toBeVisible();
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.addInitScript(() => {
    const original = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (kind, ...options) {
      return kind.startsWith('webgl') ? null : original.call(this, kind, ...options);
    };
  });
  await page.reload();
  await expect(page.getByText(/could not start WebGL/)).toBeVisible();
});

test('Lite deep links, résumé, contact validation, and accessibility', async ({ page }) => {
  await page.goto('./lite/#l-contact');
  await expect(page.locator('canvas')).toHaveCount(0);
  await page.getByRole('button', { name: 'Send message' }).click();
  await expect(page.getByLabel('Name')).toBeFocused();
  await expect(page.locator('.field__err')).toHaveCount(3);
  const download = page.waitForEvent('download');
  await page.getByRole('link', { name: 'Résumé', exact: true }).click();
  expect((await download).suggestedFilename()).toBe('resume.pdf');
  const { violations } = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
  expect(violations).toEqual([]);
});

test('project, Lite, and credits routes work with JavaScript disabled', async ({ browser, baseURL }) => {
  const context = await browser.newContext({ javaScriptEnabled: false, baseURL });
  const page = await context.newPage();
  try {
    for (const [slug, name] of [['medibridge', 'AI MediBridge'], ['civic', 'Civic Lens AI'], ['digimarg', 'DigiMARG'], ['namaste', 'NamasteStay']]) {
      await page.goto(`./projects/${slug}/`);
      await expect(page.getByRole('heading', { level: 1, name })).toBeVisible();
      await expect(page.locator('link[rel="canonical"]')).toHaveAttribute('href', new RegExp(`/projects/${slug}/$`));
    }
    await page.goto('./lite/');
    await expect(page.locator('.lite__project')).toHaveCount(4);
    await page.goto('./credits/');
    await expect(page.getByRole('heading', { name: 'Asset credits' })).toBeVisible();
  } finally {
    await context.close();
  }
});

test('professional and Lite views do not overflow on a phone', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  for (const url of ['./?view=professional', './lite/']) {
    await page.goto(url);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow).toBeLessThanOrEqual(0);
  }
});
