/* uni3d-core.js — Motor 3D Three.js v4.3 AMOLED (loop continuo rAF en GPU + damping universal + sprites 2x) */
window.UNI3D = (() => {
  'use strict';

  const pendingRegistry = [];

  const isSoftwareGl = (() => {
    try {
      const probe = document.createElement('canvas');
      const gl = probe.getContext('webgl2') || probe.getContext('webgl');
      if (!gl) return true;
      const ext = gl.getExtension('WEBGL_debug_renderer_info');
      const param = ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER;
      const gpu = String(gl.getParameter(param) || '');
      const lose = gl.getExtension('WEBGL_lose_context');
      if (lose) lose.loseContext();
      return /SwiftShader|llvmpipe|softpipe/i.test(gpu);
    } catch (_) {
      return false;
    }
  })();

  function createEngineInstance(containerEl, sceneCfg, opts = {}) {
    const controlRow = opts.controlRow || document.querySelector('.control-row');
    const stepNoteEl = opts.stepNoteEl || document.getElementById('step-note');
    if (stepNoteEl && stepNoteEl.parentNode) {
      stepNoteEl.remove();
    }

    containerEl.innerHTML = '';

    const layout = document.createElement('div');
    layout.className = 'lab2d-layout';
    containerEl.appendChild(layout);

    const stageCol = document.createElement('div');
    stageCol.className = 'lab2d-stage-col';
    layout.appendChild(stageCol);

    const canvasCard = document.createElement('section');
    canvasCard.className = 'lab2d-canvas-card';
    canvasCard.setAttribute('aria-label', 'Visor geométrico 3D');
    stageCol.appendChild(canvasCard);

    const canvasHead = document.createElement('div');
    canvasHead.className = 'lab2d-canvas-head';
    canvasCard.appendChild(canvasHead);

    const canvasTitle = document.createElement('span');
    canvasTitle.className = 'lab2d-canvas-title';
    canvasTitle.textContent = sceneCfg.stageTitle || 'Modelo geométrico 3D';
    canvasHead.appendChild(canvasTitle);

    const legendEl = document.createElement('div');
    legendEl.className = 'lab2d-legend';
    const legendItems = Array.isArray(sceneCfg.legend) ? sceneCfg.legend : [];
    legendItems.forEach((lg) => {
      const sp = document.createElement('span');
      sp.className = 'lab2d-leg-item';
      const dot = document.createElement('i');
      dot.className = 'lab2d-leg-dot';
      dot.style.setProperty('--c', lg.color || '#a1a1aa');
      sp.appendChild(dot);
      sp.appendChild(document.createTextNode(lg.label || ''));
      legendEl.appendChild(sp);
    });
    const dragHint = document.createElement('span');
    dragHint.className = 'lab2d-leg-item';
    dragHint.style.color = '#93c5fd';
    dragHint.textContent = '↻ arrastra';
    legendEl.appendChild(dragHint);
    canvasHead.appendChild(legendEl);

    const stage = document.createElement('div');
    stage.className = 'lab2d-stage3d';
    canvasCard.appendChild(stage);

    const canvasHost = document.createElement('div');
    canvasHost.className = 'sim3d-canvas-host';
    stage.appendChild(canvasHost);

    const noteEl = document.createElement('p');
    noteEl.className = 'lab2d-note';
    stageCol.appendChild(noteEl);

    const deck = document.createElement('aside');
    deck.className = 'lab2d-deck';
    deck.setAttribute('aria-label', 'Controles y fórmulas');
    layout.appendChild(deck);

    const tabsEl = document.createElement('div');
    tabsEl.className = 'lab2d-deck-tabs';
    tabsEl.setAttribute('role', 'tablist');
    tabsEl.innerHTML =
      '<button type="button" class="lab2d-tab-btn active" role="tab" aria-selected="true" data-pane="ctrl">Controles</button>' +
      '<button type="button" class="lab2d-tab-btn" role="tab" aria-selected="false" data-pane="rules">Fórmulas</button>';
    deck.appendChild(tabsEl);

    const paneCtrl = document.createElement('div');
    paneCtrl.className = 'lab2d-deck-pane';
    paneCtrl.dataset.pane = 'ctrl';
    paneCtrl.setAttribute('role', 'tabpanel');
    deck.appendChild(paneCtrl);

    const paneRules = document.createElement('div');
    paneRules.className = 'lab2d-deck-pane';
    paneRules.dataset.pane = 'rules';
    paneRules.setAttribute('role', 'tabpanel');
    paneRules.hidden = true;
    deck.appendChild(paneRules);

    const deckTabs = (window.LabKit && typeof window.LabKit.initDeckTabs === 'function')
      ? window.LabKit.initDeckTabs(deck)
      : null;

    const wrap = layout;

    let mounted = false;
    let renderer = null;
    let camera = null;
    let scene = null;
    let controls = null;
    let rafId = 0;

    function showFallback(msg) {
      const fb = document.createElement('div');
      fb.className = 'sim3d-fallback';
      fb.textContent = msg;
      stage.appendChild(fb);
    }

    function mountNow() {
      if (mounted) return;
      mounted = true;

      if (typeof window.THREE === 'undefined' || typeof window.THREE.OrbitControls === 'undefined') {
        showFallback('No se pudo cargar el motor 3D offline (vendor/three-orbit.min.js).');
        return;
      }

      const upAxis = (sceneCfg.up_axis || 'z').toLowerCase();
      function toThreeVec(arr) {
        const x = Number((arr && arr[0]) || 0);
        const y = Number((arr && arr[1]) || 0);
        const z = Number((arr && arr[2]) || 0);
        return upAxis === 'y' ? new THREE.Vector3(x, y, z) : new THREE.Vector3(x, z, -y);
      }

      const baseFov = sceneCfg.fov || 40;
      function computeFov(aspect) {
        return aspect < 1.0 ? Math.min(54, baseFov / Math.max(aspect, 0.74)) : baseFov;
      }

      let stageW = Math.max(stage.clientWidth || 640, 280);
      let stageH = Math.max(stage.clientHeight || 360, 220);
      const initAspect = stageW / stageH;

      scene = new THREE.Scene();
      // Fondo estudio radial opaco (CanvasTexture 256px en WebGL alpha:false -> cero impacto en FPS)
      const bgCanvas = document.createElement('canvas');
      bgCanvas.width = 256;
      bgCanvas.height = 256;
      const bgCtx = bgCanvas.getContext('2d');
      const bgGrad = bgCtx.createRadialGradient(128, 118, 10, 128, 128, 148);
      bgGrad.addColorStop(0, '#101014');
      bgGrad.addColorStop(0.50, '#050507');
      bgGrad.addColorStop(1, '#000000');
      bgCtx.fillStyle = bgGrad;
      bgCtx.fillRect(0, 0, 256, 256);
      const bgTex = new THREE.CanvasTexture(bgCanvas);
      bgTex.minFilter = THREE.LinearFilter;
      bgTex.magFilter = THREE.LinearFilter;
      bgTex.generateMipmaps = false;
      if ('colorSpace' in bgTex && THREE.SRGBColorSpace) {
        bgTex.colorSpace = THREE.SRGBColorSpace;
      } else if ('encoding' in bgTex && THREE.sRGBEncoding) {
        bgTex.encoding = THREE.sRGBEncoding;
      }
      scene.background = bgTex;
      camera = new THREE.PerspectiveCamera(computeFov(initAspect), initAspect, 0.05, 160);

      try {
        renderer = new THREE.WebGLRenderer({
          antialias: !isSoftwareGl,
          alpha: false,
          depth: true,
          stencil: false,
          preserveDrawingBuffer: false,
          powerPreference: 'high-performance'
        });
      } catch (_) {
        showFallback('WebGL no está disponible en este navegador.');
        return;
      }

      const maxDpr = isSoftwareGl ? 1 : 2;
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, maxDpr));
      renderer.setSize(stageW, stageH, false);
      if ('outputColorSpace' in renderer && THREE.SRGBColorSpace) {
        renderer.outputColorSpace = THREE.SRGBColorSpace;
      } else if ('outputEncoding' in renderer && THREE.sRGBEncoding) {
        renderer.outputEncoding = THREE.sRGBEncoding;
      }
      canvasHost.appendChild(renderer.domElement);

      let contextLost = false;
      renderer.domElement.addEventListener('webglcontextlost', (ev) => {
        ev.preventDefault();
        contextLost = true;
        if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
      });
      renderer.domElement.addEventListener('webglcontextrestored', () => {
        contextLost = false;
        ensureLoopOrDraw();
      });

      controls = new THREE.OrbitControls(camera, renderer.domElement);
      controls.enableDamping = !isSoftwareGl;
      controls.dampingFactor = 0.08;
      controls.minDistance = 1.6;
      controls.maxDistance = 36.0;

      const hemi = new THREE.HemisphereLight(0xf4f4f5, 0x09090b, 0.86);
      scene.add(hemi);
      const dirKey = new THREE.DirectionalLight(0xffffff, 0.78);
      dirKey.position.set(6, 12, 8);
      scene.add(dirKey);
      const dirFill = new THREE.DirectionalLight(0xa1a1aa, 0.36);
      dirFill.position.set(-8, 6, -6);
      scene.add(dirFill);

      const staticGroup = new THREE.Group();
      const labelsGroup = new THREE.Group();
      scene.add(staticGroup);
      scene.add(labelsGroup);

      const stepItems = [];
      const spriteRecords = [];
      let labelsVisible = true;
      let currentStep = 999;

      const _camRight = new THREE.Vector3();
      const _camUp = new THREE.Vector3();
      const _yAxis = new THREE.Vector3(0, 1, 0);

      const sharedCylGeo = new THREE.CylinderGeometry(1, 1, 1, 16);
      const sharedSphGeo = new THREE.SphereGeometry(1, 22, 16);
      const matCache = new Map();

      function makeRodMat(colorHex, emissiveStrength) {
        const c = String(colorHex || '#e4e4e7').toLowerCase();
        const em = typeof emissiveStrength === 'number' ? emissiveStrength : 0.24;
        const key = `${c}|${em.toFixed(2)}`;
        if (matCache.has(key)) return matCache.get(key);
        const col = new THREE.Color(c);
        const mat = new THREE.MeshLambertMaterial({ color: col, emissive: col, emissiveIntensity: em });
        matCache.set(key, mat);
        return mat;
      }

      function createCylinderBetween(p1, p2, radius, mat) {
        const diff = new THREE.Vector3().subVectors(p2, p1);
        const len = diff.length();
        if (len < 1e-4) return null;
        const mesh = new THREE.Mesh(sharedCylGeo, mat);
        mesh.position.addVectors(p1, p2).multiplyScalar(0.5);
        mesh.scale.set(radius, len, radius);
        mesh.quaternion.setFromUnitVectors(_yAxis, diff.divideScalar(len));
        return mesh;
      }

      function createArrow3D(origin, dirVec, length, colorHex, shaftR = 0.026, headR = 0.072, headL = 0.20) {
        const grp = new THREE.Group();
        const L = Math.max(length, 0.05);
        const u = dirVec.clone().normalize();
        const hl = Math.min(headL, L * 0.45);
        const sl = Math.max(0.02, L - hl);
        const mat = makeRodMat(colorHex, 0.28);
        const pMid = origin.clone().addScaledVector(u, sl);
        const shaft = createCylinderBetween(origin, pMid, shaftR, mat);
        if (shaft) grp.add(shaft);
        const cone = new THREE.Mesh(new THREE.ConeGeometry(headR, hl, 12), mat);
        cone.position.copy(pMid).addScaledVector(u, hl * 0.5);
        cone.quaternion.setFromUnitVectors(_yAxis, u);
        grp.add(cone);
        return grp;
      }

      function createPolygonMesh(pts3, mat, renderOrder = 1) {
        if (pts3.length < 3) return null;
        const posArr = [];
        for (let i = 1; i < pts3.length - 1; i++) {
          posArr.push(pts3[0].x, pts3[0].y, pts3[0].z, pts3[i].x, pts3[i].y, pts3[i].z, pts3[i + 1].x, pts3[i + 1].y, pts3[i + 1].z);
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

      function addLabel(text, worldPos, cfg = {}) {
        const labelStr = String(text || '').trim();
        if (!labelStr) return;

        const scaleFactor = 2;
        const fontSize = cfg.small ? 12 : 13;
        const padX = cfg.small ? 7 : 8;
        const padY = 4;
        const fontSpec = `700 ${fontSize * scaleFactor}px "Segoe UI Variable", "Inter", -apple-system, BlinkMacSystemFont, sans-serif`;

        const c = document.createElement('canvas');
        const ctx = c.getContext('2d');
        ctx.font = fontSpec;
        const textW = Math.ceil(ctx.measureText(labelStr).width);
        const cssW = Math.ceil(textW / scaleFactor) + padX * 2;
        const cssH = fontSize + padY * 2 + 2;

        c.width = cssW * scaleFactor;
        c.height = cssH * scaleFactor;

        const r = 6 * scaleFactor;
        const w = c.width, h = c.height, inset = 1.5;

        ctx.beginPath();
        ctx.moveTo(inset + r, inset);
        ctx.lineTo(w - inset - r, inset);
        ctx.quadraticCurveTo(w - inset, inset, w - inset, inset + r);
        ctx.lineTo(w - inset, h - inset - r);
        ctx.quadraticCurveTo(w - inset, h - inset, w - inset - r, h - inset);
        ctx.lineTo(inset + r, h - inset);
        ctx.quadraticCurveTo(inset, h - inset, inset, h - inset - r);
        ctx.lineTo(inset, inset + r);
        ctx.quadraticCurveTo(inset, inset, inset + r, inset);
        ctx.closePath();

        ctx.fillStyle = 'rgba(8, 9, 13, 0.92)';
        ctx.fill();
        ctx.lineWidth = scaleFactor;
        ctx.strokeStyle = cfg.border && cfg.border !== 'transparent' ? cfg.border : 'rgba(255, 255, 255, 0.16)';
        ctx.stroke();

        ctx.font = fontSpec;
        ctx.fillStyle = cfg.color || '#f4f4f5';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(labelStr, w * 0.5, h * 0.52);

        const tex = new THREE.CanvasTexture(c);
        tex.minFilter = THREE.LinearFilter;
        tex.magFilter = THREE.LinearFilter;
        tex.generateMipmaps = false;
        if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
        else if ('encoding' in tex && THREE.sRGBEncoding) tex.encoding = THREE.sRGBEncoding;

        const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false }));
        sprite.renderOrder = 999;
        sprite.position.copy(worldPos);
        labelsGroup.add(sprite);

        spriteRecords.push({
          sprite,
          worldPos: worldPos.clone(),
          offsetPx: cfg.offset || [0, 0],
          pxW: cssW,
          pxH: cssH,
          step: typeof cfg.step === 'number' ? cfg.step : 0
        });
      }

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
        return typeof dirRef === 'string' ? resolvePoint(dirRef).sub(originVec).normalize() : toThreeVec(dirRef).normalize();
      }

      (sceneCfg.planes || []).forEach((pl) => {
        const pts = (pl.points || []).map(resolvePoint);
        const grp = new THREE.Group();
        const mat = new THREE.MeshLambertMaterial({
          color: new THREE.Color(pl.color || '#1c385c'),
          transparent: true,
          opacity: typeof pl.opacity === 'number' ? pl.opacity : 0.45,
          side: THREE.DoubleSide,
          depthWrite: false,
          polygonOffset: true,
          polygonOffsetFactor: 2,
          polygonOffsetUnits: 2
        });
        const face = createPolygonMesh(pts, mat, 1);
        if (face) grp.add(face);
        if (pl.border_color !== null) {
          const rimMat = makeRodMat(pl.border_color || '#64748b', 0.14);
          const rimR = typeof pl.border_radius === 'number' ? pl.border_radius : 0.014;
          for (let i = 0; i < pts.length; i++) {
            const e = createCylinderBetween(pts[i], pts[(i + 1) % pts.length], rimR, rimMat);
            if (e) grp.add(e);
          }
        }
        registerStepObject(grp, pl.step || 0);
      });

      (sceneCfg.polygons || []).forEach((pg) => {
        const pts = (pg.points || []).map(resolvePoint);
        const mat = new THREE.MeshLambertMaterial({
          color: new THREE.Color(pg.color || '#0284c7'),
          transparent: true,
          opacity: typeof pg.opacity === 'number' ? pg.opacity : 0.30,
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
          opacity: typeof sol.opacity === 'number' ? sol.opacity : 0.26,
          side: THREE.DoubleSide,
          depthWrite: false
        });
        const edgeMat = makeRodMat(sol.edge_color || '#38bdf8', 0.22);
        const edgeR = typeof sol.edge_radius === 'number' ? sol.edge_radius : 0.024;
        const seenEdges = new Set();
        (sol.faces || []).forEach((faceIdxs) => {
          const fMesh = createPolygonMesh(faceIdxs.map((idx) => verts[idx]), mat, 2);
          if (fMesh) grp.add(fMesh);
          for (let i = 0; i < faceIdxs.length; i++) {
            const a = faceIdxs[i], b = faceIdxs[(i + 1) % faceIdxs.length];
            const key = a < b ? `${a}-${b}` : `${b}-${a}`;
            if (!seenEdges.has(key)) {
              seenEdges.add(key);
              const e = createCylinderBetween(verts[a], verts[b], edgeR, edgeMat);
              if (e) grp.add(e);
            }
          }
        });
        registerStepObject(grp, sol.step || 0);
      });

      (sceneCfg.segments || []).forEach((seg) => {
        const p1 = resolvePoint(seg.from), p2 = resolvePoint(seg.to);
        const step = seg.step || 0;
        const rad = typeof seg.radius === 'number' ? seg.radius : 0.032;
        const mat = makeRodMat(seg.color || '#60a5fa', seg.emissive);
        const grp = new THREE.Group();
        if (seg.dashed) {
          const diff = new THREE.Vector3().subVectors(p2, p1);
          const total = diff.length(), u = diff.clone().normalize();
          const dashLen = seg.dash_len || 0.22, gapLen = seg.gap_len || 0.12;
          let t = 0.06;
          while (t < total - 0.06) {
            const tEnd = Math.min(t + dashLen, total - 0.06);
            if (tEnd - t > 0.04) {
              const d = createCylinderBetween(p1.clone().addScaledVector(u, t), p1.clone().addScaledVector(u, tEnd), rad, mat);
              if (d) grp.add(d);
            }
            t += dashLen + gapLen;
          }
        } else {
          const rod = createCylinderBetween(p1, p2, rad, mat);
          if (rod) grp.add(rod);
        }
        registerStepObject(grp, step);
        if (seg.label) {
          const ratio = typeof seg.label_pos === 'number' ? seg.label_pos : 0.5;
          const lpos = new THREE.Vector3().lerpVectors(p1, p2, ratio);
          if (seg.label_world_offset) lpos.add(toThreeVec(seg.label_world_offset));
          addLabel(seg.label, lpos, {
            color: seg.label_color || seg.color || '#e4e4e7',
            border: seg.label_border || 'transparent',
            offset: seg.label_offset || [0, 0],
            step,
            small: true
          });
        }
      });

      (sceneCfg.right_angles || []).forEach((ra) => {
        const v = resolvePoint(ra.vertex);
        const u1 = resolveDir(v, ra.dir1), u2 = resolveDir(v, ra.dir2);
        const s = typeof ra.size === 'number' ? ra.size : 0.34;
        const r = typeof ra.radius === 'number' ? ra.radius : 0.017;
        const mat = makeRodMat(ra.color || '#34d399', 0.30);
        const c1 = v.clone().addScaledVector(u1, s);
        const c2 = v.clone().addScaledVector(u1, s).addScaledVector(u2, s);
        const c3 = v.clone().addScaledVector(u2, s);
        const grp = new THREE.Group();
        const rodA = createCylinderBetween(c1, c2, r, mat);
        const rodB = createCylinderBetween(c2, c3, r, mat);
        if (rodA) grp.add(rodA);
        if (rodB) grp.add(rodB);
        registerStepObject(grp, ra.step || 0);
      });

      (sceneCfg.angles || []).forEach((angCfg) => {
        const v = resolvePoint(angCfg.vertex);
        const u1 = resolveDir(v, angCfg.dir1), u2 = resolveDir(v, angCfg.dir2);
        const rArc = typeof angCfg.radius === 'number' ? angCfg.radius : 0.68;
        const rTube = typeof angCfg.tube_radius === 'number' ? angCfg.tube_radius : 0.018;
        const step = angCfg.step || 0;
        const color = angCfg.color || '#fbbf24';
        const theta = Math.acos(Math.max(-1, Math.min(1, u1.dot(u2))));
        if (theta < 1e-4) return;
        const arcPts = [], sinT = Math.sin(theta);
        for (let k = 0; k <= 20; k++) {
          const t = k / 20;
          const dir = new THREE.Vector3()
            .addScaledVector(u1, Math.sin((1 - t) * theta) / sinT)
            .addScaledVector(u2, Math.sin(t * theta) / sinT);
          arcPts.push(v.clone().addScaledVector(dir, rArc));
        }
        const grp = new THREE.Group();
        grp.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(arcPts), 20, rTube, 8, false), makeRodMat(color, 0.35)));
        registerStepObject(grp, step);
        if (angCfg.label) {
          const uMid = new THREE.Vector3().addVectors(u1, u2).normalize();
          const distLbl = typeof angCfg.label_dist === 'number' ? angCfg.label_dist : rArc * 1.45;
          addLabel(angCfg.label, v.clone().addScaledVector(uMid, distLbl), {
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
        let dir, len;
        if (vc.to) {
          const diff = new THREE.Vector3().subVectors(resolvePoint(vc.to), orig);
          len = diff.length(); dir = diff.normalize();
        } else {
          dir = toThreeVec(vc.dir || [1, 0, 0]).normalize();
          len = typeof vc.length === 'number' ? vc.length : 1.0;
        }
        const color = vc.color || '#fbbf24';
        registerStepObject(createArrow3D(orig, dir, len, color, vc.radius || 0.028, vc.head_radius || 0.08, vc.head_length || 0.22), vc.step || 0);
        if (vc.label) addLabel(vc.label, orig.clone().addScaledVector(dir, len + 0.18), { color, offset: vc.label_offset || [0, 0], step: vc.step || 0, small: true });
      });

      vertexMap.forEach(({ id, cfg, pos }) => {
        const step = typeof cfg.step === 'number' ? cfg.step : 0;
        const rad = typeof cfg.radius === 'number' ? cfg.radius : 0.088;
        const color = cfg.color || '#f4f4f5';
        const sph = new THREE.Mesh(sharedSphGeo, makeRodMat(color, 0.24));
        sph.position.copy(pos);
        sph.scale.setScalar(rad);
        registerStepObject(sph, step);
        const lblText = cfg.label !== undefined ? cfg.label : id;
        if (lblText) {
          const lpos = pos.clone();
          if (cfg.label_world_offset) lpos.add(toThreeVec(cfg.label_world_offset));
          addLabel(lblText, lpos, { color: cfg.label_color || color, border: cfg.border || 'transparent', offset: cfg.offset || [0, -20], step });
        }
      });

      (sceneCfg.labels || []).forEach((lb) => {
        addLabel(lb.text, resolvePoint(lb.pos), {
          color: lb.color || '#f4f4f5',
          border: lb.border || 'transparent',
          offset: lb.offset || [0, 0],
          step: lb.step || 0,
          small: lb.small !== false
        });
      });

      const hudLines = Array.isArray(sceneCfg.hud_lines) ? sceneCfg.hud_lines : [];
      const stepsCfg = Array.isArray(sceneCfg.steps) ? sceneCfg.steps : [];

      const box = new THREE.Box3().setFromObject(staticGroup);
      const center = new THREE.Vector3(), size = new THREE.Vector3();
      if (!box.isEmpty()) { box.getCenter(center); box.getSize(size); }
      const maxDim = Math.max(size.x, size.y, size.z, 4.2);

      const presets = [];
      Object.entries(sceneCfg.cameras || {}).forEach(([id, c]) => {
        if (!c || !c.pos) return;
        presets.push({ id, label: c.label || id, pos: toThreeVec(c.pos), target: c.target ? toThreeVec(c.target) : center.clone() });
      });
      if (presets.length === 0) {
        presets.push(
          { id: 'iso', label: 'Vista 3D', pos: center.clone().add(new THREE.Vector3(-maxDim * 0.78, maxDim * 0.56, maxDim * 0.92)), target: center.clone() },
          { id: 'front', label: 'Frontal', pos: center.clone().add(new THREE.Vector3(0, maxDim * 0.18, maxDim * 1.15)), target: center.clone() },
          { id: 'plan', label: 'Planta', pos: center.clone().add(new THREE.Vector3(0.01, maxDim * 1.25, 0.08)), target: center.clone() }
        );
      }

      camera.position.copy(presets[0].pos);
      controls.target.copy(presets[0].target);
      controls.update();

      let camAnim = null;

      function afterSoftwareDraw() {
        if (!isSoftwareGl || contextLost || document.hidden) return;
        if (!rafId) rafId = requestAnimationFrame(animate);
      }

      function ensureLoopOrDraw() {
        if (contextLost || document.hidden) return;
        if (!rafId) rafId = requestAnimationFrame(animate);
      }

      function flyToPreset(p) {
        camAnim = { fromPos: camera.position.clone(), toPos: p.pos.clone(), fromTgt: controls.target.clone(), toTgt: p.target.clone(), startMs: performance.now(), durMs: 380 };
        if (isSoftwareGl) afterSoftwareDraw();
      }

      controls.addEventListener('start', () => { camAnim = null; });
      if (isSoftwareGl) {
        controls.addEventListener('change', afterSoftwareDraw);
      }

      /* ── Panel derecho: Controles (stats + cámaras + relaciones clave) ── */
      const statsGrid = document.createElement('div');
      statsGrid.className = 'lab2d-stats';

      const statStep = document.createElement('div');
      statStep.className = 'lab2d-stat';
      const statStepLbl = document.createElement('span');
      statStepLbl.className = 'lab2d-stat-label';
      statStepLbl.textContent = 'Paso activo';
      const statStepVal = document.createElement('span');
      statStepVal.className = 'lab2d-stat-val';
      statStepVal.style.color = '#60a5fa';
      const statStepSub = document.createElement('span');
      statStepSub.className = 'lab2d-stat-sub is-blue';
      statStep.appendChild(statStepLbl);
      statStep.appendChild(statStepVal);
      statStep.appendChild(statStepSub);

      const statCam = document.createElement('div');
      statCam.className = 'lab2d-stat';
      const statCamLbl = document.createElement('span');
      statCamLbl.className = 'lab2d-stat-label';
      statCamLbl.textContent = 'Vista 3D';
      const statCamVal = document.createElement('span');
      statCamVal.className = 'lab2d-stat-val';
      statCamVal.style.color = '#34d399';
      statCamVal.textContent = presets[0].label;
      const statCamSub = document.createElement('span');
      statCamSub.className = 'lab2d-stat-sub';
      statCamSub.textContent = sceneCfg.source ? sceneCfg.source : 'arrastra · rueda';
      statCam.appendChild(statCamLbl);
      statCam.appendChild(statCamVal);
      statCam.appendChild(statCamSub);

      statsGrid.appendChild(statStep);
      statsGrid.appendChild(statCam);
      paneCtrl.appendChild(statsGrid);

      const camSection = document.createElement('div');
      camSection.className = 'lab2d-section';
      const camHead = document.createElement('div');
      camHead.className = 'lab2d-section-head';
      const camTitle = document.createElement('span');
      camTitle.className = 'lab2d-section-title';
      camTitle.textContent = 'Vistas de cámara';
      camHead.appendChild(camTitle);
      camSection.appendChild(camHead);

      const camGrid = document.createElement('div');
      camGrid.className = 'lab2d-cam-grid';
      camGrid.setAttribute('role', 'group');
      camGrid.setAttribute('aria-label', 'Vistas de cámara');

      const camBtns = presets.map((p, idx) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'lab2d-cam-btn' + (idx === 0 ? ' active' : '');
        b.setAttribute('aria-pressed', idx === 0 ? 'true' : 'false');
        b.textContent = p.label;
        b.addEventListener('click', () => {
          camBtns.forEach((x, j) => {
            x.classList.toggle('active', j === idx);
            x.setAttribute('aria-pressed', j === idx ? 'true' : 'false');
          });
          statCamVal.textContent = p.label;
          flyToPreset(p);
        });
        camGrid.appendChild(b);
        return b;
      });
      camSection.appendChild(camGrid);
      paneCtrl.appendChild(camSection);

      if (hudLines.length > 0) {
        const eqSection = document.createElement('div');
        eqSection.className = 'lab2d-section';
        const eqHead = document.createElement('div');
        eqHead.className = 'lab2d-section-head';
        const eqTitle = document.createElement('span');
        eqTitle.className = 'lab2d-section-title';
        eqTitle.textContent = 'Relaciones clave';
        eqHead.appendChild(eqTitle);
        eqSection.appendChild(eqHead);

        const eqList = document.createElement('div');
        eqList.className = 'lab2d-eq-list';
        hudLines.forEach((line) => {
          const row = document.createElement('div');
          row.className = 'lab2d-eq-row';
          const left = document.createElement('span');
          left.className = 'lab2d-eq-left';
          const dot = document.createElement('i');
          dot.className = 'lab2d-leg-dot';
          dot.style.setProperty('--c', (line && line.color) || '#60a5fa');
          const mathEl = document.createElement('span');
          mathEl.className = 'lab2d-eq-math sim3d-eq-text';
          const texStr = line && typeof line === 'object' ? line.tex : '';
          const txtStr = line && typeof line === 'object' ? (line.text || '') : String(line || '');
          if (texStr && window.LabKit && typeof window.LabKit.renderTex === 'function') {
            window.LabKit.renderTex(mathEl, texStr, txtStr);
          } else {
            mathEl.textContent = txtStr;
          }
          left.appendChild(dot);
          left.appendChild(mathEl);
          row.appendChild(left);
          eqList.appendChild(row);
        });
        eqSection.appendChild(eqList);
        paneCtrl.appendChild(eqSection);
      }

      /* ── Pestaña Fórmulas: secuencia completa de construcción ── */
      const ruleList = document.createElement('div');
      ruleList.className = 'lab2d-rule-list';
      stepsCfg.forEach((st) => {
        const rule = document.createElement('div');
        rule.className = 'lab2d-rule';
        const rTitle = document.createElement('span');
        rTitle.className = 'lab2d-rule-title';
        rTitle.textContent = st.label || '';
        const rDesc = document.createElement('span');
        rDesc.className = 'lab2d-rule-desc';
        rDesc.textContent = st.desc || '';
        rule.appendChild(rTitle);
        rule.appendChild(rDesc);
        if (st.tex && window.LabKit && typeof window.LabKit.renderTex === 'function') {
          const rMath = document.createElement('span');
          rMath.className = 'lab2d-rule-math';
          window.LabKit.renderTex(rMath, st.tex, st.tex);
          rule.appendChild(rMath);
        }
        ruleList.appendChild(rule);
      });
      paneRules.appendChild(ruleList);

      /* ── Barra superior (.control-row): 2 grupos estándar (Pasos | Etiquetas + Reiniciar) ── */
      let stBtns = [];

      function setStep(idx) {
        currentStep = idx;
        stBtns.forEach((x, j) => {
          x.classList.toggle('active', j === idx);
          x.setAttribute('aria-pressed', j === idx ? 'true' : 'false');
        });
        const st = stepsCfg[idx];
        if (st) {
          statStepVal.textContent = `${idx + 1} / ${stepsCfg.length}`;
          statStepSub.textContent = st.label || '';
          noteEl.innerHTML = '';
          const strong = document.createElement('strong');
          strong.textContent = (st.label || `Paso ${idx + 1}`) + ': ';
          noteEl.appendChild(strong);
          noteEl.appendChild(document.createTextNode(st.desc || ''));
          if (st.tex && window.LabKit && typeof window.LabKit.renderTex === 'function') {
            noteEl.appendChild(document.createTextNode(' · '));
            const texSpan = document.createElement('span');
            texSpan.className = 'tex';
            window.LabKit.renderTex(texSpan, st.tex, st.tex);
            noteEl.appendChild(texSpan);
          }
        }
        applyVisibility();
        if (isSoftwareGl) afterSoftwareDraw();
      }

      const stGroup = document.createElement('div');
      stGroup.className = 'btn-group';
      stGroup.setAttribute('role', 'group');
      stGroup.setAttribute('aria-label', 'Pasos de construcción');

      if (stepsCfg.length > 0) {
        const maxStep = stepsCfg.length - 1;
        currentStep = maxStep;
        stepsCfg.forEach((st, idx) => {
          const b = document.createElement('button');
          b.type = 'button';
          b.className = 'step-btn' + (idx === maxStep ? ' active' : '');
          b.setAttribute('aria-pressed', idx === maxStep ? 'true' : 'false');
          b.textContent = st.label || 'Paso ' + (idx + 1);
          b.addEventListener('click', () => setStep(idx));
          stGroup.appendChild(b);
          stBtns.push(b);
        });
      }

      const utilGroup = document.createElement('div');
      utilGroup.className = 'btn-group lab2d-reset-wrap';
      utilGroup.setAttribute('aria-label', 'Acciones de vista');

      const btnLbl = document.createElement('button');
      btnLbl.type = 'button';
      btnLbl.className = 'step-btn active';
      btnLbl.setAttribute('aria-pressed', 'true');
      btnLbl.textContent = 'Etiquetas';
      btnLbl.addEventListener('click', () => {
        labelsVisible = !labelsVisible;
        btnLbl.classList.toggle('active', labelsVisible);
        btnLbl.setAttribute('aria-pressed', labelsVisible ? 'true' : 'false');
        applyVisibility();
        if (isSoftwareGl) afterSoftwareDraw();
      });
      utilGroup.appendChild(btnLbl);

      const btnReset = document.createElement('button');
      btnReset.type = 'button';
      btnReset.className = 'step-btn';
      btnReset.textContent = 'Reiniciar';
      btnReset.addEventListener('click', () => {
        camBtns.forEach((x, idx) => {
          x.classList.toggle('active', idx === 0);
          x.setAttribute('aria-pressed', idx === 0 ? 'true' : 'false');
        });
        statCamVal.textContent = presets[0].label;
        labelsVisible = true;
        btnLbl.classList.add('active');
        btnLbl.setAttribute('aria-pressed', 'true');
        if (deckTabs) deckTabs.select('ctrl');
        flyToPreset(presets[0]);
        if (stepsCfg.length > 0) setStep(stepsCfg.length - 1);
      });
      utilGroup.appendChild(btnReset);

      if (controlRow) {
        controlRow.querySelectorAll('.lab-auto-reset').forEach((el) => el.remove());
        if (stepsCfg.length > 0) controlRow.appendChild(stGroup);
        controlRow.appendChild(utilGroup);
      }

      function applyVisibility() {
        stepItems.forEach(({ obj, step }) => { obj.visible = step <= currentStep; });
        labelsGroup.visible = labelsVisible;
        for (let i = 0; i < spriteRecords.length; i++) {
          const rec = spriteRecords[i];
          rec.sprite.visible = labelsVisible && rec.step <= currentStep;
        }
      }
      if (typeof renderer.compile === 'function') {
        renderer.compile(scene, camera);
      }
      if (stepsCfg.length > 0) {
        setStep(stepsCfg.length - 1);
      } else {
        statStepVal.textContent = '1 / 1';
        statStepSub.textContent = 'Modelo completo';
        applyVisibility();
      }

      function updateSpriteBillboards() {
        if (!labelsVisible) return;
        camera.updateMatrixWorld();
        _camRight.setFromMatrixColumn(camera.matrixWorld, 0);
        _camUp.setFromMatrixColumn(camera.matrixWorld, 1);
        const tanHalfFov = Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5));
        const factor = (2 * tanHalfFov) / stageH;

        for (let i = 0; i < spriteRecords.length; i++) {
          const rec = spriteRecords[i];
          if (!rec.sprite.visible) continue;
          const dist = camera.position.distanceTo(rec.worldPos);
          const worldPerPx = dist * factor;
          rec.sprite.scale.set(rec.pxW * worldPerPx, rec.pxH * worldPerPx, 1);
          rec.sprite.position
            .copy(rec.worldPos)
            .addScaledVector(_camRight, rec.offsetPx[0] * worldPerPx)
            .addScaledVector(_camUp, -rec.offsetPx[1] * worldPerPx);
        }
      }

      function onResize() {
        if (!renderer || !camera) return;
        const nw = Math.max(stage.clientWidth, 260);
        const nh = Math.max(stage.clientHeight, 200);
        if (nw === stageW && nh === stageH) return;
        stageW = nw;
        stageH = nh;
        const aspect = stageW / stageH;
        camera.aspect = aspect;
        camera.fov = computeFov(aspect);
        camera.updateProjectionMatrix();
        renderer.setSize(stageW, stageH, false);
        if (isSoftwareGl) afterSoftwareDraw();
      }
      window.addEventListener('resize', onResize);
      if (typeof ResizeObserver !== 'undefined') new ResizeObserver(onResize).observe(stage);

      function animate(now) {
        rafId = 0;
        if (contextLost || document.hidden) return;

        if (camAnim) {
          const t = Math.min(1, (now - camAnim.startMs) / camAnim.durMs);
          const ease = 1 - Math.pow(1 - t, 3);
          camera.position.lerpVectors(camAnim.fromPos, camAnim.toPos, ease);
          controls.target.lerpVectors(camAnim.fromTgt, camAnim.toTgt, ease);
          if (t >= 1) camAnim = null;
        }

        controls.update();
        updateSpriteBillboards();
        renderer.render(scene, camera);

        if (!isSoftwareGl || camAnim) {
          rafId = requestAnimationFrame(animate);
        }
      }

      document.addEventListener('visibilitychange', () => {
        if (document.hidden) {
          if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
        } else {
          ensureLoopOrDraw();
        }
      });

      ensureLoopOrDraw();
    }

    mountNow();
    pendingRegistry.push({ mountNow, wrap });
    return { mountNow, wrap };
  }

  return {
    mount(containerEl, sceneCfg, opts = {}) { return createEngineInstance(containerEl, sceneCfg, opts); },
    mountAll() { pendingRegistry.forEach((inst) => inst.mountNow()); }
  };
})();
