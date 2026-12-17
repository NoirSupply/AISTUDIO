import React, { useState } from 'react';
import { Check, Copy, ShieldCheck } from 'lucide-react';

const PROMPT_ANEXO_V2 = `Anexa (SIN borrar ni sobrescribir ninguna regla existente de Typst A5, img_light, sw.js, Clean URLs, iframe no-standalone ni audit_lab.py) el siguiente bloque al final de tu SKILL.md de labs interactivos y referéncialo brevemente en .agents/rules/fichas-apuntes.md:

---
## Anexo Estándar v2 (Labs nuevos S16 en adelante)

### 1. Arquitectura de 4 bloques por archivo (*_lab.html)
Todo lab nuevo usa data-arch="lab-amoled" y mantiene exactamente 4 bloques ordenados para edición quirúrgica:
- [1] CONFIG: constantes físicas/matemáticas, valores iniciales, límites y textos cortos en un solo objeto CONFIG al inicio del <script>.
- [2] DOM & STAGE: referencias DOM, carga de lab-core.css?v=5 y lab-core.js?v=5, y escenario SVG con fondo científico unificado (#stage-grid 24×24 + #stage-vignette + #stage-clip + #stage-bg).
- [3] MODELO & RENDER: función pura compute(state) separada de render(data) y update(dt).
- [4] EVENTOS & LOOP: enlace de controles, doble clic para restaurar sliders, listener "lab-reset" y bucle 60 FPS vía window.LabKit.

### 2. Helpers obligatorios de window.LabKit (en lab-core.js)
Usa window.LabKit en lugar de duplicar utilidades en cada archivo:
- Formato y cálculo: LabKit.clamp, LabKit.lerp, LabKit.fmt(n, d) (coma decimal), LabKit.fmtSigned(n, d) (signo − tipográfico y coma).
- SVG zero-reflow: LabKit.svgEl, LabKit.setAttrs, LabKit.createPool(parent, tag, n, attrs) (reutilizar nodos a 60 FPS en vez de innerHTML = "" para no saturar MutationObserver) y LabKit.injectStageBackdrop(svg).
- Interacción y bucle: LabKit.bindSlider, LabKit.bindModes, LabKit.bindReset, LabKit.bindPointerDrag, LabKit.setMetricBar y LabKit.createLoop(stepFn) (pausa automática con document.hidden).

### 3. Reglas de paridad visual AMOLED y QA automático
- Fuente única de catálogo: al crear un lab nuevo, agrega 1 sola entrada a LAB_CATALOG en apuntes/labs/lab-core.js (actualiza automáticamente index.html, menú de cambio rápido y Recientes).
- Gramática visual fija: fondo AMOLED #000000 en página, títulos con separador "·", leyendas con marcadores (● / → / ◯), comas decimales en toda lectura visible y controles en 1 fila en móvil (<= 760 px).
- Reglas críticas de qa_validators.py y qa_lab_runtime.py:
  - Declarar dentro del <style> inline del propio *_lab.html toda clase CSS usada dentro de <svg> (no depender solo de lab-core.css).
  - Todo texto HTML >= 12 px en los 5 viewports (390×900 a 1600×1050), deadH <= 85 px, bottomGap <= 40 px y desborde horizontal <= 2 px.
  - 0 CDNs externos, UTF-8 sin BOM, 0 $ o _ crudos en texto visible, 0 glifos Unicode sin soporte móvil.
- No editar sw.js a mano: scripts/deploy_labs.ps1 ejecuta scripts/update_labs_sw.py y regenera el precache con hash SHA-256 automáticamente.
---`;

const PROMPT_TURNO_1 = `Integra la base del Estándar v2 (Opción A: máximo beneficio y cero riesgo) editando únicamente apuntes/labs/lab-core.js, apuntes/labs/index.html y anexando reglas mínimas al final de apuntes/labs/lab-core.css.

Restricciones estrictas:
- NO edites ninguno de los 11 *_lab.html existentes (los 6 clásicos ya pasan audit_lab.py con 0 errores).
- NO borres ni alteres las reglas existentes de lab-core.css (respeta display: contents, order: 1..5, .control-top, soporte no-standalone/Typst, fondo AMOLED #000000 y rutas ?v=5).
- NO edites sw.js a mano (scripts/deploy_labs.ps1 lo actualiza solo vía scripts/update_labs_sw.py).
- Mantén icon-192.png, icon.svg, apple-touch-icon.png y manifest.webmanifest con rutas relativas.

1. apuntes/labs/lab-core.js:
- Enriquece LAB_CATALOG como fuente única con course, week, group, accent, summary (sin $ ni _) y keywords.
- Expón window.LabKit (SVG_NS, clamp, lerp, fmt, fmtSigned, svgEl, setAttrs, createPool, injectStageBackdrop, syncRange, bindSlider, bindModes, bindReset, bindPointerDrag, setMetricBar, createLoop con pausa en document.hidden) y window.__LAB_CORE__ (catalog, normalizeText, matchesQuery, getRecent, recordRecent, clearRecent, stripHtml, syncRangeFill, compensateSvgText, kit).
- En mountLabSwitcher(): guarda el lab actual en localStorage ("uni_labs_recent_v1", máx. 3), añade botón compacto "←" hacia index.html a la izquierda de .lab-menu-btn, flechas ‹/› (>= 640 px + fila rápida móvil dentro del menú), buscador instantáneo dentro de .lab-menu-pop e indicador "Offline" (>= 12 px) solo sin red.
- En initRanges(): guarda el valor inicial y permite doble clic sobre cualquier slider para restablecerlo.
- Añade mountAutoReset(): solo si un lab carece de botón Reiniciar/Reset, inyecta .lab-auto-reset que restaura sliders, activa el primer .step-btn y emite el evento "lab-reset".

2. apuntes/labs/index.html:
- Renderiza el catálogo consumiendo window.__LAB_CORE__ (cero listas duplicadas).
- Incluye cabecera limpia (UNI 2027-1 • Labs Interactivos + contador dinámico + Instalar App discreto auto-oculto en standalone), bloque "Continuar y recientes" (oculto si está vacío), buscador sin tildes (atajo "/" y botón ×), filtros por Curso y por Semana/Animados, y tarjetas AMOLED limpias sin nombres *_lab.html crudos.

3. Tramo final de apuntes/labs/lab-core.css:
- Anexa estilos únicamente para las clases nuevas (.lab-back-btn, .lab-nav-step, .lab-menu-search, .lab-menu-navrow, .lab-offline-badge, .lab-auto-reset) y :focus-visible consistente.
- En @media (max-width: 760px), garantiza font-size >= 12px en html.standalone sobre .panel-title, .step-btn, #step-note, .slider-top, .caption-bar, .legend, .metric-top, .status-banner, .ratio-row y .ea-pill (100 % alineado con minHtmlPx = 12.0 de qa_lab_runtime.py).

4. Verificación y publicación:
- Ejecuta audit_lab.py y qa_lab_runtime.py sobre fisica_s14_campo_potencial_lab.html, quimica_s14_equilibrio_le_chatelier_lab.html y algebra_s15_sistemas_lineales_lab.html.
- Verifica index.html en 390×900 y 1366×900 (0 errores de consola, 0 desbordes) y publica con scripts/deploy_labs.ps1.`;

const PROMPT_TURNO_2 = `Aplica la paridad visual 3D y animación viva a 60 FPS en los 4 labs animados (NO toques fórmulas físicas/químicas ni los 6 labs clásicos; declara en el <style> inline de cada HTML cualquier clase usada dentro del <svg> para cumplir qa_validators.py):

1. Base visual compartida en los 4 labs animados:
- Agrega en <defs> el patrón #stage-grid (24×24, r="0.85", rgba(255,255,255,0.09)) + #stage-vignette (#0a0c12 → #040507) y borde interno rgba(255,255,255,0.08) stroke-width="1".
- Unifica títulos con separador "·", leyendas con marcadores (● / → / ◯) y comas decimales en toda lectura visible.
- Usa pools de nodos SVG (reutilizar atributos en cada frame sin innerHTML = "" dentro del bucle rAF) para mantener 60 FPS fluidos en móvil.

2. Ajustes específicos por simulador:
- fisica_s14_energia_potencial_lab.html: añade grad-test-neg (rosa) y grad-sensor (gris) para q₂/Q₁ negativas o nulas; anima a 60 FPS 12 rayos radiales + pulsos del campo de Q₁ en modos 1 y 3, pulsos de repulsión/atracción sobre los segmentos en modos 1 y 2, pulsos de flujo sobre la trayectoria activa en modo 3 y halos con respiración suave.
- fisica_s14_campo_potencial_lab.html: 5 radialGradient 3D + placas 3D en modo uniforme, 12 rayos radiales sutiles con pulsos de entrada/salida suave, estado neutro limpio para Q = 0 (esfera grad-sensor sin rayos ni pulsos), etiquetas de valor (µC) bajo las fuentes + halos con respiración suave, sonda q₀ ampliada y flechas E/F separadas.
- fisica_s15_capacitores_lab.html: placas metálicas 3D con aura eléctrica suave y bornes en x = 295, esferas de carga 3D en pares simétricos a izquierda y derecha sin pisar el cable central, dipolos moleculares 3D, pulsos de campo con fade suave y modo 3 (Serie/Paralelo) con baterías modulares oscuras y placas metálicas 3D.
- quimica_s14_equilibrio_le_chatelier_lab.html: añade escala volumétrica graduada (1 L – 4 L) + doble varilla en el pistón metálico para eliminar el espacio vacío a la derecha y unifica comas decimales.

3. Verificación y publicación:
- Ejecuta audit_lab.py y qa_lab_runtime.py sobre los 4 labs animados en los 5 viewports estándar y publica con scripts/deploy_labs.ps1.`;

const PROMPT_TURNO_3 = `Opcional — Añade rotación 3D táctil y con mouse (Pointer Events, sin librerías externas ni CDNs) únicamente a los 2 labs de Geometría del Espacio (manteniendo intactos los demás labs clásicos S14/S15):

1. apuntes/labs/geometria_s15_poliedros_euler_lab.html:
- Declara .lab-svg { cursor: grab; touch-action: none; } y .lab-svg.dragging { cursor: grabbing; } en el <style> inline y añade una pista sutil "↻ arrastra 3D" en .legend.
- Proyecta en 3D ortográfico exacto los 5 sólidos platónicos (tetra, cube, octa, dodeca, ico) + el poliedro conjugado inscrito uniendo baricentros de caras adyacentes, con clasificación de aristas visibles/ocultas y sombreado Lambert.
- Conecta Pointer Events (o window.LabKit.bindPointerDrag), doble clic para centrar cámara y listener "lab-reset".

2. apuntes/labs/geometria_s14_triedro_t3p_lab.html:
- Declara .lab-svg { cursor: grab; touch-action: none; } y .lab-svg.dragging { cursor: grabbing; } en el <style> inline y agrega una pista >= 12 px debajo del SVG.
- Proyecta desde coordenadas 3D exactas (O=(0,0,0), B=(5,0,0), C=(2.3, 2.3√3, 0), H=(3, √3, 0), A=(3, √3, 2), M=(1.5, 1.5√3, 0), N=(3,0,0)) caras, aristas, ángulos rectos en H y M, arcos 3D y etiquetas, limitando pitch entre 0.16 y 1.30 rad.
- Conserva intactos los 4 pasos y fórmulas KaTeX, y conecta doble clic + "lab-reset".

3. Verificación y publicación:
- Corre audit_lab.py y qa_lab_runtime.py sobre ambos archivos y publica con scripts/deploy_labs.ps1.`;

type PromptId = 'anexo' | 't1' | 't2' | 't3';

export const SurgicalGuideView: React.FC = () => {
  const [copiedId, setCopiedId] = useState<PromptId | null>(null);

  const copyPrompt = async (id: PromptId, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(id);
      window.setTimeout(() => setCopiedId(null), 2000);
    } catch {
      setCopiedId(null);
    }
  };

  return (
    <div className="mx-auto w-full max-w-[960px] space-y-5 px-4 py-6 sm:px-6">
      <header className="border-b border-white/10 pb-3.5">
        <h1 className="text-[19px] font-semibold text-white">
          Prompts para Antigravity · Plan Opción A (Estándar v2)
        </h1>
        <p className="mt-1 text-[13.5px] text-zinc-400">
          Basados directamente en tus archivos reales (<code className="text-zinc-200">index.html</code>, <code className="text-zinc-200">lab-core.js</code>, <code className="text-zinc-200">lab-core.css</code>, <code className="text-zinc-200">SKILL.md</code>, <code className="text-zinc-200">audit_lab.py</code> y <code className="text-zinc-200">deploy_labs.ps1</code>). Aplica primero el <strong className="text-zinc-200">Anexo v2</strong> y el <strong className="text-zinc-200">Turno 1</strong>; los turnos 2 y 3 son opcionales y los 6 labs clásicos que ya funcionan quedan intactos.
        </p>
      </header>

      <section className="rounded-xl border border-white/10 bg-white/[0.025] p-4 sm:p-5">
        <div className="flex items-center gap-2 text-[14px] font-semibold text-emerald-300">
          <ShieldCheck className="h-4 w-4 shrink-0" aria-hidden="true" />
          <span>Compatibilidad verificada con tus validadores reales</span>
        </div>
        <div className="mt-3 grid gap-2.5 text-[13px] text-zinc-300 sm:grid-cols-2">
          <div>
            <span className="font-medium text-white">qa_lab_runtime.py (5 viewports)</span>
            <p className="text-zinc-400">Texto HTML ≥ 12 px incluso en móvil (≤ 760 px), desborde ≤ 2 px y reglas Typst/iframe intactas.</p>
          </div>
          <div>
            <span className="font-medium text-white">window.LabKit + pool zero-reflow</span>
            <p className="text-zinc-400">Helpers reutilizables y bucle 60 FPS con pausa automática para todos tus labs nuevos desde S16.</p>
          </div>
          <div>
            <span className="font-medium text-white">sw.js y deploy_labs.ps1 sin fricción</span>
            <p className="text-zinc-400">Conserva icon-192.png y rutas relativas; update_labs_sw.py regenera el hash SHA-256 al publicar.</p>
          </div>
          <div>
            <span className="font-medium text-white">Cero retrabajo en clásicos S14/S15</span>
            <p className="text-zinc-400">Tus 6 clásicos ya pasaron audit_lab.py con 0 errores; solo se tocan si alguno te incomoda en el celular.</p>
          </div>
        </div>
      </section>

      {/* Bloque 0: Anexo Estándar v2 */}
      <section className="rounded-xl border border-emerald-400/25 bg-emerald-400/[0.03] p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-[15px] font-semibold text-white">
              Paso 0 (Recomendado) · Anexo Estándar v2 para SKILL.md y fichas-apuntes.md
            </h2>
            <p className="text-[12.5px] text-zinc-400">
              Se anexa al final sin borrar ninguna regla previa; guía automáticamente a Antigravity desde S16 en adelante.
            </p>
          </div>
          <button
            type="button"
            onClick={() => copyPrompt('anexo', PROMPT_ANEXO_V2)}
            className="inline-flex min-h-[38px] items-center gap-1.5 rounded-lg border border-emerald-400/45 bg-emerald-400/14 px-3.5 text-[12.5px] font-medium text-emerald-200 transition-colors hover:bg-emerald-400/20"
          >
            {copiedId === 'anexo' ? (
              <>
                <Check className="h-3.5 w-3.5 text-emerald-300" />
                <span>Copiado</span>
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5" />
                <span>Copiar Anexo v2</span>
              </>
            )}
          </button>
        </div>
        <pre className="mt-3 max-h-[240px] overflow-auto rounded-lg border border-white/10 bg-black p-3.5 font-mono-sys text-[12px] leading-relaxed text-zinc-300 whitespace-pre-wrap">
          {PROMPT_ANEXO_V2}
        </pre>
      </section>

      {/* Prompt Turno 1 */}
      <section className="rounded-xl border border-blue-400/25 bg-blue-400/[0.03] p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-[15px] font-semibold text-white">
              Turno 1 (Recomendado · 5 min) · Catálogo AMOLED + window.LabKit + QA Móvil
            </h2>
            <p className="text-[12.5px] text-zinc-400">
              Solo edita index.html, lab-core.js y el tramo final de lab-core.css. Valida con audit_lab.py y publica.
            </p>
          </div>
          <button
            type="button"
            onClick={() => copyPrompt('t1', PROMPT_TURNO_1)}
            className="inline-flex min-h-[38px] items-center gap-1.5 rounded-lg border border-blue-400/45 bg-blue-400/14 px-3.5 text-[12.5px] font-medium text-blue-200 transition-colors hover:bg-blue-400/20"
          >
            {copiedId === 't1' ? (
              <>
                <Check className="h-3.5 w-3.5 text-emerald-300" />
                <span>Copiado</span>
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5" />
                <span>Copiar Turno 1</span>
              </>
            )}
          </button>
        </div>
        <pre className="mt-3 max-h-[250px] overflow-auto rounded-lg border border-white/10 bg-black p-3.5 font-mono-sys text-[12px] leading-relaxed text-zinc-300 whitespace-pre-wrap">
          {PROMPT_TURNO_1}
        </pre>
      </section>

      {/* Prompt Turno 2 */}
      <section className="rounded-xl border border-white/10 bg-white/[0.025] p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-[15px] font-semibold text-white">
              Turno 2 (Opcional) · Unificar animación 60 FPS y 3D en los 4 labs animados
            </h2>
            <p className="text-[12.5px] text-zinc-400">
              Aplica exactamente los pulsos de campo, interacción 3D y pistón graduado que ves en la vista previa.
            </p>
          </div>
          <button
            type="button"
            onClick={() => copyPrompt('t2', PROMPT_TURNO_2)}
            className="inline-flex min-h-[38px] items-center gap-1.5 rounded-lg border border-white/15 bg-white/[0.04] px-3.5 text-[12.5px] font-medium text-zinc-200 transition-colors hover:bg-white/[0.1]"
          >
            {copiedId === 't2' ? (
              <>
                <Check className="h-3.5 w-3.5 text-emerald-300" />
                <span>Copiado</span>
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5" />
                <span>Copiar Turno 2</span>
              </>
            )}
          </button>
        </div>
        <pre className="mt-3 max-h-[230px] overflow-auto rounded-lg border border-white/10 bg-black p-3.5 font-mono-sys text-[12px] leading-relaxed text-zinc-300 whitespace-pre-wrap">
          {PROMPT_TURNO_2}
        </pre>
      </section>

      {/* Prompt Turno 3 */}
      <section className="rounded-xl border border-white/10 bg-white/[0.025] p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-[15px] font-semibold text-white">
              Turno 3 (Opcional) · Rotación 3D táctil en Geometría (Poliedros S15 + Triedro S14)
            </h2>
            <p className="text-[12.5px] text-zinc-400">
              Pointer Events sin dependencias externas; úsalo solo si quieres arrastrar las figuras 3D en el celular.
            </p>
          </div>
          <button
            type="button"
            onClick={() => copyPrompt('t3', PROMPT_TURNO_3)}
            className="inline-flex min-h-[38px] items-center gap-1.5 rounded-lg border border-amber-400/40 bg-amber-400/12 px-3.5 text-[12.5px] font-medium text-amber-200 transition-colors hover:bg-amber-400/20"
          >
            {copiedId === 't3' ? (
              <>
                <Check className="h-3.5 w-3.5 text-emerald-300" />
                <span>Copiado</span>
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5" />
                <span>Copiar Turno 3</span>
              </>
            )}
          </button>
        </div>
        <pre className="mt-3 max-h-[230px] overflow-auto rounded-lg border border-white/10 bg-black p-3.5 font-mono-sys text-[12px] leading-relaxed text-zinc-300 whitespace-pre-wrap">
          {PROMPT_TURNO_3}
        </pre>
      </section>
    </div>
  );
};
