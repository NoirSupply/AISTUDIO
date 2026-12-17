# Especificación Técnica v3.0 — Fichas HTML5/KaTeX/SVG, Motor 3D Three.js y Láminas Matplotlib (UNI 2027-1)

> **Regla de Activación Estricta:** Los validadores (`schema_validator.py`, `qa_validators.py`, `audit_lab.py`) y el compilador v3.0 SOLO se ejecutan al crear o actualizar un entregable oficial en `apuntes/`; para dudas puntuales de práctica, responder directo en el chat en menos de 30 segundos sin herramientas de producción.

Arquitectura determinista **v3.0** para fichas unificadas interactivas (`apuntes/<curso>_s<XX>_<tema>_unificado.html`) y escenas 3D (`apuntes/sims3d/<nombre>.html`). La especificación anterior (`lab_spec_v27.md`) queda archivada como referencia de retrocompatibilidad para archivos legados en `apuntes/labs/`.

---

## 1. Flujo Obligatorio en 2 Fases (Fidelidad Deductiva Estricta)

1. **Fase 1 — Esquema Tipado y Verificado (`apuntes/schemas/<nombre>.json`):**
   - Extraer diapositiva por diapositiva directamente desde los PDFs oficiales de `references/diapositivas/` respetando el sílabo y corte vigente (`2027-1`).
   - **Modo Mini-Labs v3.0 (estándar semanal por defecto):** Para no duplicar ni fragmentar la teoría del cuaderno `.md`, las secciones usan `"blocks": []` junto con `"interactive_cards"` (declarando `"goal_md"` con el objetivo y relación gobernante `{{...}}`) y `meta.notebook_file` apuntando al cuaderno `.md`. Cada tarjeta y sección declara `introduces` / `requires` respetando orden monótono `(source_index, slide)`. El formato extendido con `"blocks"` (`definition`, `theorem`, `formula`, `concept`, `example`, `proof`, `table`, `warning`, `scope_note`, `svg_embed`) sigue plenamente soportado por retrocompatibilidad.
   - Validar obligatoriamente antes de generar HTML:
     ```bash
     python3 -m scripts.ficha_v3.schema_validator apuntes/schemas/<nombre>.json
     ```
   - Compuertas de Fase 1: orden `(source_index, slide)` estrictamente monótono, **cero referencias adelantadas** (`requires` solo puede usar símbolos ya introducidos previamente), delimitadores `$` / `$$` y llaves `{ }` TeX balanceados, ausencia de hacks HTML legados (`.frac`, `.rad`, `.rad-body`, `.overline`, `.vec`, marcas combinantes o Unicode de riesgo) y cero vocabulario institucional prohibido (`GEMINI.md` §1).
2. **Fase 2 — Compilación Determinista HTML5 v3.0 (`scripts/ficha_v3/compile_ficha.py`):**
   - Ejecutar:
     ```bash
     python3 -m scripts.ficha_v3.compile_ficha apuntes/schemas/<nombre>.json
     ```
   - Emite un único HTML5 autocontenido (`data-arch="v3.0"`, UTF-8 puro sin BOM, `newline="\n"`), **100 % offline** (`0` CDNs externos).
   - **Exclusividad 1:1:** Exactamente **1 curso y 1 semana** por ficha. Prohibido crear sufijos `_V2`, mezclar semanas, usar `generative_ui` o incluir la palabra `"Laboratorio"` en títulos visibles de fichas unificadas.

---

## 2. Empaquetado Offline, Tipografía KaTeX y Layout Editorial

1. **KaTeX Local Offline (`apuntes/labs/vendor/katex/`):**
   - `katex.min.js` + `katex-inline.css` (20 fuentes `.woff2` embebidas en base64; regenerable con `scripts/prepare_katex_vendor.py`).
   - Se embebe inline en toda ficha v3.0. El compilador `md_to_html()` convierte `$...$` y `$$...$$` a `<span class="k-math-inline" data-tex="...">` y `<div class="k-math-display" data-tex="...">`, manteniendo **cero `$` crudos** y **cero `_` técnicos** en el texto visible.
2. **Three.js Local Offline (`apuntes/vendor/three/`):**
   - `three.min.js` + `OrbitControls.js` se embeben inline **únicamente** cuando el esquema incluye tarjetas 3D (`embed_3d`).
3. **Layout Editorial Adaptativo y Navegación:**
   - **Cabecera `.top-bar`:** título oficial (`UNI • <CURSO> SEMANA <XX>`), botón dual tema `#btnTheme` (`☀️ Modo Cuaderno` / `🌙 Modo Oscuro`), botón de repaso `#btnRecall` y `.quick-nav` móvil. En **Modo Mini-Labs** (`blocks: []`), agrega enlace directo `📖 Cuaderno Maestro` cuando existe `meta.notebook_file` y omite `#btnEssential` y `#btnExpandProofs`; en esquemas heredados con `"blocks"`, mantiene `#btnEssential` y `#btnExpandProofs`. Prohibido incluir `#btnExport`, `#btnSnap`, `.modal-bg` / `#modalBg` o `window.print()`.
   - **Desktop (`1120px`):** rejilla de 2 columnas con `.toc-sidebar` sticky (progreso `Dominadas: k / N` en `localStorage` + ScrollSpy) y columna principal con `.legend-bar` y tarjetas ordenadas linealmente hasta `#sec-vf`.
   - **Modo Mini-Labs vs. Bloques *in-place*:** En Modo Mini-Labs cada tarjeta muestra `.lab-goal` breve y pasa directo al simulador interactivo; en fichas heredadas con `"blocks"`, `.example-box` y `.proof-box` compilan plegados por defecto.
4. **Modo Repaso Activo y Quiz V/F Interactivo:**
   - Todo fragmento marcado con `{{...}}` en `.lab-goal` (o en texto retrocompatible) compila en `.cloze` / `.cloze-block` revelables al clic bajo `#btnRecall`.
   - Sección final `#sec-vf` interactiva con verificación inmediata por ítem, justificación oficial y puntaje en vivo.

---

## 3. Componentes SVG Deterministas (`scripts/ficha_v3/svg_components.py`) y `SvgPlot2D`

1. **Sistema de Coordenadas y Librería Python:**
   - Canvas SVG estándar `viewBox="0 0 440 315"` con caja segura `SAFE_BOUNDS = (8.0, 14.0, 432.0, 304.0)`.
   - Usar `WorldTransform`, `SvgCanvas`, `SvgLayer`, `LabelPlacer` (detección y resolución automática de colisiones por bounding-box), integrador RK4 para líneas de campo, `svg_math_tspans()` para subíndices/superíndices en `<svg>` y el micro-motor JS compartido `SvgPlot2D` para interactividad continua con sliders.
2. **Reglas Geométricas Invariantes:**
   - Rótulo del eje Y horizontal arriba de la flecha (**prohibido `rotate(-90)`**).
   - Halo protector en todo `<text>`: `paint-order: stroke; stroke: var(--bg-plot); stroke-width: 4px; stroke-linejoin: round;`.
   - Holgura mínima de `20 px` en cajas `<rect>`, cálculo matemático verificado de `sweep-flag` y unidades exactas (ej. `"Δh = 420 mm de Hg"`).
   - **Mutación SVG obligatoria (cero chips falsos):** todo `.chip`, `.mode-btn` y slider debe modificar visiblemente la geometría o capas del `<svg>` (además de limpiar `.pt.active`).

---

## 4. Motor 3D Unificado (`scripts/geo3d_builder.py` v3.0)

1. **Modo Doble (Three.js UMD local, 0 CDN):**
   - **Embebido en ficha v3.0:** montado dentro de `.card` vía `window.UNI3D.mount` con activación lazy, controles interactivos y modo pantalla completa.
   - **Standalone:** exportado desde JSON vía `python3 scripts/geo3d_builder.py --json <escena.json> [--out apuntes/sims3d/<nombre>.html]` con contenedor `#uni3dRoot`.
2. **Capacidades Integradas:**
   - **Tema Dual Automático:** `MutationObserver` sobre `data-theme` con reconstrucción limpia entre fondo oscuro mate y Modo Cuaderno claro.
   - **Etiquetas 3D KaTeX:** badges 3D renderizados con KaTeX local sin artefactos de coordenadas.
   - **Geometría del Espacio y Física 3D:** soporte retrocompatible para sólidos (`solids`), planos, aristas, ángulos y pasos, además de módulos físicos 3D interactivos (ej. `physics_sim: "electrostatics_3d"` con cargas $Q_1, Q_2$, distancia $d$, líneas de campo 3D RK4, vectores $\vec{E}$, cascarones equipotenciales y partícula de prueba animada con telemetría).

---

## 5. Compuerta QA Multi-Estado e Inspección Visual (`audit_lab.py`)

Ningún entregable v3.0 ni escena 3D se declara terminado sin aprobar ambas fases de verificación:

1. **Auditoría Estática + Runtime Headless Playwright (`audit_lab.py` + `qa_lab_runtime.py` + `qa_validators.py`):**
   ```bash
   python3 .agents/skills/cepre-lab-builder/audit_lab.py "<ruta_html>"
   # Para escenas standalone 3D:
   python3 .agents/skills/cepre-lab-builder/audit_lab.py "apuntes/sims3d/<nombre>.html" --shots-dir "tmp/qa_shots/<nombre>"
   ```
   Verifica automáticamente:
   - Estructura y limpieza estática (0 CDNs, UTF-8 sin BOM/mojibake, 0 `$`, 0 `_` visibles, 0 términos prohibidos ni jerga de ingeniería).
   - KaTeX offline sin errores ni LaTeX crudo en el DOM visible.
   - Geometría SVG en todos los estados/chips: 0 colisiones texto-texto, 0 textos cruzando bordes/paredes, holgura `<rect>`, 0 recortes fuera de `viewBox`, 0 `.pt` flotantes y mutación real del DOM SVG en cada chip.
   - WebGL 3D real en Oscuro y Modo Cuaderno, Modo Repaso (`#btnRecall`), Quiz V/F y cero desborde horizontal en Desktop (`1280px`) y Móvil (`420px`).
   - Emite capturas PNG y `qa_manifest.json` en `tmp/qa_shots/<stem>/` y concluye con **`AUTO-QA PASSED (v3.0) — PENDING VISUAL INSPECTION`**.
2. **Inspección Visual Real Obligatoria:** Abrir las capturas PNG clave en `tmp/qa_shots/<stem>/` (desktop Oscuro/Cuaderno, móvil, Modo Repaso/V/F, tarjetas 2D/chips y vistas 3D WebGL) y verificar visualmente que no existan solapes ni recortes.
3. **Sellado Final:**
   ```bash
   python3 .agents/skills/cepre-lab-builder/audit_lab.py "<ruta_html>" --visual-ok
   ```
   Debe concluir exactamente con **`APPROVED (v3.0 APP-SHELL + VISUAL QA)`**.

---

## 6. Láminas Estáticas Matplotlib (`apuntes/img/*.png`)

- Formato compacto `2×1` (`figsize=(6.4, 8.6)`) o `2×2` (`figsize=(7.0, 7.0)`), `dpi=200`, `constrained_layout=True`.
- Aplicar `apply_uni_style()` y validar con `assert_clean_figure(fig)` desde `.agents/skills/cepre-lab-builder/qa_validators.py` antes de `fig.savefig()`.
- Prohibido usar `Axes3D` de Matplotlib; todo contenido 3D va vía `scripts/geo3d_builder.py`.

### 6.1 Láminas Vectoriales Minimalistas para Cuadernos `.md` (`apuntes/img/*.svg` — estándar principal)

- **Estética minimalista AMOLED (cero cajas cerradas ni aspecto de Excel):** Fondo sólido explícito `<rect width="100%" height="100%" fill="#000000"/>`, ejes abiertos (solo izquierdo e inferior con flechas sobrias, sin marco superior/derecho ni grilla recargada), trazos principales en blanco `#ffffff` (`1.8`–`2.4 px`), líneas auxiliares discontinuas (`stroke-dasharray`), terminaciones redondeadas (`stroke-linecap="round"`, `stroke-linejoin="round"`), tríada técnica `#5b9cf6` (azul), `#eab308` (ámbar) y `#2ecc71` (esmeralda), rellenos translúcidos suaves (`0.09`–`0.14`), notación matemática/química real (`H₂O`, `Eₐ`, `ΔH`, `°`, `⇌`) y etiquetas directas con halo `#000000` (`paint-order: stroke; stroke: #000000; stroke-width: 3.6px;`), sin solapes ni cajas de leyenda.
- **100 % autocontenidas:** Usar colores hexadecimales directos (prohibido `bg-transparent`, scripts externos o `var(--...)` sin respaldo) y auditar con `python .agents/skills/cepre-lab-builder/audit_lab.py apuntes/img/<archivo>.svg`.
- **Respaldo Matplotlib (`.png`):** Solo cuando una curva numérica densa requiera Matplotlib, usar `apply_uni_style()` y `assert_clean_figure(fig)` (ya alineados a la misma paleta minimalista `#000000` / `#ffffff` / `#5b9cf6` / `#eab308` / `#2ecc71` sin bordes superior/derecho ni grilla pesada).
