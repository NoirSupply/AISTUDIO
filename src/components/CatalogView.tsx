import React, { useEffect, useMemo, useRef, useState } from 'react';
import { ArrowUpRight, Clock, Search, WifiOff, X } from 'lucide-react';
import {
  COURSES,
  CourseName,
  LAB_CATALOG,
  LabItem,
  matchesLabQuery,
} from '../core/labCore';
import { PWAInstallButton } from './PWAInstallButton';

export type ScopeFilter = 'all' | 'S14' | 'S15' | 'S16' | 'Animados' | 'Ejercicios';

interface CatalogViewProps {
  recentFiles: string[];
  isOffline: boolean;
  compactFrame: boolean;
  onOpenLab: (file: string) => void;
  onClearRecent: () => void;
}

export const CatalogView: React.FC<CatalogViewProps> = ({
  recentFiles,
  isOffline,
  compactFrame,
  onOpenLab,
  onClearRecent,
}) => {
  const [query, setQuery] = useState('');
  const [courseFilter, setCourseFilter] = useState<'all' | CourseName>('all');
  const [scopeFilter, setScopeFilter] = useState<ScopeFilter>('all');
  const searchInputRef = useRef<HTMLInputElement>(null);

  // Atajo "/" en PC para enfocar búsqueda y Escape para limpiar
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      const isTyping =
        target &&
        (target.tagName === 'INPUT' ||
          target.tagName === 'TEXTAREA' ||
          target.isContentEditable);

      if (e.key === '/' && !isTyping && !e.metaKey && !e.ctrlKey && !e.altKey) {
        e.preventDefault();
        searchInputRef.current?.focus();
      } else if (e.key === 'Escape' && document.activeElement === searchInputRef.current) {
        if (query) {
          setQuery('');
        } else {
          searchInputRef.current?.blur();
        }
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [query]);

  const recentLabs = useMemo(() => {
    const byFile = new Map(LAB_CATALOG.map((item) => [item.file, item]));
    return recentFiles
      .map((f) => byFile.get(f))
      .filter((item): item is LabItem => Boolean(item));
  }, [recentFiles]);

  const filteredLabs = useMemo(() => {
    return LAB_CATALOG.filter((lab) => {
      if (courseFilter !== 'all' && lab.course !== courseFilter) return false;
      if (scopeFilter === 'S14' && lab.week !== 'S14') return false;
      if (scopeFilter === 'S15' && lab.week !== 'S15') return false;
      if (scopeFilter === 'S16' && lab.week !== 'S16') return false;
      if (scopeFilter === 'Animados' && lab.group !== 'Animados') return false;
      if (scopeFilter === 'Ejercicios' && lab.group !== 'Ejercicios') return false;
      if (!matchesLabQuery(lab, query)) return false;
      return true;
    });
  }, [courseFilter, scopeFilter, query]);

  const hasActiveFilters =
    query.trim().length > 0 || courseFilter !== 'all' || scopeFilter !== 'all';

  const resetFilters = () => {
    setQuery('');
    setCourseFilter('all');
    setScopeFilter('all');
    searchInputRef.current?.focus();
  };

  return (
    <div
      className={`mx-auto w-full bg-black text-zinc-200 ${
        compactFrame ? 'px-3.5 py-4' : 'max-w-[980px] px-4 py-5 sm:px-6 sm:py-7'
      }`}
    >
      {/* Cabecera compacta AMOLED */}
      <header className="flex flex-wrap items-center justify-between gap-2.5 border-b border-white/10 pb-3.5">
        <div className="min-w-0">
          <h1
            className={`font-semibold tracking-[0.02em] text-white ${
              compactFrame ? 'text-[17px]' : 'text-[19px] sm:text-[21px]'
            }`}
            style={{ textWrap: 'balance' }}
          >
            UNI 2027-1 • Labs Interactivos
          </h1>
          <div className="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 font-mono-sys text-[12px] text-zinc-400">
            <span>
              {filteredLabs.length} de {LAB_CATALOG.length} disponibles
            </span>
            {isOffline && (
              <>
                <span aria-hidden="true">·</span>
                <span className="inline-flex items-center gap-1 text-amber-400">
                  <WifiOff className="h-3 w-3" aria-hidden="true" />
                  <span>Offline</span>
                </span>
              </>
            )}
          </div>
        </div>

        <PWAInstallButton compact={compactFrame} />
      </header>

      {/* Buscador instantáneo + filtros compactos de 1 toque */}
      <section aria-label="Búsqueda y filtros" className="mt-4 space-y-2.5">
        <div className="relative">
          <Search
            className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-500"
            aria-hidden="true"
          />
          <input
            ref={searchInputRef}
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Buscar tema, fórmula o curso (ej. euler, ph, dipolo)..."
            aria-label="Buscar laboratorio"
            className="min-h-[42px] w-full rounded-lg border border-white/12 bg-white/[0.03] pl-9 pr-14 text-[14px] text-white placeholder:text-zinc-500 transition-colors focus:border-blue-400/60 focus:bg-white/[0.05] focus:outline-none"
          />
          {query ? (
            <button
              type="button"
              onClick={() => {
                setQuery('');
                searchInputRef.current?.focus();
              }}
              className="absolute right-1.5 top-1/2 flex h-8 w-8 -translate-y-1/2 items-center justify-center rounded-md text-zinc-400 transition-colors hover:bg-white/10 hover:text-white"
              aria-label="Limpiar búsqueda"
            >
              <X className="h-4 w-4" />
            </button>
          ) : (
            !compactFrame && (
              <kbd
                className="pointer-events-none absolute right-2.5 top-1/2 hidden -translate-y-1/2 rounded border border-white/12 bg-white/[0.04] px-1.5 py-0.5 font-mono-sys text-[11px] text-zinc-500 sm:inline-block"
                aria-hidden="true"
              >
                /
              </kbd>
            )
          )}
        </div>

        {/* Fila horizontal desplazable de Cursos */}
        <div
          className="no-scrollbar -mx-1 flex items-center gap-1.5 overflow-x-auto px-1 pb-0.5"
          role="group"
          aria-label="Filtrar por curso"
        >
          <button
            type="button"
            onClick={() => setCourseFilter('all')}
            aria-pressed={courseFilter === 'all'}
            className={`min-h-[36px] whitespace-nowrap shrink-0 rounded-lg border px-3 text-[13px] font-medium transition-colors duration-150 ${
              courseFilter === 'all'
                ? 'border-blue-400/50 bg-blue-400/14 text-blue-200'
                : 'border-white/10 bg-white/[0.025] text-zinc-400 hover:border-white/20 hover:text-zinc-200'
            }`}
          >
            Todos
          </button>
          {COURSES.map((course) => {
            const active = courseFilter === course;
            return (
              <button
                key={course}
                type="button"
                onClick={() => setCourseFilter(active ? 'all' : course)}
                aria-pressed={active}
                className={`min-h-[36px] whitespace-nowrap shrink-0 rounded-lg border px-3 text-[13px] font-medium transition-colors duration-150 ${
                  active
                    ? 'border-blue-400/50 bg-blue-400/14 text-blue-200'
                    : 'border-white/10 bg-white/[0.025] text-zinc-400 hover:border-white/20 hover:text-zinc-200'
                }`}
              >
                {course}
              </button>
            );
          })}
        </div>

        {/* Fila compacta de Semana / Tipo */}
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div
            className="inline-flex items-center gap-1 rounded-lg border border-white/10 bg-white/[0.025] p-1"
            role="group"
            aria-label="Filtrar por semana o tipo"
          >
            {(
              [
                { id: 'all', label: 'Todas' },
                { id: 'S14', label: 'S14' },
                { id: 'S15', label: 'S15' },
                { id: 'S16', label: 'S16' },
                { id: 'Animados', label: 'Animados' },
                { id: 'Ejercicios', label: 'Ejercicios' },
              ] as const
            ).map((opt) => {
              const active = scopeFilter === opt.id;
              return (
                <button
                  key={opt.id}
                  type="button"
                  onClick={() => setScopeFilter(opt.id)}
                  aria-pressed={active}
                  className={`min-h-[32px] whitespace-nowrap shrink-0 rounded-md px-2.5 text-[12.5px] font-medium transition-colors duration-150 ${
                    active
                      ? opt.id === 'Animados'
                        ? 'bg-emerald-400/16 text-emerald-300'
                        : 'bg-white/12 text-white'
                      : 'text-zinc-400 hover:text-zinc-200'
                  }`}
                >
                  {opt.label}
                </button>
              );
            })}
          </div>

          {hasActiveFilters && (
            <button
              type="button"
              onClick={resetFilters}
              className="min-h-[32px] whitespace-nowrap text-[12.5px] font-medium text-blue-400 transition-colors hover:text-blue-300"
            >
              Limpiar filtros
            </button>
          )}
        </div>
      </section>

      {/* Sección Recientes (oculta automáticamente si está vacía) */}
      {recentLabs.length > 0 && !query.trim() && courseFilter === 'all' && scopeFilter === 'all' && (
        <section aria-label="Abiertos recientemente" className="mt-4">
          <div className="mb-2 flex items-center justify-between">
            <div className="flex items-center gap-1.5 text-[12.5px] font-medium text-zinc-400">
              <Clock className="h-3.5 w-3.5 text-zinc-500" aria-hidden="true" />
              <span>Recientes</span>
            </div>
            <button
              type="button"
              onClick={onClearRecent}
              className="text-[12px] text-zinc-500 transition-colors hover:text-zinc-300"
            >
              Borrar historial
            </button>
          </div>
          <div
            className={`grid gap-2 ${
              compactFrame ? 'grid-cols-1' : 'grid-cols-1 sm:grid-cols-3'
            }`}
          >
            {recentLabs.map((lab) => (
              <button
                key={lab.file}
                type="button"
                onClick={() => onOpenLab(lab.file)}
                className="group flex items-center justify-between gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2.5 text-left transition-colors duration-150 hover:border-blue-400/50 hover:bg-white/[0.055]"
              >
                <div className="min-w-0">
                  <div className="font-mono-sys text-[11.5px] text-zinc-400">
                    <span className="text-blue-400">{lab.course}</span>
                    <span aria-hidden="true"> · </span>
                    <span>{lab.week}</span>
                  </div>
                  <div className="truncate text-[13.5px] font-medium text-white">
                    {lab.title}
                  </div>
                </div>
                <ArrowUpRight
                  className="h-4 w-4 shrink-0 text-zinc-500 transition-transform duration-150 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:text-blue-400"
                  aria-hidden="true"
                />
              </button>
            ))}
          </div>
        </section>
      )}

      {/* Grilla de laboratorios (sin .html crudo, metadatos limpios con ·) */}
      <section aria-label="Catálogo de laboratorios" className="mt-4">
        {filteredLabs.length === 0 ? (
          <div className="rounded-xl border border-white/10 bg-white/[0.02] px-5 py-10 text-center">
            <p className="text-[15px] font-medium text-white">
              No se encontraron laboratorios
            </p>
            <p className="mt-1 text-[13px] text-zinc-400">
              Prueba con otro término (como &ldquo;euler&rdquo;, &ldquo;ph&rdquo; o &ldquo;dipolo&rdquo;) o restablece los filtros.
            </p>
            <button
              type="button"
              onClick={resetFilters}
              className="mt-4 min-h-[40px] rounded-lg border border-blue-400/45 bg-blue-400/14 px-4 text-[13px] font-medium text-blue-200 transition-colors hover:bg-blue-400/20"
            >
              Limpiar filtros
            </button>
          </div>
        ) : (
          <div
            className={`grid gap-2.5 ${
              compactFrame
                ? 'grid-cols-1'
                : 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3'
            }`}
          >
            {filteredLabs.map((lab) => (
                <button
                  key={lab.file}
                  type="button"
                  onClick={() => onOpenLab(lab.file)}
                  className="group flex flex-col justify-between gap-2 rounded-[10px] border border-white/10 bg-white/[0.025] px-4 py-3.5 text-left transition-colors duration-150 hover:border-blue-400/55 hover:bg-white/[0.048] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-400"
                >
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between gap-2 font-mono-sys text-[12px]">
                      <div className="flex items-center gap-1.5 truncate">
                        <span className="font-semibold text-blue-400">{lab.course}</span>
                        <span className="text-zinc-600" aria-hidden="true">·</span>
                        <span className="text-zinc-400">{lab.week}</span>
                        <span className="text-zinc-600" aria-hidden="true">·</span>
                        <span className={lab.group === 'Ejercicios' ? 'text-amber-400' : 'text-emerald-400'}>
                          {lab.group === 'Ejercicios' ? 'Ejercicio' : 'Animado'}
                        </span>
                      </div>
                      <ArrowUpRight
                        className="h-3.5 w-3.5 shrink-0 text-zinc-600 transition-colors group-hover:text-blue-400"
                        aria-hidden="true"
                      />
                    </div>

                    <h2 className="text-[15px] font-semibold leading-snug text-white">
                      {lab.title}
                    </h2>
                  </div>

                  <p className="line-clamp-2 text-[12.5px] leading-relaxed text-zinc-400">
                    {lab.summary}
                  </p>
                </button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
