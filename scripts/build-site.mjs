import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve, join } from 'node:path';
import { build, createServer } from 'vite';
import { siteDescription, siteTitle, siteUrl } from '../vite.config.js';

const outDir = resolve(process.argv[2] === '--outDir' ? process.argv[3] : 'dist');
await build({ build: { outDir } });

const renderer = await createServer({ server: { middlewareMode: true, watch: null, hmr: false }, appType: 'custom' });
let pages;
try {
  const { renderPages } = await renderer.ssrLoadModule('/src/prerender.jsx');
  pages = renderPages({ title: siteTitle, description: siteDescription });
} finally {
  await renderer.close();
}

const template = await readFile(join(outDir, 'index.html'), 'utf8');
const escape = (value) => value.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
for (const { path, title, description, markup } of pages) {
  const folder = join(outDir, path);
  const html = template
    .replaceAll('__PAGE_TITLE__', () => escape(title))
    .replaceAll('__PAGE_DESCRIPTION__', () => escape(description))
    .replaceAll('__PAGE_URL__', () => escape(new URL(path, siteUrl).href))
    .replace('<div id="root"></div>', () => `<div id="root">${markup}</div>`);
  await mkdir(folder, { recursive: true });
  await writeFile(join(folder, 'index.html'), html);
}
const sitemap = pages.map(({ path }) => `  <url><loc>${escape(new URL(path, siteUrl).href)}</loc></url>`).join('\n');
await writeFile(join(outDir, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${sitemap}\n</urlset>\n`);
await writeFile(join(outDir, 'robots.txt'), `User-agent: *\nAllow: /\nSitemap: ${new URL('sitemap.xml', siteUrl)}\n`);
await writeFile(join(outDir, '.nojekyll'), '');
if (process.env.GITHUB_SHA) await writeFile(join(outDir, 'build-revision.txt'), `${process.env.GITHUB_SHA}\n`);
