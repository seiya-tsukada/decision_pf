import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// In local dev, proxy /api to FastAPI so the frontend can use same-origin paths
// (matching the Vercel deployment where /api/* is served by the Python function).
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': process.env.VITE_DEV_API_PROXY || 'http://localhost:8000',
    },
  },
});
