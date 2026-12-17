# Especificación Técnica v2.7 — Fichas HTML5/SVG, Simuladores Canvas 2D y Láminas Matplotlib

> **Regla de Activación Estricta:** Los validadores (`qa_validators.py`, `audit_lab.ps1`) y el builder de labs/láminas SOLO se ejecutan cuando el estudiante pida explícitamente crear o actualizar un entregable oficial en `apuntes/`; para dudas puntuales de práctica, responder directo en el chat en menos de 30 segundos sin usar herramientas de producción.

Blueprint determinista para producir visualizaciones científicas de nivel UNI con una sola plantilla CSS canónica, geometría calculada en Python, mutación SVG real en cada control y tema dual legible en ambos modos.

---

## 1. Reglas Anti-Deriva (Obligatorias en Todos los Chats)

1. **Una sola plantilla CSS canónica:** Clonar siempre los tokens `:root` y `[data-theme="light"]` de `examples/TEMPLATE_SVG_LAB.html` (`--bg-page`, `--bg-card`, `--bg-header`, `--bg-plot`, `--bg-pill`, `--border`, `--c-curve-1..4`, `--c-proc`, `--node-stroke`). Prohibido inventar tokens o layouts alternos (`--bg-app`, `--halo`, `.lab-grid`) o usar Tailwind CDN / librerías externas.
2. **Cabecera unificada obligatoria:** `.top-bar` + `.actions` (`☀️ Modo Cuaderno` / `🌙 Modo Oscuro`, **sin** `#btnExport` ni exportación PNG) + `.quick-nav` + `#toast`, seguida de `.legend-bar` externa. Prohibido usar `#modalTheory`, `.modal-bg` de PNG ni `window.print()`.
3. **Prohibición de "chips falsos" (Mutación SVG obligatoria) y secuencia PDF:**
   - Todo `.chip` en `.proc-bar` y todo `.mode-btn` debe modificar visiblemente la geometría o las capas del `<svg>` (recalcular `<path>`, mover cotas/vectores/meniscos/intersecciones o conmutar una capa visual dedicada).
   - Prohibido crear chips que solo cambien el texto inferior de `.note-strip` dejando el gráfico congelado.
   - Al pulsar cualquier `.chip` o `.mode-btn`, limpiar `.pt.active` dentro de su tarjeta padre.
   - Ordenar los `.chip` internos de cada simulación en la misma secuencia didáctica del PDF oficial (sin adelantar temas de secciones posteriores en el primer chip).
   - Si un botón promete "Paso a Paso" (por ejemplo, Gauss), debe mostrar cada paso real de la semana vigente sin saltar al resultado usando fórmulas de semanas futuras.
4. **Motor paramétrico único en Python (error `0.0 px`):**
   - Toda intersección, vértice, punto `.pt`, guía y flecha de cota se calcula en Python desde las mismas ecuaciones que trazan las curvas o polígonos.
   - Si un modo mueve una figura, el JS actualiza en bloque el contorno, los puntos `.pt`, sus etiquetas y sus cotas.
   - Verificar matemáticamente cada `sweep-flag` (`0` vs `1`) de arcos elípticos `A rx ry ...` antes de emitir el HTML.
5. **Exclusividad 1:1 y UTF-8 puro sin BOM:**
   - Exactamente 1 ficha por 1 curso y 1 semana (`apuntes/<curso>_s<XX>_<tema>_unificado.html`, o `apuntes/labs/<curso>_s<XX>_<tema>_lab.html` legado). Prohibido combinar semanas (`s10_s11`, `s12_s13`) o usar "Laboratorio" en títulos visibles de fichas unificadas.
   - Guardar con `open(path, "w", encoding="utf-8", newline="\n")` y verificar 0 mojibake (`ð`, `Ã`, `\ufffd`). En JS usar `'\u{1F319} Modo Oscuro'` o el emoji UTF-8 limpio `🌙 Modo Oscuro`.
6. **Orden Deductivo Lineal e Intercalado en Fichas Unificadas (`*_unificado.html`):**
   - **Ejemplos, demostraciones y figuras *in-place*:** Cada definición, propiedad o fórmula debe llevar su ejemplo numérico/ilustrativo (inline o en `.eq-box`), su demostración breve (`.proof-box`) y su figura embebida (`.fig-embed`) inmediatamente debajo del subtema que ilustra (prohibido mandarlos al final del bloque). En tablas de fórmulas notables, incluir el ejemplo verificado en la misma fila junto a cada fórmula.
   - **Cero referencias adelantadas entre secciones:** Prohibido enunciar propiedades que usen operaciones o conceptos de secciones posteriores (ej. no poner `Tr(AB)`, `(AB)^T` ni `A^m` en definiciones básicas antes de definir producto y potencias). Seguir estrictamente la secuencia deductiva del PDF oficial.
   - **Simulaciones intercaladas tras su sección:** Insertar cada `<section class="card">` interactiva inmediatamente después de la sección teórica que simula (`#sec1 → #card1 → #sec2 → #card2 → ... → Trampas de V/F`). Prohibido agrupar todas las tarjetas en un `.cards-grid` al final antes de Trampas V/F.
   - **Navegación y ancho completo:** Alinear los `.nav-pill` de `.quick-nav` exactamente en ese orden lineal y limitar `.svg-box .phase-svg` a `max-width: 560px` centrado cuando la tarjeta va a ancho completo.
   - **Lectura holgada y anti-compresión:** Prohibido agrupar varias propiedades separadas por comas en un mismo párrafo para ahorrar espacio u omitir definiciones/símbolos básicos; desglosar siempre una definición o propiedad por línea/ítem (por ejemplo, usando listas de propiedades limpias o `.theory-sublist`), definiendo cada símbolo antes de usarlo.

---

## 2. Enrutamiento de Motor y Referencias Doradas

1. **Diagramas y Gráficas Interactivas (SVG Determinista):**
   - HTML5 autocontenido con **1 `<svg>` independiente por tarjeta** (`viewBox="0 0 440 315"`).
   - **Referencias doradas oficiales en `apuntes/labs/`:**
     - `quimica_s10_manometria_tubos_u_lab.html` (geometría acoplada continua, conservación de niveles, selector Lima/Altura).
     - `quimica_s11_leyes_gases_lab.html` (escala exacta, arcos isotérmicos reales, toggle `K / °C`, tabla resumen UNI).
     - `trigonometria_s13_ecuaciones_inecuaciones_ct_lab.html` (C.T. paramétrica, arcos solución con extremos abiertos/cerrados y lectura lateral).
     - `quimica_s12_estado_liquido_viscosidad_lab.html` (Antoine real, Jurin dinámico, vectores moleculares dinámicos).
2. **Simuladores Dinámicos 60 FPS (Canvas 2D):**
   - HTML5 Canvas 2D + CSS nativo con `dpr = Math.min(window.devicePixelRatio || 1, 2)`, paso de tiempo acotado `dt <= 0.05` y `subSteps = 4`, heredando los tokens `:root` / `[data-theme="light"]`, cabecera `.top-bar` y `.legend-bar` de `examples/TEMPLATE_SVG_LAB.html` (sin botón ni modal PNG).
3. **Láminas Estáticas `.png` (`apuntes/img/*.png`):**
   - Matplotlib compacto (`2x1` vertical `figsize=(6.4, 8.6)` o `2x2` `figsize=(7.0, 7.0)`, `dpi=200`, `constrained_layout=True`).
   - Aplicar `apply_uni_style()`, usar `smooth_equilibrium()` cuando aplique y validar obligatoriamente con `assert_clean_figure(fig)` desde `.agents/skills/cepre-lab-builder/qa_validators.py` antes de `fig.savefig()`.

---

## 3. Coordenadas y Tipografía SVG (`viewBox="0 0 440 315"`)

- **Caja útil fija:** Eje Y en `x = 58` (`y = 258` a `28`, flecha en `y = 20`); Eje X en `y = 258` (`x = 58` a `416`, flecha en `x = 424`).
- **Caja segura de textos:** Todo `<text x="..." y="...">` debe quedar dentro de `[4, 436] × [10, 308]`.
- **Rótulos de ejes:** El rótulo del eje Y va siempre **horizontal arriba de la flecha** (prohibido `rotate(-90)`).
- **Halo protector obligatorio:** `text { paint-order: stroke; stroke: var(--bg-plot); stroke-width: 4px; stroke-linejoin: round; }`.
- **Notación matemática canónica sin LaTeX crudo:** Cero signos `$`, cero guiones bajos crudos (`_`) y cero marcas combinantes (`&#8407;`, `&#772;`), `⟂` (`\u27c2`), subíndices Unicode extendidos (`\u2090-\u209c`: `ₐ, ₑ, ₒ, ₓ`...), modificadores (`ᵀ` `\u1d40`, `ᵏ` `\u1d4f`, `ᵐ` `\u1d50`, `ᵢ` `\u1d62`, `ⱼ` `\u2c7c`) ni `𝕀` (`\U0001d540` / `&#120128;`) en HTML/SVG/JS (no renderizan bien en móvil; usar `ℝ−ℚ` para irracionales). En HTML usar obligatoriamente `.frac`, `.rad`+`.rad-body`, `.overline`, `.vec` y `<sub>`/`<sup>` (evitando fracciones lineales `1/2`, `kπ/2` o `√(...)`); en SVG usar subíndices numéricos básicos soportados (`H₂O`, `log₁/₂`, `X₁`, `Δh`) o `<tspan dy="3" font-size="7.5">...</tspan><tspan dy="-3" font-size="7.5">...</tspan>` en lugar de paréntesis tipo `v(x)` / `W(gas)` o glifos riesgosos.
- **Holgura mínima en cajas `<rect>`:** `rect.width - text.width >= 20 px`.
- **Unidades físicas exactas:** En cotas geométricas escribir por ejemplo `"Δh = 420 mm de Hg"`, nunca `"h = 420 mmHg"`.

---

## 4. Tema Dual, Tipografía Matemática y Diseño Visual

- **Tema Dual:** Modo Oscuro (`#060b16` / `#0c1424`) y Modo Cuaderno (`[data-theme="light"]`, `#f1f5f9` / `#ffffff`, texto `#0f172a`).
- **Sin Exportación PNG:** Queda removida permanentemente toda UI o código de exportación PNG (`#btnExport`, `#btnSnap`, `#modalBg` / `.modal-bg`, `serializeSvg()`, `generateFullPng()`).
- **Legibilidad Matemática Móvil:** Usar fuente matemática serif dedicada (`.math`: `"Cambria Math", "STIX Two Math", "Noto Serif", Georgia, serif`) para `∈, ∉, ℤ, ℕ, ℝ, ∀, ∃, ⇔, ⇒, |, ∤` evitando falsos `€` en Android, y tarjetas visuales (`.concept-card`, `.prop-list`, `.ex-box`, `.warn-box`, `.proof-box`, `.eq-pill`) para jerarquía limpia.

---

## 5. Compuerta QA Obligatoria

1. Ejecutar `validate_lab_html(html_text)` desde `.agents/skills/cepre-lab-builder/qa_validators.py` en Python y confirmar **0 errores** antes de entregar.
2. Verificar manualmente en el código que cada `.chip` y `.mode-btn` altera elementos del DOM dentro del `<svg>`.
3. En el PC local (Windows), confirmar compuerta final con:
   `powershell -ExecutionPolicy Bypass -File ".agents\skills\cepre-lab-builder\audit_lab.ps1" "<ruta_html>"` → **`APPROVED (v2.7 APP-SHELL)`** en modo oscuro y Modo Cuaderno.
