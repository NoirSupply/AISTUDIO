---
name: teamwork-resumen-cuaderno
description: Flujo para redactar y auditar cuadernos semanales en Typst A5 papel crema (.typ -> .pdf + .svg claros) a partir de las diapositivas oficiales UNI 2027-1 en references/diapositivas/.
---

# Cuaderno Semanal Typst A5 + Láminas `.svg` Claras (UNI 2027-1)

> **Activación:** Ejecutar **solo** cuando Paul pida explícitamente crear o actualizar un resumen en `apuntes/`. Para dudas de práctica o explicaciones interactivas en el chat, responder directo sin herramientas de producción.

## 1. Reglas Base
* **Archivos de salida:** código fuente `apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.typ` y PDF compilado `apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.pdf` (sin tildes en `<Curso>`: `Algebra`, `Aritmetica`, `Fisica`, `Geometria`, `Quimica`, `Trigonometria`; sin sufijos `_V2`).
* **Estándar Typst A5 Institucional UNI:** importar `"templates/uni_cuaderno_a5.typ"` (`148mm x 210mm`, `#faf8f2`, escudo oficial en esquina superior, márgenes `9.5mm x 12mm`, `Libertinus Serif` `10.9pt` + `New Computer Modern Math` `11.2pt`, paleta sobria guinda/grafito). No compilar HTML semanal (`*_unificado.html`) salvo pedido expreso.
* **Molde de referencia:** `apuntes/Fisica_Semana_14_Resumen_Cuaderno.typ` (~6–12 KB).
* **Directiva UNI:** Cero menciones a `"CEPRE"`, `"preuniversitario"`, `"academia"` o `"admisión"`.

---

## 2. Flujo en 3 Pasos

### Paso 1: Extracción del PDF Oficial (`2027-1`)
* Leer las diapositivas oficiales de la semana en `references/diapositivas/<Curso>/Semana_<XX>/` respetando el corte vigente `2027-1`.
* Extraer definiciones, teoremas con sus restricciones/dominios, constantes, casos borde y criterios en el orden natural de las diapositivas, saltando ejercicios propuestos y anotando erratas comprobadas del PDF.

### Paso 2: Redacción en Formato Cuaderno Real (`.typ`)
* **Encabezado:** invocar `#show: cuaderno.with(curso: "...", semana: "...", titulo: "...", subtitulo: "...")`.
* **Claridad y orden:** Presentar cada símbolo, variable y unidad antes o justo al usarlo (cero referencias adelantadas). Redactar en **viñetas directas de 1–2 líneas** (`- *Término:* explicación clara + ejemplo breve`), ecuaciones centradas limpias (`arrow(E)` para vectores, nunca `vec(E)`), cajas `#ley`, `#clave`, `#trampa` y tablas breves con subtítulo arriba. Prohibido escribir párrafos largos (> 55 palabras) o plantillas mecánicas tipo *"¿Por qué físico?"*.
* **Gráficos `.svg` claros (`apuntes/img_light/*.svg`):** Incluir 1–2 láminas autocontenidas con fondo transparente (`fill="none"`, tinta `#18181b` + acentos `#1d4ed8`/`#047857`/`#b45309`, halo `#faf8f2`, cero `var(--...)`) mediante `#figura(caption: "...")[#image("img_light/<archivo>.svg", width: 100%)]`. Si parte de un SVG existente en `apuntes/img/`, generar su variante con `python -B scripts/svg_to_light.py <archivo.svg>` sin sobrescribir el original.
* **Cierre:** Terminar con `#trampa(titulo: "Trampas de V/F y Notas Clave")[ ... ]`.

### Paso 3: Compilación y Validación Rápida
* Auditar cada SVG en `apuntes/img_light/` con `python -B .agents/skills/cepre-lab-builder/audit_lab.py apuntes/img_light/<archivo>.svg`.
* Compilar con `typst compile apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.typ` y confirmar cero errores ni advertencias de desborde.
