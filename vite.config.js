import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export const productionOrigin = 'https://shyammohanvis.github.io/shyammohan-dev/';
export const siteUrl = new URL(process.env.SITE_URL || productionOrigin);
siteUrl.pathname = siteUrl.pathname.replace(/\/?$/, '/');
export const siteTitle = 'SHYAM — Shyam Mohan Vishwakarma · Full-stack developer';
export const siteDescription = 'An interactive 3D portfolio by Shyam Mohan Vishwakarma, featuring AI MediBridge, Civic Lens AI, DigiMARG and NamasteStay.';

export default defineConfig(({ command }) => ({
  base: process.env.SITE_URL ? siteUrl.pathname : '/',
  plugins: [
    react(),
    {
      name: 'site-url',
      transformIndexHtml(html) {
        html = html.replaceAll('__SITE_URL__', siteUrl.href.slice(0, -1));
        return command === 'build' ? html : html
          .replaceAll('__PAGE_TITLE__', siteTitle)
          .replaceAll('__PAGE_DESCRIPTION__', siteDescription)
          .replaceAll('__PAGE_URL__', siteUrl.href);
      },
    },
  ],
  build: { chunkSizeWarningLimit: 1000 },
}));
