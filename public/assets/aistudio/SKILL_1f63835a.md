---
name: uni-fisica-3d
description: >
  ONLY activate when the user explicitly requests "simular física real", "simulación 3D",
  "escena 3D", or a 3D video (do NOT activate for normal physics or geometry problem solving).
  Renders photorealistic 3D physics simulations in Blender 5.3.0 (--background bpy script with
  Cycles OPTIX + AgX, scripts in scripts/sims3d/, temp frames in %TEMP%\uni_blender_tmp\,
  final H.264 MP4 in apuntes/video/) by default, keeping local Three.js UMD (60 FPS WebGL)
  only when explicitly asked for "interactivo", "HTML", or "para mover con el mouse" (using pure AMOLED `#000000` canvas and minimalist hairline HUD).
---

# UNI Física 3D — Motor Principal Blender (`bpy`) + Opción Secundaria Three.js

> **Activación automática:** Se activa siempre que Paul pida **"simular física real"**, una **"simulación 3D"** o una **"escena 3D"**.
> - **Por defecto (fotorrealismo):** **Blender 5.3.0** vía script `bpy` en `--background` (`Cycles OPTIX` + `AgX`) → `.mp4` en `apuntes/video/`.
> - **Solo si Paul pide explícitamente `"interactivo"`, `"HTML"` o `"para mover con el mouse"`:** Three.js UMD local (60 FPS WebGL) → `.html` autocontenido en `apuntes/sims3d/`.

---

## 1. Prohibiciones Explícitas
- **PROHIBIDO** usar `matplotlib` 3D (`Axes3D` / `mpl_toolkits.mplot3d`) para simulaciones o videos de física 3D.
- **PROHIBIDO** envolver escenas 3D en tarjetas oscuras o estructura editorial de `TEMPLATE_SVG_LAB.html` (`uni-lab-builder`). No aplicar `validate_lab_html()` ni `TEMPLATE_SVG_LAB.html` sobre `apuntes/sims3d/` ni `apuntes/video/`.
- **PROHIBIDO** guardar frames PNG intermedios dentro de Google Drive (`h:\Otros ordenadores\...`); todo temporal va en `%TEMP%\uni_blender_tmp\`.
- **PROHIBIDO** usar CDNs (`cdn.jsdelivr.net`, `unpkg.com`, `cdnjs`) o ES Modules (`type="module"`) en la opción secundaria Three.js.
- **Directiva UNI inviolable:** Cero menciones a `"CEPRE"`, `"preuniversitario"`, `"academia"` o `"admisión"` en títulos visibles, HUD, textos 3D o nombres de archivo.

---

## 2. Motor Principal: Blender 5.3.0 por Script (`bpy --background`)

### 2.1 Entorno verificado en este equipo
- **Ejecutable:** `C:\Users\mgxan\AppData\Local\Programs\Blender Foundation\blender-5.3.0-windows-x64\blender.exe` (añadido al `PATH` de usuario).
- **Versión:** `Blender 5.3.0` (edición portable).
- **Motores disponibles:** `'CYCLES'`, `'BLENDER_EEVEE'`, `'BLENDER_WORKBENCH'` (usar `'CYCLES'` para acabado fotorrealista).
- **GPU activa en Cycles:** `NVIDIA GeForce RTX 3050` vía backend **`OPTIX`** (`compute_device_type = 'OPTIX'`, respaldo `'CUDA'`).
- **Rutas de trabajo:**
  - Script `bpy`: `scripts/sims3d/<curso>_s<XX>_<tema>_blender.py`
  - Frames temporales y previews: `%TEMP%\uni_blender_tmp\<tema>\`
  - Salida final MP4: `apuntes/video/<curso>_s<XX>_<tema>_3d.mp4` (replicado en `<artifact_dir>/`).

### 2.2 Estándar Fotorrealista Obligatorio (`bpy` — API Blender 5.3)
1. **Gestión de color `AgX` y exposición calibrada:**
   - `scene.view_settings.view_transform = 'AgX'`
   - `scene.view_settings.look = 'AgX - Medium High Contrast'` (looks disponibles en 5.3: `'None'`, `'AgX - Punchy'`, `'AgX - Very High Contrast'`, `'AgX - High Contrast'`, `'AgX - Medium High Contrast'`, `'AgX - Base Contrast'`, `'AgX - Medium Low Contrast'`, `'AgX - Low Contrast'`, `'AgX - Very Low Contrast'`)
   - `scene.view_settings.exposure = 0.0` (cero luces quemadas).
2. **Cycles GPU + Denoising:**
   - Activar `OPTIX` sobre la RTX 3050 (`prefs.compute_device_type = 'OPTIX'`, `prefs.get_devices()`, `d.use = (d.type == 'OPTIX')`, `scene.cycles.device = 'GPU'`).
   - `scene.cycles.use_denoising = True`, `scene.cycles.denoiser = 'OPENIMAGEDENOISE'`.
3. **Ciclorama de estudio real:**
   - Fondo/piso continuo curvo (plano extruido con transición suave en arco, **sin** horizonte cortado ni rejillas CAD).
   - Material grafito mate: `Principled BSDF` con color oscuro neutro (`~0.045, 0.052, 0.065` lineal), `Roughness ~0.78`, `Specular IOR Level ~0.35`.
4. **Iluminación física de estudio (3 puntos + mundo tenue):**
   - Tres luces `AREA` suaves (`use_nodes` o energía calibrada): **Key** cálida (`~5000–5400 K`), **Fill** fría tenue lateral, **Rim** trasera para perfilar siluetas metálicas/cerámicas.
   - `World` Background oscuro de baja intensidad (`Strength <= 0.12`), evitando sumar dos entornos intensos a la vez.
5. **Geometría e ingeniería real (`Principled BSDF` Blender 5.3):**
   - Aplicar modificador `BEVEL` (`width >= 0.003`, `segments >= 2`, `use_clamp_overlap = True`) + `bpy.ops.object.shade_auto_smooth()` en **toda** pieza mecánica (nunca cubos con aristas filosas a 90° ni `use_auto_smooth`, eliminado en 4.1+).
   - **Sockets exactos de `Principled BSDF` en Blender 5.3:** usar `'Base Color'`, `'Metallic'`, `'Roughness'`, `'IOR'`, `'Specular IOR Level'`, `'Anisotropic'`, `'Coat Weight'`, `'Coat Roughness'`, `'Emission Color'`, `'Emission Strength'` (prohibido usar nombres obsoletos como `'Specular'`, `'Clearcoat'` o `'Emission'`).
   - Materiales realistas: aluminio cepillado con ruido procedural (`NoiseTexture` + `Bump`), latón pulido/cepillado, acero pavonado, cerámica esmaltada (`Coat Weight ~0.85`), cables reales con `Curve` extruida.
6. **Cámara cinematográfica:**
   - Lente `50–85 mm` (`cam.data.lens`), profundidad de campo sutil (`cam.data.dof.use_dof = True`, `focus_object` o `focus_distance` en el objeto principal, `aperture_fstop ~4.0–5.6`).
7. **Física real determinista:**
   - Integrar la EDO dinámica en Python con **RK4** o **Velocity Verlet** (`dt_sim <= 0.001 s`), verificar conservación de energía ($\Delta E$) y unidades SI antes de poblar keyframes a **30 fps**.

### 2.3 Flujo Obligatorio en 2 Fases (Preview → Render Final MP4)
- **Fase 1 — Fotograma de prueba (SIEMPRE primero):**
  - Renderizar **1 solo fotograma representativo** (`preview_<tema>.png` a `1280×720`) en `%TEMP%\uni_blender_tmp\<tema>\preview_<tema>.png` (copiado a `<artifact_dir>/`) usando `blender --background --python scripts/sims3d/<archivo>_blender.py -- --preview`.
  - **Mostrar el `preview_<tema>.png` a Paul** para aprobar iluminación, materiales y encuadre **antes** de lanzar el render completo.
- **Fase 2 — Render completo H.264 30 fps (solo tras aprobación):**
  - Nota Blender 5.3: `image_settings.file_format` no expone `'FFMPEG'`; renderizar secuencia `PNG` en `%TEMP%\uni_blender_tmp\<tema>\frame_%04d.png` y codificar inmediatamente con `ffmpeg` (`imageio_ffmpeg`, `-c:v libx264 -pix_fmt yuv420p -r 30 -crf 18 -movflags +faststart`) hacia `apuntes/video/<curso>_s<XX>_<tema>_3d.mp4`.
  - Verificar integridad con `ffprobe` / `read_file` de frames y limpiar `%TEMP%\uni_blender_tmp\<tema>\` al terminar.

---

## 3. Opción Secundaria: Three.js UMD Local (Solo si Paul pide `"interactivo"` / `"HTML"` / `"para mover con el mouse"`)

- **Ruta de salida:** `apuntes/sims3d/<curso>_s<XX>_<tema>_3d.html` (UTF-8 sin BOM), replicado en `<artifact_dir>/` para `<agent-embed src="file:///...">`.
- **Dependencias locales autocontenidas:** leer `apuntes/vendor/three/three.min.js` y `apuntes/vendor/three/OrbitControls.js` (r147 UMD) e inyectarlos inline en `<script>` (cero CDN, cero `type="module"`).
- **Estándar Estudio PBR Moderno + HUD Glassmorphism:**
  - `antialias: true`, `pixelRatio <= 2`, `physicallyCorrectLights = true`, `ACESFilmicToneMapping`, `toneMappingExposure = 1.1`, `outputEncoding = THREE.sRGBEncoding`.
  - Entorno HDR procedural (`PMREMGenerator.fromScene`) con 3 paneles softbox en verdadero rango HDR (`×2.8`–`×4.0`) + banda de horizonte suave asignado a `scene.environment`.
  - Fondo degradado `#0b0f17 → #151b26`, `FogExp2` coincidente, piso mate `#2a3240` con `roughnessMap` (`0.72–0.90`), sombras suaves `2048×2048` (`shadow.radius = 4`) y planos radiales de sombra de contacto (`transparent: true`, `depthWrite: false`) bajo bases apoyadas en el suelo.
  - Prohibido `THREE.ArrowHelper` o `THREE.Line` de 1 px para vectores/estelas: usar flechas 3D reales (`CylinderGeometry` 16 seg. + `ConeGeometry` 20 seg. con `MeshPhysicalMaterial`) y estela suavizada (`InstancedMesh`).
  - Reutilizar geometrías deformables (p. ej. resorte en longitud unitaria escalado por `scale.x`), añadir `roughnessMap` + `bumpMap` (`bumpScale: 0.004`) en metales cepillados, separar físicamente bancos comparativos y desplazar `controls.target.x` en escritorio (p. ej. `-0.35`) para despejar el HUD *glassmorphism*.
  - Integrador RK4 / Velocity Verlet con sub-pasos fijos y verificación headless bajo `file:///` (`console.error = 0`, `pageerror = 0`, capturas escritorio + móvil).
