---
trigger: glob
globs: "apuntes/**/*.typ, apuntes/**/*.md, apuntes/**/*.svg, apuntes/**/*.html, apuntes/labs/**/*"
description: "Reglas de cuadernos Typst A5 papel crema (.typ -> .pdf + .svg claro/transparente) y Labs interactivos AMOLED (apuntes/labs/*_lab.html) para UNI 2027-1"
---

# Reglas de Cuadernos Typst A5, Láminas `.svg` y Labs AMOLED (UNI 2027-1)

Aplica **únicamente** cuando Paul pida explícitamente crear o actualizar un archivo en `apuntes/`. Para dudas de práctica o explicaciones interactivas en el chat, responder directo en el chat (usando `.agents/skills/resolucion-grafica-chat/SKILL.md` si pide gráfico o simulación interactiva) sin ejecutar compiladores ni validadores de `apuntes/`.

---

## 1. Estándar para Cuadernos de Estudio Typst A5 (Salida Única por Defecto)

Todo cuaderno nuevo en `apuntes/` se redacta en **Typst** (`apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.typ`) y se compila a **PDF tamaño A5 papel crema liso (`#faf8f2`)** en `apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.pdf`, importando `"templates/uni_cuaderno_a5.typ"` y tomando `apuntes/Fisica_Semana_14_Resumen_Cuaderno.typ` como molde de referencia:

* **Salida por defecto:** generar el código fuente `.typ`, sus láminas `.svg` en estilo claro/transparente (`apuntes/img_light/*.svg`) y compilar con `typst compile` el PDF final `apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.pdf` (no borrar los `.md` históricos existentes). Los **Labs HTML** se crean únicamente bajo pedido en `apuntes/labs/*_lab.html` (prohibido usar `*_unificado.html` o `"Mini-Lab"`).
* **Formato editorial A5 institucional UNI y papel crema (`#faf8f2`):**
  * Página **A5 (`148 mm × 210 mm`, márgenes `9.5 mm × 12 mm`)** siguiendo exactamente el molde confirmado por Paul: cómoda en PC, imprimible 2-por-hoja en A4 y legible en celular.
  * Membrete estilo examen/separata oficial UNI con el escudo granate (`apuntes/templates/uni_logo_granate.png`) en la esquina superior izquierda (nunca como marca de agua gigante de fondo), tipografía académica integrada `Libertinus Serif` (`10.9 pt`) + `New Computer Modern Math` (`11.2 pt`) con ecuaciones numeradas `(1)`, tablas estilo `booktabs`, figuras al `100 %` y paleta sobria guinda/grafito/piedra (`#6e1419`, `#27303a`, `#f4f0e6`; cero colores chillones). En ratios cortos dentro de viñetas usar barra inclinada (`V = U_E \/ q`) para mantener altura de línea uniforme.
  * Al generar láminas claras desde `apuntes/img/*.svg` con `svg_to_light.py`, usar escala `1.22×` (`pad_x = 28`) con tipografía serif, tinta sobria y fondo transparente.
* **Fuente y orden deductivo:** guiarse directamente por los PDFs oficiales en `references/diapositivas/` según el sílabo `2027-1` (saltando ejercicios propuestos). Definir cada símbolo, variable y unidad antes o justo al usarlo (cero referencias adelantadas) y corregir cualquier errata o typo del PDF en las notas finales.
* **Estilo directo y legible (cero párrafos de libro):**
  * Usar jerarquía limpia (`==`, `===`), ecuaciones en bloques centrados con aire visual (`$ ... $` en Typst, usando `arrow(E)` para vectores —nunca `vec(E)` que produce vector columna—) y tablas académicas breves solo cuando comparen datos o fórmulas (siempre precedidas por subtítulo o línea introductoria).
  * Explicar cada concepto en **viñetas claras de 1–2 líneas** (`- *Concepto:* explicación directa + ejemplo corto si aclara`). Evitar párrafos narrativos largos (máximo ~2 líneas por párrafo introductorio) y evitar plantillas mecánicas tipo *"¿Por qué físico?"* o *"Intuición:"*.
  * Extensión orientativa: **~6–12 KB** de `.typ` por semana (nunca rellenar para inflar páginas).
* **Láminas `.svg` para Papel Crema (fondo transparente y tinta oscura):**
  * **Nuevas láminas para cuadernos Typst:** guardar en `apuntes/img_light/<archivo>.svg` con fondo transparente (`<rect width="100%" height="100%" fill="none"/>`), `viewBox` explícito con al menos **16 px de margen libre** entre cualquier `<text>` y los bordes (`text-anchor="start"`/`"end"` según borde), ejes abiertos sin caja cerrada ni grilla pesada, trazos principales `#18181b` / `#52525b`, acentos legibles sobre `#faf8f2` (`#1d4ed8` azul cobalto, `#047857` esmeralda oscuro, `#b45309` ámbar oscuro, `#be123c` carmesí), rellenos suaves (`#e6eef8`, `#f3efe4`) y halo `#faf8f2` (`paint-order: stroke; stroke: #faf8f2; stroke-width: 3.5px`).
  * **Conversión segura de láminas AMOLED existentes (`apuntes/img/*.svg`):** **nunca sobrescribir** los originales `#000000`; generar la variante clara en `apuntes/img_light/<archivo>.svg` con `python -B scripts/svg_to_light.py <archivo.svg>` (o `--all`).
  * Auditar cada SVG **únicamente** con `python -B .agents/skills/cepre-lab-builder/audit_lab.py <archivo.svg>` (prohibido abrir Edge/Chrome/Playwright/PyMuPDF para capturar PNGs de `.svg` estáticos).
  * Si un gráfico numérico denso requiere Matplotlib `.png`, usar fondo `#faf8f2` y tinta oscura `#18181b` sin bordes superior ni derecho.
* **Nomenclatura y cierre:**
  * Fuente: `apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.typ` y salida PDF `apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.pdf` (sin tildes en `<Curso>`: `Algebra`, `Aritmetica`, `Fisica`, `Geometria`, `Quimica`, `Trigonometria`; sin sufijos `_V2` ni `archivo_diarios/`).
  * Cerrar con bloque `#trampa(titulo: "Trampas de V/F y Notas Clave")[ ... ]` (trampas clave + erratas corregidas del PDF).
* **Validación:** UTF-8 sin BOM (`newline="\n"`), cero mojibake, cero `file:///`, cero términos prohibidos de `GEMINI.md` §1; compilar sin errores ni advertencias con `typst compile` y verificar `apuntes/img_light/*.svg` con `audit_lab.py`.

---

## 2. Labs Interactivos AMOLED (`apuntes/labs/<curso>_s<XX>_<concepto>_lab.html`)

Estándar oficial para Labs persistentes en `apuntes/labs/` (`data-arch="lab-amoled"`), tomando **`apuntes/labs/quimica_s14_equilibrio_le_chatelier_lab.html` como molde de referencia** (junto con `fisica_s15_capacitores_lab.html` y `fisica_s14_campo_potencial_lab.html`):

* **1 archivo = 1 concepto o problema clave** (`data-arch="lab-amoled"`). Prohibido usar `"Mini-Lab"` o `*_unificado.html`, prohibido usar CDNs (`tailwindcss.min.js`, `jsdelivr`, etc.), barra de título superior, `.dot` de color en botones, sidebar, tarjetas pesadas o toggle claro/oscuro.
* **Núcleo compartido obligatorio (`lab-core.css?v=5` + `lab-core.js?v=5`) y registro:**
  * Enlazar `<link rel="stylesheet" href="lab-core.css?v=5" />` en `<head>` y `<script src="lab-core.js?v=5"></script>` al final de `<body>` (evitar duplicar CSS global inline).
  * `lab-core.js` activa `html.standalone`, monta el selector fijo de labs (`.lab-menu-btn` / `.lab-menu-pop`) al inicio de `.control-row`, sincroniza el relleno `--p` de todos los sliders y compensa tamaños de `<text>` en `<svg viewBox>` con `ResizeObserver`.
  * **Registro en fuente única:** registrar todo lab nuevo **solo** en `LAB_CATALOG` dentro de `apuntes/labs/lab-core.js`; no duplicar tarjetas a mano en `apuntes/labs/index.html`.
  * **Labs nuevos desde S16 (Estándar v2):** estructurar el `<script>` en 4 bloques `[1] CONFIG`, `[2] DOM & STAGE`, `[3] MODELO & RENDER`, `[4] EVENTOS & LOOP` y usar `window.LabKit` (`createPool`, `bindSlider`, `bindModes`, `bindReset`, `bindPointerDrag`, `setMetricBar`, `createLoop`, etc.). Detalle en `.agents/skills/cepre-lab-builder/SKILL.md` §2.
* **Simulación animada continua (`requestAnimationFrame` + suavizado `lerp` a 60 FPS):** El escenario protagonista debe estar vivo y animado en tiempo real (partículas/vectores/cargas/cuerpos/circuitos con interpolación suave `lerp` al mover controles y bandera `dragging` para no pelear con el arrastre directo). Encerrar partículas, líneas de campo y objetos móviles dentro de `<clipPath>` del `<svg>` para que nada se salga del cuadro.
  * **Cero *reflows* en el bucle de animación:** reutilizar nodos SVG (pool de anillos, rayos, pulsos y etiquetas) actualizando solo sus atributos en lugar de reconstruir con `innerHTML = ""` o insertar `<text>` nuevos cada cuadro (evita disparar el `MutationObserver` de `lab-core.js`), y actualizar `min`/`max` de sliders únicamente si cambian.
  * **Física sin bordes ni saltos falsos:** preferir integrador Velocity Verlet con subpasos sin amortiguamiento artificial ni rebotes en bordes invisibles; en escapes radiales no limitar el radio superior (escalar cámara suavemente con `lerp` + `smoothstep`) y detener solo por contacto físico real (placa, polo o núcleo).
* **Estética AMOLED fluida, chat vs. pantalla completa:**
  * Transparente en chat/iframe (`.wrap` `max-width: 640px`), fondo `#000000` en `html.standalone`: 1 columna fluida hasta `1159px` y **2 columnas balanceadas desde `@media (min-width: 1160px)`** (`1.16fr / 0.92fr`, estiradas a `height: 100vh` cuando `min-height: 680px` sin espacio vacío inferior).
  * Sin scrollbar lateral (`scrollbar-width: none; ::-webkit-scrollbar { display: none; }`) y sin selección accidental (`user-select: none`).
  * Tipografía fluida (`clamp(...)`), UI en `"Segoe UI Variable", "Inter", sans-serif`, encabezados `.panel-title` con `letter-spacing: 0.05em`, variables científicas (`.sci-var`) en serif cursiva, valores con `tabular-nums`, y `<sub>`/`<tspan>` seguros (cero subíndices Unicode de riesgo como `ₐ`, `ₚ`, `ᵣ`); si requiere fórmulas complejas, KaTeX offline (`apuntes/labs/vendor/katex/`).
  * **Métricas en HTML nativo:** para barras de progreso, lecturas numéricas y razones (`Q/K`, `C, Q, ΔV, U`), usar `.metrics-list`, `.metric-row`, `.status-banner` y `.ratio-row` en HTML nativo en lugar de meter texto/barras dentro de un `<svg viewBox>`, evitando así que se encojan en pantallas estrechas.
  * **Layout modular multi-SVG:** `min-width: 0` en flex/grid; `.control-row` con `.btn-group`/`.step-btn`, `#step-note` y `.ea-pill`; sliders `.slider-box` con pista `4.5 px` y `--p`; **nunca mezclar ejes distintos** ni aplicar `svg { width: 100% }` a íconos inline.
  * **Lienzo SVG y pie:** `#e4e4e7` base, `#60a5fa` / `#34d399` / `#f59e0b`, gradiente/halo sutil en partículas cuando aporta claridad, `.halo` `#000000` en textos y `.caption-bar` inferior con acento izquierdo.
* **QA multi-viewport obligatorio:** iterar con `python -B .agents/skills/cepre-lab-builder/audit_lab.py "<ruta>" --skip-shots` (verifica legibilidad mínima en píxeles, cero huecos negros, cero desborde y cero gráficos fuera de cuadro en **5 viewports**: `390×900`, `540×900`, `960×900`, `1366×900`, `1600×1050`), inspeccionar en navegador real y cerrar con `--visual-ok` (`APPROVED (LAB AMOLED + VISUAL QA)`).
* **Publicación automática (Cloudflare Pages + PWA):** cada vez que se termine de crear o editar cualquier archivo dentro de `apuntes/labs/`, ejecutar automáticamente `powershell -ExecutionPolicy Bypass -File scripts/deploy_labs.ps1` (actualiza `CACHE_VERSION` y `PRECACHE_URLS` en `apuntes/labs/sw.js` vía `scripts/update_labs_sw.py` y despliega solo `apuntes/labs/` con `wrangler pages deploy`; jamás crear `node_modules/` ni `.git` dentro de `G:\`).
