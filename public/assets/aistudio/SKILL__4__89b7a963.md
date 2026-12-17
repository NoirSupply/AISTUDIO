---
name: uni-banco-examenes
description: Recopila, filtra y organiza preguntas reales de exámenes pasados UNI desde references/evaluaciones_ep2/, banco_ep2_2027_1_filtrado.json y carpetas en Google Drive por curso y tema específico, entregándolas en modo práctica sin spoilers y verificando intentos con SymPy.
---

# UNI Banco de Exámenes Pasados y Modo Práctica

Flujo para localizar, filtrar y entregar preguntas reales de evaluaciones pasadas respetando el corte curricular vigente (`2027-1` + exclusión de clase del sábado 28 nov y S14+) y el modo práctica sin spoilers.

## 1. Fuentes Priorizadas
1. **Fuente Principal PC5 (Activo — Dom 13/12/2026):**
   - `banco_pc5_pasadas.json` (518 ítems válidos `2019-2` a `2025-2` + `2026-2` retro, vía `python cepre_tool.py filtrar --banco pc5 --solo-validos --sin-liquidar` y `python cepre_tool.py get pc5 <id>`).
   - `references/evaluaciones_pc5/`: `PC5_2019_2.pdf` a `PC5_2025_2.pdf`, `Retroalimentacion_PRE_PC5_2026_2.pdf` y `RECOPILACION_PC5_PRE.pdf`.
2. **Exámenes Parciales y Final (Arrastre y Final 07/02/2027):**
   - `references/evaluaciones_ep2/` (incluyendo `2027_I_EP2.pdf`, `2026_II_EP2.pdf`–`2011_I_AL_2017_II_EP2.pdf`) y `references/evaluaciones_final/PROBLEMAS_RESUELTOS_EXAMEN_FINAL_2025_2.pdf`.
   - `banco_ep2_pasados.json` vía `python cepre_tool.py filtrar --solo-validos --sin-liquidar` y `python cepre_tool.py get ep2_pasados <id>` (para arrastre S10–S13).
3. **Banco Boletín Local (`2027-1`):**
   - `banco_ep2_2027_1_filtrado.json` y los JSONs indexados (`alg2`, `arit2`, `fis2`, `quim2`, `geo2`, `trigo2`) vía `python cepre_tool.py get`.
4. **Google Drive (`gdrive` CLI):** Carpeta `PURAS EXS` (`PC5/`, `PC6/`, `PC7/`, `EP1/`, `EP2/`) y carpetas de cursos (`Psicologia` S01–S18, etc.) para evaluaciones adicionales no descargadas.

## 2. Reglas de Filtrado y Extracción
1. **Filtro curricular estricto `2027-1` (PC5 — S14 y S15):** Verificar siempre contra los sílabos PDF `2027-1` en `references/` antes de incluir una pregunta. En PC5 considerar los feriados del **martes 08 y miércoles 09 de diciembre** (Física S15 solo condensadores; Geometría S15 solo poliedros/Euler sin poliedros regulares; Álgebra S15 sistemas lineales; Aritmética S15 números primos; Química S13 sáb + S14–S15 Equilibrio, Ácidos/Bases y Electroquímica I; Trigonometría S13 sáb + S14–S15 Sistemas/Inecuaciones, Oblicuángulos y Áreas; Humanidades PC5: 7 Psicología + 7 Filosofía).
2. **Transcripción fiel:** Encabezado **`[Archivo.pdf — Pregunta #N]`**, enunciado en LaTeX limpio y 5 alternativas `A)`–`E)`.
3. **Cero invención y manejo honesto de figuras:** Si un problema escaneado requiere ver un diagrama no incluido en texto, renderizar/inspeccionar la página o indicar `⚠️ Requiere ver figura en <Archivo.pdf>, Pregunta #N`.
4. **Cero palabras prohibidas:** Omitir en títulos o texto al estudiante cualquier sigla o término preuniversitario.

## 3. Modo Práctica (Sin Spoilers), Minuto 0 Instantáneo y Verificación Determinista
1. **Minuto 0 Instantáneo (Cero Pre-Cálculo):** Al entregar un problema nuevo (o pasar al siguiente tras un `done`), PROHIBIDO ejecutar `cepre_tool.py calc`, `verify`, SymPy, Python ad-hoc o renderizar páginas de PDF (`check_*.png`) para pre-resolver o auditar el enunciado. En Minuto 0 solo se permite `cepre_tool.py done` (si cerramos el anterior) + `cepre_tool.py filtrar` / `get ep2_pasados` en un solo comando, y pegar de inmediato el enunciado, alternativas y figura (sin pre-resolver ni calcular nada).
2. **Sin claves al entregar:** Nunca mostrar las claves ni la solución al presentar la tanda (salvo pedido expreso).
3. **Verificación obligatoria en el turno siguiente:** SymPy (`python cepre_tool.py calc` / `verify`) y cualquier verificación visual de PDF (`check_*.png`) SOLO se ejecutan en el turno siguiente, después de que el estudiante envíe su clave/intento o pida `"destráncame"` / `"solución completa"`, antes de confirmar o corregir cualquier clave.
4. **Corrección quirúrgica:** Ante error, señalar la línea o hipótesis inválida y dar una pista; entregar desarrollo completo solo si el estudiante lo solicita (`"destráncame"`, `"solución completa"`).
