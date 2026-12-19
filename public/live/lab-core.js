/* lab-core.js — Standalone, selector de labs, window.LabKit, sliders --p y auto-escala SVG */
(function () {
  const isPreviewFrame = (() => { try { return !!(window.frameElement && window.frameElement.dataset && window.frameElement.dataset.standalone === "1"); } catch { return false; } })();
  if (window.self === window.top || isPreviewFrame) {
    document.documentElement.classList.add("standalone");
  }

  const LAB_CATALOG = [
    {
      file: "fisica_s16_fem_potencial_lab.html",
      short: "Física S16",
      course: "Física",
      week: "S16",
      title: "Fuerza Electromotriz (FEM), Resistencia Interna y Potencial",
      group: "Animados",
      accent: "#67c8f8",
      summary: "Fuente real (ε, r), sentido de electrones vs. corriente, mapa de mayor/menor potencial y caídas en resistencias externas.",
      keywords: "fem fuerza electromotriz resistencia interna bornes potencial caida voltaje electrones corriente kirchhoff cortocircuito"
    },
    {
      file: "fisica_s16_corriente_drude_lab.html",
      short: "Física S16",
      course: "Física",
      week: "S16",
      title: "Corriente Eléctrica, Ley de Ohm y Modelo de Drude",
      group: "Animados",
      accent: "#67c8f8",
      summary: "Arrastre electrónico en la red cristalina, resistividad térmica, estiramiento y curva I vs. ΔV.",
      keywords: "corriente electrica ohm drude resistividad pouillet temperatura arrastre densidad"
    },
    {
      file: "fisica_s15_capacitores_lab.html",
      short: "Física S15",
      course: "Física",
      week: "S15",
      title: "Capacitores, Dieléctricos y Asociación",
      group: "Animados",
      accent: "#67c8f8",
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
      accent: "#67c8f8",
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
      accent: "#67c8f8",
      summary: "Líneas de campo, superficies equipotenciales y gradiente eléctrico en tiempo real.",
      keywords: "campo electrico potencial equipotenciales carga prueba gradiente lineas fuerza"
    },
    {
      file: "quimica_s16_faraday_electrolisis_lab.html",
      short: "Química S16",
      course: "Química",
      week: "S16",
      title: "Electrólisis y Leyes de Faraday",
      group: "Animados",
      accent: "#e59843",
      summary: "Celdas electrolíticas DC, competencia con agua en solución acuosa y 1.ª/2.ª Ley de Faraday.",
      keywords: "electrolisis faraday anodo catodo cuba serie masa equivalente carga coulombs"
    },
    {
      file: "quimica_s16_celdas_galvanicas_lab.html",
      short: "Química S16",
      course: "Química",
      week: "S16",
      title: "Celdas Galvánicas, Pilas Voltaicas y Nernst",
      group: "Animados",
      accent: "#d9915d",
      summary: "Pila Daniell, pares Zn–Ag/Cu–Ag/Mg–Cu, puente salino KNO₃, ecuación de Nernst y escala de potenciales E°.",
      keywords: "galvanica voltaica pila daniell nernst potencial reduccion puente salino anodo catodo gibbs fem"
    },
    {
      file: "quimica_s14_equilibrio_le_chatelier_lab.html",
      short: "Química S14",
      course: "Química",
      week: "S14",
      title: "Equilibrio Químico y Le Chatelier",
      group: "Animados",
      accent: "#e59843",
      summary: "Perturbaciones por presión, temperatura y concentración frente al cociente de reacción.",
      keywords: "equilibrio quimico le chatelier presion temperatura concentracion cociente reaccion kc kp"
    },
    {
      file: "quimica_s15_ph_titulacion_lab.html",
      short: "Química S15",
      course: "Química",
      week: "S15",
      title: "Escala pH/pOH y Titulación Ácido–Base",
      group: "Animados",
      accent: "#e59843",
      summary: "Curvas de valoración ácido-base, punto de equivalencia y zona amortiguadora.",
      keywords: "ph poh titulacion acido base neutralizacion equivalencia indicador"
    },
    {
      file: "algebra_s16_inecuaciones_2var_lab.html",
      short: "Álgebra S16",
      course: "Álgebra",
      week: "S16",
      title: "Sistemas de Inecuaciones en ℝ² y ℤ²",
      group: "Animados",
      accent: "#89cdf2",
      summary: "Fronteras sólidas y punteadas, región factible, conteo entero en ℤ² y restricciones no lineales.",
      keywords: "inecuaciones dos variables region factible frontera retícula enteros rouche gauss"
    },
    {
      file: "algebra_s15_sistemas_lineales_lab.html",
      short: "Álgebra S15",
      course: "Álgebra",
      week: "S15",
      title: "Sistemas Lineales 2×2 y Regla de Cramer",
      group: "Animados",
      accent: "#89cdf2",
      summary: "Interpretación geométrica de rectas 2×2, determinantes y compatibilidad del sistema.",
      keywords: "sistemas lineales cramer determinante rectas compatible incompatible indeterminado"
    },
    {
      file: "aritmetica_s16_euclides_fcsf_lab.html",
      short: "Aritmética S16",
      course: "Aritmética",
      week: "S16",
      title: "Algoritmo de Euclides, MCD/MCM y FCSF",
      group: "Animados",
      accent: "#d4d4d8",
      summary: "Teselado geométrico de Euclides, división por defecto, Bézout y fracción continua simple finita.",
      keywords: "euclides mcd mcm fraccion continua fcsf bezout division defecto aritmetica"
    },
    {
      file: "aritmetica_s15_primos_euler_lab.html",
      short: "Aritmética S15",
      course: "Aritmética",
      week: "S15",
      title: "Primos, Divisores y Función φ(N)",
      group: "Animados",
      accent: "#d4d4d8",
      summary: "Descomposición canónica, cantidad y suma de divisores y función indicatriz de Euler.",
      keywords: "numeros primos divisores euler totient descomposicion canonica aritmetica"
    },
    {
      file: "aritmetica_s14_divisibilidad_lab.html",
      short: "Aritmética S14",
      course: "Aritmética",
      week: "S14",
      title: "Divisibilidad, Restos Potenciales y Diofánticas",
      group: "Animados",
      accent: "#d4d4d8",
      summary: "División inexacta, conteo de múltiplos, Newton y gaussiano, Arquímedes, criterios base 10/n y ecuación diofántica.",
      keywords: "divisibilidad multiplos defecto exceso newton gaussiano arquimedes criterios base n diofantica aritmetica"
    },
    {
      file: "geometria_s14_triedro_t3p_lab.html",
      short: "Geometría S14",
      course: "Geometría",
      week: "S14",
      title: "Triedro y Teorema de las Tres Perpendiculares",
      group: "Animados",
      is3d: true,
      accent: "#e8ba74",
      summary: "Ángulos diedros, caras del triedro y proyección ortogonal en el espacio.",
      keywords: "triedro tres perpendiculares diedro geometria espacio ortogonal proyeccion 3d"
    },
    {
      file: "geometria_s15_poliedros_euler_lab.html",
      short: "Geometría S15",
      course: "Geometría",
      week: "S15",
      title: "Poliedros Regulares, Conjugados y Euler",
      group: "Animados",
      is3d: true,
      accent: "#e8ba74",
      summary: "Relación de Euler para caras, vértices y aristas en poliedros convexos y regulares.",
      keywords: "poliedros regulares conjugados euler caras vertices aristas tetraedro octaedro 3d"
    },
    {
      file: "geometria_s16_prisma_tronco_lab.html",
      short: "Geometría S16",
      course: "Geometría",
      week: "S16",
      title: "Prisma Oblicuo, Sección Recta y Tronco",
      group: "Animados",
      is3d: true,
      accent: "#e8ba74",
      summary: "Visor 3D de prisma oblicuo, sección recta perpendicular a las aristas y tronco de prisma triangular.",
      keywords: "prisma oblicuo seccion recta tronco prisma volumen arista lateral altura 3d"
    },
    {
      file: "geometria_s16_octaedro_caras_lab.html",
      short: "Geometría S16",
      course: "Geometría",
      week: "S16",
      title: "Octaedro Regular: Distancia entre Caras",
      group: "Ejercicios",
      kind: "ejercicio",
      is3d: true,
      source: "P11",
      accent: "#e8ba74",
      summary: "Distancia entre caras paralelas EAB y FCD mediante rombo EMFN de apotemas y altura d = ℓ√6/3.",
      keywords: "octaedro regular caras paralelas distancia rombo apotema 3d"
    },
    {
      file: "geometria_s16_octaedro_angulo_lab.html",
      short: "Geometría S16",
      course: "Geometría",
      week: "S16",
      title: "Octaedro Regular: Ángulo entre Alabeadas",
      group: "Ejercicios",
      kind: "ejercicio",
      is3d: true,
      source: "2017-II (P13)",
      accent: "#e8ba74",
      summary: "Ángulo entre DM y AN mediante paralelogramo AMQN y Ley de Cosenos en △DMQ.",
      keywords: "octaedro regular alabeadas angulo paralelogramo ley cosenos arccos 5/6 3d"
    },
    {
      file: "trigonometria_s16_cuadrilateros_area_lab.html",
      short: "Trigonometría S16",
      course: "Trigonometría",
      week: "S16",
      title: "Área de Regiones Cuadrangulares",
      group: "Animados",
      accent: "#67c8f8",
      summary: "Fórmula de Bretschneider, cuadriláteros inscriptibles (Brahmagupta), Pitot y bicéntricos.",
      keywords: "cuadrilateros area bretschneider brahmagupta pitot bicentrico inscriptible circunscriptible"
    },
    {
      file: "trigonometria_s14_oblicuangulos_lab.html",
      short: "Trigonometría S14",
      course: "Trigonometría",
      week: "S14",
      title: "Triángulos Oblicuángulos y Caso Ambiguo",
      group: "Animados",
      accent: "#67c8f8",
      summary: "Ley de senos y cosenos con análisis geométrico del caso ambiguo lado-lado-ángulo.",
      keywords: "oblicuangulos ley senos cosenos caso ambiguo triangulos trigonometria"
    },
    {
      file: "trigonometria_s15_areas_triangulares_lab.html",
      short: "Trigonometría S15",
      course: "Trigonometría",
      week: "S15",
      title: "Áreas de Regiones Triangulares",
      group: "Animados",
      accent: "#67c8f8",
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
    backBtn.href = curItem.kind === "ejercicio"
      ? "index.html#" + normText(curItem.course) + "/ejercicios"
      : "index.html#" + normText(curItem.course) + "/" + normText(curItem.week);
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
      `<rect x="1.5" y="1.5" width="5" height="5" rx="1.2" stroke="#67c8f8" stroke-width="1.4"/>` +
      `<rect x="9.5" y="1.5" width="5" height="5" rx="1.2" stroke="#e59843" stroke-width="1.4"/>` +
      `<rect x="1.5" y="9.5" width="5" height="5" rx="1.2" stroke="#a1a1aa" stroke-width="1.4"/>` +
      `<rect x="9.5" y="9.5" width="5" height="5" rx="1.2" stroke="#a1a1aa" stroke-width="1.4"/>` +
      `</svg>` +
      `<span>Labs · ${curItem.short}</span>` +
      `<svg class="chev" width="12" height="12" style="width:12px;height:12px;flex-shrink:0" viewBox="0 0 12 12" fill="none" aria-hidden="true">` +
      `<path d="M2.5 4.3L6 7.8l3.5-3.5" stroke="#a1a1aa" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>` +
      `</svg>`;

    const offlineBadge = document.createElement("span");
    offlineBadge.className = "lab-offline-badge";
    offlineBadge.textContent = "Sin red";
    let simOffline = false;
    const syncOnline = () => {
      offlineBadge.hidden = !simOffline && navigator.onLine !== false;
    };
    syncOnline();
    window.addEventListener("online", syncOnline);
    window.addEventListener("offline", syncOnline);
    window.addEventListener("message", (ev) => {
      if (ev.data && ev.data.type === "uni-preview-offline") {
        simOffline = Boolean(ev.data.offline);
        syncOnline();
      }
    });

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

      ["Animados", "Ejercicios"].forEach((grp) => {
        const items = LAB_CATALOG.filter((it) => {
          if (it.group !== grp) return false;
          if (!q) return true;
          const hay = normText(`${it.title} ${it.course} ${it.week} ${it.short} ${it.source || ""} ${it.keywords || ""}`);
          return hay.includes(q);
        });
        if (!items.length) return;

        const gh = document.createElement("div");
        gh.className = "lab-menu-grp" + (grp === "Animados" ? " anim" : "");
        gh.textContent = grp === "Animados"
          ? "Laboratorios interactivos"
          : "Ejercicios resueltos 3D";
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
      if (t.classList && t.classList.contains("svg-sign")) return;
      if (!t.dataset.fs0) {
        const attrFs = parseFloat(t.getAttribute("font-size") || "");
        const csFs = parseFloat(getComputedStyle(t).fontSize || "");
        const baseFs = Number.isFinite(attrFs) && attrFs > 0 ? attrFs : (Number.isFinite(csFs) ? csFs : 12);
        t.dataset.fs0 = String(baseFs);
      }
      const fs0 = parseFloat(t.dataset.fs0);
      if (scale >= 0.96) {
        // Escritorio amplio: elevar suavemente etiquetas muy chicas (<10.5px) sin desbordar
        const minDesk = fs0 < 10.5 ? Math.min(fs0 * 1.18, 10.8) : fs0;
        t.setAttribute("font-size", minDesk.toFixed(2));
        return;
      }
      // Pantallas medianas y móviles: garantizar legibilidad real sin inflar títulos grandes
      const targetRealPx = fs0 <= 10.2 ? 11.6 : Math.max(fs0 * 0.98, 12.6);
      const neededFs = targetRealPx / Math.max(scale, 0.48);
      const maxBoost = fs0 <= 10.5 ? fs0 * 1.52 : (scale < 0.82 ? fs0 * 1.42 : fs0 * 1.32);
      const capFs = scale < 0.82 ? 18.5 : 16.5;
      const nextFs = Math.max(fs0, Math.min(maxBoost, Math.min(neededFs, capFs)));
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
          const hasViewBoxChange = mutations.some((m) => m.type === "attributes" && m.attributeName === "viewBox");
          const hasNewText = mutations.some((m) =>
            m.type === "childList" && Array.from(m.addedNodes).some((n) => n.nodeType === 1 && (n.nodeName.toLowerCase() === "text" || n.querySelector?.("text")))
          );
          if (hasViewBoxChange || hasNewText) compensateSvgText(svg);
        });
        mo.observe(svg, { childList: true, subtree: true, attributes: true, attributeFilter: ["viewBox"] });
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

  function fmt(v, decimals = 1) {
    const n = Number(v);
    if (!Number.isFinite(n)) return "—";
    const safe = Math.abs(n) < 1e-9 ? 0 : n;
    return safe.toFixed(decimals).replace(".", ",");
  }

  function fmtSigned(v, decimals = 1) {
    const n = Number(v);
    if (!Number.isFinite(n)) return "—";
    const safe = Math.abs(n) < 1e-9 ? 0 : n;
    const absStr = Math.abs(safe).toFixed(decimals).replace(".", ",");
    if (safe > 0) return "+" + absStr;
    if (safe < 0) return "−" + absStr;
    return absStr;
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
    const o = opts || {};
    const vb = getSvgViewBoxSize(svg) || [600, 360];
    const x = o.x !== undefined ? o.x : 4;
    const y = o.y !== undefined ? o.y : 4;
    const maxW = vb[0] - x * 2;
    const maxH = vb[1] - y * 2;
    const w = o.width !== undefined ? Math.min(o.width, maxW) : maxW;
    const h = o.height !== undefined ? Math.min(o.height, maxH) : maxH;
    const rx = o.rx !== undefined ? o.rx : 10;

    let defs = svg.querySelector("defs");
    if (!defs) {
      defs = svgEl("defs");
      svg.insertBefore(defs, svg.firstChild);
    }
    if (!defs.querySelector("#stage-grid")) {
      const pat = svgEl("pattern", { id: "stage-grid", width: 24, height: 24, patternUnits: "userSpaceOnUse" }, defs);
      svgEl("circle", { cx: 12, cy: 12, r: 0.75, fill: "rgba(255,255,255,0.068)" }, pat);
    }
    if (!defs.querySelector("#stage-vignette")) {
      const rg = svgEl("radialGradient", { id: "stage-vignette", cx: "50%", cy: "50%", r: "68%" }, defs);
      svgEl("stop", { offset: "0%", "stop-color": "#0b0c0e" }, rg);
      svgEl("stop", { offset: "100%", "stop-color": "#08090b" }, rg);
    }
    if (!defs.querySelector("#stage-clip")) {
      const cp = svgEl("clipPath", { id: "stage-clip" }, defs);
      svgEl("rect", { x: x + 1, y: y + 1, width: Math.max(1, w - 2), height: Math.max(1, h - 2), rx: Math.max(0, rx - 1) }, cp);
    }
    let bg = svg.querySelector("#stage-bg");
    if (!bg) {
      bg = svgEl("rect", {
        id: "stage-bg", x, y, width: w, height: h, rx,
        fill: "url(#stage-vignette)", stroke: "rgba(255,255,255,0.08)", "stroke-width": 1
      });
      const gridRect = svgEl("rect", {
        x, y, width: w, height: h, rx, fill: "url(#stage-grid)", "pointer-events": "none"
      });
      if (defs.nextSibling) {
        svg.insertBefore(gridRect, defs.nextSibling);
        svg.insertBefore(bg, gridRect);
      } else {
        svg.appendChild(bg);
        svg.appendChild(gridRect);
      }
    }
    return bg;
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
      if (!btn.hasAttribute("aria-pressed")) {
        btn.setAttribute("aria-pressed", btn.classList.contains("active") ? "true" : "false");
      }
      btn.addEventListener("click", () => {
        buttons.forEach((b) => {
          b.classList.remove("active");
          b.setAttribute("aria-pressed", "false");
        });
        btn.classList.add("active");
        btn.setAttribute("aria-pressed", "true");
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
    let startPt = null;
    let prevPt = null;

    function toSvgPoint(ev) {
      const ctm = typeof svg.getScreenCTM === "function" ? svg.getScreenCTM() : null;
      if (ctm && typeof svg.createSVGPoint === "function") {
        try {
          const pt = svg.createSVGPoint();
          pt.x = ev.clientX;
          pt.y = ev.clientY;
          const mapped = pt.matrixTransform(ctm.inverse());
          return {
            x: mapped.x,
            y: mapped.y,
            clientX: ev.clientX,
            clientY: ev.clientY
          };
        } catch (_) {}
      }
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
      const pt = toSvgPoint(ev);
      startPt = pt;
      prevPt = pt;
      if (handlers.onStart) handlers.onStart({ ...pt, dx: 0, dy: 0, totalDx: 0, totalDy: 0 }, ev);
    };
    const onMove = (ev) => {
      if (activeId !== ev.pointerId) return;
      const pt = toSvgPoint(ev);
      const dx = prevPt ? pt.x - prevPt.x : 0;
      const dy = prevPt ? pt.y - prevPt.y : 0;
      const totalDx = startPt ? pt.x - startPt.x : 0;
      const totalDy = startPt ? pt.y - startPt.y : 0;
      prevPt = pt;
      if (handlers.onMove) handlers.onMove({ ...pt, dx, dy, totalDx, totalDy }, ev);
    };
    const onUp = (ev) => {
      if (activeId !== ev.pointerId) return;
      try { svg.releasePointerCapture(activeId); } catch (_) {}
      const pt = toSvgPoint(ev);
      const totalDx = startPt ? pt.x - startPt.x : 0;
      const totalDy = startPt ? pt.y - startPt.y : 0;
      activeId = null;
      startPt = null;
      prevPt = null;
      if (handlers.onEnd) handlers.onEnd({ ...pt, dx: 0, dy: 0, totalDx, totalDy }, ev);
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
      const rayOp = uo.rayOpacity !== undefined ? uo.rayOpacity : 0.20;
      const color = qSource > 0 ? "#e59843" : "#67c8f8";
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

  function fmtTex(v, dec) {
    return fmt(v, dec).replace(",", "{,}");
  }

  function renderTex(el, tex, fallback) {
    const node = resolveEl(el);
    if (!node) return;
    if (node.dataset && node.dataset.lastTex === tex) return;
    if (node.dataset) node.dataset.lastTex = tex;
    if (window.katex) {
      try {
        window.katex.render(tex, node, { displayMode: false, throwOnError: false, strict: "ignore" });
        return;
      } catch (_) {}
    }
    node.textContent = fallback !== undefined ? String(fallback) : String(tex);
  }

  function renderStaticTex(root) {
    const scope = root || document;
    scope.querySelectorAll(".tex[data-tex]").forEach((sp) => {
      const tex = sp.getAttribute("data-tex");
      if (tex) renderTex(sp, tex, sp.textContent);
    });
  }

  function initDeckTabs(deckOrSelector) {
    const deck = deckOrSelector ? resolveEl(deckOrSelector) : document.querySelector(".lab2d-deck");
    if (!deck) return { select: () => {} };
    const tabs = Array.from(deck.querySelectorAll(".lab2d-tab-btn[data-pane]"));
    const panes = Array.from(deck.querySelectorAll(".lab2d-deck-pane[data-pane]"));
    function select(key) {
      tabs.forEach((btn) => {
        const active = btn.dataset.pane === key;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-selected", active ? "true" : "false");
      });
      panes.forEach((pane) => {
        pane.hidden = pane.dataset.pane !== key;
        if (!pane.hidden) {
          requestAnimationFrame(() => pane.querySelectorAll("svg[viewBox]").forEach(compensateSvgText));
        }
      });
    }
    tabs.forEach((btn) => {
      btn.addEventListener("click", () => select(btn.dataset.pane));
    });
    return { select };
  }

  function initInspectorTabs(panelOrSelector) {
    const panel = panelOrSelector ? resolveEl(panelOrSelector) : document.querySelector(".inspector-panel");
    if (!panel) return { select: () => {} };
    const tabs = Array.from(panel.querySelectorAll(".inspector-tab[data-insp]"));
    const panes = Array.from(panel.querySelectorAll(".inspector-pane[data-insp-pane]"));
    function select(key) {
      tabs.forEach((btn) => {
        const active = btn.dataset.insp === key;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-selected", active ? "true" : "false");
      });
      panes.forEach((pane) => {
        pane.hidden = pane.dataset.inspPane !== key;
        if (!pane.hidden) {
          requestAnimationFrame(() => pane.querySelectorAll("svg[viewBox]").forEach(compensateSvgText));
        }
      });
    }
    tabs.forEach((btn) => {
      btn.addEventListener("click", () => select(btn.dataset.insp));
    });
    return { select };
  }

  function notifyParentNav() {
    if (window.parent && window.parent !== window) {
      try {
        window.parent.postMessage({ type: "uni-live-nav", path: window.location.pathname + window.location.hash }, "*");
      } catch (_) {}
    }
  }

  function syncSliderGridParity() {
    document.querySelectorAll(".sliders").forEach((grid) => {
      let syncing = false;
      const update = () => {
        if (syncing) return;
        syncing = true;
        try {
          const boxes = Array.from(grid.children).filter((el) => el.classList && el.classList.contains("slider-box"));
          const visible = boxes.filter((el) => !el.hidden && el.style.display !== "none");
          const isOdd = visible.length % 2 === 1;
          const fullTarget = isOdd && visible.length > 0 ? visible[0] : null;
          if (grid.classList.contains("sliders-odd") !== isOdd) {
            grid.classList.toggle("sliders-odd", isOdd);
          }
          boxes.forEach((el) => {
            const shouldFull = el === fullTarget;
            if (el.classList.contains("slider-span-full") !== shouldFull) {
              el.classList.toggle("slider-span-full", shouldFull);
            }
          });
        } finally {
          syncing = false;
        }
      };
      update();
      if (typeof MutationObserver !== "undefined") {
        const mo = new MutationObserver((mutations) => {
          const relevant = mutations.some((m) => {
            if (m.type === "childList") return true;
            const t = m.target;
            if (!t || t.parentElement !== grid) return false;
            if (m.attributeName === "class") return false;
            return t.classList && t.classList.contains("slider-box");
          });
          if (!relevant) return;
          update();
        });
        mo.observe(grid, { attributes: true, subtree: true, childList: true, attributeFilter: ["style", "hidden"] });
      }
    });
  }

  function boot() {
    ensurePwaHeadLinks();
    mountLabSwitcher();
    initRanges();
    syncSliderGridParity();
    initSvgAutoScale();
    renderStaticTex(document);
    registerServiceWorker();
    notifyParentNav();
    window.addEventListener("hashchange", notifyParentNav);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }

  // 6. Primitivos SVG planos unificados (ESTÁNDAR LIBRO AMOLED v31)
  const PALETTE = {
    canvas: "var(--bg, #000000)",
    rule: "var(--line, #1a1a1a)",
    ink: "var(--ink, #ededed)",
    sub: "var(--ink-2, #8e8e93)",
    muted: "var(--ink-3, #525257)",
    steel: "var(--accent-e, #7fa8c9)",
    copper: "var(--accent-cu, #c88352)",
    // Alias compatibles con primitivos existentes (respetan data-theme="mono")
    amber: "var(--accent-cu, #c88352)",
    cyan: "var(--accent-e, #7fa8c9)",
    green: "var(--ink, #ededed)"
  };

  function drawBattery(parent, opts = {}) {
    // Orientación horizontal estándar: borne + a la izquierda (x - w/2), − a la derecha (x + w/2)
    const cx = opts.cx ?? 0;
    const cy = opts.cy ?? 0;
    const gap = opts.gap ?? 14;
    const longH = opts.longH ?? 34;
    const shortH = opts.shortH ?? 16;
    const posCol = opts.posColor || PALETTE.amber;
    const negCol = opts.negColor || PALETTE.cyan;
    const g = svgEl("g", { class: "prim-battery" }, parent);
    const xPos = cx - gap / 2;
    const xNeg = cx + gap / 2;
    const platePos = svgEl("line", {
      x1: xPos, y1: cy - longH / 2, x2: xPos, y2: cy + longH / 2,
      stroke: posCol, "stroke-width": 2.2, "stroke-linecap": "round"
    }, g);
    const plateNeg = svgEl("line", {
      x1: xNeg, y1: cy - shortH / 2, x2: xNeg, y2: cy + shortH / 2,
      stroke: negCol, "stroke-width": 3.4, "stroke-linecap": "round"
    }, g);
    if (opts.signs !== false) {
      svgEl("text", {
        x: xPos - 10, y: cy - longH / 2 + 8, "text-anchor": "end",
        "font-size": 12, "font-family": "var(--lab-mono)", "font-weight": 600, fill: posCol
      }, g).textContent = "+";
      svgEl("text", {
        x: xNeg + 10, y: cy - longH / 2 + 8, "text-anchor": "start",
        "font-size": 12, "font-family": "var(--lab-mono)", "font-weight": 600, fill: negCol
      }, g).textContent = "−";
    }
    return { g, platePos, plateNeg, xPos, xNeg };
  }

  function drawResistor(parent, opts = {}) {
    // Símbolo IEC plano (rectángulo limpio 2px, sin degradados 3D ni tapas metálicas)
    const x = opts.x ?? 0;
    const y = opts.y ?? 0;
    const w = opts.w ?? 64;
    const h = opts.h ?? 22;
    const stroke = opts.stroke || PALETTE.ink;
    const g = svgEl("g", { class: "prim-resistor" }, parent);
    const body = svgEl("rect", {
      x: x - w / 2, y: y - h / 2, width: w, height: h, rx: 1.5,
      fill: PALETTE.canvas, stroke, "stroke-width": 2
    }, g);
    // Indicador plano opcional de disipación Joule (barra inferior de 2px)
    const heatBar = svgEl("line", {
      x1: x - w / 2 + 4, y1: y + h / 2 + 5, x2: x + w / 2 - 4, y2: y + h / 2 + 5,
      stroke: PALETTE.amber, "stroke-width": 2, "stroke-linecap": "round", opacity: 0
    }, g);
    return { g, body, heatBar };
  }

  function drawCapacitorPlates(parent, opts = {}) {
    const cx = opts.cx ?? 0;
    const cy = opts.cy ?? 0;
    const len = opts.len ?? 44;
    const gap = opts.gap ?? 14;
    const stroke = opts.stroke || PALETTE.ink;
    const g = svgEl("g", { class: "prim-capacitor" }, parent);
    const p1 = svgEl("line", {
      x1: cx - gap / 2, y1: cy - len / 2, x2: cx - gap / 2, y2: cy + len / 2,
      stroke, "stroke-width": 2.2, "stroke-linecap": "round"
    }, g);
    const p2 = svgEl("line", {
      x1: cx + gap / 2, y1: cy - len / 2, x2: cx + gap / 2, y2: cy + len / 2,
      stroke, "stroke-width": 2.2, "stroke-linecap": "round"
    }, g);
    return { g, p1, p2 };
  }

  function drawSwitch(parent, opts = {}) {
    const x1 = opts.x ?? 0;
    const y1 = opts.y ?? 0;
    const span = opts.span ?? 40;
    const stroke = opts.stroke || PALETTE.ink;
    const g = svgEl("g", { class: "prim-switch", transform: `translate(${x1}, ${y1})` }, parent);
    const leftDot = svgEl("circle", { cx: 0, cy: 0, r: 3.5, fill: PALETTE.canvas, stroke, "stroke-width": 1.8 }, g);
    const rightDot = svgEl("circle", { cx: span, cy: 0, r: 3.5, fill: PALETTE.canvas, stroke, "stroke-width": 1.8 }, g);
    const arm = svgEl("line", {
      x1: 3.5, y1: 0, x2: span - 3.5, y2: 0,
      stroke, "stroke-width": 2, "stroke-linecap": "round"
    }, g);
    return { g, leftDot, rightDot, arm, span };
  }

  function drawVectorArrow(parent, opts = {}) {
    const x1 = opts.x1 ?? 0;
    const y1 = opts.y1 ?? 0;
    const x2 = opts.x2 ?? 40;
    const y2 = opts.y2 ?? 0;
    const color = opts.color || PALETTE.ink;
    const width = opts.width ?? 1.8;
    const headLen = opts.headLen ?? 7;
    const headHalf = opts.headHalf ?? 3.6;
    const g = svgEl("g", { class: "prim-vector" }, parent);
    const line = svgEl("line", {
      x1, y1, x2, y2, stroke: color, "stroke-width": width, "stroke-linecap": "round"
    }, g);
    const head = svgEl("polygon", { fill: color }, g);
    function update(ax1, ay1, ax2, ay2) {
      const dx = ax2 - ax1;
      const dy = ay2 - ay1;
      const len = Math.hypot(dx, dy) || 1;
      const ux = dx / len;
      const uy = dy / len;
      const bx = ax2 - ux * headLen;
      const by = ay2 - uy * headLen;
      setAttrs(line, { x1: ax1.toFixed(1), y1: ay1.toFixed(1), x2: bx.toFixed(1), y2: by.toFixed(1) });
      const px = -uy * headHalf;
      const py = ux * headHalf;
      head.setAttribute("points", `${ax2.toFixed(1)},${ay2.toFixed(1)} ${(bx + px).toFixed(1)},${(by + py).toFixed(1)} ${(bx - px).toFixed(1)},${(by - py).toFixed(1)}`);
    }
    update(x1, y1, x2, y2);
    return { g, line, head, update };
  }

  function drawDimensionLine(parent, opts = {}) {
    const x1 = opts.x1 ?? 0;
    const y1 = opts.y1 ?? 0;
    const x2 = opts.x2 ?? 0;
    const y2 = opts.y2 ?? 40;
    const color = opts.color || PALETTE.muted;
    const tick = opts.tick ?? 5;
    const g = svgEl("g", { class: "prim-dimension" }, parent);
    const main = svgEl("line", { x1, y1, x2, y2, stroke: color, "stroke-width": 1.25 }, g);
    const t1 = svgEl("line", { stroke: color, "stroke-width": 1.25 }, g);
    const t2 = svgEl("line", { stroke: color, "stroke-width": 1.25 }, g);
    function update(ax1, ay1, ax2, ay2) {
      const dx = ax2 - ax1;
      const dy = ay2 - ay1;
      const len = Math.hypot(dx, dy) || 1;
      const px = (-dy / len) * tick;
      const py = (dx / len) * tick;
      setAttrs(main, { x1: ax1.toFixed(1), y1: ay1.toFixed(1), x2: ax2.toFixed(1), y2: ay2.toFixed(1) });
      setAttrs(t1, { x1: (ax1 - px).toFixed(1), y1: (ay1 - py).toFixed(1), x2: (ax1 + px).toFixed(1), y2: (ay1 + py).toFixed(1) });
      setAttrs(t2, { x1: (ax2 - px).toFixed(1), y1: (ay2 - py).toFixed(1), x2: (ax2 + px).toFixed(1), y2: (ay2 + py).toFixed(1) });
    }
    update(x1, y1, x2, y2);
    return { g, main, t1, t2, update };
  }

  function drawChargeDot(parent, opts = {}) {
    const r = opts.r ?? 3.5;
    const fill = opts.fill || PALETTE.cyan;
    return svgEl("circle", {
      cx: opts.cx ?? 0,
      cy: opts.cy ?? 0,
      r,
      fill,
      stroke: opts.stroke || PALETTE.canvas,
      "stroke-width": opts.strokeWidth ?? 1
    }, parent);
  }

  function drawNodeDot(parent, opts = {}) {
    return svgEl("circle", {
      cx: opts.cx ?? 0,
      cy: opts.cy ?? 0,
      r: opts.r ?? 3.8,
      fill: PALETTE.canvas,
      stroke: opts.stroke || PALETTE.ink,
      "stroke-width": 1.8
    }, parent);
  }

  // Validador automático de colisiones, bordes (< 8px) y guiones bajos literales usando getBBox()
  function qaCheckBounds(svg, pad = 8) {
    if (!svg || typeof svg.getBBox !== "function") return { ok: true, issues: [] };
    const vb = getSvgViewBoxSize(svg);
    const vbRaw = (svg.getAttribute("viewBox") || "").trim().split(/[\s,]+/).map(Number);
    const vx0 = vbRaw.length === 4 ? vbRaw[0] : 0;
    const vy0 = vbRaw.length === 4 ? vbRaw[1] : 0;
    const vw = vb ? vb[0] : 600;
    const vh = vb ? vb[1] : 320;
    const issues = [];
    const boxes = [];

    svg.querySelectorAll("text").forEach((el) => {
      const style = getComputedStyle(el);
      if (style.display === "none" || style.visibility === "hidden" || parseFloat(style.opacity || "1") <= 0.05) return;
      const txt = (el.textContent || "").trim();
      if (!txt) return;
      let bb;
      try { bb = el.getBBox(); } catch { return; }
      if (!bb || (bb.width === 0 && bb.height === 0)) return;
      // Ignorar nodos dentro de grupos ocultos
      let p = el.parentElement;
      while (p && p !== svg) {
        const ps = getComputedStyle(p);
        if (ps.display === "none" || ps.visibility === "hidden" || parseFloat(ps.opacity || "1") <= 0.05) return;
        p = p.parentElement;
      }
      if (bb.x < vx0 + pad || bb.y < vy0 + pad || bb.x + bb.width > vx0 + vw - pad || bb.y + bb.height > vy0 + vh - pad) {
        issues.push({ type: "out-of-bounds", text: txt, box: bb, safe: { x: vx0 + pad, y: vy0 + pad, w: vw - pad * 2, h: vh - pad * 2 } });
      }
      if (/[A-Za-z0-9]_[A-Za-z0-9]/.test(txt)) {
        issues.push({ type: "literal-underscore", text: txt });
      }
      boxes.push({ text: txt, bb });
    });

    for (let i = 0; i < boxes.length; i++) {
      for (let j = i + 1; j < boxes.length; j++) {
        const a = boxes[i].bb;
        const b = boxes[j].bb;
        const overlapX = Math.min(a.x + a.width, b.x + b.width) - Math.max(a.x, b.x);
        const overlapY = Math.min(a.y + a.height, b.y + b.height) - Math.max(a.y, b.y);
        if (overlapX > 1 && overlapY > 1) {
          issues.push({ type: "overlap", a: boxes[i].text, b: boxes[j].text, overlapX, overlapY });
        }
      }
    }
    return { ok: issues.length === 0, issues };
  }

  window.LabKit = {
    CATALOG: LAB_CATALOG,
    LAB_CATALOG,
    RECENT_KEY,
    COLORS: PALETTE,
    draw: {
      battery: drawBattery,
      resistor: drawResistor,
      capacitorPlates: drawCapacitorPlates,
      switchSymbol: drawSwitch,
      vectorArrow: drawVectorArrow,
      dimensionLine: drawDimensionLine,
      chargeDot: drawChargeDot,
      nodeDot: drawNodeDot
    },
    qaCheckBounds,
    clamp,
    lerp,
    fmt,
    fmtSigned,
    fmtTex,
    renderTex,
    renderStaticTex,
    initDeckTabs,
    initInspectorTabs,
    syncRange: syncRangeFill,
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
    qaCheckBounds,
    LAB_CATALOG,
    catalog: LAB_CATALOG
  };
})();
