---
name: uni-lab-builder
description: >
  Build unified interactive HTML5 sheets, deterministic scientific SVG diagrams,
  Three.js 3D scenes, and publication-grade Matplotlib plates (.png) for UNI 2027-1
  using Architecture v3.0: strict 2-phase deductive JSON schema pipeline, offline KaTeX
  & Three.js bundles in apuntes/vendor/, deterministic Python SVG components with auto
  anti-overlap LabelPlacer, Active Recall + interactive V/F quiz, and Playwright/SwiftShader
  visual PNG QA gate (audit_lab.py + --visual-ok). MANDATORY: Follow lab_spec_v30.md.
---

# UNI Lab & Diagram Builder — Estándar Lab AMOLED (y Pipeline v3.0)

> **Estándar Vigente de Labs (`data-arch="lab-amoled"`):** Todo Lab persistente se guarda en `apuntes/labs/<curso>_s<XX>_<concepto>_lab.html` (1 archivo = 1 concepto o problema clave, llamado **Lab**, sin `"Mini-Lab"` ni `*_unificado.html`), tomando **`apuntes/labs/quimica_s14_equilibrio_le_chatelier_lab.html` como molde dorado de referencia** (junto con `fisica_s15_capacitores_lab.html`, `fisica_s14_campo_potencial_lab.html` y `fisica_s14_energia_potencial_lab.html`). Debe enlazar **`lab-core.css?v=5`** y **`lab-core.js?v=5`** (selector moderno fijo arriba a la izquierda en `.control-row`, auto-escala SVG `ResizeObserver`, sliders `--p` automáticos, transparente `.wrap` `640px` en iframe y `#000000` en `html.standalone` con 2 columnas fluidas desde `@media (min-width: 1160px)` y altura completa cuando `min-height: 680px`), registrarse en **`LAB_CATALOG`** (`lab-core.js`) e **`apuntes/labs/index.html`**, animarse en tiempo real con `requestAnimationFrame` + suavizado **`lerp` a 60 FPS** (`dragging` en arrastre, reutilizando nodos SVG en pool para no disparar `MutationObserver` en cada cuadro, y cámara `lerp`/`smoothstep` sin rebotes artificiales ni tope radial en escapes) y usar **`<clipPath>`** para que ningún elemento escape de su cuadro SVG. Usa tipografía `clamp(...)` + `.sci-var` + `tabular-nums`, paneles numéricos/barras **`.metrics-list`** en HTML nativo (para no encogerse con el `viewBox`), layout modular con `min-width: 0` sin mezclar ejes distintos, paleta `#e4e4e7` + `#60a5fa`/`#34d399`/`#f59e0b` con `.halo` `#000000`, `.caption-bar` inferior y KaTeX offline (`apuntes/labs/vendor/katex/`) solo si hay ecuaciones complejas (**0 CDNs**). Validación obligatoria con `audit_lab.py "<ruta>" --skip-shots` (audita 5 viewports: `390×900`, `540×900`, `960×900`, `1366×900`, `1600×1050`), inspección visual real y `--visual-ok` (`APPROVED (LAB AMOLED + VISUAL QA)`).

> **Regla de Activación Estricta:** Los validadores (`schema_validator.py`, `qa_validators.py`, `audit_lab.py`) y compiladores SOLO se ejecutan cuando el estudiante pida explícitamente crear o actualizar un entregable oficial en `apuntes/`; para dudas puntuales de práctica, responder directo en el chat en menos de 30 segundos sin usar herramientas de producción.

> Ninguna sección adelanta símbolos no introducidos, ninguna coordenada SVG se estima "a ojo",
> ningún chip cambia solo el texto sin mutar el DOM SVG y ningún HTML se aprueba sin inspección visual real de PNGs.

---

## 0. Flujo Obligatorio v3.0 en 2 Fases (y Retrocompatibilidad v2.7)

La especificación vigente para fichas nuevas es **`lab_spec_v30.md`** (`lab_spec_v27.md` se conserva archivada solo para fichas legadas en `apuntes/labs/`).

### Fase 1 — Esquema Deductivo Tipado (`apuntes/schemas/<nombre>.json`)
1. Extraer diapositiva por diapositiva directamente desde los PDFs oficiales en `references/diapositivas/` respetando el corte vigente `2027-1`.
2. **Estándar vigente (Modo Mini-Labs v3.0):** El HTML semanal se genera automáticamente junto al cuaderno `.md` dedicado exclusivamente a mini-labs interactivos y autoevaluación V/F (`"blocks": []` en las secciones, `meta.notebook_file` hacia el cuaderno `.md`, y `"goal_md"` en cada tarjeta `interactive_cards`), **sin duplicar ni fragmentar la teoría en tarjetas separadas** (se mantiene compatibilidad retroactiva para esquemas con `"blocks"`).
3. Ejecutar obligatoriamente antes de compilar HTML:
   ```bash
   python3 -m scripts.ficha_v3.schema_validator apuntes/schemas/<nombre>.json
   ```
   Valida orden estrictamente monótono `(source_index, slide)`, **cero referencias adelantadas**, `$` / `$$` y llaves `{ }` balanceadas, 0 hacks heredados (`.frac`, `.rad`, `.overline`, `.vec`) y 0 términos institucionales prohibidos.

### Fase 2 — Compilación HTML5 v3.0 (`scripts/ficha_v3/compile_ficha.py`)
1. Compilar hacia `apuntes/<curso>_s<XX>_<tema>_unificado.html`:
   ```bash
   python3 -m scripts.ficha_v3.compile_ficha apuntes/schemas/<nombre>.json
   ```
2. **Empaquetado 100 % Offline (Zero CDN):**
   - KaTeX local (`apuntes/labs/vendor/katex/katex.min.js` + `katex-inline.css` con 20 `.woff2` base64; regenerable vía `scripts/prepare_katex_vendor.py`) embebido inline siempre. Cero `$` crudos y cero `_` técnicos en el DOM visible (`md_to_html()` transforma a `data-tex`).
   - Three.js local (`apuntes/vendor/three/three.min.js` + `OrbitControls.js`) embebido inline **solo** si el esquema declara tarjetas `three3d`.
3. **Layout Editorial, Tema Dual, Modo Repaso y Quiz V/F:**
   - Desktop `1120px` con `.toc-sidebar` sticky (`Dominadas: k / N` en `localStorage` + ScrollSpy) + móvil con `.quick-nav`, `.top-bar` (`#btnTheme`, `#btnRecall`, enlace `📖 Cuaderno Maestro` cuando hay `notebook_file`; **sin** `#btnExport`, `#modalBg` ni `window.print()`).
   - Fragmentos `{{...}}` en `.lab-goal` (o en bloques retrocompatibles) compilan a `.cloze` / `.cloze-block` (revelables en `#btnRecall`), cerrando con `#sec-vf` interactivo.
4. **Exclusividad 1:1 y UTF-8 puro sin BOM:** Exactamente 1 curso y 1 semana por ficha (`newline="\n"`, 0 mojibake, sin sufijos `_V2`, sin usar `"Laboratorio"` en títulos visibles de fichas unificadas). Además, generar y validar las láminas estáticas `.png` (`apuntes/img/*.png`) para incrustarlas directamente en el cuaderno `.md`.

---

## 1. Enrutamiento de Motores (2D SVG, 3D Three.js y Láminas Matplotlib)

1. **Diagramas y Simulaciones 2D Deterministas (`scripts/ficha_v3/svg_components.py` + `SvgPlot2D`):**
   - `viewBox="0 0 440 315"`, caja segura `SAFE_BOUNDS = (8.0, 14.0, 432.0, 304.0)`, `WorldTransform`, `SvgCanvas`, `SvgLayer`, `LabelPlacer` anti-solape automático, RK4 para líneas de campo, `svg_math_tspans()` para subíndices seguros y `SvgPlot2D` compartido para sliders.
   - Eje Y horizontal arriba de la flecha (prohibido `rotate(-90)`), halo en todo `<text>`, holgura `>= 20 px` en `<rect>`, `sweep-flag` verificado y mutación DOM SVG real en cada `.chip`, `.mode-btn` y slider (limpiando `.pt.active`).
   - Referencia Dorada v3.0: `apuntes/fisica_s14_electrostatica_potencial_unificado.html`. Referencias v2.7 archivadas en `apuntes/labs/`.
2. **Motor 3D Unificado (`scripts/geo3d_builder.py` v3.0):**
   - **Embebido** dentro de fichas v3.0 vía `window.UNI3D.mount` (lazy + pantalla completa) o **standalone** en `apuntes/sims3d/<nombre>.html` (`#uni3dRoot`).
   - Tema Dual vía `MutationObserver`, etiquetas 3D KaTeX y soporte Geometría del Espacio (`solids`) + Física 3D interactiva (ej. `electrostatics_3d`).
3. **Láminas Estáticas `.png` (`apuntes/img/*.png`):**
   - Matplotlib compacto (`2x1` `figsize=(6.4, 8.6)` o `2x2` `figsize=(7.0, 7.0)`, `dpi=200`, `constrained_layout=True`) validado con `apply_uni_style()` y `assert_clean_figure(fig)` desde `qa_validators.py`. Prohibido `Axes3D`.

---

## 2. Compuerta QA Multi-Estado y Aprobación Visual Obligatoria

Antes de declarar terminado cualquier entregable oficial en `apuntes/`:
1. Ejecutar:
   ```bash
   python3 .agents/skills/cepre-lab-builder/audit_lab.py "<ruta_html>"
   # Para escenas standalone 3D:
   python3 .agents/skills/cepre-lab-builder/audit_lab.py "apuntes/sims3d/<nombre>.html" --shots-dir "tmp/qa_shots/<nombre>"
   ```
   Valida 0 errores estáticos (`qa_validators.py`) + runtime headless Playwright/Chrome SwiftShader (`qa_lab_runtime.py`: KaTeX, colisiones/paredes/contención `<clipPath>` SVG, legibilidad en píxeles, cero huecos negros, mutación DOM por chip, WebGL 3D dark/light, Modo Repaso, Quiz V/F y 5 viewports `390×900`, `540×900`, `960×900`, `1366×900`, `1600×1050`) y genera PNGs + `qa_manifest.json` en `tmp/qa_shots/<stem>/`.
2. **Inspección Visual PNG Real:** Abrir y revisar visualmente las capturas clave (`view_file`) confirmando cero solapes, cero recortes y contraste correcto en Oscuro y Modo Cuaderno.
3. **Sello Final:**
   ```bash
   python3 .agents/skills/cepre-lab-builder/audit_lab.py "<ruta_html>" --visual-ok
   ```
   Debe emitir **`APPROVED (LAB AMOLED + VISUAL QA)`** para labs AMOLED o **`APPROVED (v3.0 APP-SHELL + VISUAL QA)`** para fichas v3.0.
4. Replicar en `<artifact_dir>/` y limpiar archivos temporales fuera del entregable.
