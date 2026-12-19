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
  const [monoTheme, setMonoTheme] = useState(false);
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

  const pushThemeToFrame = (isMono: boolean) => {
    try {
      const root = iframeRef.current?.contentDocument?.documentElement;
      if (root) {
        if (isMono) root.setAttribute('data-theme', 'mono');
        else root.removeAttribute('data-theme');
      }
      iframeRef.current?.contentWindow?.postMessage(
        { type: 'uni-preview-mono', mono: isMono },
        '*'
      );
    } catch {
      // Ignore cross-frame access errors
    }
  };

  useEffect(() => {
    pushOfflineToFrame(isOffline);
    pushThemeToFrame(monoTheme);
  }, [isOffline, monoTheme, tab, frameMode]);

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
      <header className="z-40 shrink-0 border-b border-[#1c1c1f] bg-black">
        <div className="mx-auto flex h-[44px] max-w-[1120px] items-center justify-between gap-2 px-3 sm:gap-6 sm:px-5">
          {/* Zona 1: Wordmark compacto */}
          <button
            type="button"
            onClick={returnToCatalogHome}
            className="text-[13px] sm:text-[14px] font-semibold tracking-tight text-[#fafafa] whitespace-nowrap shrink-0 transition-colors hover:text-[#a1a1aa]"
          >
            UNI <span className="hidden min-[390px]:inline">2027-1</span>
          </button>

          {/* Zona 2: Enlaces limpios */}
          <nav
            aria-label="Navegación principal"
            className="flex items-center gap-3 sm:gap-5 text-[12px] sm:text-[13px] font-medium"
          >
            <button
              type="button"
              onClick={() => setTab('live')}
              className={`border-b-2 py-1 whitespace-nowrap shrink-0 transition-colors ${
                tab === 'live'
                  ? 'border-[#fafafa] text-[#fafafa]'
                  : 'border-transparent text-[#a1a1aa] hover:text-[#fafafa]'
              }`}
            >
              <span className="sm:hidden">Vista Real</span>
              <span className="hidden sm:inline">Vista Real (22 Labs)</span>
            </button>
            <button
              type="button"
              onClick={() => setTab('guide')}
              className={`border-b-2 py-1 whitespace-nowrap shrink-0 transition-colors ${
                tab === 'guide'
                  ? 'border-[#fafafa] text-[#fafafa]'
                  : 'border-transparent text-[#a1a1aa] hover:text-[#fafafa]'
              }`}
            >
              Prompts
            </button>
          </nav>

          {/* Zona 3: Indicador de conexión compacto (nunca se corta en 360-390px) */}
          <div className="flex items-center shrink-0">
            <button
              type="button"
              onClick={() => setSimulatedOffline((v) => !v)}
              aria-pressed={simulatedOffline}
              aria-label={isOffline ? 'Sin conexión, pulsar para volver en línea' : 'En línea, pulsar para probar modo offline'}
              className={`inline-flex h-[30px] items-center gap-1.5 rounded-md border px-2 sm:px-2.5 text-[11.5px] font-medium whitespace-nowrap shrink-0 transition-colors ${
                isOffline
                  ? 'border-[#c88352]/50 bg-[#c88352]/10 text-[#c88352]'
                  : 'border-[#1c1c1f] bg-black text-[#a1a1aa] hover:border-[#34343a] hover:text-[#fafafa]'
              }`}
            >
              {isOffline ? (
                <>
                  <WifiOff className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                  <span className="hidden sm:inline">Offline</span>
                </>
              ) : (
                <>
                  <Wifi className="h-3.5 w-3.5 shrink-0 text-[#7fa8c9]" aria-hidden="true" />
                  <span className="hidden sm:inline">En línea</span>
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
              <span className="text-zinc-400 truncate">22 labs offline + Three.js 3D + KaTeX</span>
            </div>

            <div className="flex items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={() => setMonoTheme((v) => !v)}
                aria-pressed={monoTheme}
                className={`inline-flex h-[28px] items-center gap-1 rounded-md border px-2.5 text-[11.5px] whitespace-nowrap transition-colors ${
                  monoTheme
                    ? 'border-[#ededed] bg-[#ededed] text-black font-medium'
                    : 'border-white/10 bg-[#111114] text-zinc-300 hover:border-white/25 hover:text-white'
                }`}
              >
                <span>{monoTheme ? 'Mono: ON' : 'Tema Mono'}</span>
              </button>
              <button
                type="button"
                onClick={() => {
                  setTab('live');
                  setCurrentRouteLabel('fisica_s16_fem_potencial_lab.html');
                  if (iframeRef.current) {
                    iframeRef.current.src = '/live/fisica_s16_fem_potencial_lab.html?v=21';
                  }
                }}
                className="inline-flex h-[28px] items-center gap-1 rounded-md border border-white/10 bg-[#111114] px-2.5 text-[11.5px] text-zinc-200 hover:border-white/25 hover:text-white whitespace-nowrap"
              >
                <span>Piloto FEM S16</span>
              </button>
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
                  onLoad={() => { pushOfflineToFrame(isOffline); pushThemeToFrame(monoTheme); }}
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
              onLoad={() => { pushOfflineToFrame(isOffline); pushThemeToFrame(monoTheme); }}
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
