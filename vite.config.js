import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Vercel exposes the production hostname at build time; fall back to a
// predictable default so the social meta tags are always absolute URLs.
const siteUrl = (
  process.env.SITE_URL ||
  (process.env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}` : 'https://shyammohan-dev.vercel.app')
).replace(/\/$/, '');

export default defineConfig({
  plugins: [
    react(),
    {
      name: 'site-url',
      transformIndexHtml: (html) => html.replaceAll('__SITE_URL__', siteUrl),
    },
  ],
  build: {
    chunkSizeWarningLimit: 1000,
    rollupOptions: {
      output: {
        manualChunks(id) {
          // Post-processing is loaded on demand (see Experience.jsx), so it must not be pulled into r3f.
          if (id.includes('node_modules/postprocessing') || id.includes('node_modules/@react-three/postprocessing')) return undefined;
          if (id.includes('node_modules/three/')) return 'three';
          if (id.includes('node_modules/@react-three') || id.includes('node_modules/three-stdlib') || id.includes('node_modules/troika')) return 'r3f';
          if (id.includes('node_modules/gsap') || id.includes('node_modules/@gsap')) return 'gsap';
          return undefined;
        },
      },
    },
  },
});
