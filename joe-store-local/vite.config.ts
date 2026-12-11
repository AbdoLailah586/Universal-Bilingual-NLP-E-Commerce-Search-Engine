import { defineConfig, Plugin } from 'vite';
import react from '@vitejs/plugin-react';

function slimSeedCatalogPlugin(): Plugin {
  return {
    name: 'slim-seed-catalog-plugin',
    enforce: 'pre',
    resolveId(source, importer) {
      if (
        importer &&
        source.endsWith('/data/seedProducts') &&
        !source.includes('?fallback')
      ) {
        return '\0virtual:empty-seed-products';
      }
      return null;
    },
    load(id) {
      if (id === '\0virtual:empty-seed-products') {
        return 'export const initialProducts = [];';
      }
      return null;
    }
  };
}

export default defineConfig({
  plugins: [slimSeedCatalogPlugin(), react()],
  server: {
    port: 5174,
    open: false,
    host: true,
    proxy: {
      '/api': 'http://127.0.0.1:8000',
      '/stores': 'http://127.0.0.1:8000'
    }
  },
  build: {
    copyPublicDir: false,
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks: {
          'vendor-react': ['react', 'react-dom'],
          'vendor-icons': ['lucide-react'],
          'vendor-excel': ['read-excel-file/browser', 'write-excel-file/browser'],
        }
      }
    },
    chunkSizeWarningLimit: 1200
  }
});
