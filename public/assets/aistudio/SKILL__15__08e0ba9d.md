---
name: uni-lab-builder
description: >
  Build and audit interactive Labs AMOLED (data-arch="lab-amoled") for UNI 2027-1 in
  apuntes/labs/: lab-core.css?v=5 + lab-core.js?v=5, window.LabKit, registration in
  LAB_CATALOG, 60 FPS requestAnimationFrame + lerp animation, and the audit_lab.py QA gate
  (static + headless Playwright/SwiftShader runtime + visual seal). Legacy v2.7/v3.0
  (unificado, Mini-Labs, compile_ficha.py) lives in legacy_v30.md.
---

# UNI Lab Builder — Estándar Lab AMOLED vigente

> **Activación estricta:** validadores y builders SOLO cuando Paul pida crear o actualizar un entregable oficial en `apuntes/`. Para dudas de práctica, responder directo en el chat.

> **Legado:** fichas `*_unificado.html`, Modo Mini-Labs, `compile_ficha.py`, `schema_validator.py`, motores 2D/3D/Matplotlib v3.0 → ver [`legacy_v30.md`](legacy_v30.md) (y `lab_spec_v30.md` / `lab_spec_v27.md`). No usar para labs nuevos.

## 1. Estándar vigente (`data-arch="lab-amoled"`)

- **Ruta y molde:** `apuntes/labs/<curso>_s<XX>_<concepto>_lab.html` (1 archivo = 1 concepto; sin `"Mini-Lab"` ni `*_unificado.html`). Molde dorado: `apuntes/labs/quimica_s14_equilibrio_le_chatelier_lab.html` (también `fisica_s15_capacitores_lab.html`, `fisica_s14_campo_potencial_lab.html`, `fisica_s14_energia_potencial_lab.html`).
- **Núcleo compartido obligatorio:** `<link rel="stylesheet" href="lab-core.css?v=5" />` en `<head>` y `<script src="lab-core.js?v=5"></script>` al final de `<body>`. Aporta `html.standalone` (`#000000`, 2 columnas desde `min-width: 1160px`), selector fijo de labs en `.control-row`, `--p` automático en sliders y auto-escala SVG con `ResizeObserver`. No duplicar CSS global inline.
- **Animación:** `requestAnimationFrame` + `lerp` a 60 FPS, bandera `dragging` en arrastre, nodos SVG reutilizados en pool (sin `innerHTML = ""` en el bucle), todo contenido en `<clipPath>`.
- **UI:** paneles numéricos en HTML nativo (`.metrics-list`, `.metric-row`, `.status-banner`, `.ratio-row`), `.caption-bar` inferior, `.sci-var` + `tabular-nums`, `min-width: 0` en flex/grid, halo `paint-order: stroke` `#000000` en `<text>`, paleta `#e4e4e7` + `#60a5fa` / `#34d399` / `#f59e0b`. KaTeX solo offline (`apuntes/labs/vendor/katex/`), **0 CDNs**.
- **Prohibido:** `rotate(-90)` en `<svg>`, `$` crudo o `_` crudo en texto visible, glifos Unicode de riesgo (`ₐ`, `ᵀ`, `⟂`…), términos institucionales vetados por `GEMINI.md` §1.

## 2. Estándar v2 — labs nuevos desde S16

### 2.1 Estructura fija del `<script>` en 4 bloques

```js
/* ===== [1] CONFIG ===== */            // constantes físicas, rangos, colores, textos de pasos
/* ===== [2] DOM & STAGE ===== */       // refs DOM, creación de pools, injectStageBackdrop
/* ===== [3] MODELO & RENDER ===== */   // estado, física (lerp/targets), render(): solo actualiza atributos
/* ===== [4] EVENTOS & LOOP ===== */    // bindSlider / bindModes / bindReset / bindPointerDrag + createLoop
```

### 2.2 `window.LabKit` (en `lab-core.js`)

| API | Uso |
|---|---|
| `clamp`, `lerp`, `fmt`, `fmtSigned` | Matemática y formato numérico (con `tabular-nums`) |
| `svgEl`, `setAttrs` | Crear nodos SVG y actualizar atributos en lote |
| `createPool` | Pool *zero-reflow*: reutiliza nodos (anillos, rayos, etiquetas) a 60 FPS, sin `innerHTML = ""` |
| `injectStageBackdrop` | Fondo/halo estándar del escenario SVG |
| `bindSlider`, `bindModes`, `bindReset` | Sliders con `--p`, grupos `.step-btn`/`.chip`, botón de reinicio |
| `bindPointerDrag` | Arrastre directo (activa `dragging`) |
| `setMetricBar` | Actualiza barras/valores de `.metrics-list` |
| `createLoop` | Bucle `requestAnimationFrame` con pausa automática si `document.hidden` |

> Los labs v1 existentes (S14–S15) no se reescriben; LabKit es opcional allí y obligatorio en labs nuevos S16+.

### 2.3 Registro en fuente única

Agregar el lab **únicamente** en `LAB_CATALOG` dentro de `apuntes/labs/lab-core.js`. No duplicar tarjetas a mano en `apuntes/labs/index.html`.

## 3. Compuerta QA (`audit_lab.py`)

Flags reales (verificados en el script): `--shots-dir DIR`, `--skip-shots`, `--skip-runtime`, `--visual-ok`.

1. **Iterar (rápido, sin PNGs):**
   ```bash
   python -B .agents/skills/cepre-lab-builder/audit_lab.py "apuntes/labs/<lab>.html" --skip-shots
   ```
   Corre `qa_validators.py` (estático; si el HTML enlaza un CSS local como `lab-core.css?v=5`, lo lee y lo pasa como `extra_css`) + runtime headless `qa_lab_runtime.py` en 5 viewports (`390×900`, `540×900`, `960×900`, `1366×900`, `1600×1050`).
2. **Pasada con capturas:** mismo comando sin `--skip-shots`. Genera PNGs + `qa_manifest.json` en `tmp/qa_shots/<stem>/` (o `--shots-dir`) y termina en `AUTO-QA PASSED — PENDING VISUAL INSPECTION`.
3. **Inspección visual real** de las capturas clave (solapes, recortes, contraste).
4. **Sellado:**
   ```bash
   python -B .agents/skills/cepre-lab-builder/audit_lab.py "apuntes/labs/<lab>.html" --visual-ok
   ```
   Exige capturas previas (salvo `--skip-shots`) y emite **`APPROVED (LAB AMOLED + VISUAL QA)`**.

Láminas `.svg` estáticas: `audit_lab.py <archivo.svg>` (sin navegador). Escenas 3D standalone: `audit_lab.py "apuntes/sims3d/<nombre>.html" --shots-dir "tmp/qa_shots/<nombre>"`.

## 4. Cierre

Tras crear/editar cualquier archivo en `apuntes/labs/`: `powershell -ExecutionPolicy Bypass -File scripts/deploy_labs.ps1` (jamás crear `node_modules/` ni `.git` en `G:\`). Detalle de layout y reglas en `.agents/rules/fichas-apuntes.md` §2.
