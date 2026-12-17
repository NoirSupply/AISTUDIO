---
name: resolucion-grafica-chat
description: >-
  Crea explicaciones interactivas y resoluciones gráficas en el chat mediante widgets HTML+SVG 2D (estilo AMOLED minimalista tipo editor moderno, con los datos exactos del enunciado, gráficas con sliders de parámetros o construcciones paso a paso) embebidos con generative_ui, sin crear scripts .py ni ejecutar compiladores de apuntes/. Úsala cuando Paul pida "resolver gráficamente", "ver el gráfico", "dibuja los trazos", "muéstrame interactivamente" o pida entender cómo cambia una función, vector, circuito o sistema al variar parámetros.
---

# Explicación Interactiva y Resolución Gráfica en Chat (Estilo AMOLED Minimalista)

> **Cuándo usar:** Cuando Paul pida en el chat una explicación visual o interactiva de un ejercicio o concepto:
> - **Álgebra y Trigonometría:** gráficas con los datos exactos del enunciado, asíntotas/cortes y sliders o botones para ver transformaciones en vivo (ej. $|f(x)|$, $f(|x|)$, desplazamientos, inecuaciones, circunferencia trigonométrica, amplitud/periodo).
> - **Geometría (plana y del espacio):** construcción paso a paso con trazos auxiliares, marcas de $90^\circ$ en perspectiva, arcos y cotas exactas.
> - **Física y Química:** vectores, diagramas de cuerpo libre, campo/equipotenciales, ciclos termodinámicos, $Q$ vs. $K$ o desplazamientos de Le Chatelier con controles manipulables.
> **Excepción:** Si Paul pide explícitamente *"en 3D"*, *"para rotar con el mouse"* o *"escena 3D"*, usar `.agents/rules/simulaciones-3d.md`. Si pide guardar un Lab persistente en `apuntes/labs/` o un cuaderno en `apuntes/`, usar `.agents/rules/fichas-apuntes.md`.

---

## 1. Reglas de Higiene y Rapidez
1. **Cero archivos `.py` ni compiladores de `apuntes/`:** No crear scripts `.py` en el repositorio ni ejecutar compiladores/validadores de `apuntes/` para widgets efímeros del chat.
2. **Cálculo exacto en memoria:** Si la figura requiere proyección 3D→2D, raíces, intersecciones o curvas exactas, calcularlas con un único comando rápido `python -B -c "..."` en memoria (sin guardar nada en disco).
3. **Salida en `<artifact_dir>/`:** Escribir un único HTML autocontenido (`<tema>_<id>.html`) con `ArtifactMetadata` (`UserFacing: true`, `RequestFeedback: false`) y embeberlo en el chat con:
   ```html
   <agent-embed src="file:///<artifact_dir>/<archivo>.html"></agent-embed>
   ```

---

## 2. Estándar Visual AMOLED Sobrio (0 CDNs)

Seguir el diseño AMOLED sobrio y limpio del molde **`apuntes/labs/quimica_s14_equilibrio_le_chatelier_lab.html`** (cero barra de título superior, cero `.dot`, cero tarjetas pesadas, cero botones azul brillante, cero CDNs):

* **Tokens, fondo e higiene táctil:** Nunca sobrescribir `:root` dentro del chat; aplicar tokens solo bajo `html.standalone` (`background: #000000`), manteniendo `html, body { margin: 0; padding: 0; background: transparent; scrollbar-width: none; overflow-x: hidden; }` (más `::-webkit-scrollbar { display: none; }` para evitar la barra blanca lateral) y `* { user-select: none; -webkit-user-select: none; }` para cero selección accidental al arrastrar/pulsar. Activar `if (window.self === window.top) document.documentElement.classList.add("standalone");` y, en escritorio (`html.standalone` a `@media (min-width: 900px)`), permitir ancho completo responsive para que también llene la pantalla si se abre directo en Chrome.
* **Tipografía diferenciada (estilo simulador universitario, 0 CDNs):** cuerpo en `"Segoe UI Variable", "Inter", system-ui, sans-serif`, títulos `.panel-title` con `letter-spacing: 0.06em`, variables científicas (`.sci-var`) en serif cursiva (`"Cambria Math", "STIX Two Text", Georgia, serif`) y valores numéricos en monoespaciado `tabular-nums`.
* **Controles modernos y sliders AMOLED:** barra `.control-row` con borde inferior fino (`1px solid rgba(255,255,255,0.085)`), cápsula `.btn-group` (`rgba(255,255,255,0.032)`, botones `.step-btn` solo texto, activo translúcido sin `.dot`), **sliders finos de `4 px` con progreso dinámico `--p` (`linear-gradient`)** y thumb circular `12 px` blanco con borde `--c` y halo `#000000` (`touch-action: pan-y`; con flag `dragging` si los valores evolucionan en vivo), y nota monoespaciada `#step-note`. Soportar atajos (`←`, `→`, `0`, `1..N`).
* **Layout modular multi-SVG y móvil (`<= 500 px`):** `min-width: 0` en contenedores grid/flex e `input[type="range"]`; el escenario principal (ej. reactor molecular o construcción geométrica) lleva el protagonismo; no aplicar `svg { width: 100% }` a mini íconos inline dentro de pills/botones; **separar siempre cada gráfica con ejes distintos en su propio panel independiente con ejes rotulados** (nunca superponer perfiles energéticos $H$ sobre curvas temporales $v$ vs. $t$).
* **SVG sobrio y legible:** base monocromo (`#e4e4e7`, `#a1a1aa`) + acento técnico contenido (`#60a5fa`, `#34d399`, `#f59e0b`), planos con sombreado limpio (`fill-opacity: 0.13–0.15`), trazos redondeados, `font-variant-numeric: tabular-nums`, halo `#000000` (`stroke-width: 3px`) y márgenes `>= 16 px`.
* **Nota inferior (`.caption-bar`):** `background: rgba(255,255,255,0.032); border: 1px solid rgba(255,255,255,0.085); border-left: 2px solid rgba(255,255,255,0.35); border-radius: 8px; padding: 8px 11px;`.
* **Deducción breve en el chat:** Debajo del embed, resumir en pasos cortos y claros (formato UNI `$$ ... $$`, sin palabras institucionales prohibidas) lo que muestra el gráfico. Si se verifica visualmente, usar reglas CSS preventivas primero y máximo 1 captura headless final al cerrar cambios grandes de layout.
