import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode }) => ({
  plugins: [react()],
  optimizeDeps: {
    include: [
      'react',
      'react-dom',
      'react-dom/client',
      'react/jsx-runtime',
      'react/jsx-dev-runtime',
      '@tanstack/react-query',
      'lucide-react',
      'cytoscape',
      'react-markdown',
      'remark-gfm',
      'remark-math',
      'rehype-katex',
      '@codemirror/state',
      '@codemirror/view',
      '@codemirror/lang-python',
      '@codemirror/language',
      '@lezer/highlight',
    ],
  },
  server: {
    proxy: {
      '/api': {
        target: loadEnv(mode, '.', 'LAB_').LAB_BACKEND || 'http://127.0.0.1:8000',
        rewrite: (path) => path.replace(/^\/api(?!\/v1\/)/, ''),
      },
    },
  },
}))
