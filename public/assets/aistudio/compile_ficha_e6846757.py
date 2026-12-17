#!/usr/bin/env python3
"""
compile_ficha.py — Compilador Fase 2 (Esquema JSON v3.0 Verificado -> HTML5 Autocontenido v3.0).
Genera fichas unificadas con KaTeX offline embebido, layout editorial adaptativo,
componentes SVG deterministas, escenas 3D Three.js (lazy + fullscreen) y Modo Repaso Activo.

Uso:
    python3 -m scripts.ficha_v3.compile_ficha apuntes/schemas/<nombre>.json
"""
from __future__ import annotations

import argparse
import html
import importlib
import json
import re
import sys
from pathlib import Path
from typing import Any

from .fisica_s14_diagrams import FIGURE_RENDERERS as FISICA_S14_FIGURES
from .schema_validator import validate_schema
from .svg_components import SVG_PLOT_2D_JS, svg_math_tspans

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
KATEX_DIR = ROOT_DIR / "apuntes" / "vendor" / "katex"

ALL_FIGURES: dict[str, Any] = {}
ALL_FIGURES.update(FISICA_S14_FIGURES)


def _load_diagram_module(module_name: str) -> tuple[dict[str, Any], dict[str, str]]:
    mod = (
        importlib.import_module(f".{module_name}", package=__package__)
        if __package__
        else importlib.import_module(f"scripts.ficha_v3.{module_name}")
    )
    return (
        dict(getattr(mod, "FIGURE_RENDERERS", {})),
        dict(getattr(mod, "CONTROLLERS_JS", {})),
    )

_MATH_DISPLAY_RE = re.compile(r"\$\$(.+?)\$\$", flags=re.S)
_MATH_INLINE_RE = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$", flags=re.S)
_CLOZE_RE = re.compile(r"\{\{(.+?)\}\}", flags=re.S)


def md_to_html(text: str) -> str:
    """
    Convierte texto Markdown ligero + LaTeX ($...$, $$...$$) + oclusiones {{...}}
    en HTML seguro sin signos '$' crudos en el DOM visible.
    """
    if not text:
        return ""
    tokens: list[str] = []

    def _store_display(m: re.Match[str]) -> str:
        tex = m.group(1).strip()
        idx = len(tokens)
        tokens.append(f'<div class="k-math-display" data-tex="{html.escape(tex, quote=True)}"></div>')
        return f"@@MTOK{idx}@@"

    def _store_inline(m: re.Match[str]) -> str:
        tex = m.group(1).strip()
        idx = len(tokens)
        tokens.append(f'<span class="k-math" data-tex="{html.escape(tex, quote=True)}"></span>')
        return f"@@MTOK{idx}@@"

    work = _MATH_DISPLAY_RE.sub(_store_display, str(text))
    work = _MATH_INLINE_RE.sub(_store_inline, work)
    work = work.replace(r"\$", "&#36;")

    # Escapar HTML restante
    work = html.escape(work, quote=False)

    # Cloze {{...}} antes de restaurar tokens matemáticos (permite {{$formula$}})
    work = _CLOZE_RE.sub(
        lambda m: f'<span class="cloze" tabindex="0" title="Toca para revelar">{m.group(1)}</span>',
        work,
    )
    # Negrita, cursiva y código inline
    work = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", work)
    work = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", work)
    work = re.sub(r"`([^`]+?)`", r"<code>\1</code>", work)
    work = work.replace("\n", "<br>")

    # Restaurar math tokens
    for idx, tok in enumerate(tokens):
        work = work.replace(f"@@MTOK{idx}@@", tok)
    return work


def _render_block(blk: dict[str, Any], figures_map: dict[str, Any] | None = None) -> str:
    btype = blk["type"]
    title = html.escape(blk.get("title", ""))
    ess_attr = ' data-essential="false"' if blk.get("essential") is False else ""

    if btype == "definition":
        sym_html = (
            f'<span class="k-math" data-tex="{html.escape(blk["symbol"], quote=True)}"></span>'
            if blk.get("symbol")
            else ""
        )
        body = f'<p>{md_to_html(blk["body_md"])}</p>' if blk.get("body_md") else ""
        items = ""
        if blk.get("items_md"):
            lis = "".join(f"<li>{md_to_html(it)}</li>" for it in blk["items_md"])
            items = f'<ul class="prop-list">{lis}</ul>'
        ftex = ""
        if blk.get("formula_tex"):
            cls = "eq-box cloze-block" if blk.get("cloze_tex") else "eq-box"
            ftex = f'<div class="{cls}" tabindex="0"><div class="k-math-display" data-tex="{html.escape(blk["formula_tex"], quote=True)}"></div></div>'
        return (
            f'<div class="sem-card sem-def"{ess_attr}>'
            f'<div class="sem-head"><span class="sem-badge badge-def">Definición</span><h3>{md_to_html(blk.get("title", ""))}</h3>{sym_html}</div>'
            f'{body}{items}{ftex}</div>'
        )

    if btype == "theorem":
        hyp = ""
        if blk.get("hypotheses"):
            hlis = "".join(f"<li>{md_to_html(h)}</li>" for h in blk["hypotheses"])
            hyp = f'<ul class="prop-list">{hlis}</ul>'
        body = f'<p>{md_to_html(blk["body_md"])}</p>'
        ftex = ""
        if blk.get("formula_tex"):
            cls = "eq-box cloze-block" if blk.get("cloze_tex") else "eq-box"
            ftex = f'<div class="{cls}" tabindex="0"><div class="k-math-display" data-tex="{html.escape(blk["formula_tex"], quote=True)}"></div></div>'
        return (
            f'<div class="sem-card sem-thm"{ess_attr}>'
            f'<div class="sem-head"><span class="sem-badge badge-thm">Ley / Principio</span><h3>{md_to_html(blk.get("title", ""))}</h3></div>'
            f'{body}{hyp}{ftex}</div>'
        )

    if btype == "formula":
        cls = "eq-box cloze-block" if blk.get("cloze_tex") else "eq-box"
        eq = f'<div class="{cls}" tabindex="0"><div class="k-math-display" data-tex="{html.escape(blk["tex"], quote=True)}"></div></div>'
        vars_html = ""
        if blk.get("variables"):
            vlis = "".join(
                f'<li><span class="k-math" data-tex="{html.escape(v["sym"], quote=True)}"></span>: {md_to_html(v["desc_md"])}</li>'
                for v in blk["variables"]
            )
            vars_html = f'<ul class="prop-list">{vlis}</ul>'
        note = f'<p class="sem-note">{md_to_html(blk["note_md"])}</p>' if blk.get("note_md") else ""
        return (
            f'<div class="sem-card sem-formula"{ess_attr}>'
            f'<div class="sem-head"><span class="sem-badge badge-formula">Fórmula</span><h3>{md_to_html(blk.get("title", ""))}</h3></div>'
            f'{eq}{vars_html}{note}</div>'
        )

    if btype == "concept":
        body = f'<p>{md_to_html(blk["body_md"])}</p>' if blk.get("body_md") else ""
        items = ""
        if blk.get("items_md"):
            lis = []
            for it in blk["items_md"]:
                if isinstance(it, dict):
                    lbl = md_to_html(it.get("label", ""))
                    txt = md_to_html(it.get("text_md", ""))
                    lis.append(f"<li><strong>{lbl}:</strong> {txt}</li>")
                else:
                    lis.append(f"<li>{md_to_html(str(it))}</li>")
            items = f'<ul class="prop-list">{"".join(lis)}</ul>'
        return (
            f'<div class="sem-card sem-concept"{ess_attr}>'
            f'<div class="sem-head"><span class="sem-badge badge-concept">Concepto</span><h3>{md_to_html(blk.get("title", ""))}</h3></div>'
            f'{body}{items}</div>'
        )

    if btype == "example":
        body = f'<p>{md_to_html(blk["body_md"])}</p>' if blk.get("body_md") else ""
        steps = ""
        if blk.get("steps_md"):
            slis = "".join(f"<li>{md_to_html(s)}</li>" for s in blk["steps_md"])
            steps = f'<ol class="step-list">{slis}</ol>'
        tex_html = (
            f'<div class="eq-box"><div class="k-math-display" data-tex="{html.escape(blk["tex"], quote=True)}"></div></div>'
            if blk.get("tex")
            else ""
        )
        return (
            f'<details class="example-box"{ess_attr}>'
            f'<summary><span class="sem-badge badge-ex">Ejemplo</span><span class="proof-title">{md_to_html(blk.get("title", ""))}</span></summary>'
            f'<div class="proof-inner">{body}{steps}{tex_html}</div></details>'
        )

    if btype == "proof":
        body = f'<p>{md_to_html(blk["body_md"])}</p>' if blk.get("body_md") else ""
        steps = ""
        if blk.get("steps_md"):
            slis = "".join(f"<li>{md_to_html(s)}</li>" for s in blk["steps_md"])
            steps = f'<ol class="step-list">{slis}</ol>'
        conc = (
            f'<div class="eq-box"><div class="k-math-display" data-tex="{html.escape(blk["conclusion_tex"], quote=True)}"></div></div>'
            if blk.get("conclusion_tex")
            else ""
        )
        return (
            f'<details class="proof-box"{ess_attr}>'
            f'<summary><span class="sem-badge badge-proof">Demostración</span><span class="proof-title">{md_to_html(blk.get("title", ""))}</span></summary>'
            f'<div class="proof-inner">{body}{steps}{conc}</div></details>'
        )

    if btype == "table":
        intro = f'<p class="tbl-intro">{md_to_html(blk["intro_md"])}</p>' if blk.get("intro_md") else ""
        ths = "".join(f"<th>{md_to_html(h)}</th>" for h in blk["headers"])
        trs = []
        for row in blk["rows"]:
            tds = "".join(f"<td>{md_to_html(cell)}</td>" for cell in row)
            trs.append(f"<tr>{tds}</tr>")
        return (
            f'<div class="sem-card sem-table"{ess_attr}>'
            f'<div class="sem-head"><span class="sem-badge badge-table">Síntesis</span><h3>{md_to_html(blk.get("title", ""))}</h3></div>'
            f'{intro}<div class="table-wrap"><table class="uni-table"><thead><tr>{ths}</tr></thead>'
            f'<tbody>{"".join(trs)}</tbody></table></div></div>'
        )

    if btype == "warning":
        body = f'<p>{md_to_html(blk["body_md"])}</p>' if blk.get("body_md") else ""
        items = ""
        if blk.get("items_md"):
            lis = "".join(f"<li>{md_to_html(it)}</li>" for it in blk["items_md"])
            items = f'<ul class="prop-list">{lis}</ul>'
        return (
            f'<div class="sem-card sem-warn"{ess_attr}>'
            f'<div class="sem-head"><span class="sem-badge badge-warn">Trampa UNI</span><h3>{md_to_html(blk.get("title", ""))}</h3></div>'
            f'{body}{items}</div>'
        )

    if btype == "scope_note":
        body = f'<p>{md_to_html(blk["body_md"])}</p>' if blk.get("body_md") else ""
        return (
            f'<div class="scope-note"{ess_attr}><strong>Nota de alcance ({title}):</strong> {body}</div>'
        )

    if btype == "svg_embed":
        fig_reg = figures_map or ALL_FIGURES
        fig_id = blk["figure_id"]
        if fig_id not in fig_reg:
            raise KeyError(f"Figura SVG no registrada: {fig_id}")
        svg_markup = fig_reg[fig_id]()
        cap = md_to_html(blk["caption_md"])
        ftitle = html.escape(blk.get("title", ""))
        title_el = f'<div class="fig-title">{ftitle}</div>' if ftitle else ""
        return (
            f'<figure class="fig-embed"{ess_attr}>{title_el}{svg_markup}'
            f'<figcaption class="fig-caption">{cap}</figcaption></figure>'
        )

    raise ValueError(f"Tipo de bloque no soportado: {btype}")


def _render_svg2d_card(
    card: dict[str, Any],
    figures_map: dict[str, Any] | None = None,
    mastery_sec_id: str | None = None,
) -> str:
    fig_reg = figures_map or ALL_FIGURES
    cid = html.escape(card["id"])
    title = html.escape(card["title"])
    subtitle = md_to_html(card["subtitle"])
    spec = card["spec"]
    fig_id = spec["figure_id"]
    if fig_id not in fig_reg:
        raise KeyError(f"Simulación SVG2D no registrada: {fig_id}")
    svg_html = fig_reg[fig_id]()

    chips = spec.get("chips", [])
    chip_btns = []
    for idx, ch in enumerate(chips):
        active_cls = " active" if idx == 0 else ""
        chip_btns.append(
            f'<button type="button" class="chip{active_cls}" data-card="{cid}" '
            f'data-chip-idx="{idx}">{md_to_html(ch["label"])}</button>'
        )

    sliders_html = ""
    if spec.get("sliders"):
        s_items = []
        for sld in spec["sliders"]:
            sid = html.escape(sld["id"])
            val = sld["value"]
            unit = html.escape(sld.get("unit", ""))
            sign_p = "+" if unit == "μC" and float(val) > 0 else ""
            s_items.append(
                f'<label class="slider-ctrl">'
                f'<span>{html.escape(sld["label"])}</span>'
                f'<input type="range" id="{sid}" min="{sld["min"]}" max="{sld["max"]}" '
                f'step="{sld["step"]}" value="{val}">'
                f'<span class="slider-val" id="{sid}_val">{sign_p}{val} {unit}</span>'
                f'</label>'
            )
        sliders_html = f'<div class="sliders-bar" id="{cid}_sliders">{"".join(s_items)}</div>'

    first_note = md_to_html(chips[0]["note_md"]) if chips else ""
    first_dot = chips[0].get("dot_color", "var(--c-curve-3)") if chips else "var(--c-curve-3)"
    head_right = (
        f'<div class="sec-head-right"><span class="sec-tag">Simulación 2D</span>'
        f'<button type="button" class="mastery-btn" data-sec="{html.escape(mastery_sec_id)}" data-state="none">○ Marcar estado</button></div>'
        if mastery_sec_id
        else '<span class="sec-tag">Simulación 2D</span>'
    )
    goal_html = f'<div class="lab-goal">{md_to_html(card["goal_md"])}</div>' if card.get("goal_md") else ""

    return (
        f'<section class="card" id="{cid}" data-card-kind="svg2d">'
        f'<div class="card-head"><div><h2>{title}</h2><div class="card-sub">{subtitle}</div></div>'
        f'{head_right}</div>'
        f'{goal_html}'
        f'<div class="svg-box">{svg_html}</div>'
        f'<div class="proc-bar"><span class="proc-label">Explorar:</span>{"".join(chip_btns)}</div>'
        f'{sliders_html}'
        f'<div class="note-strip"><span class="note-dot" id="{cid}_dot" style="background:{first_dot};"></span>'
        f'<div class="note-txt" id="{cid}_note">{first_note}</div></div>'
        f'</section>'
    )


def _render_three3d_card(card: dict[str, Any], mastery_sec_id: str | None = None) -> str:
    cid = html.escape(card["id"])
    title = html.escape(card["title"])
    subtitle = md_to_html(card["subtitle"])
    head_right = (
        f'<div class="sec-head-right"><span class="sec-tag">Entorno 3D</span>'
        f'<button type="button" class="mastery-btn" data-sec="{html.escape(mastery_sec_id)}" data-state="none">○ Marcar estado</button></div>'
        if mastery_sec_id
        else '<span class="sec-tag">Entorno 3D</span>'
    )
    goal_html = f'<div class="lab-goal">{md_to_html(card["goal_md"])}</div>' if card.get("goal_md") else ""
    return (
        f'<section class="card card-3d" id="{cid}" data-card-kind="three3d">'
        f'<div class="card-head"><div><h2>{title}</h2><div class="card-sub">{subtitle}</div></div>'
        f'{head_right}</div>'
        f'{goal_html}'
        f'<div class="sim3d-host" id="{cid}_host"></div>'
        f'</section>'
    )


def _render_vf_section(vf_quiz: list[dict[str, Any]]) -> str:
    items_html = []
    for idx, q in enumerate(vf_quiz, 1):
        qid = html.escape(q["id"])
        ans = "true" if q["answer"] else "false"
        trap = html.escape(q["trap_tag"])
        stmt = md_to_html(q["statement_md"])
        expl = md_to_html(q["explanation_md"])
        items_html.append(
            f'<article class="vf-quiz-item" id="vf_{qid}" data-qid="{qid}" data-answer="{ans}" data-answered="0">'
            f'<div class="vf-top"><span class="vf-num">#{idx}</span>'
            f'<span class="vf-trap">{trap}</span></div>'
            f'<div class="vf-stmt">{stmt}</div>'
            f'<div class="vf-actions">'
            f'<button type="button" class="vf-btn" data-choice="true">Verdadero (V)</button>'
            f'<button type="button" class="vf-btn" data-choice="false">Falso (F)</button>'
            f'</div>'
            f'<div class="vf-expl" hidden>'
            f'<div class="vf-verdict"></div>'
            f'<div class="vf-expl-body">{expl}</div>'
            f'</div>'
            f'</article>'
        )

    total = len(vf_quiz)
    return (
        f'<section class="theory-section vf-section" id="sec-vf">'
        f'<div class="sec-head"><div><h2>Trampas de Examen y Autoevaluación V / F</h2>'
        f'<p class="sec-sub">Responde antes de desplegar la justificación formal.</p></div>'
        f'<span class="sec-tag">Modo Repaso Activo</span></div>'
        f'<div class="theory-body">'
        f'<div class="vf-toolbar">'
        f'<div class="vf-score" id="vfScoreBox">Puntaje V/F: <strong>0 / {total}</strong></div>'
        f'<div class="vf-toolbar-btns">'
        f'<button type="button" class="btn btn-sm" id="btnVfRevealAll">Mostrar explicaciones</button>'
        f'<button type="button" class="btn btn-sm" id="btnVfReset">Reiniciar Quiz</button>'
        f'</div></div>'
        f'<div class="vf-list">{"".join(items_html)}</div>'
        f'</div></section>'
    )


CSS_V3 = r"""
:root {
  --bg-page: #060b16;
  --bg-card: #0c1424;
  --bg-header: #101b30;
  --bg-plot: #0c1424;
  --bg-pill: #15223b;
  --border: #1e2d47;
  --border-soft: rgba(148, 163, 184, 0.22);
  --text-main: #f1f5f9;
  --text-sub: #cbd5e1;
  --text-muted: #94a3b8;
  --axis: #cbd5e1;
  --guide: rgba(148, 163, 184, 0.36);
  --grid: rgba(148, 163, 184, 0.14);
  --c-curve-1: #fb7185;
  --c-curve-2: #10b981;
  --c-curve-3: #38bdf8;
  --c-curve-4: #c084fc;
  --c-proc: #facc15;
  --fill-forbid: rgba(251, 113, 133, 0.14);
  --fill-ok: rgba(16, 185, 129, 0.14);
  --fill-info: rgba(56, 189, 248, 0.13);
  --fill-warn: rgba(250, 204, 21, 0.15);
  --fill-purple: rgba(192, 132, 252, 0.14);
  --node-stroke: #0c1424;
  --btn-bg: #16243d;
  --btn-hover: #203354;
  --btn-active-bg: rgba(250, 204, 21, 0.16);
  --btn-active-border: #facc15;
  --row-alt: rgba(148, 163, 184, 0.06);
  --card-shadow: 0 6px 24px rgba(0, 0, 0, 0.28);
  --font-sans: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}
[data-theme="light"] {
  --bg-page: #f1f5f9;
  --bg-card: #ffffff;
  --bg-header: #f8fafc;
  --bg-plot: #ffffff;
  --bg-pill: #e2e8f0;
  --border: #cbd5e1;
  --border-soft: #e2e8f0;
  --text-main: #0f172a;
  --text-sub: #334155;
  --text-muted: #475569;
  --axis: #1e293b;
  --guide: rgba(71, 85, 105, 0.42);
  --grid: rgba(71, 85, 105, 0.15);
  --c-curve-1: #e11d48;
  --c-curve-2: #059669;
  --c-curve-3: #0284c7;
  --c-curve-4: #9333ea;
  --c-proc: #b45309;
  --fill-forbid: rgba(225, 29, 72, 0.09);
  --fill-ok: rgba(5, 150, 105, 0.10);
  --fill-info: rgba(2, 132, 199, 0.09);
  --fill-warn: rgba(180, 83, 9, 0.11);
  --fill-purple: rgba(147, 51, 234, 0.10);
  --node-stroke: #ffffff;
  --btn-bg: #ffffff;
  --btn-hover: #e2e8f0;
  --btn-active-bg: rgba(180, 83, 9, 0.12);
  --btn-active-border: #b45309;
  --row-alt: #f8fafc;
  --card-shadow: 0 4px 18px rgba(15, 23, 42, 0.07);
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
html { scroll-behavior: smooth; }
body {
  background: var(--bg-page);
  color: var(--text-main);
  font-family: var(--font-sans);
  line-height: 1.66;
  -webkit-font-smoothing: antialiased;
}
.shell {
  width: 100%;
  max-width: 1120px;
  margin: 0 auto;
  padding: 18px 16px 48px;
  display: grid;
  grid-template-columns: 256px minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}
.toc-sidebar {
  position: sticky;
  top: 16px;
  max-height: calc(100vh - 32px);
  overflow-y: auto;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 14px;
  box-shadow: var(--card-shadow);
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.toc-brand { font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--c-curve-3); }
.toc-title { font-size: 0.94rem; font-weight: 800; line-height: 1.3; color: var(--text-main); }
.progress-box { background: var(--bg-header); border: 1px solid var(--border-soft); border-radius: 10px; padding: 9px 10px; display: flex; flex-direction: column; gap: 6px; font-size: 0.75rem; font-weight: 700; }
.progress-track { width: 100%; height: 7px; border-radius: 99px; background: var(--bg-pill); overflow: hidden; }
.progress-fill { height: 100%; width: 0%; background: linear-gradient(90deg, var(--c-curve-3), var(--c-curve-2)); transition: width 0.25s ease; }
.toc-list { list-style: none; display: flex; flex-direction: column; gap: 4px; }
.toc-link {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 6px 8px;
  border-radius: 8px;
  text-decoration: none;
  font-size: 0.77rem;
  font-weight: 600;
  color: var(--text-sub);
  border: 1px solid transparent;
  transition: all 0.15s ease;
}
.toc-link:hover { background: var(--bg-header); color: var(--text-main); }
.toc-link.active { background: var(--fill-info); border-color: var(--c-curve-3); color: var(--text-main); font-weight: 800; }
.toc-link.toc-sim { padding-left: 18px; font-size: 0.72rem; color: var(--text-muted); }
.toc-dot { width: 14px; text-align: center; font-weight: 800; font-size: 0.78rem; color: var(--text-muted); flex-shrink: 0; }
.toc-link[data-state="done"] .toc-dot { color: var(--c-curve-2); }
.toc-link[data-state="review"] .toc-dot { color: var(--c-proc); }

.main-col { min-width: 0; display: flex; flex-direction: column; gap: 18px; }
@media (max-width: 1023px) {
  .shell { grid-template-columns: minmax(0, 1fr); max-width: 760px; padding: 10px 8px 34px; gap: 14px; }
  .toc-sidebar { display: none; }
}

.top-bar {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 15px 17px;
  box-shadow: var(--card-shadow);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.top-kicker { font-family: var(--font-mono); font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--c-curve-3); }
.top-bar h1 { font-size: clamp(1.12rem, 3.4vw, 1.45rem); font-weight: 800; letter-spacing: -0.02em; line-height: 1.24; }
.top-sub { font-size: 0.82rem; color: var(--text-sub); }
.actions { display: flex; gap: 8px; flex-wrap: wrap; }
.btn {
  font-family: var(--font-sans);
  font-size: 0.80rem;
  font-weight: 700;
  padding: 8px 12px;
  min-height: 36px;
  border-radius: 9px;
  border: 1px solid var(--border);
  background: var(--btn-bg);
  color: var(--text-main);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: border-color 0.15s ease;
  user-select: none;
}
.btn:hover { background: var(--btn-hover); border-color: var(--c-curve-3); }
.btn-sm { font-size: 0.74rem; padding: 5px 10px; min-height: 30px; }
.btn-recall-on { background: var(--btn-active-bg); border-color: var(--btn-active-border); color: var(--c-proc); }
.btn-essential-on { border-color: var(--c-curve-3); background: var(--fill-info); color: var(--c-curve-3); }
.quick-nav { display: flex; gap: 6px; overflow-x: auto; padding: 2px 0; scrollbar-width: none; }
.quick-nav::-webkit-scrollbar { display: none; }
.nav-pill {
  font-size: 0.73rem;
  font-weight: 700;
  padding: 5px 10px;
  border-radius: 999px;
  border: 1px solid var(--border-soft);
  background: var(--bg-header);
  color: var(--text-sub);
  text-decoration: none;
  white-space: nowrap;
}
.nav-pill:hover { border-color: var(--c-curve-3); color: var(--text-main); }
.toast { display: none; font-family: var(--font-mono); font-size: 0.75rem; font-weight: 600; padding: 7px 10px; border-radius: 8px; background: var(--bg-pill); border: 1px solid var(--border-soft); }
.toast.show { display: block; }

.legend-bar {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 9px 13px;
  box-shadow: var(--card-shadow);
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px 14px;
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--text-sub);
}
.leg-item { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
.leg-stroke { width: 16px; height: 3.5px; border-radius: 99px; background: currentColor; }

.theory-section, .card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 14px;
  box-shadow: var(--card-shadow);
  overflow: hidden;
  scroll-margin-top: 12px;
}
.sec-head, .card-head {
  background: var(--bg-header);
  border-bottom: 1px solid var(--border-soft);
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.sec-head h2 { font-size: clamp(0.98rem, 2.8vw, 1.15rem); font-weight: 800; line-height: 1.28; }
.sec-sub { font-size: 0.76rem; color: var(--text-muted); margin-top: 2px; }
.sec-head-right { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
.sec-tag {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 3px 9px;
  border-radius: 999px;
  background: var(--bg-pill);
  border: 1px solid var(--border-soft);
  color: var(--c-curve-3);
  white-space: nowrap;
}
.mastery-btn {
  appearance: none;
  font-size: 0.72rem;
  font-weight: 700;
  padding: 4px 9px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text-sub);
  cursor: pointer;
  white-space: nowrap;
}
.mastery-btn[data-state="done"] { background: var(--fill-ok); border-color: var(--c-curve-2); color: var(--c-curve-2); }
.mastery-btn[data-state="review"] { background: var(--fill-warn); border-color: var(--c-proc); color: var(--c-proc); }

.theory-body { padding: 14px 16px; display: flex; flex-direction: column; gap: 11px; font-size: 0.92rem; }
@media (max-width: 640px) { .theory-body { padding: 12px 11px; gap: 9px; font-size: 0.90rem; } }

/* Bloques semánticos */
.sem-card {
  background: var(--bg-header);
  border: 1px solid var(--border-soft);
  border-left: 3.5px solid var(--c-curve-3);
  border-radius: 11px;
  padding: 10px 13px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.sem-def { border-left-color: var(--c-curve-3); }
.sem-thm { border-left-color: var(--c-curve-4); }
.sem-formula { border-left-color: var(--c-proc); }
.sem-concept { border-left-color: var(--c-curve-3); }
.sem-ex { border-left-color: var(--c-curve-2); background: var(--fill-ok); }
.sem-warn { border-left-color: var(--c-curve-1); background: var(--fill-forbid); }
.sem-table { border-left-color: var(--c-curve-3); }

.sem-head { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.sem-head h3 { font-size: 0.93rem; font-weight: 800; color: var(--text-main); flex: 1 1 auto; }
.sem-badge {
  font-family: var(--font-mono);
  font-size: 0.65rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 2px 7px;
  border-radius: 6px;
  border: 1px solid transparent;
}
.badge-def { background: var(--fill-info); color: var(--c-curve-3); border-color: rgba(56, 189, 248, 0.30); }
.badge-thm { background: var(--fill-purple); color: var(--c-curve-4); border-color: rgba(192, 132, 252, 0.32); }
.badge-formula { background: var(--fill-warn); color: var(--c-proc); border-color: rgba(250, 204, 21, 0.32); }
.badge-concept { background: var(--bg-pill); color: var(--text-sub); border-color: var(--border); }
.badge-ex { background: var(--fill-ok); color: var(--c-curve-2); border-color: rgba(16, 185, 129, 0.35); }
.badge-warn { background: var(--fill-forbid); color: var(--c-curve-1); border-color: rgba(251, 113, 133, 0.35); }
.badge-proof { background: var(--fill-ok); color: var(--c-curve-2); border-color: rgba(16, 185, 129, 0.35); }
.badge-table { background: var(--fill-info); color: var(--c-curve-3); border-color: rgba(56, 189, 248, 0.30); }

.prop-list, .step-list { padding-left: 18px; display: flex; flex-direction: column; gap: 6px; color: var(--text-sub); font-size: 0.89rem; }
.prop-list li strong, .step-list li strong { color: var(--text-main); }
.sem-note { font-size: 0.85rem; color: var(--text-sub); }
.eq-box {
  background: var(--bg-card);
  border: 1px solid var(--border-soft);
  border-left: 3px solid var(--c-proc);
  border-radius: 9px;
  padding: 10px 12px;
  overflow-x: auto;
  text-align: center;
}
.k-math-display { overflow-x: auto; padding: 2px 0; }
.k-math-display .katex-display { margin: 0.25em 0; }

.proof-box, .example-box {
  background: var(--bg-header);
  border: 1px solid var(--border-soft);
  border-left: 3.5px solid var(--c-curve-2);
  border-radius: 10px;
  overflow: hidden;
}
.example-box { background: var(--fill-ok); }
.proof-box summary, .example-box summary {
  list-style: none;
  cursor: pointer;
  padding: 9px 13px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 800;
  font-size: 0.87rem;
  user-select: none;
}
.proof-box summary::-webkit-details-marker,
.example-box summary::-webkit-details-marker { display: none; }
.proof-box summary::after,
.example-box summary::after { content: "▸"; margin-left: auto; color: var(--text-muted); transition: transform 0.15s ease; }
.proof-box[open] summary::after,
.example-box[open] summary::after { transform: rotate(90deg); }
.proof-inner { padding: 0 13px 11px; display: flex; flex-direction: column; gap: 7px; font-size: 0.87rem; color: var(--text-sub); }

/* Vista Esencial (oculta ejemplos, demos, notas de alcance y bloques opcionales sin borrar datos) */
[data-view="essential"] .example-box,
[data-view="essential"] .proof-box,
[data-view="essential"] .scope-note,
[data-view="essential"] .sem-note,
[data-view="essential"] [data-essential="false"] { display: none !important; }
[data-view="essential"] .theory-body { gap: 8px; }

.scope-note {
  background: var(--fill-info);
  border: 1px solid var(--border-soft);
  border-left: 3.5px solid var(--c-curve-3);
  border-radius: 9px;
  padding: 10px 13px;
  font-size: 0.84rem;
  color: var(--text-sub);
}
.scope-note strong { color: var(--text-main); }

.table-wrap { width: 100%; overflow-x: auto; border: 1px solid var(--border); border-radius: 9px; }
.uni-table { width: 100%; border-collapse: collapse; font-size: 0.80rem; text-align: left; }
.uni-table th { background: var(--bg-card); color: var(--text-main); padding: 8px 10px; font-weight: 800; border-bottom: 1px solid var(--border); }
.uni-table td { padding: 9px 10px; border-bottom: 1px solid var(--border-soft); color: var(--text-sub); vertical-align: top; }
.uni-table tr:nth-child(even) td { background: var(--row-alt); }
.tbl-intro { font-size: 0.85rem; color: var(--text-sub); }

/* Modo Repaso Activo (oclusión) */
.cloze, .cloze-block { transition: filter 0.18s ease, background 0.18s ease; border-radius: 6px; }
[data-recall="on"] .cloze:not(.revealed) {
  background: var(--bg-pill);
  color: transparent !important;
  border: 1px dashed var(--c-proc);
  padding: 0 6px;
  cursor: pointer;
  user-select: none;
}
[data-recall="on"] .cloze:not(.revealed) * { opacity: 0 !important; }
[data-recall="on"] .cloze.revealed { background: var(--fill-warn); padding: 0 4px; }
[data-recall="on"] .cloze-block:not(.revealed) { position: relative; cursor: pointer; }
[data-recall="on"] .cloze-block:not(.revealed) .k-math-display { filter: blur(7px); opacity: 0.16; pointer-events: none; }
[data-recall="on"] .cloze-block:not(.revealed)::after {
  content: "Toca para revelar fórmula";
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 800;
  color: var(--c-proc);
}

/* Figuras y Simulaciones 2D SVG */
.fig-embed {
  background: var(--bg-plot);
  border: 1px solid var(--border-soft);
  border-radius: 11px;
  padding: 10px 10px 7px;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.fig-title { font-size: 0.82rem; font-weight: 800; color: var(--text-main); margin-bottom: 4px; text-align: center; }
.fig-caption { font-family: var(--font-mono); font-size: 0.73rem; color: var(--text-sub); padding: 5px 8px 2px; text-align: center; }
.card-head h2 { font-size: clamp(0.94rem, 2.8vw, 1.06rem); font-weight: 800; }
.card-sub { font-family: var(--font-mono); font-size: 0.73rem; color: var(--text-sub); margin-top: 2px; }
.lab-goal {
  padding: 10px 16px;
  font-size: 0.87rem;
  line-height: 1.55;
  color: var(--text-sub);
  background: var(--bg-card);
  border-bottom: 1px solid var(--border-soft);
}
.lab-goal strong { color: var(--text-main); }
.svg-box { background: var(--bg-plot); padding: 6px 4px 2px; width: 100%; }
.phase-svg { display: block; width: 100%; max-width: 560px; margin: 0 auto; height: auto; touch-action: pan-y; }
.phase-svg text { font-family: var(--font-sans); paint-order: stroke; stroke: var(--bg-plot); stroke-width: 2.8px; stroke-linejoin: round; user-select: none; }
.svg-lbl { font-family: var(--font-sans); }
.lbl-badge { fill: var(--text-sub); font-family: var(--font-mono); font-size: 9px; font-weight: 700; }
.axis-line { stroke-linecap: round; }
.guide-line { stroke: var(--guide); stroke-linecap: round; }
.grid-line { stroke: var(--grid); }
.curve-line { stroke-linecap: round; stroke-linejoin: round; }
.arrow-line { stroke-linecap: round; stroke-linejoin: round; }
.arc-line { stroke-linecap: round; }
.cota-line { stroke-linecap: round; }
.iso-plane { stroke-linejoin: round; }
.pt { cursor: pointer; outline: none; }
.pt-hit { fill: transparent; }
.pt-dot { stroke: var(--node-stroke); stroke-width: 1.8; }
.pt-ring { opacity: 0; transition: opacity 0.18s ease; }
.pt:hover .pt-ring, .pt:focus .pt-ring, .pt.active .pt-ring { opacity: 0.92; }

.proc-bar { padding: 9px 12px; background: var(--bg-card); border-top: 1px solid var(--border-soft); display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.proc-label { font-size: 0.70rem; font-weight: 800; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.04em; margin-right: 3px; }
.chip {
  background: var(--btn-bg);
  color: var(--text-sub);
  border: 1px solid var(--border);
  border-radius: 7px;
  padding: 4px 9px;
  font-size: 0.73rem;
  font-weight: 700;
  cursor: pointer;
}
.chip:hover { color: var(--text-main); background: var(--btn-hover); border-color: var(--c-curve-3); }
.chip.active { color: var(--text-main); background: var(--btn-active-bg); border-color: var(--btn-active-border); }
.sliders-bar { padding: 8px 12px; background: var(--bg-header); border-top: 1px solid var(--border-soft); display: flex; flex-wrap: wrap; gap: 8px 14px; }
.slider-ctrl { display: flex; align-items: center; gap: 6px; font-size: 0.76rem; font-weight: 700; flex: 1 1 170px; }
.slider-ctrl input[type="range"] { flex: 1 1 85px; accent-color: var(--c-curve-3); cursor: pointer; }
.slider-val { font-family: var(--font-mono); font-size: 0.74rem; color: var(--c-curve-3); min-width: 56px; text-align: right; }
.note-strip { padding: 9px 12px; background: var(--bg-card); border-top: 1px solid var(--border-soft); display: flex; align-items: flex-start; gap: 8px; min-height: 44px; font-size: 0.79rem; line-height: 1.48; color: var(--text-sub); }
.note-dot { width: 8px; height: 8px; border-radius: 50%; margin-top: 6px; flex-shrink: 0; }
.note-txt strong { color: var(--text-main); }

/* Quiz V/F */
.vf-toolbar { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; background: var(--bg-header); border: 1px solid var(--border-soft); border-radius: 10px; padding: 9px 12px; }
.vf-score { font-family: var(--font-mono); font-size: 0.82rem; color: var(--text-main); }
.vf-toolbar-btns { display: flex; gap: 6px; flex-wrap: wrap; }
.vf-list { display: flex; flex-direction: column; gap: 11px; }
.vf-quiz-item { background: var(--bg-header); border: 1px solid var(--border-soft); border-radius: 11px; padding: 12px 14px; display: flex; flex-direction: column; gap: 9px; }
.vf-quiz-item.vf-correct { border-color: var(--c-curve-2); background: var(--fill-ok); }
.vf-quiz-item.vf-wrong { border-color: var(--c-curve-1); background: var(--fill-forbid); }
.vf-top { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.vf-num { font-family: var(--font-mono); font-size: 0.74rem; font-weight: 800; color: var(--c-curve-3); }
.vf-trap { font-family: var(--font-mono); font-size: 0.68rem; font-weight: 700; padding: 2px 7px; border-radius: 999px; background: var(--bg-pill); color: var(--text-sub); }
.vf-stmt { font-size: 0.90rem; font-weight: 600; color: var(--text-main); }
.vf-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.vf-btn {
  appearance: none;
  padding: 6px 13px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text-main);
  font-size: 0.78rem;
  font-weight: 700;
  cursor: pointer;
}
.vf-btn:hover { border-color: var(--c-curve-3); }
.vf-btn.selected { border-width: 2px; border-color: var(--c-proc); }
.vf-expl { border-top: 1px solid var(--border-soft); padding-top: 8px; font-size: 0.85rem; color: var(--text-sub); }
.vf-verdict { font-weight: 800; margin-bottom: 4px; color: var(--text-main); }
"""


def _build_runtime_js(
    meta: dict[str, Any],
    svg_cards_meta: list[dict[str, Any]],
    three_cards_meta: list[dict[str, Any]],
    has_svg_plot_2d: bool,
    custom_controllers_js: str = "",
) -> str:
    cfg_payload = {
        "storage_key": f"uni_v3_{meta['course_slug']}_s{int(meta['week']):02d}",
        "svg_cards": svg_cards_meta,
        "three_cards": three_cards_meta,
    }
    cfg_json = json.dumps(cfg_payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    svg_plot_js = SVG_PLOT_2D_JS if has_svg_plot_2d else ""

    return f"""
{svg_plot_js}
(() => {{
  'use strict';
  const CFG = {cfg_json};
  const root = document.documentElement;
  const btnTheme = document.getElementById('btnTheme');
  const btnRecall = document.getElementById('btnRecall');
  const btnEssential = document.getElementById('btnEssential');
  const btnExpandProofs = document.getElementById('btnExpandProofs');
  const toast = document.getElementById('toast');

  let toastTimer = null;
  function showToast(msg) {{
    if (!toast) return;
    if (toastTimer) clearTimeout(toastTimer);
    toast.textContent = msg;
    toast.classList.add('show');
    toastTimer = setTimeout(() => toast.classList.remove('show'), 3200);
  }}

  // 1. Renderizar KaTeX en toda la página y registrar errores en __KATEX_ERRORS__
  window.__KATEX_ERRORS__ = [];
  function renderMathIn(el) {{
    if (!window.katex) return;
    el.querySelectorAll('.k-math').forEach((sp) => {{
      if (sp.dataset.rendered === '1') return;
      const tex = sp.getAttribute('data-tex') || '';
      try {{
        window.katex.render(tex, sp, {{ displayMode: false, throwOnError: true, strict: 'ignore' }});
        sp.dataset.rendered = '1';
      }} catch (err) {{
        window.__KATEX_ERRORS__.push({{ tex, err: String(err) }});
        sp.textContent = tex;
      }}
    }});
    el.querySelectorAll('.k-math-display').forEach((dv) => {{
      if (dv.dataset.rendered === '1') return;
      const tex = dv.getAttribute('data-tex') || '';
      try {{
        window.katex.render(tex, dv, {{ displayMode: true, throwOnError: true, strict: 'ignore' }});
        dv.dataset.rendered = '1';
      }} catch (err) {{
        window.__KATEX_ERRORS__.push({{ tex, err: String(err) }});
        dv.textContent = tex;
      }}
    }});
  }}
  renderMathIn(document);

  // 2. Tema Dual (Modo Oscuro / Modo Cuaderno)
  function toggleTheme() {{
    const toLight = root.getAttribute('data-theme') !== 'light';
    root.setAttribute('data-theme', toLight ? 'light' : 'dark');
    const txt = toLight ? '\\u{{1F319}} Modo Oscuro' : '☀️ Modo Cuaderno';
    if (btnTheme) btnTheme.textContent = txt;
    document.querySelectorAll('[data-action="toggle-theme"]').forEach((b) => {{ b.textContent = txt; }});
    showToast(toLight ? 'Modo Cuaderno claro activado.' : 'Modo Oscuro activado.');
  }}
  if (btnTheme) btnTheme.addEventListener('click', toggleTheme);
  document.querySelectorAll('[data-action="toggle-theme"]').forEach((b) => b.addEventListener('click', toggleTheme));

  // 3. Modo Repaso Activo (oclusión + plegado de ejemplos y demostraciones)
  function toggleRecall() {{
    const on = root.getAttribute('data-recall') !== 'on';
    root.setAttribute('data-recall', on ? 'on' : 'off');
    document.querySelectorAll('.cloze, .cloze-block').forEach((el) => el.classList.remove('revealed'));
    if (on) {{
      document.querySelectorAll('details.proof-box, details.example-box').forEach((d) => {{ d.open = false; }});
    }}
    const txt = on ? '🧠 Modo Repaso: ON' : '🧠 Modo Repaso: OFF';
    if (btnRecall) {{
      btnRecall.textContent = txt;
      btnRecall.classList.toggle('btn-recall-on', on);
    }}
    document.querySelectorAll('[data-action="toggle-recall"]').forEach((b) => {{
      b.textContent = txt;
      b.classList.toggle('btn-recall-on', on);
    }});
    showToast(on ? 'Modo Repaso Activo: toca las fórmulas ocultas para comprobar tu memoria.' : 'Modo Repaso desactivado.');
  }}
  if (btnRecall) btnRecall.addEventListener('click', toggleRecall);
  document.querySelectorAll('[data-action="toggle-recall"]').forEach((b) => b.addEventListener('click', toggleRecall));

  // 3b. Vista Esencial / Vista Completa
  function toggleEssential() {{
    const toEss = root.getAttribute('data-view') !== 'essential';
    root.setAttribute('data-view', toEss ? 'essential' : 'full');
    const txt = toEss ? '⚡ Vista Esencial: ON' : '⚡ Vista Esencial';
    if (btnEssential) {{
      btnEssential.textContent = txt;
      btnEssential.classList.toggle('btn-essential-on', toEss);
    }}
    document.querySelectorAll('[data-action="toggle-essential"]').forEach((b) => {{
      b.textContent = txt;
      b.classList.toggle('btn-essential-on', toEss);
    }});
    showToast(toEss ? 'Vista Esencial: solo definiciones, fórmulas, leyes y trampas V/F.' : 'Vista Completa restaurada (despliega ejemplos y demos cuando quieras).');
  }}
  if (btnEssential) btnEssential.addEventListener('click', toggleEssential);
  document.querySelectorAll('[data-action="toggle-essential"]').forEach((b) => b.addEventListener('click', toggleEssential));

  document.querySelectorAll('.cloze, .cloze-block').forEach((el) => {{
    const reveal = () => {{
      if (root.getAttribute('data-recall') === 'on') el.classList.toggle('revealed');
    }};
    el.addEventListener('click', reveal);
    el.addEventListener('keydown', (ev) => {{
      if (ev.key === 'Enter' || ev.key === ' ') {{ ev.preventDefault(); reveal(); }}
    }});
  }});

  document.querySelectorAll('details.proof-box, details.example-box').forEach((d) => {{
    d.addEventListener('toggle', () => {{
      if (d.open) renderMathIn(d);
    }});
  }});

  if (btnExpandProofs) {{
    let allOpen = false;
    btnExpandProofs.addEventListener('click', () => {{
      allOpen = !allOpen;
      document.querySelectorAll('details.proof-box, details.example-box').forEach((d) => {{
        d.open = allOpen;
        if (allOpen) renderMathIn(d);
      }});
      btnExpandProofs.textContent = allOpen ? 'Plegar ejemplos y demos' : 'Abrir ejemplos y demos';
    }});
  }}

  // 4. Progreso por sección en localStorage (Dominado / Repasar)
  function loadProgress() {{
    try {{ return JSON.parse(localStorage.getItem(CFG.storage_key) || '{{}}'); }} catch (_) {{ return {{}}; }}
  }}
  function saveProgress(st) {{
    try {{ localStorage.setItem(CFG.storage_key, JSON.stringify(st)); }} catch (_) {{}}
  }}
  const masteryState = loadProgress();
  const secButtons = Array.from(document.querySelectorAll('.mastery-btn'));

  function syncProgressUI() {{
    let doneCount = 0;
    secButtons.forEach((btn) => {{
      const sid = btn.getAttribute('data-sec');
      const st = masteryState[sid] || 'none';
      btn.setAttribute('data-state', st);
      btn.textContent = st === 'done' ? '✓ Dominado' : (st === 'review' ? '↻ Repasar' : '○ Marcar estado');
      if (st === 'done') doneCount++;
      const tocLink = document.querySelector(`.toc-link[data-sec-link="${{sid}}"]`);
      if (tocLink) {{
        tocLink.setAttribute('data-state', st);
        const dot = tocLink.querySelector('.toc-dot');
        if (dot) dot.textContent = st === 'done' ? '✓' : (st === 'review' ? '↻' : '○');
      }}
    }});
    const total = secButtons.length || 1;
    const pct = Math.round((doneCount / total) * 100);
    const lbl = document.getElementById('progText');
    const fill = document.getElementById('progFill');
    if (lbl) lbl.textContent = `Dominadas: ${{doneCount}} / ${{total}}`;
    if (fill) fill.style.width = `${{pct}}%`;
  }}

  secButtons.forEach((btn) => {{
    btn.addEventListener('click', () => {{
      const sid = btn.getAttribute('data-sec');
      const cur = masteryState[sid] || 'none';
      const nxt = cur === 'none' ? 'done' : (cur === 'done' ? 'review' : 'none');
      masteryState[sid] = nxt;
      saveProgress(masteryState);
      syncProgressUI();
    }});
  }});
  syncProgressUI();

  // 5. ScrollSpy para índice lateral
  const tocLinks = Array.from(document.querySelectorAll('.toc-link[href^="#"]'));
  if ('IntersectionObserver' in window && tocLinks.length > 0) {{
    const obs = new IntersectionObserver((entries) => {{
      entries.forEach((e) => {{
        if (e.isIntersecting) {{
          const id = e.target.id;
          tocLinks.forEach((a) => a.classList.toggle('active', a.getAttribute('href') === '#' + id));
        }}
      }});
    }}, {{ rootMargin: '-18% 0px -65% 0px' }});
    document.querySelectorAll('.theory-section, .card').forEach((s) => obs.observe(s));
  }}

  // 6. Puntos interactivos .pt en SVG
  document.querySelectorAll('.pt').forEach((pt) => {{
    const activate = () => {{
      const card = pt.closest('.card');
      if (!card) return;
      card.querySelectorAll('.pt.active').forEach((p) => p.classList.remove('active'));
      pt.classList.add('active');
      const noteEl = card.querySelector('.note-txt');
      if (noteEl) {{
        noteEl.textContent = '';
        const b = document.createElement('strong');
        b.textContent = 'Inspección: ';
        noteEl.appendChild(b);
        noteEl.appendChild(document.createTextNode(pt.getAttribute('data-title') || 'Punto notable'));
      }}
    }};
    pt.addEventListener('click', activate);
    pt.addEventListener('keydown', (ev) => {{
      if (ev.key === 'Enter' || ev.key === ' ') {{ ev.preventDefault(); activate(); }}
    }});
  }});

  // 7. Controladores de tarjetas SVG 2D + Sliders SvgPlot2D
  function updateCoulombSvg() {{
    const q1El = document.getElementById('sld_q1');
    const q2El = document.getElementById('sld_q2');
    const dEl = document.getElementById('sld_d');
    if (!q1El || !q2El || !dEl || !window.SvgPlot2D) return;
    const q1 = parseFloat(q1El.value);
    const q2 = parseFloat(q2El.value);
    const d = parseFloat(dEl.value);
    document.getElementById('sld_q1_val').textContent = `${{q1 > 0 ? '+' : ''}}${{q1}} μC`;
    document.getElementById('sld_q2_val').textContent = `${{q2 > 0 ? '+' : ''}}${{q2}} μC`;
    document.getElementById('sld_d_val').textContent = `${{d.toFixed(1)}} m`;

    const halfPx = (d / 4.5) * 110 + 20;
    const x1 = 220 - halfPx;
    const x2 = 220 + halfPx;
    const y = 150;

    SvgPlot2D.movePt(document.getElementById('coulQ1Grp'), x1, y);
    SvgPlot2D.movePt(document.getElementById('coulQ2Grp'), x2, y);
    const c1 = q1 >= 0 ? 'var(--c-curve-1)' : 'var(--c-curve-3)';
    const c2 = q2 >= 0 ? 'var(--c-curve-1)' : 'var(--c-curve-3)';
    document.getElementById('coulQ1Circ').setAttribute('fill', c1);
    document.getElementById('coulQ2Circ').setAttribute('fill', c2);
    document.getElementById('coulQ1Sign').textContent = q1 >= 0 ? '+' : '−';
    document.getElementById('coulQ2Sign').textContent = q2 >= 0 ? '+' : '−';
    document.getElementById('coulQ1Sign').setAttribute('x', x1.toFixed(2));
    document.getElementById('coulQ2Sign').setAttribute('x', x2.toFixed(2));

    const q1Lbl = document.getElementById('coulQ1Lbl');
    const q2Lbl = document.getElementById('coulQ2Lbl');
    q1Lbl.textContent = `Q₁ = ${{q1 > 0 ? '+' : ''}}${{q1}} μC`;
    q2Lbl.textContent = `Q₂ = ${{q2 > 0 ? '+' : ''}}${{q2}} μC`;
    q1Lbl.setAttribute('fill', c1);
    q2Lbl.setAttribute('fill', c2);
    SvgPlot2D.clampLabel(q1Lbl, x1, 122, 42, 188, 24, 270);
    SvgPlot2D.clampLabel(q2Lbl, x2, 122, 252, 398, 24, 270);

    // Cota
    document.getElementById('coulCotaL1').setAttribute('x1', x1.toFixed(2));
    document.getElementById('coulCotaL1').setAttribute('x2', x1.toFixed(2));
    document.getElementById('coulCotaL2').setAttribute('x1', x2.toFixed(2));
    document.getElementById('coulCotaL2').setAttribute('x2', x2.toFixed(2));
    document.getElementById('coulCotaBar').setAttribute('x1', x1.toFixed(2));
    document.getElementById('coulCotaBar').setAttribute('x2', x2.toFixed(2));
    document.getElementById('coulDistLbl').textContent = `d = ${{d.toFixed(1).replace('.', ',')}} m`;

    const F_mN = 9.0 * Math.abs(q1 * q2) / (d * d);
    const sameSign = (q1 * q2) >= 0;
    const fCol = sameSign ? 'var(--c-curve-1)' : 'var(--c-curve-2)';
    const fLen = Math.max(24, Math.min(84, 18 + Math.sqrt(F_mN) * 9.5));

    const f1Line = document.getElementById('coulF1Line');
    const f1Head = document.getElementById('coulF1Head');
    const f2Line = document.getElementById('coulF2Line');
    const f2Head = document.getElementById('coulF2Head');
    f1Line.setAttribute('stroke', fCol);
    f1Head.setAttribute('fill', fCol);
    f2Line.setAttribute('stroke', fCol);
    f2Head.setAttribute('fill', fCol);

    const dir1 = sameSign ? -1 : 1;
    const dir2 = sameSign ? 1 : -1;
    const f1End = Math.max(20, Math.min(208, x1 + dir1 * (16 + fLen)));
    const f2End = Math.max(232, Math.min(420, x2 + dir2 * (16 + fLen)));
    SvgPlot2D.updateArrow(f1Line, f1Head, x1 + dir1 * 16, y, f1End, y, 7.5);
    SvgPlot2D.updateArrow(f2Line, f2Head, x2 + dir2 * 16, y, f2End, y, 7.5);

    const f1Lbl = document.getElementById('coulF1Lbl');
    const f2Lbl = document.getElementById('coulF2Lbl');
    f1Lbl.setAttribute('fill', fCol);
    f2Lbl.setAttribute('fill', fCol);
    SvgPlot2D.clampLabel(f1Lbl, (x1 + f1End) * 0.5, 138, 24, 206, 24, 270);
    SvgPlot2D.clampLabel(f2Lbl, (x2 + f2End) * 0.5, 138, 234, 416, 24, 270);

    document.getElementById('coulModeTitle').textContent =
      `Interacción electrostática: ${{sameSign ? 'Repulsión (igual signo)' : 'Atracción (signos opuestos)'}}`;
    document.getElementById('coulReadout').textContent =
      `|F₁₂| = |F₂₁| = ${{F_mN.toFixed(2).replace('.', ',')}} mN • Acción y reacción`;
    const pill = document.getElementById('lblCoulombFormula');
    if (pill) {{
      pill.innerHTML = `|F<tspan dy="2" font-size="6.8">12</tspan><tspan dy="-2">| = K</tspan><tspan dy="2" font-size="6.8">E</tspan><tspan dy="-2"> |Q₁||Q₂|/d² = ${{F_mN.toFixed(2).replace('.', ',')}} mN</tspan>`;
    }}
  }}

  function updatePotencialSvg() {{
    const qEl = document.getElementById('sld_pot_q');
    if (!qEl || !window.SvgPlot2D) return;
    const q = parseFloat(qEl.value);
    document.getElementById('sld_pot_q_val').textContent = `${{q > 0 ? '+' : ''}}${{q}} μC`;
    const wt = SvgPlot2D.worldTransform(0.0, 5.0, -25.0, 25.0, 64.0, 34.0, 382.0, 246.0);
    const pts = [];
    for (let k = 0; k < 45; k++) {{
      const d = 0.72 + k * (4.28 / 44.0);
      const v = Math.max(-24.5, Math.min(24.5, (9.0 * q) / d));
      const [px, py] = wt.toPx(d, v);
      pts.push(`${{k === 0 ? 'M' : 'L'}} ${{px.toFixed(2)}} ${{py.toFixed(2)}}`);
    }}
    const curveEl = document.getElementById('potCurvePath');
    const col = q >= 0 ? 'var(--c-curve-1)' : 'var(--c-curve-3)';
    curveEl.setAttribute('d', pts.join(' '));
    curveEl.setAttribute('stroke', col);

    const vA = (9.0 * q) / 1.5;
    const vB = (9.0 * q) / 3.0;
    const [ax, ay] = wt.toPx(1.5, Math.max(-24.5, Math.min(24.5, vA)));
    const [bx, by] = wt.toPx(3.0, Math.max(-24.5, Math.min(24.5, vB)));
    SvgPlot2D.movePt(document.getElementById('potPtA'), ax, ay);
    SvgPlot2D.movePt(document.getElementById('potPtB'), bx, by);
    const info = document.getElementById('potCurveInfo');
    info.setAttribute('fill', col);
    info.textContent = `Q = ${{q >= 0 ? '+' : ''}}${{q}} μC: V(1,5m) = ${{vA >= 0 ? '+' : ''}}${{vA.toFixed(1).replace('.', ',')}} kV → V(3m) = ${{vB >= 0 ? '+' : ''}}${{vB.toFixed(1).replace('.', ',')}} kV`;
  }}

  const sldQ1 = document.getElementById('sld_q1');
  const sldQ2 = document.getElementById('sld_q2');
  const sldD = document.getElementById('sld_d');
  if (sldQ1 && sldQ2 && sldD) {{
    [sldQ1, sldQ2, sldD].forEach((el) => el.addEventListener('input', updateCoulombSvg));
    updateCoulombSvg();
  }}
  const sldPotQ = document.getElementById('sld_pot_q');
  if (sldPotQ) {{
    sldPotQ.addEventListener('input', updatePotencialSvg);
    updatePotencialSvg();
  }}

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {{}};
  {custom_controllers_js}

  CFG.svg_cards.forEach((cMeta) => {{
    const cardEl = document.getElementById(cMeta.id);
    if (!cardEl) return;
    const chips = cMeta.chips || [];
    const btns = Array.from(cardEl.querySelectorAll('.chip[data-card]'));
    btns.forEach((btn) => {{
      btn.addEventListener('click', () => {{
        const idx = parseInt(btn.getAttribute('data-chip-idx'), 10);
        const ch = chips[idx];
        if (!ch) return;
        cardEl.querySelectorAll('.pt.active').forEach((p) => p.classList.remove('active'));
        btns.forEach((b) => b.classList.toggle('active', b === btn));

        // Ocultar todos los grupos de esta tarjeta y mostrar el elegido
        const allGrps = new Set(chips.map((x) => x.target_group).filter(Boolean));
        allGrps.forEach((gid) => {{
          const g = document.getElementById(gid);
          if (g) g.style.display = (gid === ch.target_group) ? 'block' : 'none';
        }});

        // Aplicar presets si el chip mueve sliders
        const slidersWrap = document.getElementById(`${{cMeta.id}}_sliders`);
        if (slidersWrap && typeof ch.sliders_visible === 'boolean') {{
          slidersWrap.style.display = ch.sliders_visible ? 'flex' : 'none';
        }}
        if (ch.preset_values) {{
          Object.entries(ch.preset_values).forEach(([k, val]) => {{
            const inp = document.getElementById(k);
            if (inp) inp.value = String(val);
          }});
          if (cMeta.controller === 'coulomb') updateCoulombSvg();
          if (cMeta.controller === 'potencial') updatePotencialSvg();
          if (cMeta.controller && window.FICHA_CONTROLLERS && typeof window.FICHA_CONTROLLERS[cMeta.controller] === 'function') {{
            window.FICHA_CONTROLLERS[cMeta.controller]();
          }}
        }}

        if (cMeta.formula_id && ch.formula_svg) {{
          const pel = document.getElementById(cMeta.formula_id);
          if (pel) pel.innerHTML = ch.formula_svg;
        }}
        const dotEl = document.getElementById(`${{cMeta.id}}_dot`);
        const noteEl = document.getElementById(`${{cMeta.id}}_note`);
        if (dotEl && ch.dot_color) dotEl.style.background = ch.dot_color;
        if (noteEl && ch.note_html) {{
          noteEl.innerHTML = ch.note_html;
          renderMathIn(noteEl);
        }}
      }});
    }});
  }});

  // 8. Montar tarjetas 3D Three.js
  if (window.UNI3D && Array.isArray(CFG.three_cards)) {{
    CFG.three_cards.forEach((tc) => {{
      const host = document.getElementById(`${{tc.id}}_host`);
      if (host) {{
        window.UNI3D.mount(host, tc.scene_cfg, {{ lazy: true, standalone: false }});
      }}
    }});
  }}

  // 9. Quiz V/F Interactivo
  const vfItems = Array.from(document.querySelectorAll('.vf-quiz-item'));
  const vfScoreBox = document.getElementById('vfScoreBox');
  function updateVfScore() {{
    let correct = 0;
    vfItems.forEach((it) => {{
      if (it.classList.contains('vf-correct')) correct++;
    }});
    if (vfScoreBox) {{
      vfScoreBox.innerHTML = `Puntaje V/F: <strong>${{correct}} / ${{vfItems.length}}</strong>`;
    }}
  }}
  vfItems.forEach((it) => {{
    const truth = it.getAttribute('data-answer') === 'true';
    const expl = it.querySelector('.vf-expl');
    const verdict = it.querySelector('.vf-verdict');
    const btns = Array.from(it.querySelectorAll('.vf-btn'));
    btns.forEach((b) => {{
      b.addEventListener('click', () => {{
        const choice = b.getAttribute('data-choice') === 'true';
        const ok = (choice === truth);
        btns.forEach((x) => x.classList.toggle('selected', x === b));
        it.setAttribute('data-answered', '1');
        it.classList.toggle('vf-correct', ok);
        it.classList.toggle('vf-wrong', !ok);
        if (verdict) {{
          verdict.textContent = ok
            ? `✓ Correcto (${{truth ? 'Verdadero' : 'Falso'}})`
            : `✕ Incorrecto — la respuesta correcta es ${{truth ? 'Verdadero (V)' : 'Falso (F)'}}`;
        }}
        if (expl) expl.hidden = false;
        updateVfScore();
      }});
    }});
  }});

  const btnVfReset = document.getElementById('btnVfReset');
  if (btnVfReset) {{
    btnVfReset.addEventListener('click', () => {{
      vfItems.forEach((it) => {{
        it.setAttribute('data-answered', '0');
        it.classList.remove('vf-correct', 'vf-wrong');
        it.querySelectorAll('.vf-btn').forEach((b) => b.classList.remove('selected'));
        const expl = it.querySelector('.vf-expl');
        if (expl) expl.hidden = true;
      }});
      updateVfScore();
    }});
  }}
  const btnVfRevealAll = document.getElementById('btnVfRevealAll');
  if (btnVfRevealAll) {{
    let revealed = false;
    btnVfRevealAll.addEventListener('click', () => {{
      revealed = !revealed;
      vfItems.forEach((it) => {{
        const expl = it.querySelector('.vf-expl');
        if (expl) expl.hidden = !revealed && it.getAttribute('data-answered') !== '1';
      }});
      btnVfRevealAll.textContent = revealed ? 'Ocultar explicaciones' : 'Mostrar explicaciones';
    }});
  }}
}})();
"""


def compile_schema_to_html(schema_path: Path) -> Path:
    data = json.loads(schema_path.read_text(encoding="utf-8"))
    val = validate_schema(data)
    if not val["ok"]:
        raise ValueError("Esquema inválido en Fase 1:\n" + "\n".join(val["errors"]))

    meta = data["meta"]
    sections = data["sections"]
    vf_quiz = data["vf_quiz"]

    figures_map = dict(ALL_FIGURES)
    controllers_map: dict[str, str] = {}
    if meta.get("diagram_module"):
        mod_figs, mod_ctrls = _load_diagram_module(str(meta["diagram_module"]))
        figures_map.update(mod_figs)
        controllers_map.update(mod_ctrls)

    has_three = any(
        card.get("kind") == "three3d"
        for sec in sections
        for card in sec.get("interactive_cards", [])
    )

    katex_css = (KATEX_DIR / "katex-inline.css").read_text(encoding="utf-8")
    katex_js = (KATEX_DIR / "katex.min.js").read_text(encoding="utf-8").replace("</script>", "<\\/script>")

    three_css = ""
    three_bundle = ""
    three_runtime = ""
    if has_three:
        from scripts.geo3d_builder import (
            get_geo3d_css,
            get_geo3d_runtime_js,
            get_three_vendor_bundle,
        )

        three_css = get_geo3d_css()
        three_bundle = get_three_vendor_bundle()
        three_runtime = get_geo3d_runtime_js()

    # Construir TOC, QuickNav, Secciones y Tarjetas en estricto orden lineal
    toc_items: list[str] = []
    quick_pills: list[str] = []
    body_blocks: list[str] = []
    svg_cards_meta: list[dict[str, Any]] = []
    three_cards_meta: list[dict[str, Any]] = []
    used_controllers: list[str] = []
    has_svg_plot_2d = False

    is_labs_only = all(not (sec.get("blocks") or []) for sec in sections)

    for sec in sections:
        sid = html.escape(sec["id"])
        nlabel = html.escape(sec["nav_label"])
        sec_blocks = sec.get("blocks") or []
        sec_cards = sec.get("interactive_cards") or []

        if sec_blocks:
            toc_items.append(
                f'<li><a class="toc-link" href="#{sid}" data-sec-link="{sid}">'
                f'<span class="toc-dot">○</span><span>{nlabel}</span></a></li>'
            )
            quick_pills.append(f'<a class="nav-pill" href="#{sid}">{nlabel}</a>')

            blocks_html = "".join(_render_block(blk, figures_map) for blk in sec_blocks)
            body_blocks.append(
                f'<section class="theory-section" id="{sid}">'
                f'<div class="sec-head">'
                f'<div><h2>{html.escape(sec["title"])}</h2></div>'
                f'<div class="sec-head-right">'
                f'<span class="sec-tag">{html.escape(sec["tag"])}</span>'
                f'<button type="button" class="mastery-btn" data-sec="{sid}" data-state="none">○ Marcar estado</button>'
                f'</div></div>'
                f'<div class="theory-body">{blocks_html}</div>'
                f'</section>'
            )

        for c_idx, card in enumerate(sec_cards):
            cid = html.escape(card["id"])
            clbl = html.escape(card["nav_label"])
            m_sid = None
            if not sec_blocks and c_idx == 0:
                m_sid = sec["id"]
                toc_items.append(
                    f'<li><a class="toc-link" href="#{cid}" data-sec-link="{sid}">'
                    f'<span class="toc-dot">○</span><span>{clbl}</span></a></li>'
                )
            else:
                toc_items.append(
                    f'<li><a class="toc-link toc-sim" href="#{cid}">'
                    f'<span class="toc-dot">▸</span><span>{clbl}</span></a></li>'
                )
            quick_pills.append(f'<a class="nav-pill" href="#{cid}">{clbl}</a>')
            if card["kind"] == "svg2d":
                body_blocks.append(_render_svg2d_card(card, figures_map, mastery_sec_id=m_sid))
                spec = card["spec"]
                if spec.get("sliders"):
                    has_svg_plot_2d = True
                ctrl = spec.get("controller")
                if ctrl and ctrl in controllers_map and ctrl not in used_controllers:
                    used_controllers.append(ctrl)
                chips_meta = []
                for ch in spec.get("chips", []):
                    chips_meta.append(
                        {
                            "target_group": ch.get("target_group"),
                            "dot_color": ch.get("dot_color", "var(--c-curve-3)"),
                            "formula_svg": svg_math_tspans(ch.get("formula_svg", ""), base_size=8.9) if ch.get("formula_svg") else "",
                            "note_html": md_to_html(ch.get("note_md", "")),
                            "sliders_visible": ch.get("sliders_visible", True),
                            "preset_values": ch.get("preset_values"),
                        }
                    )
                svg_cards_meta.append(
                    {
                        "id": card["id"],
                        "formula_id": spec.get("formula_id"),
                        "controller": ctrl,
                        "chips": chips_meta,
                    }
                )
            elif card["kind"] == "three3d":
                body_blocks.append(_render_three3d_card(card, mastery_sec_id=m_sid))
                three_cards_meta.append(
                    {
                        "id": card["id"],
                        "scene_cfg": card["spec"],
                    }
                )

    # Cierre V/F
    toc_items.append(
        '<li><a class="toc-link" href="#sec-vf"><span class="toc-dot">⚡</span><span>Quiz V/F UNI</span></a></li>'
    )
    quick_pills.append('<a class="nav-pill" href="#sec-vf">Quiz V/F UNI</a>')
    body_blocks.append(_render_vf_section(vf_quiz))

    legend_html = "".join(
        f'<span class="leg-item" style="color:var(--{html.escape(lg["color_token"])})">'
        f'<span class="leg-stroke"></span>{html.escape(lg["label"])}</span>'
        for lg in meta["legend"]
    )

    page_title = html.escape(f"{meta['course']} S{int(meta['week']):02d} • {meta['title']}")
    kicker = html.escape(f"UNI • {meta['course']} Semana {int(meta['week']):02d}")
    sub = html.escape(meta["subtitle"])

    custom_controllers_js = "\n".join(controllers_map[c] for c in used_controllers)
    runtime_js = _build_runtime_js(
        meta, svg_cards_meta, three_cards_meta, has_svg_plot_2d, custom_controllers_js=custom_controllers_js
    )

    sidebar_btns_html = (
        '<button type="button" class="btn btn-sm" data-action="toggle-theme">☀️ Modo Cuaderno</button>'
        '<button type="button" class="btn btn-sm" data-action="toggle-recall">🧠 Modo Repaso: OFF</button>'
        + ('' if is_labs_only else '<button type="button" class="btn btn-sm" data-action="toggle-essential">⚡ Vista Esencial</button>')
    )
    nb_link_html = (
        f'<a class="btn" href="{html.escape(str(meta["notebook_file"]), quote=True)}" style="text-decoration:none;">📖 Cuaderno Maestro</a>'
        if meta.get("notebook_file")
        else ""
    )
    topbar_btns_html = (
        '<button type="button" class="btn" id="btnTheme">☀️ Modo Cuaderno</button>'
        '<button type="button" class="btn" id="btnRecall">🧠 Modo Repaso: OFF</button>'
        + (
            nb_link_html
            if is_labs_only
            else '<button type="button" class="btn" id="btnEssential">⚡ Vista Esencial</button>'
                 '<button type="button" class="btn" id="btnExpandProofs">Abrir ejemplos y demos</button>'
        )
    )

    full_html = f"""<!DOCTYPE html>
<html lang="es" data-theme="dark" data-arch="v3.0" data-recall="off" data-view="full">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{page_title}</title>
  <style>
{katex_css}
{CSS_V3}
{three_css}
  </style>
</head>
<body>
  <div class="shell">
    <aside class="toc-sidebar" aria-label="Índice y progreso">
      <div>
        <div class="toc-brand">{kicker}</div>
        <div class="toc-title">{html.escape(meta['title'])}</div>
      </div>
      <div class="progress-box">
        <span id="progText">Dominadas: 0 / {len(sections)}</span>
        <div class="progress-track"><div class="progress-fill" id="progFill"></div></div>
      </div>
      <div style="display:flex;flex-direction:column;gap:6px;">
        {sidebar_btns_html}
      </div>
      <ul class="toc-list">{"".join(toc_items)}</ul>
    </aside>

    <main class="main-col">
      <header class="top-bar">
        <div class="top-kicker">{kicker}</div>
        <h1>{html.escape(meta['title'])}</h1>
        <p class="top-sub">{sub}</p>
        <div class="actions">
          {topbar_btns_html}
        </div>
        <nav class="quick-nav" aria-label="Navegación rápida">{"".join(quick_pills)}</nav>
        <div class="toast" id="toast" role="status" aria-live="polite"></div>
      </header>

      <div class="legend-bar">{legend_html}</div>

      {"".join(body_blocks)}
    </main>
  </div>

  <script>{katex_js}</script>
  {f'<script>{three_bundle}</script>' if has_three else ''}
  {f'<script>{three_runtime}</script>' if has_three else ''}
  <script>{runtime_js}</script>
</body>
</html>
"""
    out_path = ROOT_DIR / meta["output_html"]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(full_html, encoding="utf-8", newline="\n")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Compila esquema JSON v3.0 a ficha HTML5 autocontenida.")
    parser.add_argument("schema_json", help="Ruta al archivo JSON de esquema v3.0")
    args = parser.parse_args()
    out = compile_schema_to_html(Path(args.schema_json))
    print(f"OK compilado v3.0: {out} ({out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
