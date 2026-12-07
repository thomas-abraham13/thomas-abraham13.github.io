import { copyFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import routes from './src/profile/routes.json';

// GitHub Pages has no SPA rewrites. It does serve /projects from projects.html
// with a 200, so each known route gets a copy of the app shell under that name
// and React Router takes over from there. Anything else falls through to
// 404.html, which is also the app shell, so the NotFound page still renders
// (with a genuine 404 status).
const githubPagesRoutes = () => ({
  name: 'github-pages-routes',
  apply: 'build',
  async writeBundle({ dir }) {
    const shell = resolve(dir, 'index.html');
    const pages = routes.sections.map(({ path }) => `${path.replace(/^\//, '')}.html`);
    await Promise.all(
      [...pages, '404.html'].map((page) => copyFile(shell, resolve(dir, page))),
    );
  },
});

export default defineConfig({
  plugins: [react(), githubPagesRoutes()],
  build: {
    outDir: 'build',
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test/setup.js',
    css: false,
  },
});
