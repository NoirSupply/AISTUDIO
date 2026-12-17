import { createRoot } from 'react-dom/client';
import App from './App.tsx';
import { initLabCoreGlobal } from './core/labCore.ts';
import './index.css';

// Exponer fuente única de catálogo en window.__LAB_CORE__
initLabCoreGlobal();

// Registro de sw.js estrictamente en HTTPS producción (respeta flujo sin caché en dev)
if (
  import.meta.env.PROD &&
  typeof window !== 'undefined' &&
  window.location.protocol === 'https:' &&
  'serviceWorker' in navigator
) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {});
  });
}

createRoot(document.getElementById('root')!).render(<App />);
