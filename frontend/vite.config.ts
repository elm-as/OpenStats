/// <reference types="vitest" />
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig(({ mode }) => ({
  plugins: [react()],
  // Logiciel de bureau : chemins relatifs. Electron charge l'interface via
  // loadFile(), donc en file://, où « /assets/... » pointe vers la racine du disque.
  // En ligne : chemins absolus. Avec './', recharger /data/dictionnaire ou ouvrir
  // /share/... cherche les scripts dans /data/assets/ et la page reste blanche.
  base: mode === 'desktop' ? './' : '/',
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
      // Seulement les graphiques utilisés (voir le fichier), pas les 5 Mo de Plotly.
      'plotly.js/dist/plotly': path.resolve(__dirname, './src/lib/plotlyReduit.ts'),
    },
  },
  // En développement, les sources de Plotly lisent `global`, qui n'existe pas dans un navigateur.
  optimizeDeps: {
    esbuildOptions: { define: { global: 'globalThis' } },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test/setup.ts'],
    css: false,
    include: ['src/**/*.{test,spec}.{ts,tsx}'],
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true,
      },
    },
  },
  build: {
    chunkSizeWarningLimit: 2500,
    rollupOptions: {
      output: {
        manualChunks(id: string) {
          if (!id.includes('node_modules')) {
            return undefined;
          }
          // Normalize Windows path separators for deterministic cross-platform matching
          const normalized = id.replace(/\\/g, '/');

          // 1. Plotly scientific charting (noyau et types utilisés)
          if (normalized.includes('plotly.js') || normalized.includes('react-plotly')) {
            return 'vendor-plotly';
          }

          // 2. ReactFlow / @xyflow canvas graph engine (~300 kB)
          if (normalized.includes('@xyflow')) {
            return 'vendor-reactflow';
          }

          // 3. Monaco code editor (~1.5 MB)
          if (normalized.includes('@monaco-editor') || normalized.includes('monaco-editor')) {
            return 'vendor-monaco';
          }

          // 4. KaTeX mathematical formula rendering (~250 kB)
          if (normalized.includes('katex') || normalized.includes('react-katex')) {
            return 'vendor-katex';
          }

          // 5. Lucide icons (~38 kB)
          if (normalized.includes('lucide-react')) {
            return 'vendor-icons';
          }

          // 6. Core React & State runtime (~150 kB)
          if (
            normalized.includes('/react/') ||
            normalized.includes('/react-dom/') ||
            normalized.includes('/scheduler/') ||
            normalized.includes('/react-router/') ||
            normalized.includes('/react-router-dom/') ||
            normalized.includes('/@remix-run/router/') ||
            normalized.includes('/@reduxjs/toolkit/') ||
            normalized.includes('/react-redux/')
          ) {
            return 'vendor-react';
          }

          return undefined;
        },
      },
    },
  },
}));
