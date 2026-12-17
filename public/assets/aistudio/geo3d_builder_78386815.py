#!/usr/bin/env python3
"""
geo3d_builder.py — Motor 3D Unificado v3.0 (Three.js UMD local, 0 CDN)
Soporta Geometría del Espacio y Física 3D interactiva, tema dual (Oscuro / Cuaderno),
etiquetas 3D con KaTeX, y modo doble:
  1. Embebible dentro de fichas HTML v3.0 (window.UNI3D.mount con activación lazy + pantalla completa).
  2. Standalone hacia apuntes/sims3d/<nombre>.html.

Uso CLI:
    python3 scripts/geo3d_builder.py --json <escena.json> [--out apuntes/sims3d/<nombre>.html]
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
THREE_VENDOR_DIR = ROOT_DIR / "apuntes" / "vendor" / "three"
KATEX_VENDOR_DIR = ROOT_DIR / "apuntes" / "vendor" / "katex"
FORBIDDEN_WORDS = ("cepre", "preuniversitario", "academia", "admisión", "admision")


def _check_clean_text(text: str, label: str) -> None:
    low = text.lower()
    for word in FORBIDDEN_WORDS:
        if word in low:
            raise ValueError(f"Palabra prohibida '{word}' encontrada en {label}.")


def get_three_vendor_bundle() -> str:
    three_js_path = THREE_VENDOR_DIR / "three.min.js"
    orbit_js_path = THREE_VENDOR_DIR / "OrbitControls.js"
    if not three_js_path.exists() or not orbit_js_path.exists():
        raise FileNotFoundError(f"Faltan dependencias locales Three.js en {THREE_VENDOR_DIR}")
    three_js = three_js_path.read_text(encoding="utf-8").replace("</script>", "<\\/script>")
    orbit_js = orbit_js_path.read_text(encoding="utf-8").replace("</script>", "<\\/script>")
    return f"{three_js}\n{orbit_js}"


def get_geo3d_css() -> str:
    return r"""
/* === UNI3D Motor 3D v3.0 (Dual Theme + Embebible + Standalone) === */
.sim3d-wrap {
  --s3d-bg: radial-gradient(circle at 52% 46%, #1f2938 0%, #141b26 58%, #0d131d 100%);
  --s3d-panel: rgba(11, 18, 34, 0.86);
  --s3d-border: rgba(148, 163, 184, 0.25);
  --s3d-text: #e2e8f0;
  --s3d-sub: #94a3b8;
  --s3d-lbl-bg: rgba(11, 18, 34, 0.90);
  --s3d-accent: #38bdf8;
  --s3d-gold: #fde047;
  position: relative;
  display: flex;
  flex-direction: column;
  background: var(--bg-card, #0c1424);
  color: var(--s3d-text);
  border-radius: 12px;
  overflow: hidden;
}
[data-theme="light"] .sim3d-wrap {
  --s3d-bg: radial-gradient(circle at 50% 42%, #ffffff 0%, #f1f5f9 62%, #e2e8f0 100%);
  --s3d-panel: rgba(255, 255, 255, 0.92);
  --s3d-border: rgba(100, 116, 139, 0.28);
  --s3d-text: #0f172a;
  --s3d-sub: #475569;
  --s3d-lbl-bg: rgba(255, 255, 255, 0.94);
  --s3d-accent: #0284c7;
  --s3d-gold: #b45309;
}
.sim3d-wrap.sim3d-fullscreen {
  position: fixed;
  inset: 0;
  z-index: 9990;
  border-radius: 0;
  width: 100vw;
  height: 100vh;
}
.sim3d-stage {
  position: relative;
  width: 100%;
  height: 410px;
  background: var(--s3d-bg);
  overflow: hidden;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}
.sim3d-wrap.sim3d-standalone {
  height: 100vh;
}
.sim3d-wrap.sim3d-standalone .sim3d-stage {
  flex: 1 1 auto;
  height: auto;
  min-height: 0;
}
.sim3d-wrap.sim3d-fullscreen .sim3d-stage {
  flex: 1 1 auto;
  height: auto;
  min-height: 0;
}
@media (max-width: 640px) {
  .sim3d-stage { height: 340px; }
}
.sim3d-canvas-host {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}
.sim3d-canvas-host canvas {
  display: block;
  width: 100%;
  height: 100%;
  touch-action: none;
}
.sim3d-labels {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
  z-index: 6;
}
.sim3d-lbl {
  position: absolute;
  left: 0;
  top: 0;
  padding: 2px 7px;
  border-radius: 7px;
  background: var(--s3d-lbl-bg);
  border: 1.4px solid transparent;
  font-family: var(--font-sans, "Inter", system-ui, sans-serif);
  font-weight: 700;
  font-size: 12.5px;
  line-height: 1.25;
  white-space: nowrap;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.25);
  will-change: transform;
  transition: opacity 0.12s ease;
}
.sim3d-lbl.lbl-sm { font-size: 11.5px; padding: 2px 6px; }
.sim3d-lbl.hidden { opacity: 0; visibility: hidden; }
.sim3d-lbl .katex { font-size: 0.96em; }

.sim3d-lazy-cover {
  position: absolute;
  inset: 0;
  z-index: 15;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  background: var(--s3d-bg);
  padding: 18px;
  text-align: center;
}
.sim3d-lazy-cover.hidden { display: none; }
.sim3d-lazy-btn {
  appearance: none;
  border: 1.5px solid var(--s3d-accent);
  background: rgba(56, 189, 248, 0.15);
  color: var(--s3d-text);
  font-weight: 800;
  font-size: 0.85rem;
  padding: 9px 18px;
  border-radius: 10px;
  cursor: pointer;
}
.sim3d-lazy-btn:hover { background: rgba(56, 189, 248, 0.28); }

.sim3d-hud-top {
  position: absolute;
  top: 10px;
  left: 10px;
  right: 10px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
  pointer-events: none;
  z-index: 12;
  flex-wrap: wrap;
}
.sim3d-hud-box {
  pointer-events: auto;
  background: var(--s3d-panel);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid var(--s3d-border);
  border-radius: 10px;
  padding: 6px 9px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
  max-width: min(370px, 100%);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.22);
}
.sim3d-telem {
  pointer-events: auto;
  background: var(--s3d-panel);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1.4px solid var(--s3d-gold);
  border-radius: 10px;
  padding: 6px 10px;
  font-family: var(--font-mono, ui-monospace, monospace);
  font-size: 0.72rem;
  font-weight: 700;
  line-height: 1.45;
  color: var(--s3d-text);
  max-width: min(320px, 100%);
}
.sim3d-btn {
  appearance: none;
  border: 1px solid var(--s3d-border);
  background: rgba(148, 163, 184, 0.10);
  color: var(--s3d-text);
  font-size: 0.70rem;
  font-weight: 700;
  padding: 4px 8px;
  border-radius: 7px;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.15s ease, border-color 0.15s ease;
}
.sim3d-btn:hover { background: rgba(148, 163, 184, 0.22); }
.sim3d-btn.active {
  background: rgba(56, 189, 248, 0.20);
  border-color: var(--s3d-accent);
}
.sim3d-btn.step-active {
  background: rgba(250, 204, 21, 0.20);
  border-color: var(--s3d-gold);
  color: var(--s3d-gold);
}
.sim3d-controls-panel {
  background: var(--bg-card, #0c1424);
  border-top: 1px solid var(--border-soft, rgba(148, 163, 184, 0.22));
  padding: 9px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.sim3d-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 12px;
}
.sim3d-row-lbl {
  font-size: 0.70rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--s3d-sub);
}
.sim3d-slider-grp {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.74rem;
  font-weight: 700;
  color: var(--s3d-text);
  flex: 1 1 165px;
}
.sim3d-slider-grp input[type="range"] {
  flex: 1 1 85px;
  accent-color: var(--s3d-accent);
  cursor: pointer;
}
.sim3d-slider-val {
  font-family: var(--font-mono, ui-monospace, monospace);
  font-size: 0.72rem;
  min-width: 56px;
  text-align: right;
  color: var(--s3d-accent);
}
.sim3d-step-desc {
  font-size: 0.75rem;
  line-height: 1.45;
  color: var(--s3d-text);
  padding: 6px 9px;
  border-radius: 8px;
  background: rgba(148, 163, 184, 0.08);
  border-left: 3px solid var(--s3d-gold);
}
.sim3d-legend-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px 12px;
  font-size: 0.70rem;
  color: var(--s3d-sub);
}
.sim3d-dot {
  display: inline-block;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  margin-right: 4px;
  vertical-align: middle;
}
"""


def get_geo3d_runtime_js() -> str:
    return r"""
window.UNI3D = (() => {
  'use strict';

  const pendingRegistry = [];

  function isLightTheme() {
    return document.documentElement.getAttribute('data-theme') === 'light';
  }

  function themeColor(hex) {
    if (!isLightTheme() || !hex) return hex;
    const map = {
      '#f8fafc': '#0f172a',
      '#e2e8f0': '#1e293b',
      '#cbd5e1': '#334155',
      '#facc15': '#b45309',
      '#fde047': '#b45309',
      '#38bdf8': '#0284c7',
      '#34d399': '#059669',
      '#10b981': '#059669',
      '#fb7185': '#e11d48',
      '#f87171': '#dc2626',
      '#f472b6': '#db2777',
      '#c4b5fd': '#7c3aed'
    };
    return map[String(hex).toLowerCase()] || hex;
  }

  function createEngineInstance(containerEl, sceneCfg, opts = {}) {
    const standalone = Boolean(opts.standalone);
    const wrap = document.createElement('div');
    wrap.className = 'sim3d-wrap' + (standalone ? ' sim3d-standalone' : '');
    containerEl.innerHTML = '';
    containerEl.appendChild(wrap);

    const stage = document.createElement('div');
    stage.className = 'sim3d-stage';
    wrap.appendChild(stage);

    const canvasHost = document.createElement('div');
    canvasHost.className = 'sim3d-canvas-host';
    stage.appendChild(canvasHost);

    const labelsLayer = document.createElement('div');
    labelsLayer.className = 'sim3d-labels';
    stage.appendChild(labelsLayer);

    const hudTop = document.createElement('div');
    hudTop.className = 'sim3d-hud-top';
    stage.appendChild(hudTop);

    const camBox = document.createElement('div');
    camBox.className = 'sim3d-hud-box';
    hudTop.appendChild(camBox);

    const telemBox = document.createElement('div');
    telemBox.className = 'sim3d-telem';
    telemBox.style.display = 'none';
    hudTop.appendChild(telemBox);

    const ctrlPanel = document.createElement('div');
    ctrlPanel.className = 'sim3d-controls-panel';
    wrap.appendChild(ctrlPanel);

    let mounted = false;
    let renderer = null;
    let camera = null;
    let scene = null;
    let controls = null;
    let rafId = null;
    let lazyCover = null;
    let themeObserver = null;

    if (opts.lazy && !standalone) {
      lazyCover = document.createElement('div');
      lazyCover.className = 'sim3d-lazy-cover';
      const titleTxt = document.createElement('div');
      titleTxt.style.fontWeight = '800';
      titleTxt.style.fontSize = '0.92rem';
      titleTxt.textContent = sceneCfg.title || 'Simulación 3D Interactiva';
      const subTxt = document.createElement('div');
      subTxt.style.fontSize = '0.78rem';
      subTxt.style.color = 'var(--s3d-sub)';
      subTxt.textContent = 'Escena Three.js 3D offline • Arrastra para rotar y haz zoom';
      const btnMount = document.createElement('button');
      btnMount.type = 'button';
      btnMount.className = 'sim3d-lazy-btn';
      btnMount.textContent = 'Activar vista 3D';
      btnMount.addEventListener('click', () => mountNow());
      lazyCover.appendChild(titleTxt);
      lazyCover.appendChild(subTxt);
      lazyCover.appendChild(btnMount);
      stage.appendChild(lazyCover);
    }

    function mountNow() {
      if (mounted) return;
      mounted = true;
      if (lazyCover) lazyCover.classList.add('hidden');

      const upAxis = (sceneCfg.up_axis || 'z').toLowerCase();
      function toThreeVec(arr) {
        const x = Number((arr && arr[0]) || 0);
        const y = Number((arr && arr[1]) || 0);
        const z = Number((arr && arr[2]) || 0);
        return upAxis === 'y' ? new THREE.Vector3(x, y, z) : new THREE.Vector3(x, z, -y);
      }

      const wInit = Math.max(stage.clientWidth || 640, 300);
      const hInit = Math.max(stage.clientHeight || 400, 260);

      scene = new THREE.Scene();
      camera = new THREE.PerspectiveCamera(sceneCfg.fov || 40, wInit / hInit, 0.05, 160);

      renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        preserveDrawingBuffer: true,
        powerPreference: 'high-performance'
      });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setSize(wInit, hInit);
      if ('outputColorSpace' in renderer && THREE.SRGBColorSpace) {
        renderer.outputColorSpace = THREE.SRGBColorSpace;
      } else if ('outputEncoding' in renderer && THREE.sRGBEncoding) {
        renderer.outputEncoding = THREE.sRGBEncoding;
      }
      canvasHost.appendChild(renderer.domElement);

      controls = new THREE.OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.08;
      controls.minDistance = 1.6;
      controls.maxDistance = 36.0;

      const hemi = new THREE.HemisphereLight(0xe2e8f0, 0x334155, isLightTheme() ? 1.15 : 0.92);
      scene.add(hemi);
      const dirKey = new THREE.DirectionalLight(0xfff7ed, 0.78);
      dirKey.position.set(6, 12, 8);
      scene.add(dirKey);
      const dirFill = new THREE.DirectionalLight(0xbfdbfe, 0.48);
      dirFill.position.set(-8, 6, -6);
      scene.add(dirFill);

      const staticGroup = new THREE.Group();
      const dynamicGroup = new THREE.Group();
      scene.add(staticGroup);
      scene.add(dynamicGroup);

      const stepItems = [];
      const labelRecords = [];
      let labelsVisible = true;
      let currentStep = 999;

      function clearDynamic() {
        while (dynamicGroup.children.length > 0) {
          const ch = dynamicGroup.children.pop();
          dynamicGroup.remove(ch);
        }
        // Eliminar labels dinámicos
        for (let i = labelRecords.length - 1; i >= 0; i--) {
          if (labelRecords[i].dynamic) {
            labelRecords[i].el.remove();
            labelRecords.splice(i, 1);
          }
        }
      }

      function addLabel(text, worldPos, cfg = {}) {
        if (!text && !cfg.tex) return;
        const el = document.createElement('div');
        el.className = 'sim3d-lbl' + (cfg.small ? ' lbl-sm' : '');
        const fg = themeColor(cfg.color || '#f8fafc');
        const bd = cfg.border ? themeColor(cfg.border) : 'transparent';
        el.style.color = fg;
        el.style.borderColor = bd;
        if (cfg.tex && window.katex) {
          try {
            window.katex.render(cfg.tex, el, { throwOnError: false, strict: 'ignore' });
          } catch (_) {
            el.textContent = text || cfg.tex;
          }
        } else {
          el.textContent = text || '';
        }
        labelsLayer.appendChild(el);
        labelRecords.push({
          el,
          worldPos: worldPos.clone(),
          offsetPx: cfg.offset || [0, 0],
          rawColor: cfg.color || '#f8fafc',
          rawBorder: cfg.border || 'transparent',
          step: typeof cfg.step === 'number' ? cfg.step : 0,
          dynamic: Boolean(cfg.dynamic),
          isParticle: Boolean(cfg.isParticle)
        });
      }

      function makeRodMat(colorHex, emissiveStrength) {
        const c = themeColor(colorHex || '#e2e8f0');
        return new THREE.MeshStandardMaterial({
          color: new THREE.Color(c),
          roughness: 0.85,
          metalness: 0.02,
          emissive: new THREE.Color(c),
          emissiveIntensity: typeof emissiveStrength === 'number' ? emissiveStrength : 0.22
        });
      }

      function createCylinderBetween(p1, p2, radius, mat, segs = 14) {
        const diff = new THREE.Vector3().subVectors(p2, p1);
        const len = diff.length();
        if (len < 1e-4) return null;
        const geom = new THREE.CylinderGeometry(radius, radius, len, segs);
        const mesh = new THREE.Mesh(geom, mat);
        mesh.position.addVectors(p1, p2).multiplyScalar(0.5);
        mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), diff.normalize());
        return mesh;
      }

      function createArrow3D(origin, dirVec, length, colorHex, shaftR = 0.026, headR = 0.072, headL = 0.20) {
        const grp = new THREE.Group();
        const L = Math.max(length, 0.05);
        const u = dirVec.clone().normalize();
        const hl = Math.min(headL, L * 0.45);
        const sl = Math.max(0.02, L - hl);
        const mat = makeRodMat(colorHex, 0.26);
        const pMid = origin.clone().addScaledVector(u, sl);
        const shaft = createCylinderBetween(origin, pMid, shaftR, mat, 12);
        if (shaft) grp.add(shaft);
        const cone = new THREE.Mesh(new THREE.ConeGeometry(headR, hl, 14), mat);
        cone.position.copy(pMid).addScaledVector(u, hl * 0.5);
        cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), u);
        grp.add(cone);
        return grp;
      }

      function createPolygonMesh(pts3, mat, renderOrder = 1) {
        if (pts3.length < 3) return null;
        const posArr = [];
        for (let i = 1; i < pts3.length - 1; i++) {
          posArr.push(pts3[0].x, pts3[0].y, pts3[0].z);
          posArr.push(pts3[i].x, pts3[i].y, pts3[i].z);
          posArr.push(pts3[i + 1].x, pts3[i + 1].y, pts3[i + 1].z);
        }
        const geom = new THREE.BufferGeometry();
        geom.setAttribute('position', new THREE.Float32BufferAttribute(posArr, 3));
        geom.computeVertexNormals();
        const mesh = new THREE.Mesh(geom, mat);
        mesh.renderOrder = renderOrder;
        return mesh;
      }

      function registerStepObject(obj, step) {
        staticGroup.add(obj);
        stepItems.push({ obj, step: typeof step === 'number' ? step : 0 });
        return obj;
      }

      // ---------------------------------------------------------------
      // A. Primitivas de Geometría y Escena Estática (retrocompatibles)
      // ---------------------------------------------------------------
      const vertexMap = new Map();
      Object.entries(sceneCfg.vertices || {}).forEach(([id, v]) => {
        const cfg = Array.isArray(v) ? { pos: v } : v;
        vertexMap.set(id, { id, cfg, pos: toThreeVec(cfg.pos || [0, 0, 0]) });
      });

      function resolvePoint(ref) {
        if (typeof ref === 'string') {
          const v = vertexMap.get(ref);
          if (!v) throw new Error('Vértice no definido: ' + ref);
          return v.pos.clone();
        }
        return toThreeVec(ref);
      }

      function resolveDir(originVec, dirRef) {
        if (typeof dirRef === 'string') {
          return resolvePoint(dirRef).sub(originVec).normalize();
        }
        return toThreeVec(dirRef).normalize();
      }

      (sceneCfg.planes || []).forEach((pl) => {
        const pts = (pl.points || []).map(resolvePoint);
        const grp = new THREE.Group();
        const mat = new THREE.MeshLambertMaterial({
          color: new THREE.Color(pl.color || '#1c385c'),
          transparent: true,
          opacity: typeof pl.opacity === 'number' ? pl.opacity : 0.54,
          side: THREE.DoubleSide,
          depthWrite: false,
          polygonOffset: true,
          polygonOffsetFactor: 2,
          polygonOffsetUnits: 2
        });
        const face = createPolygonMesh(pts, mat, 1);
        if (face) grp.add(face);
        if (pl.border_color !== null) {
          const rimMat = makeRodMat(pl.border_color || '#64748b', 0.12);
          const rimR = typeof pl.border_radius === 'number' ? pl.border_radius : 0.014;
          for (let i = 0; i < pts.length; i++) {
            const e = createCylinderBetween(pts[i], pts[(i + 1) % pts.length], rimR, rimMat, 10);
            if (e) grp.add(e);
          }
        }
        registerStepObject(grp, pl.step || 0);
      });

      (sceneCfg.polygons || []).forEach((pg) => {
        const pts = (pg.points || []).map(resolvePoint);
        const mat = new THREE.MeshLambertMaterial({
          color: new THREE.Color(pg.color || '#be185d'),
          transparent: true,
          opacity: typeof pg.opacity === 'number' ? pg.opacity : 0.34,
          side: THREE.DoubleSide,
          depthWrite: false,
          polygonOffset: true,
          polygonOffsetFactor: -1,
          polygonOffsetUnits: -1
        });
        const mesh = createPolygonMesh(pts, mat, 2);
        if (mesh) registerStepObject(mesh, pg.step || 0);
      });

      (sceneCfg.solids || []).forEach((sol) => {
        const verts = (sol.vertices || []).map(toThreeVec);
        const grp = new THREE.Group();
        const mat = new THREE.MeshLambertMaterial({
          color: new THREE.Color(sol.color || '#0284c7'),
          transparent: true,
          opacity: typeof sol.opacity === 'number' ? sol.opacity : 0.28,
          side: THREE.DoubleSide,
          depthWrite: false
        });
        const edgeMat = makeRodMat(sol.edge_color || '#38bdf8', 0.22);
        const edgeR = typeof sol.edge_radius === 'number' ? sol.edge_radius : 0.025;
        const seenEdges = new Set();
        (sol.faces || []).forEach((faceIdxs) => {
          const fPts = faceIdxs.map((idx) => verts[idx]);
          const fMesh = createPolygonMesh(fPts, mat, 2);
          if (fMesh) grp.add(fMesh);
          for (let i = 0; i < faceIdxs.length; i++) {
            const a = faceIdxs[i];
            const b = faceIdxs[(i + 1) % faceIdxs.length];
            const key = a < b ? `${a}-${b}` : `${b}-${a}`;
            if (!seenEdges.has(key)) {
              seenEdges.add(key);
              const e = createCylinderBetween(verts[a], verts[b], edgeR, edgeMat, 12);
              if (e) grp.add(e);
            }
          }
        });
        registerStepObject(grp, sol.step || 0);
      });

      (sceneCfg.segments || []).forEach((seg) => {
        const p1 = resolvePoint(seg.from);
        const p2 = resolvePoint(seg.to);
        const step = seg.step || 0;
        const rad = typeof seg.radius === 'number' ? seg.radius : 0.032;
        const mat = makeRodMat(seg.color || '#38bdf8', seg.emissive);
        const grp = new THREE.Group();
        if (seg.dashed) {
          const diff = new THREE.Vector3().subVectors(p2, p1);
          const total = diff.length();
          const u = diff.clone().normalize();
          const dashLen = seg.dash_len || 0.22;
          const gapLen = seg.gap_len || 0.12;
          let t = 0.06;
          while (t < total - 0.06) {
            const tEnd = Math.min(t + dashLen, total - 0.06);
            if (tEnd - t > 0.04) {
              const d = createCylinderBetween(
                p1.clone().addScaledVector(u, t),
                p1.clone().addScaledVector(u, tEnd),
                rad, mat, 12
              );
              if (d) grp.add(d);
            }
            t += dashLen + gapLen;
          }
        } else {
          const rod = createCylinderBetween(p1, p2, rad, mat, 14);
          if (rod) grp.add(rod);
        }
        registerStepObject(grp, step);
        if (seg.label || seg.tex) {
          const ratio = typeof seg.label_pos === 'number' ? seg.label_pos : 0.5;
          const lpos = new THREE.Vector3().lerpVectors(p1, p2, ratio);
          if (seg.label_world_offset) lpos.add(toThreeVec(seg.label_world_offset));
          addLabel(seg.label, lpos, {
            tex: seg.tex,
            color: seg.label_color || seg.color || '#e2e8f0',
            border: seg.label_border || 'transparent',
            offset: seg.label_offset || [0, 0],
            step,
            small: true
          });
        }
      });

      (sceneCfg.right_angles || []).forEach((ra) => {
        const v = resolvePoint(ra.vertex);
        const u1 = resolveDir(v, ra.dir1);
        const u2 = resolveDir(v, ra.dir2);
        const s = typeof ra.size === 'number' ? ra.size : 0.34;
        const r = typeof ra.radius === 'number' ? ra.radius : 0.017;
        const step = ra.step || 0;
        const mat = makeRodMat(ra.color || '#34d399', 0.30);
        const c1 = v.clone().addScaledVector(u1, s);
        const c2 = v.clone().addScaledVector(u1, s).addScaledVector(u2, s);
        const c3 = v.clone().addScaledVector(u2, s);
        const grp = new THREE.Group();
        const rodA = createCylinderBetween(c1, c2, r, mat, 10);
        const rodB = createCylinderBetween(c2, c3, r, mat, 10);
        if (rodA) grp.add(rodA);
        if (rodB) grp.add(rodB);
        registerStepObject(grp, step);
      });

      (sceneCfg.angles || []).forEach((angCfg) => {
        const v = resolvePoint(angCfg.vertex);
        const u1 = resolveDir(v, angCfg.dir1);
        const u2 = resolveDir(v, angCfg.dir2);
        const rArc = typeof angCfg.radius === 'number' ? angCfg.radius : 0.68;
        const rTube = typeof angCfg.tube_radius === 'number' ? angCfg.tube_radius : 0.018;
        const step = angCfg.step || 0;
        const color = angCfg.color || '#facc15';
        const dot = Math.max(-1, Math.min(1, u1.dot(u2)));
        const theta = Math.acos(dot);
        if (theta < 1e-4) return;
        const arcPts = [];
        for (let k = 0; k <= 24; k++) {
          const t = k / 24;
          const dir = new THREE.Vector3()
            .addScaledVector(u1, Math.sin((1 - t) * theta) / Math.sin(theta))
            .addScaledVector(u2, Math.sin(t * theta) / Math.sin(theta));
          arcPts.push(v.clone().addScaledVector(dir, rArc));
        }
        const grp = new THREE.Group();
        grp.add(new THREE.Mesh(
          new THREE.TubeGeometry(new THREE.CatmullRomCurve3(arcPts), 24, rTube, 10, false),
          makeRodMat(color, 0.35)
        ));
        registerStepObject(grp, step);
        if (angCfg.label || angCfg.tex) {
          const uMid = new THREE.Vector3().addVectors(u1, u2).normalize();
          const distLbl = typeof angCfg.label_dist === 'number' ? angCfg.label_dist : rArc * 1.45;
          const lpos = v.clone().addScaledVector(uMid, distLbl);
          addLabel(angCfg.label, lpos, {
            tex: angCfg.tex,
            color: angCfg.label_color || color,
            border: angCfg.label_border || 'transparent',
            offset: angCfg.label_offset || [0, 0],
            step,
            small: true
          });
        }
      });

      (sceneCfg.vectors || []).forEach((vc) => {
        const orig = resolvePoint(vc.origin);
        let dir;
        let len;
        if (vc.to) {
          const targetP = resolvePoint(vc.to);
          const diff = new THREE.Vector3().subVectors(targetP, orig);
          len = diff.length();
          dir = diff.normalize();
        } else {
          dir = toThreeVec(vc.dir || [1, 0, 0]).normalize();
          len = typeof vc.length === 'number' ? vc.length : 1.0;
        }
        const color = vc.color || '#facc15';
        const arr = createArrow3D(orig, dir, len, color, vc.radius || 0.028, vc.head_radius || 0.08, vc.head_length || 0.22);
        registerStepObject(arr, vc.step || 0);
        if (vc.label || vc.tex) {
          const lpos = orig.clone().addScaledVector(dir, len + 0.18);
          addLabel(vc.label, lpos, {
            tex: vc.tex,
            color,
            offset: vc.label_offset || [0, 0],
            step: vc.step || 0,
            small: true
          });
        }
      });

      (sceneCfg.charges || []).forEach((ch) => {
        const pos = resolvePoint(ch.pos);
        const q = Number(ch.q || 1);
        const color = ch.color || (q > 0 ? '#fb7185' : (q < 0 ? '#38bdf8' : '#94a3b8'));
        const r = typeof ch.radius === 'number' ? ch.radius : 0.22;
        const sph = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), makeRodMat(color, 0.35));
        sph.position.copy(pos);
        registerStepObject(sph, ch.step || 0);
        if (ch.label || ch.tex) {
          addLabel(ch.label, pos, {
            tex: ch.tex,
            color,
            offset: ch.label_offset || [0, -24],
            step: ch.step || 0
          });
        }
      });

      (sceneCfg.equipotential_shells || []).forEach((sh) => {
        const c = resolvePoint(sh.center);
        const r = typeof sh.radius === 'number' ? sh.radius : 1.2;
        const color = sh.color || '#38bdf8';
        const grp = new THREE.Group();
        const mat = new THREE.MeshLambertMaterial({
          color: new THREE.Color(color),
          transparent: true,
          opacity: typeof sh.opacity === 'number' ? sh.opacity : 0.12,
          side: THREE.DoubleSide,
          depthWrite: false
        });
        const sph = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 18), mat);
        sph.position.copy(c);
        grp.add(sph);
        const ring = new THREE.Mesh(
          new THREE.TorusGeometry(r, 0.015, 8, 48),
          makeRodMat(sh.ring_color || color, 0.30)
        );
        ring.position.copy(c);
        ring.rotation.x = Math.PI / 2;
        grp.add(ring);
        registerStepObject(grp, sh.step || 0);
        if (sh.label || sh.tex) {
          addLabel(sh.label, c.clone().add(new THREE.Vector3(r * 0.72, r * 0.45, 0)), {
            tex: sh.tex,
            color,
            step: sh.step || 0,
            small: true
          });
        }
      });

      vertexMap.forEach(({ id, cfg, pos }) => {
        const step = typeof cfg.step === 'number' ? cfg.step : 0;
        const rad = typeof cfg.radius === 'number' ? cfg.radius : 0.088;
        const color = cfg.color || '#f8fafc';
        const sph = new THREE.Mesh(new THREE.SphereGeometry(rad, 22, 14), makeRodMat(color, 0.20));
        sph.position.copy(pos);
        registerStepObject(sph, step);
        const lblText = cfg.label !== undefined ? cfg.label : id;
        if (lblText || cfg.tex) {
          const lpos = pos.clone();
          if (cfg.label_world_offset) lpos.add(toThreeVec(cfg.label_world_offset));
          addLabel(lblText, lpos, {
            tex: cfg.tex,
            color: cfg.label_color || color,
            border: cfg.border || 'transparent',
            offset: cfg.offset || [0, -20],
            step
          });
        }
      });

      (sceneCfg.labels || []).forEach((lb) => {
        const lpos = resolvePoint(lb.pos);
        addLabel(lb.text, lpos, {
          tex: lb.tex,
          color: lb.color || '#f8fafc',
          border: lb.border || 'transparent',
          offset: lb.offset || [0, 0],
          step: lb.step || 0,
          small: lb.small !== false
        });
      });

      // ---------------------------------------------------------------
      // B. Suite Interactiva Física 3D (physics_sim === 'electrostatics_3d')
      // ---------------------------------------------------------------
      let simState = null;
      let rebuildDynamicScene = null;
      let testParticleMesh = null;
      let testTrailMesh = null;
      let testForceArrow = null;

      if (sceneCfg.physics_sim === 'electrostatics_3d') {
        telemBox.style.display = 'block';
        simState = {
          preset: 'dipole',
          q1: 4.0,
          q2: -4.0,
          d: 2.8,
          showLines: true,
          showVectors: true,
          showEquipot: true,
          showParticle: true,
          qTestSign: 1,
          playing: false,
          pPos: new THREE.Vector3(-0.35, 0.65, 0.45),
          pVel: new THREE.Vector3(0.18, 0.0, -0.10),
          trail: []
        };

        // Rejilla sutil en plano ecuatorial (y=0 en Three.js)
        const gridHelper = new THREE.GridHelper(8.4, 14, 0x475569, 0x334155);
        gridHelper.position.y = -1.45;
        gridHelper.material.opacity = 0.22;
        gridHelper.material.transparent = true;
        staticGroup.add(gridHelper);

        function activeCharges() {
          if (simState.preset === 'single') {
            return [{ pos: new THREE.Vector3(0, 0, 0), q: simState.q1, lbl: 'Q_1' }];
          }
          const half = simState.d * 0.5;
          return [
            { pos: new THREE.Vector3(-half, 0, 0), q: simState.q1, lbl: 'Q_1' },
            { pos: new THREE.Vector3(half, 0, 0), q: simState.q2, lbl: 'Q_2' }
          ];
        }

        function evalFieldAndPotential(pt) {
          const chs = activeCharges();
          const E = new THREE.Vector3();
          let V = 0.0;
          const K = 9.0; // K_E * 1uC -> kV*m
          for (let i = 0; i < chs.length; i++) {
            const c = chs[i];
            const diff = new THREE.Vector3().subVectors(pt, c.pos);
            const r2 = Math.max(diff.lengthSq(), 0.09);
            const r = Math.sqrt(r2);
            const r3 = r2 * r;
            E.addScaledVector(diff, (K * c.q) / r3);
            V += (K * c.q) / r;
          }
          return { E, V };
        }

        function rk4Line3D(startPt, dirSign, chs) {
          const pts = [startPt.clone()];
          const p = startPt.clone();
          const h = 0.14;
          const maxSteps = 75;
          const stopR = 0.28;
          const boundR = 4.5;

          function stepDir(pos) {
            const { E } = evalFieldAndPotential(pos);
            const m = E.length();
            if (m < 1e-6) return null;
            return E.multiplyScalar(dirSign / m);
          }

          for (let s = 0; s < maxSteps; s++) {
            const k1 = stepDir(p);
            if (!k1) break;
            const k2 = stepDir(p.clone().addScaledVector(k1, 0.5 * h));
            if (!k2) break;
            const k3 = stepDir(p.clone().addScaledVector(k2, 0.5 * h));
            if (!k3) break;
            const k4 = stepDir(p.clone().addScaledVector(k3, h));
            if (!k4) break;
            const dp = new THREE.Vector3()
              .addScaledVector(k1, 1)
              .addScaledVector(k2, 2)
              .addScaledVector(k3, 2)
              .addScaledVector(k4, 1)
              .multiplyScalar(h / 6.0);
            p.add(dp);
            if (p.length() > boundR) break;
            let hit = false;
            for (let i = 0; i < chs.length; i++) {
              if (p.distanceTo(chs[i].pos) <= stopR) {
                hit = true;
                break;
              }
            }
            pts.push(p.clone());
            if (hit) break;
          }
          return pts;
        }

        function updateTelemetry() {
          const { E, V } = evalFieldAndPotential(simState.pPos);
          const qT = simState.qTestSign * 1.0; // 1 uC
          const Fmag = Math.abs(qT) * E.length(); // mN
          const Ue = qT * V; // mJ
          const sgnStr = simState.qTestSign > 0 ? '+1 μC' : '−1 μC';
          telemBox.innerHTML =
            `<div>Partícula <b>q = ${sgnStr}</b> en P(${simState.pPos.x.toFixed(1)}, ${simState.pPos.y.toFixed(1)}, ${simState.pPos.z.toFixed(1)}) m</div>` +
            `<div style="color:var(--s3d-accent)">|E| = ${E.length().toFixed(2)} kN/C &nbsp;|&nbsp; V = ${V >= 0 ? '+' : ''}${V.toFixed(2)} kV</div>` +
            `<div style="color:var(--s3d-gold)">|F<sub>E</sub>| = ${Fmag.toFixed(2)} mN &nbsp;|&nbsp; U<sub>E</sub> = ${Ue >= 0 ? '+' : ''}${Ue.toFixed(2)} mJ</div>`;
        }

        function resetParticle() {
          simState.pPos.set(simState.preset === 'single' ? 1.1 : 0.0, 0.72, 0.55);
          simState.pVel.set(0, 0, 0);
          simState.trail = [simState.pPos.clone()];
          rebuildDynamicScene();
        }

        rebuildDynamicScene = function () {
          clearDynamic();
          const chs = activeCharges();

          // 1. Cargas fuente
          chs.forEach((c) => {
            const col = c.q > 0 ? '#fb7185' : (c.q < 0 ? '#38bdf8' : '#94a3b8');
            const sph = new THREE.Mesh(new THREE.SphereGeometry(0.24, 24, 18), makeRodMat(col, 0.35));
            sph.position.copy(c.pos);
            dynamicGroup.add(sph);
            const signTex = `${c.lbl} = ${c.q >= 0 ? '+' : ''}${c.q.toFixed(0)}\\,\\mu\\text{C}`;
            addLabel(`${c.lbl} = ${c.q} uC`, c.pos, {
              tex: signTex,
              color: col,
              offset: [0, -26],
              dynamic: true
            });
          });

          // 2. Líneas de campo 3D RK4 (esfera Fibonacci)
          if (simState.showLines) {
            const seedsN = 12;
            const golden = Math.PI * (3 - Math.sqrt(5));
            chs.forEach((c) => {
              if (Math.abs(c.q) < 0.2) return;
              const dirSign = c.q > 0 ? 1 : -1;
              for (let k = 0; k < seedsN; k++) {
                const y = 1 - (k / (seedsN - 1)) * 2;
                const radAtY = Math.sqrt(Math.max(0, 1 - y * y));
                const theta = golden * k;
                const offset = new THREE.Vector3(Math.cos(theta) * radAtY, y, Math.sin(theta) * radAtY).multiplyScalar(0.30);
                const pts = rk4Line3D(c.pos.clone().add(offset), dirSign, chs);
                if (pts.length >= 3) {
                  const curve = new THREE.CatmullRomCurve3(pts);
                  const tube = new THREE.Mesh(
                    new THREE.TubeGeometry(curve, Math.min(36, pts.length * 2), 0.014, 7, false),
                    makeRodMat('#10b981', 0.28)
                  );
                  dynamicGroup.add(tube);
                  // Cono direccional en el punto medio
                  const midIdx = Math.floor(pts.length * 0.45);
                  if (midIdx > 0 && midIdx + 1 < pts.length) {
                    const tangent = new THREE.Vector3().subVectors(pts[midIdx + 1], pts[midIdx - 1]).normalize();
                    if (dirSign < 0) tangent.negate();
                    const cone = new THREE.Mesh(new THREE.ConeGeometry(0.052, 0.14, 10), makeRodMat('#10b981', 0.32));
                    cone.position.copy(pts[midIdx]);
                    cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), tangent);
                    dynamicGroup.add(cone);
                  }
                }
              }
            });
          }

          // 3. Vectores E de muestreo 3D
          if (simState.showVectors) {
            const ringPts = [];
            for (let ix = -2; ix <= 2; ix += 2) {
              for (let iz = -2; iz <= 2; iz += 2) {
                if (ix === 0 && iz === 0) continue;
                ringPts.push(new THREE.Vector3(ix * 0.95, 0.45, iz * 0.95));
              }
            }
            ringPts.forEach((pt) => {
              const { E } = evalFieldAndPotential(pt);
              const mag = E.length();
              if (mag < 0.15) return;
              const vLen = Math.min(0.92, 0.24 + 0.11 * Math.sqrt(mag));
              dynamicGroup.add(createArrow3D(pt, E.normalize(), vLen, '#facc15', 0.017, 0.048, 0.13));
            });
          }

          // 4. Superficies equipotenciales 3D
          if (simState.showEquipot) {
            chs.forEach((c) => {
              if (Math.abs(c.q) < 0.2) return;
              const col = c.q > 0 ? '#fb7185' : '#38bdf8';
              [0.85, 1.45].forEach((rad) => {
                const mat = new THREE.MeshLambertMaterial({
                  color: new THREE.Color(col),
                  transparent: true,
                  opacity: 0.10,
                  side: THREE.DoubleSide,
                  depthWrite: false
                });
                const sph = new THREE.Mesh(new THREE.SphereGeometry(rad, 24, 16), mat);
                sph.position.copy(c.pos);
                dynamicGroup.add(sph);
                const torus = new THREE.Mesh(new THREE.TorusGeometry(rad, 0.011, 8, 40), makeRodMat(col, 0.24));
                torus.position.copy(c.pos);
                torus.rotation.x = Math.PI / 2;
                dynamicGroup.add(torus);
              });
            });
          }

          // 5. Partícula de prueba + vector fuerza
          if (simState.showParticle) {
            const pCol = simState.qTestSign > 0 ? '#facc15' : '#c084fc';
            testParticleMesh = new THREE.Mesh(new THREE.SphereGeometry(0.14, 18, 14), makeRodMat(pCol, 0.45));
            testParticleMesh.position.copy(simState.pPos);
            dynamicGroup.add(testParticleMesh);
            const { E } = evalFieldAndPotential(simState.pPos);
            const fDir = E.clone().multiplyScalar(simState.qTestSign);
            if (fDir.length() > 1e-4) {
              testForceArrow = createArrow3D(simState.pPos, fDir.normalize(), 0.72, pCol, 0.022, 0.062, 0.16);
              dynamicGroup.add(testForceArrow);
            }
            addLabel('q', simState.pPos, {
              tex: simState.qTestSign > 0 ? '+q' : '-q',
              color: pCol,
              offset: [14, -14],
              small: true,
              dynamic: true,
              isParticle: true
            });
          }
          updateTelemetry();
        }

        // Controles en ctrlPanel para Física 3D
        const presetRow = document.createElement('div');
        presetRow.className = 'sim3d-row';
        const pLbl = document.createElement('span');
        pLbl.className = 'sim3d-row-lbl';
        pLbl.textContent = 'Sistema:';
        presetRow.appendChild(pLbl);
        const presetBtns = {};
        [
          ['single', 'Carga +Q', () => { simState.preset = 'single'; simState.q1 = 4; simState.q2 = 0; }],
          ['dipole', 'Dipolo (+Q, −Q)', () => { simState.preset = 'dipole'; simState.q1 = 4; simState.q2 = -4; }],
          ['same', 'Iguales (+Q, +Q)', () => { simState.preset = 'same'; simState.q1 = 4; simState.q2 = 4; }]
        ].forEach(([pid, plab, fn]) => {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'sim3d-btn' + (pid === 'dipole' ? ' active' : '');
          b.textContent = plab;
          b.addEventListener('click', () => {
            fn();
            Object.values(presetBtns).forEach((x) => x.classList.remove('active'));
            b.classList.add('active');
            q1Slider.value = String(simState.q1);
            q1Val.textContent = `${simState.q1 >= 0 ? '+' : ''}${simState.q1} μC`;
            q2Slider.value = String(simState.q2);
            q2Val.textContent = `${simState.q2 >= 0 ? '+' : ''}${simState.q2} μC`;
            q2Slider.disabled = (pid === 'single');
            dSlider.disabled = (pid === 'single');
            resetParticle();
          });
          presetBtns[pid] = b;
          presetRow.appendChild(b);
        });
        ctrlPanel.appendChild(presetRow);

        // Sliders Q1, Q2, d
        const sldRow = document.createElement('div');
        sldRow.className = 'sim3d-row';
        function makeSlider(lblText, min, max, step, val, unit, onInput) {
          const grp = document.createElement('label');
          grp.className = 'sim3d-slider-grp';
          const sp = document.createElement('span');
          sp.textContent = lblText;
          const inp = document.createElement('input');
          inp.type = 'range';
          inp.min = String(min);
          inp.max = String(max);
          inp.step = String(step);
          inp.value = String(val);
          const vSp = document.createElement('span');
          vSp.className = 'sim3d-slider-val';
          vSp.textContent = `${val >= 0 && unit === 'μC' ? '+' : ''}${val} ${unit}`;
          inp.addEventListener('input', () => {
            const num = parseFloat(inp.value);
            vSp.textContent = `${num >= 0 && unit === 'μC' ? '+' : ''}${num} ${unit}`;
            onInput(num);
          });
          grp.appendChild(sp);
          grp.appendChild(inp);
          grp.appendChild(vSp);
          sldRow.appendChild(grp);
          return [inp, vSp];
        }
        const [q1Slider, q1Val] = makeSlider('Q₁', -6, 6, 1, simState.q1, 'μC', (v) => { simState.q1 = v; rebuildDynamicScene(); });
        const [q2Slider, q2Val] = makeSlider('Q₂', -6, 6, 1, simState.q2, 'μC', (v) => { simState.q2 = v; rebuildDynamicScene(); });
        const [dSlider] = makeSlider('d', 1.6, 4.2, 0.2, simState.d, 'm', (v) => { simState.d = v; rebuildDynamicScene(); });
        ctrlPanel.appendChild(sldRow);

        // Toggles de capas y partícula Play/Pausa
        const layerRow = document.createElement('div');
        layerRow.className = 'sim3d-row';
        const lLbl = document.createElement('span');
        lLbl.className = 'sim3d-row-lbl';
        lLbl.textContent = 'Capas:';
        layerRow.appendChild(lLbl);
        [
          ['showLines', 'Líneas 3D'],
          ['showVectors', 'Vectores E'],
          ['showEquipot', 'Equipotenciales']
        ].forEach(([key, txt]) => {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'sim3d-btn active';
          b.textContent = txt;
          b.addEventListener('click', () => {
            simState[key] = !simState[key];
            b.classList.toggle('active', simState[key]);
            rebuildDynamicScene();
          });
          layerRow.appendChild(b);
        });

        const btnQSign = document.createElement('button');
        btnQSign.type = 'button';
        btnQSign.className = 'sim3d-btn active';
        btnQSign.textContent = 'Prueba: +q';
        btnQSign.addEventListener('click', () => {
          simState.qTestSign = -simState.qTestSign;
          btnQSign.textContent = simState.qTestSign > 0 ? 'Prueba: +q' : 'Prueba: −q';
          rebuildDynamicScene();
        });
        layerRow.appendChild(btnQSign);

        const btnPlay = document.createElement('button');
        btnPlay.type = 'button';
        btnPlay.className = 'sim3d-btn';
        btnPlay.textContent = '▶ Play';
        btnPlay.addEventListener('click', () => {
          simState.playing = !simState.playing;
          btnPlay.textContent = simState.playing ? '⏸ Pausa' : '▶ Play';
          btnPlay.classList.toggle('step-active', simState.playing);
        });
        layerRow.appendChild(btnPlay);

        const btnResetP = document.createElement('button');
        btnResetP.type = 'button';
        btnResetP.className = 'sim3d-btn';
        btnResetP.textContent = '↺ Partícula';
        btnResetP.addEventListener('click', () => {
          simState.playing = false;
          btnPlay.textContent = '▶ Play';
          btnPlay.classList.remove('step-active');
          resetParticle();
        });
        layerRow.appendChild(btnResetP);
        ctrlPanel.appendChild(layerRow);

        rebuildDynamicScene();
      }

      // ---------------------------------------------------------------
      // C. Cámaras, Etiquetas, Pantalla Completa y Pasos
      // ---------------------------------------------------------------
      const box = new THREE.Box3().setFromObject(scene);
      const center = new THREE.Vector3();
      const size = new THREE.Vector3();
      if (!box.isEmpty()) {
        box.getCenter(center);
        box.getSize(size);
      }
      const maxDim = Math.max(size.x, size.y, size.z, 4.2);

      const camCfg = sceneCfg.cameras || {};
      const presets = [];
      if (camCfg.isometric) {
        presets.push({ id: 'iso', label: camCfg.isometric.label || 'Isométrica', pos: toThreeVec(camCfg.isometric.pos), target: camCfg.isometric.target ? toThreeVec(camCfg.isometric.target) : center.clone() });
      } else {
        presets.push({ id: 'iso', label: 'Isométrica', pos: center.clone().add(new THREE.Vector3(-maxDim * 0.78, maxDim * 0.56, maxDim * 0.92)), target: center.clone() });
      }
      if (camCfg.edge) {
        presets.push({ id: 'edge', label: camCfg.edge.label || 'Frontal', pos: toThreeVec(camCfg.edge.pos), target: camCfg.edge.target ? toThreeVec(camCfg.edge.target) : center.clone() });
      } else {
        presets.push({ id: 'edge', label: 'Frontal', pos: center.clone().add(new THREE.Vector3(0, maxDim * 0.18, maxDim * 1.15)), target: center.clone() });
      }
      if (camCfg.plan) {
        presets.push({ id: 'plan', label: camCfg.plan.label || 'Planta', pos: toThreeVec(camCfg.plan.pos), target: camCfg.plan.target ? toThreeVec(camCfg.plan.target) : center.clone() });
      } else {
        presets.push({ id: 'plan', label: 'Planta', pos: center.clone().add(new THREE.Vector3(0.01, maxDim * 1.25, 0.08)), target: center.clone() });
      }

      camera.position.copy(presets[0].pos);
      controls.target.copy(presets[0].target);
      controls.update();

      let camAnim = null;
      function flyToPreset(p) {
        camAnim = { fromPos: camera.position.clone(), toPos: p.pos.clone(), fromTgt: controls.target.clone(), toTgt: p.target.clone(), startMs: performance.now(), durMs: 380 };
      }
      controls.addEventListener('start', () => { camAnim = null; });

      const camBtns = [];
      presets.forEach((p, idx) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'sim3d-btn' + (idx === 0 ? ' active' : '');
        b.textContent = p.label;
        b.addEventListener('click', () => {
          camBtns.forEach((x) => x.classList.remove('active'));
          b.classList.add('active');
          flyToPreset(p);
        });
        camBox.appendChild(b);
        camBtns.push(b);
      });

      const btnLbl = document.createElement('button');
      btnLbl.type = 'button';
      btnLbl.className = 'sim3d-btn active';
      btnLbl.textContent = 'Etiquetas';
      btnLbl.addEventListener('click', () => {
        labelsVisible = !labelsVisible;
        btnLbl.classList.toggle('active', labelsVisible);
        applyVisibility();
      });
      camBox.appendChild(btnLbl);

      if (!standalone) {
        const btnFs = document.createElement('button');
        btnFs.type = 'button';
        btnFs.className = 'sim3d-btn';
        btnFs.textContent = 'Pantalla completa';
        btnFs.addEventListener('click', () => {
          const on = wrap.classList.toggle('sim3d-fullscreen');
          btnFs.textContent = on ? 'Salir pantalla completa' : 'Pantalla completa';
          setTimeout(onResize, 30);
        });
        document.addEventListener('keydown', (ev) => {
          if (ev.key === 'Escape' && wrap.classList.contains('sim3d-fullscreen')) {
            wrap.classList.remove('sim3d-fullscreen');
            btnFs.textContent = 'Pantalla completa';
            setTimeout(onResize, 30);
          }
        });
        camBox.appendChild(btnFs);
      } else {
        const btnTh = document.createElement('button');
        btnTh.type = 'button';
        btnTh.className = 'sim3d-btn';
        btnTh.textContent = isLightTheme() ? '\u{1F319} Modo Oscuro' : '☀️ Modo Cuaderno';
        btnTh.addEventListener('click', () => {
          const toLight = !isLightTheme();
          document.documentElement.setAttribute('data-theme', toLight ? 'light' : 'dark');
          btnTh.textContent = toLight ? '\u{1F319} Modo Oscuro' : '☀️ Modo Cuaderno';
        });
        camBox.appendChild(btnTh);
      }

      // Pasos progresivos (si Geometría tiene steps)
      const stepsCfg = sceneCfg.steps || [];
      if (stepsCfg.length > 0) {
        const stRow = document.createElement('div');
        stRow.className = 'sim3d-row';
        const stDesc = document.createElement('div');
        stDesc.className = 'sim3d-step-desc';
        const maxStep = stepsCfg.length - 1;
        currentStep = maxStep;
        const stBtns = [];
        stepsCfg.forEach((st, idx) => {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'sim3d-btn' + (idx === maxStep ? ' step-active' : '');
          b.textContent = st.label || ('Paso ' + idx);
          b.addEventListener('click', () => {
            currentStep = idx;
            stBtns.forEach((x, j) => x.classList.toggle('step-active', j === idx));
            stDesc.textContent = st.desc || '';
            applyVisibility();
          });
          stRow.appendChild(b);
          stBtns.push(b);
        });
        stDesc.textContent = stepsCfg[maxStep].desc || '';
        ctrlPanel.appendChild(stRow);
        ctrlPanel.appendChild(stDesc);
      }

      if (Array.isArray(sceneCfg.legend) && sceneCfg.legend.length > 0) {
        const lgRow = document.createElement('div');
        lgRow.className = 'sim3d-legend-row';
        sceneCfg.legend.forEach((lg) => {
          const sp = document.createElement('span');
          const d = document.createElement('i');
          d.className = 'sim3d-dot';
          d.style.background = themeColor(lg.color || '#94a3b8');
          sp.appendChild(d);
          sp.appendChild(document.createTextNode(lg.label || ''));
          lgRow.appendChild(sp);
        });
        ctrlPanel.appendChild(lgRow);
      }

      function applyVisibility() {
        stepItems.forEach(({ obj, step }) => { obj.visible = step <= currentStep; });
        labelRecords.forEach((rec) => {
          const vis = labelsVisible && rec.step <= currentStep;
          rec.el.classList.toggle('hidden', !vis);
        });
      }
      applyVisibility();

      // Sincronizar tema con MutationObserver
      themeObserver = new MutationObserver(() => {
        hemi.intensity = isLightTheme() ? 1.15 : 0.92;
        if (simState && typeof rebuildDynamicScene === 'function') {
          rebuildDynamicScene();
        }
        labelRecords.forEach((rec) => {
          rec.el.style.color = themeColor(rec.rawColor);
          if (rec.rawBorder !== 'transparent') rec.el.style.borderColor = themeColor(rec.rawBorder);
        });
      });
      themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

      function onResize() {
        if (!renderer || !camera) return;
        const w = Math.max(stage.clientWidth, 260);
        const h = Math.max(stage.clientHeight, 220);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
      }
      window.addEventListener('resize', onResize);

      const tmpVec = new THREE.Vector3();
      function updateProjectedLabels() {
        if (!labelsVisible) return;
        const w = stage.clientWidth || 640;
        const h = stage.clientHeight || 400;
        camera.updateMatrixWorld();
        for (let i = 0; i < labelRecords.length; i++) {
          const rec = labelRecords[i];
          if (rec.step > currentStep) continue;
          tmpVec.copy(rec.worldPos).project(camera);
          if (tmpVec.z > 1 || tmpVec.z < -1) {
            rec.el.classList.add('hidden');
            continue;
          }
          rec.el.classList.remove('hidden');
          const sx = Math.max(28, Math.min(w - 28, (tmpVec.x * 0.5 + 0.5) * w + rec.offsetPx[0]));
          const sy = Math.max(18, Math.min(h - 18, (-tmpVec.y * 0.5 + 0.5) * h + rec.offsetPx[1]));
          rec.el.style.transform = `translate3d(${sx.toFixed(1)}px, ${sy.toFixed(1)}px, 0) translate(-50%, -50%)`;
        }
      }

      let lastMs = performance.now();
      function animate(now) {
        rafId = requestAnimationFrame(animate);
        const dt = Math.min(0.04, Math.max(0.001, (now - lastMs) * 0.001));
        lastMs = now;

        if (simState && simState.playing && simState.showParticle) {
          // Integrar movimiento de partícula q en el campo eléctrico
          const chs = simState.preset === 'single'
            ? [{ pos: new THREE.Vector3(0, 0, 0), q: simState.q1 }]
            : [{ pos: new THREE.Vector3(-simState.d * 0.5, 0, 0), q: simState.q1 }, { pos: new THREE.Vector3(simState.d * 0.5, 0, 0), q: simState.q2 }];
          const E = new THREE.Vector3();
          let V = 0;
          let tooClose = false;
          for (let i = 0; i < chs.length; i++) {
            const diff = new THREE.Vector3().subVectors(simState.pPos, chs[i].pos);
            const r = diff.length();
            if (r < 0.34) { tooClose = true; break; }
            const r3 = r * r * r;
            E.addScaledVector(diff, (9.0 * chs[i].q) / r3);
            V += (9.0 * chs[i].q) / r;
          }
          if (tooClose || simState.pPos.length() > 4.2) {
            simState.pPos.set(simState.preset === 'single' ? 1.1 : 0.0, 0.72, 0.55);
            simState.pVel.set(0, 0, 0);
          } else {
            const accel = E.clone().multiplyScalar(0.18 * simState.qTestSign);
            simState.pVel.addScaledVector(accel, dt).multiplyScalar(0.985);
            if (simState.pVel.length() > 2.4) simState.pVel.setLength(2.4);
            simState.pPos.addScaledVector(simState.pVel, dt);
          }
          if (testParticleMesh) testParticleMesh.position.copy(simState.pPos);
          const qLblRec = labelRecords.find((r) => r.isParticle);
          if (qLblRec) qLblRec.worldPos.copy(simState.pPos);
          const Fmag = E.length();
          const Ue = simState.qTestSign * V;
          const sgnStr = simState.qTestSign > 0 ? '+1 μC' : '−1 μC';
          telemBox.innerHTML =
            `<div>Partícula <b>q = ${sgnStr}</b> en P(${simState.pPos.x.toFixed(1)}, ${simState.pPos.y.toFixed(1)}, ${simState.pPos.z.toFixed(1)}) m</div>` +
            `<div style="color:var(--s3d-accent)">|E| = ${E.length().toFixed(2)} kN/C &nbsp;|&nbsp; V = ${V >= 0 ? '+' : ''}${V.toFixed(2)} kV</div>` +
            `<div style="color:var(--s3d-gold)">|F<sub>E</sub>| = ${Fmag.toFixed(2)} mN &nbsp;|&nbsp; U<sub>E</sub> = ${Ue >= 0 ? '+' : ''}${Ue.toFixed(2)} mJ</div>`;
        }

        if (camAnim) {
          const t = Math.min(1, (now - camAnim.startMs) / camAnim.durMs);
          const ease = 1 - Math.pow(1 - t, 3);
          camera.position.lerpVectors(camAnim.fromPos, camAnim.toPos, ease);
          controls.target.lerpVectors(camAnim.fromTgt, camAnim.toTgt, ease);
          if (t >= 1) camAnim = null;
        }
        controls.update();
        renderer.render(scene, camera);
        updateProjectedLabels();
      }
      rafId = requestAnimationFrame(animate);
    }

    if (!opts.lazy || standalone) {
      mountNow();
    } else if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver((entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          io.disconnect();
          mountNow();
        }
      }, { rootMargin: '120px' });
      io.observe(wrap);
    }

    pendingRegistry.push({ mountNow, wrap });
    return { mountNow, wrap };
  }

  function mount(containerEl, sceneCfg, opts = {}) {
    return createEngineInstance(containerEl, sceneCfg, opts);
  }

  function mountAll() {
    pendingRegistry.forEach((inst) => inst.mountNow());
  }

  return { mount, mountAll };
})();
"""


STANDALONE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="es" data-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>__PAGE_TITLE__</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 100%; height: 100%; overflow: hidden; font-family: "Inter", system-ui, sans-serif; }
    __KATEX_CSS__
    __GEO3D_CSS__
  </style>
</head>
<body>
  <div id="uni3dRoot" style="width:100%;height:100%;"></div>
  <script>__KATEX_JS__</script>
  <script>__THREE_BUNDLE__</script>
  <script>__GEO3D_RUNTIME__</script>
  <script>
    (function () {
      const cfg = __SCENE_JSON__;
      window.UNI3D.mount(document.getElementById('uni3dRoot'), cfg, { standalone: true, lazy: false });
    })();
  </script>
</body>
</html>
"""


def build_scene_html(scene_cfg: dict, out_path: Path, include_katex: bool = True) -> Path:
    three_bundle = get_three_vendor_bundle()
    katex_css = ""
    katex_js = ""
    if include_katex and (KATEX_VENDOR_DIR / "katex-inline.css").exists():
        katex_css = (KATEX_VENDOR_DIR / "katex-inline.css").read_text(encoding="utf-8")
        katex_js = (KATEX_VENDOR_DIR / "katex.min.js").read_text(encoding="utf-8").replace("</script>", "<\\/script>")

    scene_json = json.dumps(scene_cfg, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page_title = html.escape(scene_cfg.get("title", "UNI • Simulación 3D"))

    _check_clean_text(page_title, "title")
    _check_clean_text(scene_json, "scene JSON")

    out_html = (
        STANDALONE_TEMPLATE
        .replace("__PAGE_TITLE__", page_title)
        .replace("__KATEX_CSS__", katex_css)
        .replace("__KATEX_JS__", katex_js)
        .replace("__GEO3D_CSS__", get_geo3d_css())
        .replace("__THREE_BUNDLE__", three_bundle)
        .replace("__GEO3D_RUNTIME__", get_geo3d_runtime_js())
        .replace("__SCENE_JSON__", scene_json)
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out_html, encoding="utf-8", newline="\n")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Compila una escena JSON a Three.js HTML5 local autocontenido.")
    parser.add_argument("--json", required=True, help="Ruta al archivo JSON de la escena 3D.")
    parser.add_argument("--out", help="Ruta HTML de salida (por defecto apuntes/sims3d/<nombre>.html).")
    args = parser.parse_args()

    json_path = Path(args.json)
    scene_cfg = json.loads(json_path.read_text(encoding="utf-8"))
    out_path = Path(args.out) if args.out else (ROOT_DIR / "apuntes" / "sims3d" / f"{json_path.stem}.html")
    res = build_scene_html(scene_cfg, out_path)
    print(f"OK: {res} ({res.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
