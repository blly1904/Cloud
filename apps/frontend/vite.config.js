import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'
import viteCompression from 'vite-plugin-compression'

export default defineConfig({
  base: process.env.VITE_BASE_PATH || '/',
  plugins: [
    vue(),
    viteCompression({
      algorithm: 'gzip',
      ext: '.gz',
    }),
  ],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          'tdesign': ['tdesign-vue-next'],
          'echarts': ['echarts'],
          'vendor': ['vue', 'vue-router', 'pinia', 'axios'],
          'editor': ['@tiptap/vue-3', '@tiptap/starter-kit'],
          'xlsx': ['xlsx'],
        }
      }
    },
    chunkSizeWarningLimit: 500,
  },
  server: {
    port: 3000,
    host: '0.0.0.0',
    allowedHosts: ['1009lzhp40750.vicp.fun'],
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      }
    },
    headers: {
      'Cache-Control': 'no-cache, no-store, must-revalidate'
    }
  }
})
