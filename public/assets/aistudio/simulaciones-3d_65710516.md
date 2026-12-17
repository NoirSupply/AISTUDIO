---
trigger: model_decision
description: "SOLO activar cuando el usuario pida explícitamente una simulación 3D interactiva, escena 3D o video 3D (NO activar en ejercicios normales de Física o Geometría). Reglas para geo3d_builder.py / Three.js y Blender 5.3.0 (UNI 2027-1)."
---

# Reglas de Simulaciones 3D Interactivas (v3.0 — UNI 2027-1)

* **Motor Principal Unificado (`scripts/geo3d_builder.py` v3.0 — Three.js UMD local, 0 CDN):**
  - Dependencias offline en `apuntes/vendor/three/` (`three.min.js` + `OrbitControls.js`) + etiquetas 3D KaTeX locales (`apuntes/labs/vendor/katex/`) + Tema Dual automático (`MutationObserver` en `data-theme`: Oscuro mate y Modo Cuaderno claro).
  - **Modo Doble:**
    1. **Embebido en fichas HTML v3.0 (`window.UNI3D.mount`):** dentro de tarjetas interactivas con activación lazy, controles físicos/geométricos y pantalla completa.
    2. **Standalone (`apuntes/sims3d/<nombre>.html`):** compilado con `python3 scripts/geo3d_builder.py --json <escena.json> [--out apuntes/sims3d/<nombre>.html]`, replicado en `<artifact_dir>/` y embebido con `<agent-embed src="file:///...">`.
  - Soporta tanto **Geometría del Espacio** (`solids`, planos, aristas, ángulos, pasos) como **Física 3D interactiva** (ej. `physics_sim: "electrostatics_3d"` con cargas $Q_1, Q_2$, líneas de campo 3D RK4, vectores $\vec{E}$, equipotenciales y partícula de prueba).
* **Videos fotorrealistas en Blender (Opcional — solo en PC local con GPU):**
  - Únicamente si Paul pide explícitamente un video `.mp4` renderizado en **Blender**, seguir `.agents/skills/uni-fisica-3d/SKILL.md` (no disponible en el entorno Linux en la nube).
* **Compuerta QA Obligatoria y Prohibiciones:**
  - Validar toda escena 3D standalone con `python3 .agents/skills/cepre-lab-builder/audit_lab.py "apuntes/sims3d/<nombre>.html" --shots-dir "tmp/qa_shots/<nombre>"`, inspeccionar visualmente los PNGs en Oscuro y Modo Cuaderno y sellar con `--visual-ok`.
  - **Matplotlib `Axes3D`:** desactivado para 3D (reemplazado por `scripts/geo3d_builder.py` / Three.js UMD local).
  - **PROHIBIDO** aplicar `TEMPLATE_SVG_LAB.html` o `compile_ficha.py` directamente sobre `apuntes/sims3d/` o `apuntes/video/`.
