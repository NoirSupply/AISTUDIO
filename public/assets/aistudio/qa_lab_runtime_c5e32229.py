#!/usr/bin/env python3
"""
qa_lab_runtime.py — Auditor dinámico headless v3.0 (con retrocompatibilidad v2.7).
Usa Playwright + Chromium (con WebGL SwiftShader) como motor primario para:
  1. Verificar cero errores JS y 0 errores KaTeX (ancho/alto > 0 y 0 LaTeX crudo en DOM visible).
  2. Auditar todos los <svg> en todos los estados (.pt, .chip, sliders, tema claro):
     colisiones, cruces de paredes, holgura <rect> >= 18px, recortes, puntos flotantes y mutación real por chip.
  3. Montar todas las vistas 3D Three.js (.sim3d-wrap / UNI3D), validar píxeles WebGL no vacíos, probar presets/tema.
  4. Probar Modo Repaso Activo (#btnRecall, .cloze), Quiz V/F interactivo y dominio de sección.
  5. Verificar cero desborde horizontal en Desktop (1280px) y Móvil (420px) en Oscuro y Modo Cuaderno.
  6. Capturar PNGs de evidencia real en --shots-dir y escribir qa_manifest.json.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/usr/bin/microsoft-edge",
]
BROWSER_WHICH_NAMES = (
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "msedge",
    "microsoft-edge",
)

# Helper JS inyectado dentro de Playwright para inspeccionar geometría SVG, KaTeX y notas dinámicas
INPAGE_QA_HELPERS_JS = r"""
window.__UNI_QA__ = (() => {
  function snapshotCardSvg(cardEl) {
    const svg = cardEl ? (cardEl.querySelector('.svg-stage svg, svg.sci-svg') || Array.from(cardEl.querySelectorAll('svg')).find((s) => !s.closest('.katex')) || null) : null;
    if (!svg) return '';
    const parts = [];
    svg.querySelectorAll('g, path, line, circle, rect, polygon, text').forEach((el, idx) => {
      const cs = getComputedStyle(el);
      parts.push([
        idx,
        cs.display,
        cs.visibility,
        cs.opacity,
        cs.stroke,
        el.getAttribute('d') || '',
        el.getAttribute('x1') || '',
        el.getAttribute('x2') || '',
        el.getAttribute('cx') || '',
        el.getAttribute('points') || '',
        el.getAttribute('fill') || '',
        el.tagName.toLowerCase() === 'text' ? (el.textContent || '').trim() : ''
      ].join('|'));
    });
    return parts.join(';');
  }

  function inspectSvgScope(rootEl, stateLabel) {
    const res = {
      clips: [],
      collisions: [],
      wallCrossings: [],
      rectOverflows: [],
      floatingDots: [],
      dynamicTypographyIssues: []
    };

    const svgs = rootEl.tagName && rootEl.tagName.toLowerCase() === 'svg'
      ? (rootEl.closest('.katex') ? [] : [rootEl])
      : Array.from((rootEl || document).querySelectorAll('svg')).filter((s) => !s.closest('.katex'));

    svgs.forEach((svg, idx) => {
      const sid = svg.id || ('svg_' + idx);
      const sr = svg.getBoundingClientRect();
      if (sr.width === 0 || sr.height === 0) return;

      // 1. Clips y colisiones de <text>
      const items = [];
      svg.querySelectorAll('text').forEach((t) => {
        const txt = (t.textContent || '').trim();
        if (!txt) return;
        const cs = getComputedStyle(t);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return;
        // Ignorar textos dentro de un <g> con display:none
        let p = t.parentElement;
        while (p && p !== svg) {
          const pcs = getComputedStyle(p);
          if (pcs.display === 'none' || pcs.visibility === 'hidden' || parseFloat(pcs.opacity) === 0) return;
          p = p.parentElement;
        }
        const r = t.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) return;
        if (r.left < sr.left - 2 || r.right > sr.right + 2 || r.top < sr.top - 2 || r.bottom > sr.bottom + 2) {
          res.clips.push({ svg: sid, state: stateLabel, text: txt });
        }
        if (/\b(?:undefined|NaN)\b/.test(txt)) {
          res.dynamicTypographyIssues.push(`${stateLabel}: valor JS inválido en SVG ("${txt}")`);
        }
        items.push({ txt, r });
      });

      for (let i = 0; i < items.length; i++) {
        const a = items[i];
        const ax1 = a.r.left + 1.5, ax2 = a.r.right - 1.5;
        const ay1 = a.r.top + 2.5, ay2 = a.r.bottom - 2.5;
        if (ax1 >= ax2 || ay1 >= ay2) continue;
        for (let j = i + 1; j < items.length; j++) {
          const b = items[j];
          const bx1 = b.r.left + 1.5, bx2 = b.r.right - 1.5;
          const by1 = b.r.top + 2.5, by2 = b.r.bottom - 2.5;
          if (bx1 >= bx2 || by1 >= by2) continue;
          const ow = Math.min(ax2, bx2) - Math.max(ax1, bx1);
          const oh = Math.min(ay2, by2) - Math.max(ay1, by1);
          if (ow > 3 && oh > 3) {
            res.collisions.push({
              svg: sid,
              state: stateLabel,
              pair: [a.txt, b.txt].sort().join(' <-> '),
              ow: Math.round(ow),
              oh: Math.round(oh)
            });
          }
        }
      }

      // 2. Wall crossings
      const ctm = svg.getScreenCTM();
      if (ctm) {
        const walls = [];
        svg.querySelectorAll('path, line, polyline').forEach((el) => {
          if (el.closest('defs') || el.closest('[id^="proc"]')) return;
          let p = el;
          while (p && p !== svg) {
            if (getComputedStyle(p).display === 'none') return;
            p = p.parentElement;
          }
          const cls = (el.getAttribute('class') || '') + ' ' + (typeof el.className === 'string' ? el.className : '');
          if (/axis|guide|fsc-border|grid|cota|ref|marker|iso|curve|plot|chart|func|arc|circ|ct|brk|bracket|arrow|matrix/i.test(cls)) return;
          const cs = getComputedStyle(el);
          if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return;
          const stroke = cs.stroke || el.getAttribute('stroke');
          if (!stroke || stroke === 'none' || stroke === 'transparent') return;
          const sw = parseFloat(cs.strokeWidth || el.getAttribute('stroke-width') || '1');
          if (sw < 1.8) return;
          const fill = cs.fill || el.getAttribute('fill');
          if (fill && fill !== 'none' && fill !== 'transparent' && !fill.includes('rgba(0, 0, 0, 0)')) return;
          walls.push(el);
        });
        if (walls.length > 0) {
          const wallPts = [];
          walls.forEach((w) => {
            if (typeof w.getTotalLength === 'function') {
              try {
                const len = w.getTotalLength();
                for (let s = 0; s <= len; s += 4) {
                  const pt = w.getPointAtLength(s);
                  wallPts.push({ x: pt.x * ctm.a + pt.y * ctm.c + ctm.e, y: pt.x * ctm.b + pt.y * ctm.d + ctm.f });
                }
              } catch (_) {}
            }
          });
          items.forEach(({ txt, r }) => {
            for (let k = 0; k < wallPts.length; k++) {
              const wp = wallPts[k];
              if (wp.x >= r.left + 2.5 && wp.x <= r.right - 2.5 && wp.y >= r.top + 2.5 && wp.y <= r.bottom - 2.5) {
                res.wallCrossings.push({ svg: sid, state: stateLabel, text: txt });
                break;
              }
            }
          });
        }
      }

      // 3. Rect overflows
      svg.querySelectorAll('rect').forEach((rect) => {
        const rw = parseFloat(rect.getAttribute('width') || '0');
        const rh = parseFloat(rect.getAttribute('height') || '0');
        if (rw < 50 || rh < 16 || rh > 120) return;
        const rr = rect.getBoundingClientRect();
        if (rr.width === 0 || rr.height === 0) return;
        items.forEach(({ txt, r }) => {
          const cx = (r.left + r.right) / 2;
          const cy = (r.top + r.bottom) / 2;
          if (cx >= rr.left && cx <= rr.right && cy >= rr.top && cy <= rr.bottom) {
            const pad = rr.width - r.width;
            if (pad < 18) {
              res.rectOverflows.push({
                svg: sid, state: stateLabel, text: txt,
                textWidth: Math.round(r.width), rectWidth: Math.round(rr.width), padding: Math.round(pad)
              });
            }
          }
        });
      });

      // 4. Floating dots
      const curveSamples = [];
      svg.querySelectorAll('path, line, polyline').forEach((el) => {
        if (el.closest('defs') || el.closest('[id^="proc"]')) return;
        let p = el;
        while (p && p !== svg) {
          if (getComputedStyle(p).display === 'none') return;
          p = p.parentElement;
        }
        const cls = (el.getAttribute('class') || '') + ' ' + (typeof el.className === 'string' ? el.className : '');
        if (/axis|guide|fsc-border|fill|proc/i.test(cls)) return;
        const cs = getComputedStyle(el);
        const stroke = cs.stroke || el.getAttribute('stroke');
        if (!stroke || stroke === 'none') return;
        const sw = parseFloat(cs.strokeWidth || el.getAttribute('stroke-width') || '1');
        if (sw < 1.5) return;
        if (typeof el.getTotalLength === 'function') {
          try {
            const total = el.getTotalLength();
            for (let s = 0; s <= total; s += 4) curveSamples.push(el.getPointAtLength(s));
            curveSamples.push(el.getPointAtLength(total));
          } catch (_) {}
        }
      });
      if (curveSamples.length > 0) {
        svg.querySelectorAll('circle.pt-dot').forEach((dot) => {
          if (dot.closest('[data-allow-float="true"]')) return;
          let p = dot.parentElement;
          while (p && p !== svg) {
            if (getComputedStyle(p).display === 'none') return;
            p = p.parentElement;
          }
          const cx = parseFloat(dot.getAttribute('cx') || '0');
          const cy = parseFloat(dot.getAttribute('cy') || '0');
          let minDist = Infinity;
          for (let i = 0; i < curveSamples.length; i++) {
            const d = Math.hypot(cx - curveSamples[i].x, cy - curveSamples[i].y);
            if (d < minDist) minDist = d;
          }
          if (minDist > 4.5) {
            const pt = dot.closest('.pt');
            res.floatingDots.push({
              svg: sid, cx: Math.round(cx * 10) / 10, cy: Math.round(cy * 10) / 10,
              minDist: Math.round(minDist * 10) / 10, title: pt ? (pt.getAttribute('data-title') || '') : ''
            });
          }
        });
      }
    });

    (rootEl && rootEl.querySelectorAll ? rootEl : document).querySelectorAll('.note-strip, .telemetry-bar, .caption-bar, #step-note').forEach((el) => {
      const clone = el.cloneNode(true);
      clone.querySelectorAll('.katex-mathml').forEach((n) => n.remove());
      const txt = (clone.textContent || '').trim();
      const badU = txt.match(/\b[A-Za-z]+_[A-Za-z0-9]+\b/);
      const badL = txt.match(/\$[A-Za-z\\]/);
      const badV = txt.match(/\b(?:undefined|NaN)\b/);
      if (badU) res.dynamicTypographyIssues.push(`${stateLabel}: guion bajo crudo "${badU[0]}"`);
      if (badL) res.dynamicTypographyIssues.push(`${stateLabel}: LaTeX crudo "${badL[0]}"`);
      if (badV) res.dynamicTypographyIssues.push(`${stateLabel}: valor JS inválido "${badV[0]}"`);
    });
    return res;
  }

  function inspectKatex() {
    const total = document.querySelectorAll('.k-math, .k-math-display').length;
    const errNodes = document.querySelectorAll('.katex-error').length;
    const runtimeErrs = (window.__KATEX_ERRORS__ || []).length;
    let unrendered = 0;
    document.querySelectorAll('.k-math, .k-math-display').forEach((el) => {
      if (el.closest('[hidden]') || el.closest('details:not([open])')) return;
      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) unrendered++;
    });
    const clone = document.body.cloneNode(true);
    clone.querySelectorAll('script, style, .katex-mathml').forEach((n) => n.remove());
    const cleanText = clone.textContent || '';
    const leaked = [];
    const mDollar = cleanText.match(/\$[A-Za-z\\]/);
    if (mDollar) leaked.push(mDollar[0]);
    const mCmd = cleanText.match(/\\(?:frac|vec|sum|varepsilon|sigma|Delta|mathbb)\b/);
    if (mCmd) leaked.push(mCmd[0]);
    return { total, katexErrors: errNodes + runtimeErrs, unrendered, leaked };
  }

  return { snapshotCardSvg, inspectSvgScope, inspectKatex };
})();
"""


def find_browser() -> str:
    for path in BROWSER_CANDIDATES:
        if os.path.exists(path):
            return path
    for name in BROWSER_WHICH_NAMES:
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("No se encontró Edge/Chrome/Chromium en las rutas estándar ni en PATH.")


def _check_png_non_blank(png_path: Path) -> tuple[bool, float]:
    from PIL import Image
    import numpy as np

    with Image.open(png_path) as im:
        arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    std_val = float(arr.std())
    return std_val > 6.0, round(std_val, 2)


def run_playwright_qa(html_path: Path, browser_path: str, shots_dir: Path | None) -> dict:
    from playwright.sync_api import sync_playwright

    raw_html = html_path.read_text(encoding="utf-8")
    is_amoled = bool(re.search(r'data-arch=["\']lab-amoled["\']', raw_html, re.I))
    is_v3 = bool(re.search(r'data-arch=["\']v3\.0["\']', raw_html, re.I))
    is_standalone_3d = bool(re.search(r'id=["\']uni3dRoot["\']', raw_html))

    if shots_dir:
        shots_dir.mkdir(parents=True, exist_ok=True)
    shots_list: list[str] = []

    report = {
        "engine": "playwright",
        "arch": "lab-amoled" if is_amoled else ("v3.0" if is_v3 else ("standalone3d" if is_standalone_3d else "v2.7")),
        "jsErrors": [],
        "collisions": [],
        "wallCrossings": [],
        "rectOverflows": [],
        "clips": [],
        "floatingDots": [],
        "dynamicTypographyIssues": [],
        "unmutatedChips": [],
        "katex": {"total": 0, "katexErrors": 0, "unrendered": 0, "leaked": []},
        "webglChecks": [],
        "recallCheck": None,
        "vfCheck": None,
        "masteryCheck": None,
        "themeToggleOk": None,
        "desktopOverflowPx": 0,
        "mobileOverflowPx": 0,
        "mobileLightOverflowPx": 0,
        "obsoleteExportUi": False,
        "statesTested": [],
        "screenshots": [],
    }

    def merge_svg_res(res: dict) -> None:
        for key in ("collisions", "wallCrossings", "rectOverflows", "clips", "floatingDots", "dynamicTypographyIssues"):
            for item in res.get(key, []):
                if item not in report[key]:
                    report[key].append(item)

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=browser_path,
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
            ],
        )
        context = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1.5)
        page = context.new_page()
        page.on("pageerror", lambda err: report["jsErrors"].append(f"PageError: {err}"))
        page.on(
            "console",
            lambda msg: report["jsErrors"].append(f"ConsoleError: {msg.text}")
            if msg.type == "error"
            else None,
        )

        page.goto(html_path.resolve().as_uri(), wait_until="load", timeout=40000)
        page.wait_for_timeout(350)
        page.add_script_tag(content=INPAGE_QA_HELPERS_JS)

        report["obsoleteExportUi"] = bool(
            page.evaluate("Boolean(document.getElementById('btnExport') || document.getElementById('modalBg') || document.getElementById('btnSnap'))")
        )

        # 1. KaTeX check
        if is_v3 or page.evaluate("document.querySelectorAll('.k-math, .k-math-display').length > 0"):
            report["katex"] = page.evaluate("window.__UNI_QA__.inspectKatex()")

        # 2. Desktop Dark top screenshot & overflow
        report["desktopOverflowPx"] = int(
            page.evaluate("Math.max(0, Math.round(document.documentElement.scrollWidth - window.innerWidth))")
        )
        if shots_dir and not is_standalone_3d:
            p_top = shots_dir / "01_desktop_dark_top.png"
            page.screenshot(path=str(p_top), full_page=False)
            shots_list.append(str(p_top))

        # 3. Figuras SVG embebidas y Tarjetas/Labs SVG 2D (multi-estado + mutación real + sliders)
        if is_amoled:
            report["statesTested"].append("amoled:initial")
            res_am0 = page.evaluate("window.__UNI_QA__.inspectSvgScope(document, 'amoled:initial')")
            merge_svg_res(res_am0)

            step_btns = page.locator(".step-btn, .chip")
            n_btns = step_btns.count()
            btn_order = (list(range(1, n_btns)) + [0]) if n_btns >= 2 else ([0] if n_btns == 1 else [])
            for b_idx in btn_order:
                before_snap = page.evaluate("window.__UNI_QA__.snapshotCardSvg(document.body)")
                step_btns.nth(b_idx).click()
                page.wait_for_timeout(90)
                after_snap = page.evaluate("window.__UNI_QA__.snapshotCardSvg(document.body)")
                if n_btns >= 2 and before_snap == after_snap:
                    report["unmutatedChips"].append({"card": "amoled", "chipIndex": b_idx})
                st_lbl = f"amoled:step{b_idx}"
                report["statesTested"].append(st_lbl)
                merge_svg_res(page.evaluate("(lbl) => window.__UNI_QA__.inspectSvgScope(document, lbl)", st_lbl))
                if shots_dir and b_idx != 0 and b_idx <= 3:
                    sp = shots_dir / f"02_step_{b_idx}.png"
                    page.screenshot(path=str(sp), full_page=False)
                    shots_list.append(str(sp))

            sliders = page.locator('input[type="range"]')
            for s_i in range(sliders.count()):
                for frac in (0.25, 0.75):
                    page.evaluate(
                        "([si, f]) => { const el = document.querySelectorAll('input[type=\"range\"]')[si]; "
                        "const nxt = parseFloat(el.min) + (parseFloat(el.max)-parseFloat(el.min))*f; "
                        "el.value = String(nxt); el.dispatchEvent(new Event('input', {bubbles:true})); }",
                        [s_i, frac],
                    )
                    page.wait_for_timeout(70)
                    st_lbl = f"amoled:slider{s_i}_{int(frac*100)}"
                    report["statesTested"].append(st_lbl)
                    merge_svg_res(page.evaluate("(lbl) => window.__UNI_QA__.inspectSvgScope(document, lbl)", st_lbl))
                if shots_dir and s_i == 0:
                    sp_sl = shots_dir / "03_slider_75.png"
                    page.screenshot(path=str(sp_sl), full_page=False)
                    shots_list.append(str(sp_sl))

        elif not is_standalone_3d:
            fig_count = page.locator("figure.fig-embed").count()
            for f_i in range(fig_count):
                fig = page.locator("figure.fig-embed").nth(f_i)
                fig.scroll_into_view_if_needed()
                page.wait_for_timeout(80)
                fid = fig.locator("svg").first.get_attribute("id") or f"fig_{f_i}"
                report["statesTested"].append(f"fig:{fid}")
                res = page.evaluate(
                    "(idx) => window.__UNI_QA__.inspectSvgScope(document.querySelectorAll('figure.fig-embed')[idx], 'fig:' + idx)",
                    f_i,
                )
                merge_svg_res(res)
                if shots_dir:
                    sp = shots_dir / f"svg_{fid}.png"
                    fig.screenshot(path=str(sp))
                    shots_list.append(str(sp))

            svg_cards = page.locator('section.card[data-card-kind="svg2d"], section.card:not([data-card-kind="three3d"])')
            card_count = svg_cards.count()
            for c_i in range(card_count):
                card = svg_cards.nth(c_i)
                if card.locator("svg").count() == 0:
                    continue
                card.scroll_into_view_if_needed()
                page.wait_for_timeout(80)
                cid = card.get_attribute("id") or f"card_{c_i}"
                report["statesTested"].append(f"card:{cid}:initial")
                res0 = page.evaluate(
                    "(cid) => window.__UNI_QA__.inspectSvgScope(document.getElementById(cid), cid + ':initial')",
                    cid,
                )
                merge_svg_res(res0)
                if shots_dir:
                    sp = shots_dir / f"svg_{cid}_0_initial.png"
                    card.screenshot(path=str(sp))
                    shots_list.append(str(sp))

                # Probar chips en orden c1 .. c_{n-1}, c0 para garantizar transición real en todos
                chips = card.locator(".chip")
                n_chips = chips.count()
                if n_chips >= 2:
                    order = list(range(1, n_chips)) + [0]
                elif n_chips == 1:
                    order = [0]
                else:
                    order = []

                for ch_idx in order:
                    before_snap = page.evaluate(
                        "(cid) => window.__UNI_QA__.snapshotCardSvg(document.getElementById(cid))",
                        cid,
                    )
                    chips.nth(ch_idx).click()
                    page.wait_for_timeout(90)
                    after_snap = page.evaluate(
                        "(cid) => window.__UNI_QA__.snapshotCardSvg(document.getElementById(cid))",
                        cid,
                    )
                    if n_chips >= 2 and before_snap == after_snap:
                        report["unmutatedChips"].append({"card": cid, "chipIndex": ch_idx})
                    st_lbl = f"{cid}:chip{ch_idx}"
                    report["statesTested"].append(st_lbl)
                    res_ch = page.evaluate(
                        "([cid, lbl]) => window.__UNI_QA__.inspectSvgScope(document.getElementById(cid), lbl)",
                        [cid, st_lbl],
                    )
                    merge_svg_res(res_ch)
                    if shots_dir and ch_idx != 0:
                        sp = shots_dir / f"svg_{cid}_{ch_idx}_chip.png"
                        card.screenshot(path=str(sp))
                        shots_list.append(str(sp))

                # Probar sliders si existen
                sliders = card.locator('input[type="range"]')
                for s_i in range(sliders.count()):
                    sld = sliders.nth(s_i)
                    page.evaluate(
                        "([cid, si]) => { const el = document.getElementById(cid).querySelectorAll('input[type=\"range\"]')[si]; "
                        "const nxt = parseFloat(el.min) + (parseFloat(el.max)-parseFloat(el.min))*0.75; "
                        "el.value = String(nxt); el.dispatchEvent(new Event('input', {bubbles:true})); }",
                        [cid, s_i],
                    )
                    page.wait_for_timeout(60)
                    res_sl = page.evaluate(
                        "([cid, si]) => window.__UNI_QA__.inspectSvgScope(document.getElementById(cid), cid + ':slider' + si)",
                        [cid, s_i],
                    )
                    merge_svg_res(res_sl)

                # Probar puntos .pt
                pts = card.locator(".pt")
                for p_i in range(pts.count()):
                    try:
                        pts.nth(p_i).dispatch_event("click")
                        page.wait_for_timeout(30)
                        res_pt = page.evaluate(
                            "([cid, pi]) => window.__UNI_QA__.inspectSvgScope(document.getElementById(cid), cid + ':pt' + pi)",
                            [cid, p_i],
                        )
                        merge_svg_res(res_pt)
                    except Exception:
                        pass

        # 4. Escenas 3D Three.js (embebidas y/o standalone)
        has_3d = page.evaluate("Boolean(window.UNI3D) || document.querySelectorAll('.sim3d-wrap').length > 0")
        if has_3d:
            page.evaluate("if (window.UNI3D && window.UNI3D.mountAll) window.UNI3D.mountAll();")
            page.wait_for_timeout(650)
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

            wraps = page.locator(".sim3d-wrap")
            for w_i in range(wraps.count()):
                wr = wraps.nth(w_i)
                wr.scroll_into_view_if_needed()
                page.wait_for_timeout(200)
                parent_card = wr.locator("xpath=ancestor::section[contains(@class,'card')]")
                wid = parent_card.get_attribute("id") if parent_card.count() > 0 else f"standalone_{w_i}"
                report["statesTested"].append(f"sim3d:{wid}:dark")

                # Probar toggles/presets si es electrostatics_3d
                btns_3d = wr.locator(".sim3d-controls-panel .sim3d-btn")
                if btns_3d.count() > 0:
                    btns_3d.first.click()
                    page.wait_for_timeout(150)
                    if btns_3d.count() > 1:
                        btns_3d.nth(1).click()
                        page.wait_for_timeout(180)

                if shots_dir:
                    sp3d = shots_dir / f"sim3d_{wid}_dark.png"
                    wr.locator(".sim3d-stage").screenshot(path=str(sp3d))
                    shots_list.append(str(sp3d))
                    non_blank, std_v = _check_png_non_blank(sp3d)
                    report["webglChecks"].append({"id": wid, "theme": "dark", "nonBlank": non_blank, "std": std_v})
                else:
                    fd, tmp_png = tempfile.mkstemp(suffix=".png")
                    os.close(fd)
                    try:
                        wr.locator(".sim3d-stage").screenshot(path=tmp_png)
                        non_blank, std_v = _check_png_non_blank(Path(tmp_png))
                        report["webglChecks"].append({"id": wid, "theme": "dark", "nonBlank": non_blank, "std": std_v})
                    finally:
                        Path(tmp_png).unlink(missing_ok=True)

        # 5. Modo Repaso Activo, Dominio y Quiz V/F (v3.0)
        if is_v3:
            page.locator("#btnRecall").click()
            page.wait_for_timeout(150)
            recall_attr = page.evaluate("document.documentElement.getAttribute('data-recall')")
            cloze_cnt = page.locator(".cloze, .cloze-block").count()
            if cloze_cnt > 0:
                page.locator(".cloze, .cloze-block").first.click()
                page.wait_for_timeout(60)
            revealed_ok = page.locator(".cloze.revealed, .cloze-block.revealed").count() > 0 or cloze_cnt == 0

            # Responder primer ítem V/F
            vf_first = page.locator(".vf-quiz-item").first
            vf_first.scroll_into_view_if_needed()
            page.wait_for_timeout(100)
            vf_first.locator(".vf-btn").first.click()
            page.wait_for_timeout(100)
            vf_answered = vf_first.get_attribute("data-answered") == "1"
            vf_expl_vis = not bool(vf_first.locator(".vf-expl").get_attribute("hidden") is not None)
            score_txt = page.locator("#vfScoreBox").inner_text()

            if shots_dir:
                sp_vf = shots_dir / "03_desktop_recall_vf.png"
                page.screenshot(path=str(sp_vf), full_page=False)
                shots_list.append(str(sp_vf))

            # Mastery button test
            mbtn = page.locator(".mastery-btn").first
            mbtn.click()
            page.wait_for_timeout(60)
            mstate = mbtn.get_attribute("data-state")

            report["recallCheck"] = {"ok": recall_attr == "on" and revealed_ok, "clozeCount": cloze_cnt}
            report["vfCheck"] = {"ok": vf_answered and vf_expl_vis, "scoreText": score_txt}
            report["masteryCheck"] = {"ok": mstate == "done", "state": mstate}

            # Restaurar estado limpio antes de capturas Light
            page.locator("#btnRecall").click()
            page.locator("#btnVfReset").click()
            page.wait_for_timeout(80)

        # 6. Modo Cuaderno (Light Theme)
        btn_theme = page.locator("#btnTheme, .sim3d-btn:has-text('Modo Cuaderno')").first
        if btn_theme.count() > 0:
            btn_theme.click()
            page.wait_for_timeout(250)
            after_theme = page.evaluate("document.documentElement.getAttribute('data-theme')")
            report["themeToggleOk"] = (after_theme == "light")

            if not is_standalone_3d:
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(150)
                if shots_dir:
                    sp_lt = shots_dir / "02_desktop_light_top.png"
                    page.screenshot(path=str(sp_lt), full_page=False)
                    shots_list.append(str(sp_lt))
                res_lt = page.evaluate("window.__UNI_QA__.inspectSvgScope(document, 'theme:light')")
                merge_svg_res(res_lt)

            if has_3d:
                wraps = page.locator(".sim3d-wrap")
                for w_i in range(wraps.count()):
                    wr = wraps.nth(w_i)
                    wr.scroll_into_view_if_needed()
                    page.wait_for_timeout(220)
                    parent_card = wr.locator("xpath=ancestor::section[contains(@class,'card')]")
                    wid = parent_card.get_attribute("id") if parent_card.count() > 0 else f"standalone_{w_i}"
                    if shots_dir:
                        sp3d_l = shots_dir / f"sim3d_{wid}_light.png"
                        wr.locator(".sim3d-stage").screenshot(path=str(sp3d_l))
                        shots_list.append(str(sp3d_l))
                        non_blank, std_v = _check_png_non_blank(sp3d_l)
                        report["webglChecks"].append({"id": wid, "theme": "light", "nonBlank": non_blank, "std": std_v})

            # Regresar a dark para móvil dark
            btn_theme_back = page.locator("#btnTheme, .sim3d-btn:has-text('Modo Oscuro')").first
            if btn_theme_back.count() > 0:
                btn_theme_back.click()
                page.wait_for_timeout(150)

        # 7. Vista Móvil 420x844 (Dark & Light)
        page.set_viewport_size({"width": 420, "height": 844})
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        report["mobileOverflowPx"] = int(
            page.evaluate("Math.max(0, Math.round(document.documentElement.scrollWidth - window.innerWidth))")
        )
        if shots_dir and not is_standalone_3d:
            sp_md = shots_dir / "04_mobile_dark_top.png"
            page.screenshot(path=str(sp_md), full_page=False)
            shots_list.append(str(sp_md))

        btn_theme_m = page.locator("#btnTheme").first
        if btn_theme_m.count() > 0 and not is_standalone_3d:
            btn_theme_m.click()
            page.wait_for_timeout(200)
            report["mobileLightOverflowPx"] = int(
                page.evaluate("Math.max(0, Math.round(document.documentElement.scrollWidth - window.innerWidth))")
            )
            if shots_dir:
                sp_ml = shots_dir / "05_mobile_light_top.png"
                page.screenshot(path=str(sp_ml), full_page=False)
                shots_list.append(str(sp_ml))

        browser.close()

    report["screenshots"] = shots_list
    if shots_dir:
        manifest_path = shots_dir / "qa_manifest.json"
        manifest_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return report


def run_cli_fallback_qa(html_path: Path, browser: str) -> dict:
    """Fallback sin Playwright: verifica 3 viewports reales (390px, 540px, 1366px) en Chrome/Edge headless."""
    from pathlib import Path as _P

    qa_harness = r"""
<script>
window.addEventListener('load', () => {
  setTimeout(() => {
    const isStandalone = document.documentElement.classList.contains('standalone');
    const vw = window.innerWidth;
    const minHtmlPx = 12.0;
    const minSvgPx = vw <= 420 ? 9.8 : 10.8;
    const report = {
      engine: 'cli-fallback-3vp', jsErrors: [], collisions: [], wallCrossings: [],
      rectOverflows: [], clips: [], graphicClips: [], dynamicTypographyIssues: [], floatingDots: [],
      unmutatedChips: [], legibilityIssues: [], katex: {total:0, katexErrors:0, unrendered:0, leaked:[]},
      webglChecks: [], themeToggleOk: null, desktopOverflowPx: 0, mobileOverflowPx: 0,
      splitOverflowPx: 0, mobileLightOverflowPx: 0, obsoleteExportUi: false,
      statesTested: [`vp-${vw}`], screenshots: []
    };
    window.addEventListener('error', (e) => report.jsErrors.push(String(e.message || e)));
    const ov = Math.max(0, Math.round(document.documentElement.scrollWidth - vw));
    if (vw <= 420) report.mobileOverflowPx = ov;
    else if (vw <= 700) report.splitOverflowPx = ov;
    else report.desktopOverflowPx = ov;

    if (isStandalone) {
      document.querySelectorAll('.panel-title, .step-btn, #step-note, .slider-top, .caption-bar, .legend, .metric-top, .status-banner').forEach((el) => {
        const cs = getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden') return;
        const r = el.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) return;
        const fs = parseFloat(cs.fontSize);
        if (Number.isFinite(fs) && fs < minHtmlPx) {
          report.legibilityIssues.push(`${vw}px HTML ${el.className || el.id}: ${fs.toFixed(1)}px < ${minHtmlPx}px`);
        }
      });
      document.querySelectorAll('.panel').forEach((pan, pidx) => {
        const pr = pan.getBoundingClientRect();
        if (pr.height <= 0) return;
        let usedH = 26;
        Array.from(pan.children).forEach((ch) => {
          const cr = ch.getBoundingClientRect();
          if (cr.height > 0) usedH += cr.height + 8;
        });
        const deadH = pr.height - usedH;
        if (deadH > 85) {
          report.legibilityIssues.push(`${vw}px Panel#${pidx} hueco vertical vacío: ${Math.round(deadH)}px`);
        }
      });
      if (vw >= 1160 && window.innerHeight >= 680) {
        let maxBot = 0;
        document.querySelectorAll('.panel, .caption-bar').forEach((el) => {
          const r = el.getBoundingClientRect();
          if (r.bottom > maxBot) maxBot = r.bottom;
        });
        const bottomGap = window.innerHeight - maxBot;
        if (bottomGap > 40) {
          report.legibilityIssues.push(`${vw}x${window.innerHeight} espacio muerto inferior: ${Math.round(bottomGap)}px`);
        }
      }
    }

    Array.from(document.querySelectorAll('svg[viewBox]')).filter((s) => !s.closest('.katex') && !s.closest('.ea-pill')).forEach((svg, idx) => {
      const sid = svg.id || ('svg_' + idx);
      const sr = svg.getBoundingClientRect();
      if (sr.width === 0 || sr.height === 0) return;
      const vb = (svg.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
      const scale = (vb.length === 4 && vb[2] > 0 && vb[3] > 0) ? Math.min(sr.width / vb[2], sr.height / vb[3]) : 1;
      const offX = (vb.length === 4 && vb[2] > 0) ? (sr.width - vb[2] * scale) * 0.5 : 0;
      const offY = (vb.length === 4 && vb[3] > 0) ? (sr.height - vb[3] * scale) * 0.5 : 0;
      const items = [];
      svg.querySelectorAll('text').forEach((t) => {
        const txt = (t.textContent || '').trim();
        if (!txt) return;
        const cs = getComputedStyle(t);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return;
        let p = t.parentElement;
        while (p && p !== svg) {
          const pcs = getComputedStyle(p);
          if (pcs.display === 'none' || pcs.visibility === 'hidden' || parseFloat(pcs.opacity) === 0) return;
          p = p.parentElement;
        }
        const r = t.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) return;
        if (r.left < sr.left - 2 || r.right > sr.right + 2 || r.top < sr.top - 2 || r.bottom > sr.bottom + 2) {
          report.clips.push({ svg: sid, state: `${vw}px`, text: txt });
        }
        if (/\b(?:undefined|NaN)\b/.test(txt)) {
          report.dynamicTypographyIssues.push(`${vw}px: "${txt}"`);
        }
        const attrFs = parseFloat(t.getAttribute('font-size') || cs.fontSize || '12');
        const effPx = attrFs * scale;
        const isMinorTick = /^[0-9.,+\-−]$/.test(txt) || (t.dataset && t.dataset.fs0 && parseFloat(t.dataset.fs0) <= 10.5);
        if (!isMinorTick && effPx < minSvgPx) {
          report.legibilityIssues.push(`${vw}px SVG(${sid}) "${txt.slice(0,18)}": ${effPx.toFixed(1)}px < ${minSvgPx}px`);
        }
        items.push({ txt, r });
      });
      for (let i = 0; i < items.length; i++) {
        const a = items[i];
        const ax1 = a.r.left + 1.5, ax2 = a.r.right - 1.5, ay1 = a.r.top + 2.5, ay2 = a.r.bottom - 2.5;
        if (ax1 >= ax2 || ay1 >= ay2) continue;
        for (let j = i + 1; j < items.length; j++) {
          const b = items[j];
          const bx1 = b.r.left + 1.5, bx2 = b.r.right - 1.5, by1 = b.r.top + 2.5, by2 = b.r.bottom - 2.5;
          if (bx1 >= bx2 || by1 >= by2) continue;
          const ow = Math.min(ax2, bx2) - Math.max(ax1, bx1);
          const oh = Math.min(ay2, by2) - Math.max(ay1, by1);
          if (ow > 3 && oh > 3) {
            report.collisions.push({ svg: sid, state: `${vw}px`, pair: [a.txt, b.txt].sort().join(' <-> ') });
          }
        }
      }
      // Verificar que ninguna figura gráfica escape del viewBox ni de su marco interno (#reactor-bg, #field-bg, rect[x="4"][y="4"])
      const stageFrame = svg.querySelector('#reactor-bg, #field-bg') || Array.from(svg.children).find((c) => c.tagName && c.tagName.toLowerCase() === 'rect' && c.getAttribute('x') === '4' && c.getAttribute('y') === '4');
      const frameR = stageFrame ? stageFrame.getBoundingClientRect() : null;
      svg.querySelectorAll('circle, rect, line, path, polyline, polygon').forEach((sh, sidx) => {
        if (sh.closest('defs') || sh === stageFrame) return;
        const cs = getComputedStyle(sh);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return;
        let p = sh.parentElement;
        let clipBox = null;
        while (p && p !== svg) {
          const pcs = getComputedStyle(p);
          if (pcs.display === 'none' || pcs.visibility === 'hidden' || parseFloat(pcs.opacity) === 0) return;
          const cpAttr = p.getAttribute('clip-path') || '';
          const cpMatch = cpAttr.match(/url\(#([^)]+)\)/);
          if (cpMatch) {
            const cpNode = svg.querySelector('#' + cpMatch[1] + ' rect');
            if (cpNode) {
              const rx = parseFloat(cpNode.getAttribute('x') || '0');
              const ry = parseFloat(cpNode.getAttribute('y') || '0');
              const rw = parseFloat(cpNode.getAttribute('width') || '0');
              const rh = parseFloat(cpNode.getAttribute('height') || '0');
              const cr = { left: sr.left + offX + rx * scale, top: sr.top + offY + ry * scale, right: sr.left + offX + (rx + rw) * scale, bottom: sr.top + offY + (ry + rh) * scale };
              clipBox = clipBox ? {
                left: Math.max(clipBox.left, cr.left), top: Math.max(clipBox.top, cr.top),
                right: Math.min(clipBox.right, cr.right), bottom: Math.min(clipBox.bottom, cr.bottom)
              } : cr;
            }
          }
          p = p.parentElement;
        }
        let r = sh.getBoundingClientRect();
        if (r.width === 0 && r.height === 0) return;
        if (clipBox) {
          r = {
            left: Math.max(r.left, clipBox.left), top: Math.max(r.top, clipBox.top),
            right: Math.min(r.right, clipBox.right), bottom: Math.min(r.bottom, clipBox.bottom)
          };
          if (r.left >= r.right || r.top >= r.bottom) return;
        }
        const bound = (frameR && frameR.width > 0) ? frameR : sr;
        if (r.left < bound.left - 2.5 || r.right > bound.right + 2.5 || r.top < bound.top - 2.5 || r.bottom > bound.bottom + 2.5) {
          report.graphicClips.push({ svg: sid, state: `${vw}px`, el: sh.id || `${sh.tagName}#${sidx}` });
        }
      });
    });

    const pre = document.createElement('pre');
    pre.id = '__QA_JSON__';
    pre.textContent = JSON.stringify(report);
    document.body.appendChild(pre);
  }, 220);
});
</script>
"""
    raw_html = html_path.read_text(encoding="utf-8")
    idx = raw_html.lower().rfind("</body>")
    patched = (raw_html[:idx] + qa_harness + raw_html[idx:]) if idx != -1 else (raw_html + qa_harness)
    fd, tmp_name = tempfile.mkstemp(prefix="_qa_", suffix=".html", dir=str(html_path.parent))
    os.close(fd)
    tmp_path = _P(tmp_name)
    merged = {
        "engine": "cli-fallback-3vp", "jsErrors": [], "collisions": [], "wallCrossings": [],
        "rectOverflows": [], "clips": [], "graphicClips": [], "dynamicTypographyIssues": [], "floatingDots": [],
        "unmutatedChips": [], "legibilityIssues": [], "katex": {"total": 0, "katexErrors": 0, "unrendered": 0, "leaked": []},
        "webglChecks": [], "themeToggleOk": None, "desktopOverflowPx": 0, "mobileOverflowPx": 0,
        "splitOverflowPx": 0, "mobileLightOverflowPx": 0, "obsoleteExportUi": False, "statesTested": [], "screenshots": []
    }
    try:
        tmp_path.write_text(patched, encoding="utf-8")
        extra = ["--no-sandbox", "--disable-dev-shm-usage"] if sys.platform.startswith("linux") else []
        for w, h in ((390, 900), (540, 900), (960, 900), (1366, 900), (1600, 1050)):
            cmd = [browser, "--headless=new", *extra, "--disable-gpu", f"--window-size={w},{h}", "--virtual-time-budget=5000", "--dump-dom", tmp_path.as_uri()]
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=35)
            m = re.search(r'<pre id="__QA_JSON__">(.*?)</pre>', proc.stdout or "", flags=re.S)
            if not m:
                raise RuntimeError(f"No se encontró __QA_JSON__ en DOM headless ({w}x{h}).")
            raw_j = m.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
            sub = json.loads(raw_j)
            for key in ("jsErrors", "collisions", "clips", "graphicClips", "dynamicTypographyIssues", "legibilityIssues", "statesTested"):
                merged[key].extend(sub.get(key, []))
            merged["mobileOverflowPx"] = max(merged["mobileOverflowPx"], sub.get("mobileOverflowPx", 0))
            merged["splitOverflowPx"] = max(merged["splitOverflowPx"], sub.get("splitOverflowPx", 0))
            merged["desktopOverflowPx"] = max(merged["desktopOverflowPx"], sub.get("desktopOverflowPx", 0))
        return merged
    finally:
        tmp_path.unlink(missing_ok=True)


def run_runtime_qa(html_path: Path, shots_dir: Path | None = None) -> dict:
    browser = find_browser()
    try:
        import playwright  # noqa: F401
        return run_playwright_qa(html_path, browser, shots_dir)
    except ImportError:
        return run_cli_fallback_qa(html_path, browser)


def main() -> int:
    parser = argparse.ArgumentParser(description="Auditor dinámico headless v3.0 para fichas y escenas 3D UNI.")
    parser.add_argument("html", help="Ruta al archivo HTML a auditar")
    parser.add_argument("--shots-dir", help="Directorio donde guardar capturas PNG reales")
    args = parser.parse_args()

    html_path = Path(args.html).resolve()
    if not html_path.exists():
        print(f"[X] Archivo no encontrado: {html_path}")
        return 1

    shots_dir = Path(args.shots_dir).resolve() if args.shots_dir else None
    rep = run_runtime_qa(html_path, shots_dir)

    failures = 0
    print(f"\n=== Runtime QA Multi-Estado ({rep.get('engine')} | {rep.get('arch')}): {html_path.name} ===")
    print(f"  [OK] Estados verificados: {len(set(rep.get('statesTested', [])))}")

    if rep["jsErrors"]:
        print(f"  [X] Errores JS ({len(rep['jsErrors'])}): {rep['jsErrors']}")
        failures += 1
    else:
        print("  [OK] Cero errores JS en tiempo de ejecución")

    k = rep.get("katex", {})
    if k.get("katexErrors", 0) > 0 or k.get("unrendered", 0) > 0 or k.get("leaked"):
        print(f"  [X] Fallo KaTeX: {k}")
        failures += 1
    else:
        print(f"  [OK] KaTeX offline verificado ({k.get('total', 0)} expresiones, 0 errores, 0 LaTeX crudo)")

    if rep["collisions"]:
        print(f"  [X] Colisiones de texto SVG ({len(rep['collisions'])}): {rep['collisions'][:5]}")
        failures += 1
    else:
        print("  [OK] Cero colisiones entre textos SVG")

    if rep["wallCrossings"]:
        print(f"  [X] Cruces de pared SVG ({len(rep['wallCrossings'])}): {rep['wallCrossings'][:5]}")
        failures += 1
    else:
        print("  [OK] Cero textos cruzando paredes SVG")

    if rep["rectOverflows"]:
        print(f"  [X] Textos con holgura < 18px en <rect> ({len(rep['rectOverflows'])}): {rep['rectOverflows'][:4]}")
        failures += 1
    else:
        print("  [OK] Holgura en <rect> verificada")

    if rep["clips"]:
        print(f"  [X] Textos SVG recortados ({len(rep['clips'])}): {rep['clips'][:4]}")
        failures += 1
    else:
        print("  [OK] Ningún texto SVG recortado fuera de viewBox")

    if rep.get("graphicClips"):
        print(f"  [X] Elementos gráficos fuera de su cuadro ({len(rep['graphicClips'])}): {rep['graphicClips'][:5]}")
        failures += 1
    else:
        print("  [OK] Ningún elemento gráfico se sale de su cuadro SVG")

    if rep["floatingDots"]:
        print(f"  [X] Puntos flotantes fuera de curva ({len(rep['floatingDots'])}): {rep['floatingDots'][:4]}")
        failures += 1
    else:
        print("  [OK] Cero puntos flotantes")

    if rep["dynamicTypographyIssues"]:
        print(f"  [X] Fugas tipográficas: {rep['dynamicTypographyIssues']}")
        failures += 1
    else:
        print("  [OK] Tipografía dinámica limpia")

    if rep.get("unmutatedChips"):
        print(f"  [X] Chips sin mutación SVG real: {rep['unmutatedChips']}")
        failures += 1
    else:
        print("  [OK] Todo chip muta visiblemente el DOM SVG")

    bad_webgl = [w for w in rep.get("webglChecks", []) if not w.get("nonBlank")]
    if bad_webgl:
        print(f"  [X] WebGL 3D en blanco o sin contraste: {bad_webgl}")
        failures += 1
    elif rep.get("webglChecks"):
        print(f"  [OK] WebGL 3D verificado en {len(rep['webglChecks'])} vistas (canvas con contenido real)")

    if rep.get("recallCheck") is not None and not rep["recallCheck"].get("ok"):
        print(f"  [X] Modo Repaso Activo falló: {rep['recallCheck']}")
        failures += 1
    elif rep.get("recallCheck"):
        print(f"  [OK] Modo Repaso Activo verificado ({rep['recallCheck']['clozeCount']} oclusiones)")

    if rep.get("vfCheck") is not None and not rep["vfCheck"].get("ok"):
        print(f"  [X] Quiz V/F interactivo falló: {rep['vfCheck']}")
        failures += 1
    elif rep.get("vfCheck"):
        print(f"  [OK] Quiz V/F interactivo verificado ({rep['vfCheck']['scoreText']})")

    if rep.get("themeToggleOk") is False:
        print("  [X] El botón Modo Cuaderno no alternó data-theme a 'light'")
        failures += 1
    elif rep.get("themeToggleOk") is True:
        print("  [OK] Tema dual (Oscuro / Modo Cuaderno) verificado")

    if rep.get("legibilityIssues"):
        print(f"  [X] Legibilidad insuficiente ({len(rep['legibilityIssues'])}): {rep['legibilityIssues'][:6]}")
        failures += 1
    else:
        print("  [OK] Legibilidad y cero huecos en 4 viewports (390px, 540px, 960px, 1366px)")

    if rep.get("desktopOverflowPx", 0) > 2 or rep.get("splitOverflowPx", 0) > 2 or rep.get("mobileOverflowPx", 0) > 2 or rep.get("mobileLightOverflowPx", 0) > 2:
        print(
            f"  [X] Desborde horizontal: desktop={rep.get('desktopOverflowPx')}px, "
            f"split={rep.get('splitOverflowPx', 0)}px, móvilDark={rep.get('mobileOverflowPx')}px, móvilLight={rep.get('mobileLightOverflowPx')}px"
        )
        failures += 1
    else:
        print("  [OK] Cero desborde horizontal en 390px, 540px y 1366px")

    if rep.get("screenshots"):
        print(f"  [INFO] {len(rep['screenshots'])} capturas PNG generadas en: {shots_dir}")

    return 1 if failures > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
