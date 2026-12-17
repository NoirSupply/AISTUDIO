import { useEffect, useRef, useState } from 'react';
import { Monitor, RotateCcw, Smartphone, Wifi, WifiOff } from 'lucide-react';
import { SurgicalGuideView } from './components/SurgicalGuideView';
import { useOnlineStatus } from './hooks/useOnlineStatus';

type ShellTab = 'live' | 'guide';
type FrameMode = 'desktop' | 'mobile-390';

export default function App() {
  const [tab, setTab] = useState<ShellTab>('live');
  const [frameMode, setFrameMode] = useState<FrameMode>('desktop');
  const [simulatedOffline, setSimulatedOffline] = useState(false);
  const [frameKey, setFrameKey] = useState(0);
  const [currentRouteLabel, setCurrentRouteLabel] = useState('index.html');

  const iframeRef = useRef<HTMLIFrameElement>(null);
  const realOnline = useOnlineStatus();
  const isOffline = !realOnline || simulatedOffline;

  const pushOfflineToFrame = (offlineState: boolean) => {
    try {
      iframeRef.current?.contentWindow?.postMessage(
        { type: 'uni-preview-offline', offline: offlineState },
        '*'
      );
    } catch {
      // Ignore cross-frame messaging errors
    }
  };

  useEffect(() => {
    pushOfflineToFrame(isOffline);
  }, [isOffline, tab, frameMode]);

  useEffect(() => {
    const onMsg = (ev: MessageEvent) => {
      if (ev.data && ev.data.type === 'uni-live-nav' && typeof ev.data.path === 'string') {
        const clean = ev.data.path.split('/').pop() || 'index.html';
        setCurrentRouteLabel(clean);
      }
    };
    window.addEventListener('message', onMsg);
    return () => window.removeEventListener('message', onMsg);
  }, []);

  const returnToCatalogHome = () => {
    setTab('live');
    setCurrentRouteLabel('index.html');
    if (iframeRef.current) {
      iframeRef.current.src = '/live/index.html';
    } else {
      setFrameKey((k) => k + 1);
    }
  };

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-black text-zinc-200">
      {/* Top Bar Contract: 3 zonas en una fila compacta */}
      <header className="z-40 shrink-0 border-b border-white/[0.085] bg-[#060608]">
        <div className="mx-auto flex h-[48px] max-w-[1440px] items-center justify-between gap-4 px-4 sm:gap-8 sm:px-6">
          {/* Zona 1: Wordmark */}
          <button
            type="button"
            onClick={returnToCatalogHome}
            className="text-[15px] font-semibold tracking-tight text-zinc-100 whitespace-nowrap shrink-0 transition-colors hover:text-[#60a5fa]"
          >
            UNI 2027-1
          </button>

          {/* Zona 2: Enlaces limpios */}
          <nav
            aria-label="Navegación principal"
            className="flex items-center gap-5 text-[13px] font-medium"
          >
            <button
              type="button"
              onClick={() => setTab('live')}
              className={`border-b-2 py-1 whitespace-nowrap shrink-0 transition-colors ${
                tab === 'live'
                  ? 'border-[#3b82f6] text-zinc-100'
                  : 'border-transparent text-zinc-400 hover:text-zinc-200'
              }`}
            >
              Vista Real (19 Labs)
            </button>
            <button
              type="button"
              onClick={() => setTab('guide')}
              className={`border-b-2 py-1 whitespace-nowrap shrink-0 transition-colors ${
                tab === 'guide'
                  ? 'border-[#3b82f6] text-zinc-100'
                  : 'border-transparent text-zinc-400 hover:text-zinc-200'
              }`}
            >
              Prompts Antigravity
            </button>
          </nav>

          {/* Zona 3: Acción contextual (probar estado Offline) */}
          <div className="flex items-center shrink-0">
            <button
              type="button"
              onClick={() => setSimulatedOffline((v) => !v)}
              aria-pressed={simulatedOffline}
              className={`inline-flex min-h-[34px] items-center gap-1.5 rounded-lg border px-2.5 text-[12px] font-medium whitespace-nowrap shrink-0 transition-colors ${
                isOffline
                  ? 'border-amber-500/40 bg-amber-500/12 text-amber-300'
                  : 'border-white/10 bg-[#111114] text-zinc-300 hover:border-white/22 hover:text-white'
              }`}
            >
              {isOffline ? (
                <>
                  <WifiOff className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Offline</span>
                </>
              ) : (
                <>
                  <Wifi className="h-3.5 w-3.5 text-[#3b82f6]" aria-hidden="true" />
                  <span>Probar Offline</span>
                </>
              )}
            </button>
          </div>
        </div>
      </header>

      {/* Barra de viewport (solo escritorio en Vista Real; oculta en móvil real para pantalla completa) */}
      {tab === 'live' && (
        <div className="hidden md:block shrink-0 border-b border-white/[0.08] bg-[#08080a]">
          <div className="mx-auto flex max-w-[1440px] items-center justify-between gap-4 px-6 py-1.5 text-[12px] text-zinc-400">
            <div className="flex items-center gap-2 min-w-0 font-mono-sys">
              <span className="text-zinc-500">Activo:</span>
              <span className="truncate text-zinc-200">{currentRouteLabel}</span>
              <span className="text-zinc-700" aria-hidden="true">·</span>
              <span className="text-zinc-400 truncate">19 labs offline + Three.js 3D + KaTeX</span>
            </div>

            <div className="flex items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={returnToCatalogHome}
                className="inline-flex h-[28px] items-center gap-1 rounded-md border border-white/10 bg-[#111114] px-2 text-[11.5px] text-zinc-300 hover:border-white/22 hover:text-white whitespace-nowrap"
              >
                <RotateCcw className="h-3 w-3" aria-hidden="true" />
                <span>Inicio</span>
              </button>

              <div
                className="inline-flex items-center gap-0.5 rounded-lg border border-white/10 bg-[#050507] p-0.5"
                role="group"
                aria-label="Seleccionar ancho de prueba"
              >
                <button
                  type="button"
                  onClick={() => setFrameMode('desktop')}
                  aria-pressed={frameMode === 'desktop'}
                  className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-[11.5px] font-medium whitespace-nowrap transition-colors ${
                    frameMode === 'desktop'
                      ? 'bg-[#2563eb] text-white'
                      : 'text-zinc-400 hover:text-zinc-200'
                  }`}
                >
                  <Monitor className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Escritorio</span>
                </button>
                <button
                  type="button"
                  onClick={() => setFrameMode('mobile-390')}
                  aria-pressed={frameMode === 'mobile-390'}
                  className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-[11.5px] font-medium whitespace-nowrap transition-colors ${
                    frameMode === 'mobile-390'
                      ? 'bg-[#2563eb] text-white'
                      : 'text-zinc-400 hover:text-zinc-200'
                  }`}
                >
                  <Smartphone className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Móvil 390×844</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Área principal */}
      <main className="relative flex-1 min-h-0 bg-black">
        {tab === 'live' ? (
          frameMode === 'mobile-390' ? (
            <div className="flex h-full w-full items-start justify-center overflow-auto bg-[#060608] px-4 py-4">
              <div className="flex h-[min(844px,calc(100vh-116px))] w-[390px] max-w-full flex-col overflow-hidden rounded-[24px] border border-white/15 bg-black shadow-2xl">
                <div className="flex shrink-0 items-center justify-between border-b border-white/10 bg-[#0a0a0c] px-4 py-1.5 font-mono-sys text-[11px] text-zinc-400">
                  <span>390 × 844 · AMOLED</span>
                  <span>{isOffline ? 'Sin red' : 'Standalone'}</span>
                </div>
                <iframe
                  key={`mobile-${frameKey}`}
                  ref={iframeRef}
                  src="/live/index.html"
                  title="Vista previa móvil 390×844 de UNI 2027-1 Labs"
                  data-standalone="1"
                  onLoad={() => pushOfflineToFrame(isOffline)}
                  className="h-full w-full flex-1 border-0 bg-black"
                />
              </div>
            </div>
          ) : (
            <iframe
              key={`desktop-${frameKey}`}
              ref={iframeRef}
              src="/live/index.html"
              title="Vista previa en vivo de UNI 2027-1 Labs"
              data-standalone="1"
              onLoad={() => pushOfflineToFrame(isOffline)}
              className="h-full w-full border-0 bg-black"
            />
          )
        ) : (
          <div className="h-full overflow-y-auto">
            <SurgicalGuideView />
          </div>
        )}
      </main>
    </div>
  );
}
