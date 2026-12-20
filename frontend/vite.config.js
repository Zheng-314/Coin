import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  // Production builds use same-origin API paths, including during local preview.
  preview: {
    proxy: {
      '/api': 'http://127.0.0.1:5001',
      '^/predict$': { target: 'http://127.0.0.1:5001', bypass: req => req.method === 'GET' ? '/index.html' : undefined },
    },
  },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
})
