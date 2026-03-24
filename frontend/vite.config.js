import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/sensors': 'http://localhost:8000',
      '/predict': 'http://localhost:8000',
      '/alerts': 'http://localhost:8000',
      '/maintenance': 'http://localhost:8000',
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
      },
    },
  },
})
