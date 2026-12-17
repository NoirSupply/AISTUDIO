/* lab-core.js — Standalone, selector de labs, sliders --p y auto-escala SVG */
(function () {
  if (window.self === window.top) {
    document.documentElement.classList.add("standalone");
  }

  const LAB_CATALOG = [
    { file: "fisica_s15_capacitores_lab.html", short: "Física S15", title: "Capacitores, Dieléctricos y Asociación", group: "Animados" },
    { file: "fisica_s14_energia_potencial_lab.html", short: "Física S14", title: "Energía Potencial Eléctrica y Conservación", group: "Animados" },
    { file: "fisica_s14_campo_potencial_lab.html", short: "Física S14", title: "Campo Eléctrico, Potencial y Equipotenciales", group: "Animados" },
    { file: "quimica_s14_equilibrio_le_chatelier_lab.html", short: "Química S14", title: "Equilibrio Químico y Le Chatelier", group: "Animados" },
    { file: "quimica_s15_ph_titulacion_lab.html", short: "Química S15", title: "Escala pH/pOH y Titulación Ácido–Base", group: "Clásicos" },
    { file: "algebra_s15_sistemas_lineales_lab.html", short: "Álgebra S15", title: "Sistemas Lineales 2×2 y Regla de Cramer", group: "Clásicos" },
    { file: "aritmetica_s15_primos_euler_lab.html", short: "Aritmética S15", title: "Primos, Divisores y Función φ(N)", group: "Clásicos" },
    { file: "geometria_s14_triedro_t3p_lab.html", short: "Geometría S14", title: "Triedro y Teorema de las Tres Perpendiculares", group: "Clásicos" },
    { file: "geometria_s15_poliedros_euler_lab.html", short: "Geometría S15", title: "Poliedros Regulares, Conjugados y Euler", group: "Clásicos" },
    { file: "trigonometria_s14_oblicuangulos_lab.html", short: "Trigonometría S14", title: "Triángulos Oblicuángulos y Caso Ambiguo", group: "Clásicos" },
    { file: "trigonometria_s15_areas_triangulares_lab.html", short: "Trigonometría S15", title: "Áreas de Regiones Triangulares", group: "Clásicos" }
  ];

  // 1. Menú AMOLED moderno fijo arriba a la izquierda en .control-row (solo en standalone)
  function mountLabSwitcher() {
    const row = document.querySelector(".control-row");
    if (!row || document.querySelector(".lab-switcher")) return;
    const mountTarget = row.querySelector(".control-top, .top-ctrl") || row;

    const stripHtml = (s) => (s || "").toLowerCase().replace(/\.html$/i, "");
    const currentSlug = stripHtml(window.location.pathname.replace(/\/+$/, "").split("/").pop() || "");
    const curItem = LAB_CATALOG.find((it) => stripHtml(it.file) === currentSlug) || LAB_CATALOG[0];

    const wrap = document.createElement("div");
    wrap.className = "lab-switcher";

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

    const pop = document.createElement("div");
    pop.className = "lab-menu-pop";
    pop.hidden = true;
    pop.setAttribute("role", "menu");

    ["Animados", "Clásicos"].forEach((grp) => {
      const gh = document.createElement("div");
      gh.className = "lab-menu-grp" + (grp === "Animados" ? " anim" : "");
      gh.textContent = grp === "Animados" ? "ANIMADOS · 60 FPS" : "CLÁSICOS";
      pop.appendChild(gh);

      LAB_CATALOG.filter((it) => it.group === grp).forEach((it) => {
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
        pop.appendChild(a);
      });
    });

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

    wrap.appendChild(btn);
    document.body.appendChild(pop);
    mountTarget.insertBefore(wrap, mountTarget.firstChild);
  }

  // 2. Sincronizar relleno --p en sliders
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

    // Re-compensar solo cuando se insertan nuevos nodos <text> o <g>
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

  window.__LAB_CORE__ = { syncRangeFill, compensateSvgText };
})();
