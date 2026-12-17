/* lab-core.js — Standalone, selector de labs, window.LabKit, sliders --p y auto-escala SVG */
(function () {
  if (window.self === window.top) {
    document.documentElement.classList.add("standalone");
  }

  const LAB_CATALOG = [
    {
      file: "fisica_s15_capacitores_lab.html",
      short: "Física S15",
      course: "Física",
      week: "S15",
      title: "Capacitores, Dieléctricos y Asociación",
      group: "Animados",
      accent: "#60a5fa",
      summary: "Placas paralelas, dieléctrico deslizante, asociación serie/paralelo y energía almacenada.",
      keywords: "capacitancia dielectrico placas serie paralelo voltaje carga energia electrostatica"
    },
    {
      file: "fisica_s14_energia_potencial_lab.html",
      short: "Física S14",
      course: "Física",
      week: "S14",
      title: "Energía Potencial Eléctrica y Conservación",
      group: "Animados",
      accent: "#60a5fa",
      summary: "Trabajo eléctrico, energía potencial entre cargas y conservación de energía mecánica.",
      keywords: "energia potencial electrica trabajo conservacion carga cinetica coulomb"
    },
    {
      file: "fisica_s14_campo_potencial_lab.html",
      short: "Física S14",
      course: "Física",
      week: "S14",
      title: "Campo Eléctrico, Potencial y Equipotenciales",
      group: "Animados",
      accent: "#60a5fa",
      summary: "Líneas de campo, superficies equipotenciales y gradiente eléctrico en tiempo real.",
      keywords: "campo electrico potencial equipotenciales carga prueba gradiente lineas fuerza"
    },
    {
      file: "quimica_s14_equilibrio_le_chatelier_lab.html",
      short: "Química S14",
      course: "Química",
      week: "S14",
      title: "Equilibrio Químico y Le Chatelier",
      group: "Animados",
      accent: "#34d399",
      summary: "Perturbaciones por presión, temperatura y concentración frente al cociente de reacción.",
      keywords: "equilibrio quimico le chatelier presion temperatura concentracion cociente reaccion kc kp"
    },
    {
      file: "quimica_s15_ph_titulacion_lab.html",
      short: "Química S15",
      course: "Química",
      week: "S15",
      title: "Escala pH/pOH y Titulación Ácido–Base",
      group: "Clásicos",
      accent: "#34d399",
      summary: "Curvas de valoración ácido-base, punto de equivalencia y zona amortiguadora.",
      keywords: "ph poh titulacion acido base neutralizacion equivalencia indicador"
    },
    {
      file: "algebra_s15_sistemas_lineales_lab.html",
      short: "Álgebra S15",
      course: "Álgebra",
      week: "S15",
      title: "Sistemas Lineales 2×2 y Regla de Cramer",
      group: "Clásicos",
      accent: "#f59e0b",
      summary: "Interpretación geométrica de rectas 2×2, determinantes y compatibilidad del sistema.",
      keywords: "sistemas lineales cramer determinante rectas compatible incompatible indeterminado"
    },
    {
      file: "aritmetica_s15_primos_euler_lab.html",
      short: "Aritmética S15",
      course: "Aritmética",
      week: "S15",
      title: "Primos, Divisores y Función φ(N)",
      group: "Clásicos",
      accent: "#a78bfa",
      summary: "Descomposición canónica, cantidad y suma de divisores y función indicatriz de Euler.",
      keywords: "numeros primos divisores euler totient descomposicion canonica aritmetica"
    },
    {
      file: "geometria_s14_triedro_t3p_lab.html",
      short: "Geometría S14",
      course: "Geometría",
      week: "S14",
      title: "Triedro y Teorema de las Tres Perpendiculares",
      group: "Clásicos",
      accent: "#fb7185",
      summary: "Ángulos diedros, caras del triedro y proyección ortogonal en el espacio.",
      keywords: "triedro tres perpendiculares diedro geometria espacio ortogonal proyeccion"
    },
    {
      file: "geometria_s15_poliedros_euler_lab.html",
      short: "Geometría S15",
      course: "Geometría",
      week: "S15",
      title: "Poliedros Regulares, Conjugados y Euler",
      group: "Clásicos",
      accent: "#fb7185",
      summary: "Relación de Euler para caras, vértices y aristas en poliedros convexos y regulares.",
      keywords: "poliedros regulares conjugados euler caras vertices aristas tetraedro octaedro"
    },
    {
      file: "trigonometria_s14_oblicuangulos_lab.html",
      short: "Trigonometría S14",
      course: "Trigonometría",
      week: "S14",
      title: "Triángulos Oblicuángulos y Caso Ambiguo",
      group: "Clásicos",
      accent: "#38bdf8",
      summary: "Ley de senos y cosenos con análisis geométrico del caso ambiguo lado-lado-ángulo.",
      keywords: "oblicuangulos ley senos cosenos caso ambiguo triangulos trigonometria"
    },
    {
      file: "trigonometria_s15_areas_triangulares_lab.html",
      short: "Trigonometría S15",
      course: "Trigonometría",
      week: "S15",
      title: "Áreas de Regiones Triangulares",
      group: "Clásicos",
      accent: "#38bdf8",
      summary: "Fórmulas trigonométricas, Herón, inradio y circunradio para áreas triangulares.",
      keywords: "areas triangulares heron inradio circunradio exradio trigonometria"
    }
  ];

  const RECENT_KEY = "uni_labs_recent_v1";
  const stripHtml = (s) => (s || "").toLowerCase().replace(/\.html$/i, "");

  function recordRecentLab(slug) {
    if (!slug || slug === "index") return;
    const match = LAB_CATALOG.find((it) => stripHtml(it.file) === slug);
    if (!match) return;
    try {
      const raw = localStorage.getItem(RECENT_KEY);
      const list = Array.isArray(JSON.parse(raw || "[]")) ? JSON.parse(raw || "[]") : [];
      const next = [match.file, ...list.filter((f) => f !== match.file)].slice(0, 3);
      localStorage.setItem(RECENT_KEY, JSON.stringify(next));
    } catch (_) {}
  }

  function normText(s) {
    return (s || "")
      .toString()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }

  // 1. Menú AMOLED moderno fijo arriba a la izquierda en .control-row (solo en standalone)
  function mountLabSwitcher() {
    const row = document.querySelector(".control-row");
    if (!row || document.querySelector(".lab-switcher")) return;
    const mountTarget = row.querySelector(".control-top, .top-ctrl") || row;

    const currentSlug = stripHtml(window.location.pathname.replace(/\/+$/, "").split("/").pop() || "");
    const curIdxRaw = LAB_CATALOG.findIndex((it) => stripHtml(it.file) === currentSlug);
    const curIdx = curIdxRaw >= 0 ? curIdxRaw : 0;
    const curItem = LAB_CATALOG[curIdx];
    const prevItem = LAB_CATALOG[(curIdx - 1 + LAB_CATALOG.length) % LAB_CATALOG.length];
    const nextItem = LAB_CATALOG[(curIdx + 1) % LAB_CATALOG.length];
    recordRecentLab(currentSlug);

    const wrap = document.createElement("div");
    wrap.className = "lab-switcher";

    const backBtn = document.createElement("a");
    backBtn.href = "index.html";
    backBtn.className = "lab-back-btn";
    backBtn.setAttribute("aria-label", "Volver al catálogo de labs");
    backBtn.title = "Catálogo de labs";
    backBtn.innerHTML =
      `<svg width="13" height="13" style="width:13px;height:13px;flex-shrink:0" viewBox="0 0 16 16" fill="none" aria-hidden="true">` +
      `<path d="M10.5 3.5L6 8l4.5 4.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>` +
      `</svg>`;

    const prevStep = document.createElement("a");
    prevStep.href = prevItem.file;
    prevStep.className = "lab-nav-step";
    prevStep.setAttribute("aria-label", `Lab anterior: ${prevItem.short} — ${prevItem.title}`);
    prevStep.title = `Anterior · ${prevItem.short}`;
    prevStep.textContent = "‹";

    const nextStep = document.createElement("a");
    nextStep.href = nextItem.file;
    nextStep.className = "lab-nav-step";
    nextStep.setAttribute("aria-label", `Lab siguiente: ${nextItem.short} — ${nextItem.title}`);
    nextStep.title = `Siguiente · ${nextItem.short}`;
    nextStep.textContent = "›";

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "lab-menu-btn";
    btn.setAttribute("aria-haspopup", "true");
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-label", "Cambiar de laboratorio");
    btn.innerHTML =
      `<svg width="14" height="14" style="width:14px;height:14px;flex-shrink:0" viewBox="0 0 16 16" fill="none" aria-hidden="true">` +
      `<rect x="1.5" y="1.5" width="5" height="5" rx="1.2" stroke="#60a5fa" stroke-width="1.4"/>` +
      `<rect x="9.5" y="1.5" width="5" height="5" rx="1.2" stroke="#34d399" stroke-width="1.4"/>` +
      `<rect x="1.5" y="9.5" width="5" height="5" rx="1.2" stroke="#a1a1aa" stroke-width="1.4"/>` +
      `<rect x="9.5" y="9.5" width="5" height="5" rx="1.2" stroke="#a1a1aa" stroke-width="1.4"/>` +
      `</svg>` +
      `<span>Labs · ${curItem.short}</span>` +
      `<svg class="chev" width="12" height="12" style="width:12px;height:12px;flex-shrink:0" viewBox="0 0 12 12" fill="none" aria-hidden="true">` +
      `<path d="M2.5 4.3L6 7.8l3.5-3.5" stroke="#a1a1aa" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>` +
      `</svg>`;

    const offlineBadge = document.createElement("span");
    offlineBadge.className = "lab-offline-badge";
    offlineBadge.textContent = "Offline";
    offlineBadge.hidden = navigator.onLine !== false;
    const syncOnline = () => {
      offlineBadge.hidden = navigator.onLine !== false;
    };
    window.addEventListener("online", syncOnline);
    window.addEventListener("offline", syncOnline);

    const pop = document.createElement("div");
    pop.className = "lab-menu-pop";
    pop.hidden = true;
    pop.setAttribute("role", "menu");

    const navRow = document.createElement("div");
    navRow.className = "lab-menu-navrow";
    const navPrev = document.createElement("a");
    navPrev.href = prevItem.file;
    navPrev.className = "lab-menu-navlink";
    navPrev.title = `${prevItem.short} · ${prevItem.title}`;
    navPrev.textContent = "‹ Anterior";
    const navNext = document.createElement("a");
    navNext.href = nextItem.file;
    navNext.className = "lab-menu-navlink";
    navNext.title = `${nextItem.short} · ${nextItem.title}`;
    navNext.textContent = "Siguiente ›";
    navRow.appendChild(navPrev);
    navRow.appendChild(navNext);
    pop.appendChild(navRow);

    const searchWrap = document.createElement("div");
    searchWrap.className = "lab-menu-search-wrap";
    const searchInput = document.createElement("input");
    searchInput.type = "search";
    searchInput.className = "lab-menu-search";
    searchInput.placeholder = "Buscar lab o curso…";
    searchInput.setAttribute("aria-label", "Buscar laboratorio");
    searchWrap.appendChild(searchInput);
    pop.appendChild(searchWrap);

    const listHost = document.createElement("div");
    listHost.className = "lab-menu-list";
    pop.appendChild(listHost);

    function renderPopList(query) {
      const q = normText((query || "").trim());
      listHost.innerHTML = "";
      let shown = 0;

      ["Animados", "Clásicos"].forEach((grp) => {
        const items = LAB_CATALOG.filter((it) => {
          if (it.group !== grp) return false;
          if (!q) return true;
          const hay = normText(`${it.title} ${it.course} ${it.week} ${it.short} ${it.keywords || ""}`);
          return hay.includes(q);
        });
        if (!items.length) return;

        const gh = document.createElement("div");
        gh.className = "lab-menu-grp" + (grp === "Animados" ? " anim" : "");
        gh.textContent = grp === "Animados" ? "ANIMADOS · 60 FPS" : "CLÁSICOS";
        listHost.appendChild(gh);

        items.forEach((it) => {
          shown++;
          const isCur = stripHtml(it.file) === currentSlug;
          const a = document.createElement("a");
          a.href = it.file;
          a.className = "lab-menu-item" + (isCur ? " current" : "");
          a.setAttribute("role", "menuitem");
          a.innerHTML =
            `<span class="lab-item-main">` +
            `<span class="lab-item-tag">${it.short}</span>` +
            `<span class="lab-item-title">${it.title}</span>` +
            `</span>` +
            (isCur ? `<span class="lab-item-dot" aria-hidden="true"></span>` : ``);
          listHost.appendChild(a);
        });
      });

      if (!shown) {
        const empty = document.createElement("div");
        empty.className = "lab-menu-empty";
        empty.textContent = "Sin coincidencias";
        listHost.appendChild(empty);
      }
    }

    renderPopList("");
    searchInput.addEventListener("input", () => renderPopList(searchInput.value));
    searchInput.addEventListener("click", (ev) => ev.stopPropagation());

    const foot = document.createElement("a");
    foot.href = "index.html";
    foot.className = "lab-menu-footer";
    foot.innerHTML = `<span>Catálogo completo (${LAB_CATALOG.length} labs)</span><span>→</span>`;
    pop.appendChild(foot);

    function positionPop() {
      const br = btn.getBoundingClientRect();
      const maxLeft = Math.max(10, window.innerWidth - Math.min(355, window.innerWidth - 20) - 10);
      pop.style.left = Math.min(Math.max(10, br.left), maxLeft).toFixed(1) + "px";
      pop.style.top = (br.bottom + 6).toFixed(1) + "px";
    }

    function closeMenu() {
      pop.hidden = true;
      btn.setAttribute("aria-expanded", "false");
    }

    function openMenu() {
      positionPop();
      pop.hidden = false;
      btn.setAttribute("aria-expanded", "true");
      if (window.innerWidth > 760) {
        requestAnimationFrame(() => searchInput.focus());
      }
    }

    btn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      if (pop.hidden) openMenu();
      else closeMenu();
    });

    document.addEventListener("click", (ev) => {
      if (!pop.hidden && !pop.contains(ev.target) && !btn.contains(ev.target)) {
        closeMenu();
      }
    });
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && !pop.hidden) closeMenu();
    });
    window.addEventListener("resize", () => {
      if (!pop.hidden) positionPop();
    });

    wrap.appendChild(backBtn);
    wrap.appendChild(btn);
    wrap.appendChild(prevStep);
    wrap.appendChild(nextStep);
    wrap.appendChild(offlineBadge);
    document.body.appendChild(pop);
    mountTarget.insertBefore(wrap, mountTarget.firstChild);
  }

  // 2. Sincronizar relleno --p en sliders y doble clic para reiniciar a defaultValue
  function syncRangeFill(el) {
    const mn = parseFloat(el.min || "0");
    const mx = parseFloat(el.max || "100");
    const v = parseFloat(el.value || "0");
    const pct = mx > mn ? Math.max(0, Math.min(100, ((v - mn) / (mx - mn)) * 100)) : 0;
    el.style.setProperty("--p", pct.toFixed(1) + "%");
  }

  function initRanges() {
    document.querySelectorAll('input[type="range"]').forEach((el) => {
      syncRangeFill(el);
      el.addEventListener("input", () => syncRangeFill(el));
      el.addEventListener("change", () => syncRangeFill(el));
      el.addEventListener("dblclick", () => {
        if (el.defaultValue !== undefined && el.defaultValue !== "") {
          el.value = el.defaultValue;
          syncRangeFill(el);
          el.dispatchEvent(new Event("input", { bubbles: true }));
          el.dispatchEvent(new Event("change", { bubbles: true }));
        }
      });
    });
  }

  // 3. Compensación automática de font-size en <svg> cuando el panel se estrecha
  function getSvgViewBoxSize(svg) {
    const vb = (svg.getAttribute("viewBox") || "").trim().split(/[\s,]+/).map(Number);
    return vb.length === 4 && vb[2] > 0 && vb[3] > 0 ? [vb[2], vb[3]] : null;
  }

  function compensateSvgText(svg) {
    const vb = getSvgViewBoxSize(svg);
    if (!vb) return;
    const rect = svg.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;

    const scale = Math.min(rect.width / vb[0], rect.height / vb[1]);

    svg.querySelectorAll("text").forEach((t) => {
      if (!t.dataset.fs0) {
        const attrFs = parseFloat(t.getAttribute("font-size") || "");
        const csFs = parseFloat(getComputedStyle(t).fontSize || "");
        const baseFs = Number.isFinite(attrFs) && attrFs > 0 ? attrFs : (Number.isFinite(csFs) ? csFs : 12);
        t.dataset.fs0 = String(baseFs);
      }
      const fs0 = parseFloat(t.dataset.fs0);
      const targetRealPx = fs0 <= 10.6 ? 11.2 : Math.max(fs0, 12.2);
      const neededFs = targetRealPx / Math.max(scale, 0.55);
      const nextFs = Math.max(fs0, Math.min(fs0 * 1.45, neededFs));
      t.setAttribute("font-size", nextFs.toFixed(2));
    });
  }

  function initSvgAutoScale() {
    const svgs = Array.from(document.querySelectorAll("svg[viewBox]")).filter(
      (s) => !s.closest(".katex") && !s.closest(".ea-pill")
    );
    if (!svgs.length) return;

    const updateAll = () => svgs.forEach(compensateSvgText);

    if (typeof ResizeObserver !== "undefined") {
      const ro = new ResizeObserver((entries) => {
        entries.forEach((entry) => compensateSvgText(entry.target));
      });
      svgs.forEach((s) => ro.observe(s));
    } else {
      window.addEventListener("resize", updateAll);
    }

    if (typeof MutationObserver !== "undefined") {
      svgs.forEach((svg) => {
        const mo = new MutationObserver((mutations) => {
          const hasNewText = mutations.some((m) =>
            Array.from(m.addedNodes).some((n) => n.nodeType === 1 && (n.nodeName.toLowerCase() === "text" || n.querySelector?.("text")))
          );
          if (hasNewText) compensateSvgText(svg);
        });
        mo.observe(svg, { childList: true, subtree: true });
      });
    }

    updateAll();
    window.addEventListener("load", updateAll);
    requestAnimationFrame(updateAll);
  }

  // 4. Metadatos PWA y registro de Service Worker offline (solo bajo HTTPS)
  function ensurePwaHeadLinks() {
    const head = document.head;
    if (!head) return;
    const ensureMeta = (name, content) => {
      if (!head.querySelector(`meta[name="${name}"]`)) {
        const m = document.createElement("meta");
        m.name = name;
        m.content = content;
        head.appendChild(m);
      }
    };
    const ensureLink = (rel, attrs) => {
      const sel = attrs.sizes ? `link[rel="${rel}"][sizes="${attrs.sizes}"]` : `link[rel="${rel}"]`;
      if (!head.querySelector(sel)) {
        const l = document.createElement("link");
        l.rel = rel;
        Object.keys(attrs).forEach((k) => l.setAttribute(k, attrs[k]));
        head.appendChild(l);
      }
    };
    ensureMeta("theme-color", "#000000");
    ensureMeta("apple-mobile-web-app-capable", "yes");
    ensureMeta("apple-mobile-web-app-status-bar-style", "black");
    ensureLink("icon", { href: "icon.svg", type: "image/svg+xml" });
    ensureLink("apple-touch-icon", { href: "apple-touch-icon.png", sizes: "180x180" });
    if (location.protocol === "https:" || location.protocol === "http:") {
      ensureLink("manifest", { href: "manifest.webmanifest" });
    }
  }

  function registerServiceWorker() {
    if (location.protocol !== "https:" || !("serviceWorker" in navigator)) return;
    const register = () => {
      navigator.serviceWorker.register("./sw.js").catch(() => {});
    };
    if (document.readyState === "complete") register();
    else window.addEventListener("load", register, { once: true });
  }

  // 5. window.LabKit — Helpers estándar para labs S16+
  const SVG_NS = "http://www.w3.org/2000/svg";

  function clamp(v, min, max) {
    return v < min ? min : v > max ? max : v;
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  function fmt(v, decimals = 2) {
    const n = Number(v);
    if (!Number.isFinite(n)) return "0";
    const s = n.toFixed(decimals);
    return s === "-0.00" || s === "-0.0" || s === "-0" ? s.slice(1) : s;
  }

  function fmtSigned(v, decimals = 2) {
    const n = Number(v);
    if (!Number.isFinite(n)) return "+0";
    const abs = fmt(Math.abs(n), decimals);
    return (n < 0 ? "−" : "+") + abs;
  }

  function setAttrs(el, attrs) {
    if (!el || !attrs) return el;
    for (const k in attrs) {
      if (Object.prototype.hasOwnProperty.call(attrs, k) && attrs[k] !== undefined) {
        el.setAttribute(k, String(attrs[k]));
      }
    }
    return el;
  }

  function svgEl(tag, attrs, parent) {
    const el = document.createElementNS(SVG_NS, tag);
    if (attrs) setAttrs(el, attrs);
    if (parent) parent.appendChild(el);
    return el;
  }

  function createPool(parent, factory, initialSize = 0) {
    const nodes = [];
    for (let i = 0; i < initialSize; i++) {
      const n = factory(i);
      if (parent && n && !n.parentNode) parent.appendChild(n);
      nodes.push(n);
    }
    return {
      begin() {
        return { used: 0 };
      },
      next(ctx) {
        const idx = ctx ? ctx.used++ : 0;
        if (idx >= nodes.length) {
          const n = factory(idx);
          if (parent && n && !n.parentNode) parent.appendChild(n);
          nodes.push(n);
        }
        const node = nodes[idx];
        if (node && node.style.display === "none") node.style.display = "";
        return node;
      },
      end(ctx) {
        const from = ctx ? ctx.used : 0;
        for (let i = from; i < nodes.length; i++) {
          if (nodes[i] && nodes[i].style.display !== "none") {
            nodes[i].style.display = "none";
          }
        }
      },
      nodes
    };
  }

  function injectStageBackdrop(svg, opts = {}) {
    if (!svg) return null;
    const vb = getSvgViewBoxSize(svg) || [440, 315];
    const w = opts.width || vb[0];
    const h = opts.height || vb[1];
    const g = svgEl("g", { class: "lab-stage-backdrop", "pointer-events": "none" });
    svgEl("rect", {
      x: 0,
      y: 0,
      width: w,
      height: h,
      fill: opts.fill || "#000000"
    }, g);
    if (opts.grid !== false) {
      const step = opts.step || 40;
      const stroke = opts.gridStroke || "rgba(255,255,255,0.04)";
      for (let x = step; x < w; x += step) {
        svgEl("line", { x1: x, y1: 0, x2: x, y2: h, stroke, "stroke-width": 1 }, g);
      }
      for (let y = step; y < h; y += step) {
        svgEl("line", { x1: 0, y1: y, x2: w, y2: y, stroke, "stroke-width": 1 }, g);
      }
    }
    if (svg.firstChild) svg.insertBefore(g, svg.firstChild);
    else svg.appendChild(g);
    return g;
  }

  function resolveEl(target) {
    return typeof target === "string" ? document.querySelector(target) : target;
  }

  function bindSlider(target, onChange) {
    const el = resolveEl(target);
    if (!el) return () => {};
    const handler = () => {
      syncRangeFill(el);
      if (onChange) onChange(parseFloat(el.value), el);
    };
    el.addEventListener("input", handler);
    el.addEventListener("change", handler);
    handler();
    return () => {
      el.removeEventListener("input", handler);
      el.removeEventListener("change", handler);
    };
  }

  function bindModes(containerOrSelector, onSelect) {
    const root = resolveEl(containerOrSelector) || document;
    const buttons = Array.from(root.querySelectorAll(".step-btn, .chip"));
    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        buttons.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const val = btn.dataset.mode || btn.dataset.step || btn.dataset.val || btn.textContent.trim();
        if (onSelect) onSelect(val, btn);
      });
    });
    return buttons;
  }

  function bindReset(target, onReset) {
    const btn = resolveEl(target);
    if (!btn) return;
    btn.addEventListener("click", () => {
      document.querySelectorAll('input[type="range"]').forEach((el) => {
        if (el.defaultValue !== undefined && el.defaultValue !== "") {
          el.value = el.defaultValue;
          syncRangeFill(el);
        }
      });
      if (onReset) onReset();
    });
  }

  function bindPointerDrag(svg, handlers) {
    if (!svg || !handlers) return () => {};
    let activeId = null;

    function toSvgPoint(ev) {
      const rect = svg.getBoundingClientRect();
      const vb = getSvgViewBoxSize(svg) || [rect.width || 1, rect.height || 1];
      const sx = rect.width > 0 ? vb[0] / rect.width : 1;
      const sy = rect.height > 0 ? vb[1] / rect.height : 1;
      return {
        x: (ev.clientX - rect.left) * sx,
        y: (ev.clientY - rect.top) * sy,
        clientX: ev.clientX,
        clientY: ev.clientY
      };
    }

    const onDown = (ev) => {
      if (activeId !== null) return;
      activeId = ev.pointerId;
      try { svg.setPointerCapture(activeId); } catch (_) {}
      if (handlers.onStart) handlers.onStart(toSvgPoint(ev), ev);
    };
    const onMove = (ev) => {
      if (activeId !== ev.pointerId) return;
      if (handlers.onMove) handlers.onMove(toSvgPoint(ev), ev);
    };
    const onUp = (ev) => {
      if (activeId !== ev.pointerId) return;
      try { svg.releasePointerCapture(activeId); } catch (_) {}
      activeId = null;
      if (handlers.onEnd) handlers.onEnd(toSvgPoint(ev), ev);
    };

    svg.addEventListener("pointerdown", onDown);
    svg.addEventListener("pointermove", onMove);
    svg.addEventListener("pointerup", onUp);
    svg.addEventListener("pointercancel", onUp);
    return () => {
      svg.removeEventListener("pointerdown", onDown);
      svg.removeEventListener("pointermove", onMove);
      svg.removeEventListener("pointerup", onUp);
      svg.removeEventListener("pointercancel", onUp);
    };
  }

  function setMetricBar(rowOrSelector, pct, textVal) {
    const row = resolveEl(rowOrSelector);
    if (!row) return;
    const fill = row.querySelector(".metric-fill, .bar-fill");
    if (fill) fill.style.width = clamp(Number(pct) || 0, 0, 100).toFixed(1) + "%";
    const val = row.querySelector(".metric-val, .val");
    if (val && textVal !== undefined) val.textContent = String(textVal);
  }

  function createLoop(stepFn) {
    let rafId = 0;
    let running = false;
    let lastTs = 0;

    function tick(ts) {
      if (!running) return;
      if (document.hidden) {
        rafId = requestAnimationFrame(tick);
        return;
      }
      const dt = lastTs ? Math.min(0.05, (ts - lastTs) / 1000) : 1 / 60;
      lastTs = ts;
      stepFn(dt, ts);
      rafId = requestAnimationFrame(tick);
    }

    function onVis() {
      if (!document.hidden && running) lastTs = 0;
    }
    document.addEventListener("visibilitychange", onVis);

    return {
      start() {
        if (running) return;
        running = true;
        lastTs = 0;
        rafId = requestAnimationFrame(tick);
      },
      stop() {
        running = false;
        if (rafId) cancelAnimationFrame(rafId);
        rafId = 0;
      }
    };
  }

  function createRadialField(parent, opts) {
    const o = opts || {};
    const nRays = o.nRays || 12;
    const pulsesPerRay = o.pulsesPerRay || 4;
    const spacingPx = o.spacingPx || 104;
    const speedPx = o.speedPx || 56;
    const rStart = o.rStart || 17;
    const dotR = o.dotR || 2.05;
    const pad = o.pad || 6;

    const root = svgEl("g", { "pointer-events": "none" }, parent);
    const rays = [];
    for (let i = 0; i < nRays; i++) {
      const ang = (i * 2 * Math.PI) / nRays;
      const cos = Math.cos(ang);
      const sin = Math.sin(ang);
      const line = svgEl("line", { "stroke-width": "1.05", opacity: "0" }, root);
      const dots = [];
      for (let k = 0; k < pulsesPerRay; k++) {
        dots.push(svgEl("circle", { r: dotR.toFixed(2), opacity: "0" }, root));
      }
      rays.push({ i, cos, sin, line, dots });
    }

    let hidden = true;

    function hide() {
      if (hidden) return;
      hidden = true;
      for (let i = 0; i < rays.length; i++) {
        rays[i].line.setAttribute("opacity", "0");
        const dots = rays[i].dots;
        for (let k = 0; k < dots.length; k++) dots[k].setAttribute("opacity", "0");
      }
    }

    function update(cx, cy, fieldW, fieldH, qSource, timeSec, uOpts) {
      if (Math.abs(qSource) < 0.05) {
        hide();
        return;
      }
      hidden = false;
      const uo = uOpts || {};
      const rayOp = uo.rayOpacity !== undefined ? uo.rayOpacity : 0.22;
      const color = qSource > 0 ? "#f59e0b" : "#60a5fa";
      const outward = qSource > 0;
      const travel = (timeSec || 0) * speedPx;

      for (let i = 0; i < rays.length; i++) {
        const r = rays[i];
        const tx = Math.abs(r.cos) > 1e-4 ? (r.cos > 0 ? (fieldW - pad - cx) : (cx - pad)) / Math.abs(r.cos) : Infinity;
        const ty = Math.abs(r.sin) > 1e-4 ? (r.sin > 0 ? (cy - pad) : (fieldH - pad - cy)) / Math.abs(r.sin) : Infinity;
        const maxR = Math.max(rStart + 8, Math.min(tx, ty));

        r.line.setAttribute("x1", (cx + (rStart - 1) * r.cos).toFixed(1));
        r.line.setAttribute("y1", (cy - (rStart - 1) * r.sin).toFixed(1));
        r.line.setAttribute("x2", (cx + maxR * r.cos).toFixed(1));
        r.line.setAttribute("y2", (cy - maxR * r.sin).toFixed(1));
        r.line.setAttribute("stroke", color);
        r.line.setAttribute("opacity", rayOp.toFixed(2));

        const stagger = ((i % 3) / 3) * spacingPx;
        const rawMod = ((travel + stagger) % spacingPx + spacingPx) % spacingPx;
        const baseOff = outward ? rawMod : (spacingPx - rawMod) % spacingPx;

        for (let k = 0; k < r.dots.length; k++) {
          const dist = rStart + baseOff + k * spacingPx;
          const dot = r.dots[k];
          if (dist >= maxR - 2) {
            dot.setAttribute("opacity", "0");
            continue;
          }
          const fadeIn = clamp((dist - rStart) / 22, 0, 1);
          const fadeOut = clamp((maxR - dist) / 28, 0, 1);
          const op = 0.14 + 0.74 * fadeIn * fadeOut;
          dot.setAttribute("cx", (cx + dist * r.cos).toFixed(1));
          dot.setAttribute("cy", (cy - dist * r.sin).toFixed(1));
          dot.setAttribute("fill", color);
          dot.setAttribute("opacity", op.toFixed(2));
        }
      }
    }

    return { root, update, hide };
  }

  function boot() {
    ensurePwaHeadLinks();
    mountLabSwitcher();
    initRanges();
    initSvgAutoScale();
    registerServiceWorker();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }

  window.LabKit = {
    CATALOG: LAB_CATALOG,
    LAB_CATALOG,
    RECENT_KEY,
    clamp,
    lerp,
    fmt,
    fmtSigned,
    svgEl,
    setAttrs,
    createPool,
    injectStageBackdrop,
    bindSlider,
    bindModes,
    bindReset,
    bindPointerDrag,
    setMetricBar,
    createLoop,
    createRadialField
  };

  window.__LAB_CORE__ = {
    syncRangeFill,
    compensateSvgText,
    LAB_CATALOG
  };
})();
