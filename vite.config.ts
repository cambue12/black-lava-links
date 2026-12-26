import { defineConfig } from 'vite';
export default defineConfig({ build: { outDir: 'dist/site', rollupOptions: { input: 'viewer.html' } } });
