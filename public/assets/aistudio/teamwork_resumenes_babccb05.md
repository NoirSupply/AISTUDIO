---
trigger: model_decision
description: "Directiva corta cuando se delegan cuadernos Typst A5 en apuntes/ mediante subagentes"
---

# Directiva de Teamwork para Cuadernos Typst A5 (UNI 2027-1)

Aplica a todo subagente (`invoke_subagent`) únicamente cuando Paul pida explícitamente crear o actualizar un cuaderno en `apuntes/`:

* **Regla única:** Seguir `.agents/rules/fichas-apuntes.md` y `.agents/skills/teamwork-resumen-cuaderno/SKILL.md`, tomando `apuntes/Fisica_Semana_14_Resumen_Cuaderno.typ` como molde real (~6–12 KB, viñetas breves de 1–2 líneas, 1–2 `.svg` claros/transparentes en `apuntes/img_light/*.svg`, erratas del PDF corregidas, cierre con `#trampa(titulo: "Trampas de V/F y Notas Clave")`), compilando a `apuntes/<Curso>_Semana_<XX>_Resumen_Cuaderno.pdf`.
* **Sin HTML automático:** Generar **solo** `.typ` -> `.pdf` + `.svg` en `img_light/` (no compilar `*_unificado.html` salvo pedido expreso).
* **Validación:** Ejecutar `audit_lab.py <archivo.svg>` sobre cada SVG (`python -B`, sin dejar `__pycache__`) y verificar compilación limpia con `typst compile`.
