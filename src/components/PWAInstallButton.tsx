import React, { useState } from 'react';
import { Download, Share, X } from 'lucide-react';
import { usePWAInstall } from '../hooks/usePWAInstall';

interface PWAInstallButtonProps {
  compact?: boolean;
}

export const PWAInstallButton: React.FC<PWAInstallButtonProps> = ({ compact = false }) => {
  const { isInstallable, isInstalled, isIOS, install } = usePWAInstall();
  const [showGuide, setShowGuide] = useState(false);

  if (isInstalled) {
    return null;
  }

  const handleClick = async () => {
    if (isInstallable) {
      await install();
      return;
    }
    setShowGuide(true);
  };

  return (
    <>
      <button
        type="button"
        onClick={handleClick}
        className={`inline-flex items-center gap-1.5 rounded-lg border border-white/15 bg-white/[0.04] font-medium text-zinc-100 transition-colors duration-150 hover:border-blue-400/50 hover:bg-blue-400/10 whitespace-nowrap shrink-0 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-400 ${
          compact ? 'min-h-[34px] px-2.5 text-xs' : 'min-h-[38px] px-3 text-xs'
        }`}
        aria-label="Instalar aplicación UNI Labs"
      >
        {isIOS ? <Share className="h-3.5 w-3.5 text-blue-400" /> : <Download className="h-3.5 w-3.5 text-blue-400" />}
        <span>{isIOS ? 'Instalar en iOS' : 'Instalar App'}</span>
      </button>

      {showGuide && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm"
          role="dialog"
          aria-modal="true"
          aria-labelledby="pwa-guide-title"
          onClick={() => setShowGuide(false)}
        >
          <div
            className="w-full max-w-sm rounded-xl border border-white/15 bg-[#0b0c10] p-5 text-zinc-200 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-4">
              <h3 id="pwa-guide-title" className="text-base font-semibold text-white">
                Instalar UNI 2027-1 Labs
              </h3>
              <button
                type="button"
                onClick={() => setShowGuide(false)}
                className="flex h-8 w-8 items-center justify-center rounded-lg text-zinc-400 transition-colors hover:bg-white/10 hover:text-white"
                aria-label="Cerrar guía de instalación"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            {isIOS ? (
              <ol className="mt-3 space-y-2.5 text-sm text-zinc-300">
                <li>
                  1. Toca el botón <strong className="text-white">Compartir</strong> en la barra inferior de Safari.
                </li>
                <li>
                  2. Desliza hacia abajo y selecciona <strong className="text-white">Añadir a pantalla de inicio</strong>.
                </li>
                <li>
                  3. Pulsa <strong className="text-white">Añadir</strong> para abrirlo a pantalla completa AMOLED sin conexión.
                </li>
              </ol>
            ) : (
              <div className="mt-3 space-y-3 text-sm text-zinc-300">
                <p>
                  En Android (Chrome / Edge) o escritorio, el botón activa el diálogo nativo de instalación cuando el sitio corre en HTTPS con su manifiesto PWA.
                </p>
                <div className="rounded-lg border border-white/10 bg-black/60 p-3 text-xs text-zinc-400 space-y-1.5">
                  <p className="font-medium text-zinc-200">En iPhone / iPad (Safari):</p>
                  <p>1. Pulsa Compartir en la barra del navegador.</p>
                  <p>2. Elige Añadir a pantalla de inicio.</p>
                </div>
              </div>
            )}

            <button
              type="button"
              onClick={() => setShowGuide(false)}
              className="mt-4 min-h-[40px] w-full rounded-lg border border-white/15 bg-white/[0.06] text-sm font-medium text-white transition-colors hover:bg-white/[0.12]"
            >
              Entendido
            </button>
          </div>
        </div>
      )}
    </>
  );
};
