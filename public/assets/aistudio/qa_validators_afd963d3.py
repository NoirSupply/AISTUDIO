"""
qa_validators.py — Suite de validación automatizada para el skill uni-lab-builder.
Incluye:
  1. validate_resumen_md(text, expect_lab=False) -> audita resúmenes de cuaderno v5.
  2. validate_lab_html(html_text) -> audita fichas interactivas HTML5/SVG v2.7.
  3. UNI_PALETTE, apply_uni_style(), smooth_equilibrium(), assert_clean_figure(fig) -> QA Matplotlib.
"""
from __future__ import annotations

import math
import re
from typing import Iterable, Optional

_MOJIBAKE_RE = re.compile(r"ð[\x80-\xff]|Ã[\x80-\xbf]|\ufffd")
_FORBIDDEN_WORDS_RE = re.compile(r"\b(cepre|preuniversitario|academia|admisi[oó]n)\b", re.IGNORECASE)
_RAW_UNDERSCORE_RE = re.compile(r"[A-Za-z0-9\]\)]_[A-Za-z0-9]")
_UNSUPPORTED_GLYPHS_RE = re.compile(
    "[\u0300-\u036f\u20d0-\u20ff\u27c2\u2090-\u209c\u1d40\u1d4f\u1d50\u1d62\u2c7c\U0001d540]"
    r"|&#(?:772|8407|10178|833[6-9]|834[0-8]|7488|7503|7504|7522|11388|120128);"
    r"|&#x(?:0?304|20d7|27c2|209[0-9a-c]|1d40|1d4f|1d50|1d62|2c7c|1d540);",
    re.IGNORECASE,
)


def validate_resumen_md(text: str, expect_lab: bool = False) -> dict:
    """Ejecuta controles automáticos v5 sobre un resumen Markdown. Devuelve dict con errors y métricas."""
    errors: list[str] = []

    if text.startswith("\ufeff"):
        errors.append("Contiene BOM UTF-8 al inicio del archivo.")
    if _MOJIBAKE_RE.search(text):
        errors.append("Se detectó mojibake o carácter de reemplazo corrupto.")

    bad_words = _FORBIDDEN_WORDS_RE.findall(text)
    if bad_words:
        errors.append(f"Palabras institucionales prohibidas detectadas: {sorted(set(bad_words))}")

    if "file:///" in text:
        errors.append("Contiene ruta absoluta file:/// prohibida; usar ruta relativa *_unificado.html, labs/... o img/...")

    if re.search(r"RAMA\s+[I12]|┌|├|└|─{3,}", text):
        errors.append("Contiene diagramas ASCII o divisiones RAMA I/II prohibidas.")

    no_math = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    no_math = re.sub(r"\$[^$]+\$", " X ", no_math)
    no_math = re.sub(r"(?m)^\s*\|.*\|\s*$", lambda m: " " if re.match(r"^\s*\|[\s:\-\|]+\|\s*$", m.group(0)) else m.group(0).replace("|", " "), no_math)
    prose_words = len(no_math.split())

    lines = text.splitlines()
    for idx, ln in enumerate(lines):
        if ln.startswith("|") and idx + 1 < len(lines) and re.match(r"^\|\s*:?---", lines[idx + 1]):
            j = idx - 1
            while j >= 0 and not lines[j].strip():
                j -= 1
            stripped_prev = lines[j].rstrip() if j >= 0 else ""
            lstr = lines[j].lstrip() if j >= 0 else ""
            valid_tbl_intro = lstr.startswith("#") or (
                lstr.startswith(("*", "**", ">"))
                and (stripped_prev.endswith(":") or stripped_prev.endswith(":**"))
            )
            if j < 0 or not valid_tbl_intro:
                errors.append(f"Tabla flotante en línea {idx + 1}: falta línea o subtítulo introductorio antes de la tabla.")

    if re.search(r"¿Por qu[eé]\s+(?:f[ií]sico|qu[ií]mico|matem[aá]tico)\??|Intuici[oó]n\s+(?:f[ií]sica|qu[ií]mica)\s*:", text, re.I):
        errors.append("Contiene subtítulos/plantillas mecánicas tipo '¿Por qué físico?' o 'Intuición física:'; integrar el razonamiento en la prosa.")

    # Bloquear párrafos largos tipo libro de texto fuera de viñetas/tablas/citas
    for p_idx, block in enumerate(re.split(r"\n\s*\n", no_math), 1):
        b_lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not b_lines:
            continue
        first = b_lines[0]
        if first.startswith(("#", "*", "-", ">", "|", "![", "---")) or re.match(r"^\d+\.\s", first):
            continue
        p_words = len(" ".join(b_lines).split())
        if p_words > 55:
            errors.append(
                f"Párrafo narrativo demasiado largo ({p_words} palabras, bloque {p_idx}): "
                "redactar como cuaderno directo en viñetas breves (máx. ~2 líneas por párrafo)."
            )

    # Verificar estructura del nuevo formato de cuaderno (molde Quimica S13/S14)
    first_nonempty = next((ln.strip() for ln in lines if ln.strip()), "")
    if not re.match(r"^#\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\s+—\s+Semana\s+\d{2}:", first_nonempty):
        errors.append(
            "Encabezado antiguo: debe iniciar con '# <Curso> — Semana <XX>: <Tema>'."
        )
    if "> **Material UNI 2027-1**" not in text:
        errors.append("Falta línea de cabecera '> **Material UNI 2027-1** · ...'.")
    h2_count = sum(1 for ln in lines if ln.startswith("## "))
    if h2_count < 2:
        errors.append(f"Faltan secciones Markdown '## ' (encontradas: {h2_count}, mínimo 2).")
    if "](labs/" in text or "> [!" in text:
        errors.append("Contiene enlaces o bloques heredados del formato antiguo ('labs/' o '> [!').")

    if "**Trampas de V/F" not in text:
        errors.append("Falta la sección de cierre '**Trampas de V/F y Notas Clave**'.")

    if expect_lab:
        if "Resumen interactivo" not in text:
            errors.append("Falta bloque de enlace al resumen interactivo.")
        if "*Guía de orientación:*" not in text:
            errors.append("Falta '*Guía de orientación:*' debajo del enlace al resumen interactivo.")

    return {"ok": not errors, "prose_words": prose_words, "errors": errors}


def validate_lab_html(html_text: str) -> dict:
    """Audita un archivo HTML de lab/ficha según la especificación lab-amoled, v3.0 o v2.7."""
    errors: list[str] = []
    is_amoled = bool(re.search(r'data-arch=["\']lab-amoled["\']', html_text, re.I))
    is_v3 = bool(re.search(r'data-arch=["\']v3\.0["\']', html_text, re.I))

    if html_text.startswith("\ufeff"):
        errors.append("Contiene BOM UTF-8.")
    if _MOJIBAKE_RE.search(html_text):
        errors.append("Se detectó mojibake en el HTML.")
    if _UNSUPPORTED_GLYPHS_RE.search(html_text):
        errors.append(
            "Contiene marcas combinantes o glifos riesgosos en móvil "
            "(ej. &#8407;, &#772;, ⟂, subíndices \\u2090-\\u209c, modificadores ᵀ/ᵏ/ᵐ/ᵢ/ⱼ o 𝕀/&#120128;)."
        )

    for forbidden_pat, msg in [
        (r"tailwindcss\.min\.js|cdn\.tailwindcss\.com|jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com", "Dependencia CDN externa prohibida."),
        (r"id=[\"']modalTheory[\"']", "Contiene #modalTheory obsoleto."),
        (r"id=[\"']btnExport[\"']|id=[\"']modalBg[\"']|id=[\"']btnSnap[\"']", "Contiene exportación PNG obsoleta (#btnExport / #modalBg / #btnSnap, removida permanentemente)."),
        (r"window\.print\s*\(", "Contiene window.print() prohibido."),
        (r"document\.querySelector\(['\"]style['\"]\)\.textContent", "Copia <style> crudo en JS (filtra :root oscuro en Modo Cuaderno)."),
    ]:
        if re.search(forbidden_pat, html_text, re.IGNORECASE):
            errors.append(msg)

    for svg_m in re.finditer(r"<svg\b[^>]*>.*?</svg>", html_text, flags=re.S | re.I):
        if re.search(r"rotate\(\s*-90", svg_m.group(0), re.I):
            errors.append("Contiene rótulo de eje rotado rotate(-90) prohibido en <svg>.")
            break

    if is_amoled:
        required_checks = [
            (r"html\.standalone", "Falta regla CSS html.standalone para fondo #000000 en navegador."),
            (r'class=["\'][^"\']*\bcontrol-row\b', "Falta barra de controles .control-row."),
            (r'(?:class=["\'][^"\']*\b(?:step-btn|chip)\b|type=["\']range["\'])', "Falta al menos un control interactivo (.step-btn, .chip o slider range)."),
            (r'class=["\'][^"\']*\bcaption-bar\b', "Falta barra de deducción .caption-bar."),
        ]
        if re.search(r"<svg\b", html_text, re.I):
            required_checks.append((r"paint-order\s*:\s*stroke", "Falta halo protector paint-order: stroke en textos SVG."))
        if re.search(r'class=["\'][^"\']*\bk-math', html_text):
            required_checks.append((r"katex", "Usa .k-math sin bundle KaTeX offline embebido."))
    else:
        required_checks = [
            (r'\[data-theme="light"\]', "Falta bloque de tema claro [data-theme='light']."),
            (r'class="top-bar"', "Falta cabecera .top-bar."),
            (r'class="quick-nav"', "Falta navegación rápida .quick-nav."),
            (r'class="legend-bar', "Falta barra de leyenda externa .legend-bar."),
            (r'viewBox="0 0 440 315"', "Falta SVG con viewBox='0 0 440 315'."),
            (r"paint-order\s*:\s*stroke", "Falta halo protector paint-order: stroke en textos SVG."),
        ]
        if is_v3:
            required_checks.extend([
                (r"katex", "Falta bundle KaTeX offline embebido en ficha v3.0."),
                (r'class="toc-sidebar"', "Falta índice lateral .toc-sidebar en ficha v3.0."),
                (r'id="btnRecall"', "Falta botón #btnRecall (Modo Repaso Activo) en ficha v3.0."),
                (r'class="vf-quiz-item"', "Falta quiz interactivo .vf-quiz-item en ficha v3.0."),
                (r'class="cloze', "Falta soporte de oclusiones .cloze/.cloze-block en Modo Repaso."),
            ])

    for required_pat, msg in required_checks:
        if not re.search(required_pat, html_text):
            errors.append(msg)

    body_match = re.search(r"<body[^>]*>(.*)</body>", html_text, flags=re.S | re.I)
    if body_match:
        style_text = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html_text, flags=re.S | re.I))
        style_classes = set(re.findall(r"\.([A-Za-z_][\w-]*)", style_text))
        for svg_block in re.findall(r"<svg\b[^>]*>(.*?)</svg>", body_match.group(1), flags=re.S | re.I):
            missing_svg_cls = set()
            for cm in re.finditer(r'class=["\']([^"\']+)["\']', svg_block):
                for cls_name in cm.group(1).split():
                    if cls_name not in style_classes:
                        missing_svg_cls.add(cls_name)
            if missing_svg_cls:
                errors.append(f"Clases usadas en <svg> sin declarar en <style>: {sorted(missing_svg_cls)}.")

        body_clean = re.sub(r"<script[^>]*>.*?</script>", " ", body_match.group(1), flags=re.S | re.I)
        body_clean = re.sub(r"<style[^>]*>.*?</style>", " ", body_clean, flags=re.S | re.I)
        visible_text = re.sub(r"<[^>]+>", " ", body_clean)
        bad_words_html = _FORBIDDEN_WORDS_RE.findall(visible_text)
        if bad_words_html:
            errors.append(f"Palabras institucionales prohibidas en HTML visible: {sorted(set(bad_words_html))}")
        if "$" in visible_text:
            errors.append("Aparece signo '$' (posible LaTeX crudo) en texto visible del <body>.")
        if _RAW_UNDERSCORE_RE.search(visible_text):
            errors.append("Aparecen guiones bajos crudos (ej. P_c, E_a) en texto visible del <body>.")

        if not is_amoled:
            body_flat = re.sub(r"<g\b[^>]*transform=[\"'][^\"']*translate\([^)]*\)[^>]*>.*?</g>", " ", body_clean, flags=re.S | re.I)
            for m in re.finditer(r"<text\b[^>]*>", body_flat):
                tag = m.group(0)
                xm = re.search(r'\bx="(-?\d+(?:\.\d+)?)"', tag)
                ym = re.search(r'\by="(-?\d+(?:\.\d+)?)"', tag)
                if xm and ym:
                    x, y = float(xm.group(1)), float(ym.group(1))
                    if not (4.0 <= x <= 436.0 and 10.0 <= y <= 308.0):
                        errors.append(f"Texto SVG fuera de caja segura [4..436, 10..308]: x={x}, y={y}.")
        else:
            if re.search(r"\bmini-?lab\b|_unificado", visible_text, re.I):
                errors.append("Contiene términos heredados ('Mini-Lab' o '_unificado') prohibidos en Lab AMOLED.")

    arch_name = "lab-amoled" if is_amoled else ("v3.0" if is_v3 else "v2.7")
    return {"ok": not errors, "errors": errors, "arch": arch_name}


UNI_PALETTE = {
    "bg_page": "#000000",
    "bg_plot": "#000000",
    "border": "#26262b",
    "grid": "#1f2228",
    "axis": "#9ca3af",
    "text_main": "#ffffff",
    "text_sub": "#9ca3af",
    "c1": "#5b9cf6",   # Azul técnico
    "c2": "#eab308",   # Ámbar técnico
    "c3": "#2ecc71",   # Esmeralda técnico
    "c4": "#a78bfa",   # Violeta secundario (solo si hay 4.ª serie)
    "proc": "#ffffff", # Destacado limpio
}


def apply_uni_style() -> None:
    """Aplica la paleta minimalista AMOLED (fondo #000000, ejes abiertos sin grilla recargada) para láminas Matplotlib."""
    import matplotlib as mpl

    mpl.rcParams.update({
        "figure.facecolor": UNI_PALETTE["bg_page"],
        "axes.facecolor": UNI_PALETTE["bg_plot"],
        "savefig.facecolor": UNI_PALETTE["bg_page"],
        "axes.edgecolor": UNI_PALETTE["axis"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": UNI_PALETTE["text_sub"],
        "axes.titlecolor": UNI_PALETTE["text_main"],
        "axes.titleweight": "semibold",
        "axes.titlesize": 12.0,
        "axes.labelsize": 10.5,
        "axes.grid": False,
        "grid.color": UNI_PALETTE["grid"],
        "grid.alpha": 0.35,
        "grid.linestyle": "--",
        "xtick.color": UNI_PALETTE["text_sub"],
        "ytick.color": UNI_PALETTE["text_sub"],
        "xtick.labelsize": 9.8,
        "ytick.labelsize": 9.8,
        "text.color": UNI_PALETTE["text_main"],
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
        "lines.linewidth": 2.3,
        "legend.frameon": False,
        "legend.fontsize": 9.5,
        "mathtext.default": "regular",
    })

def smooth_equilibrium(t_values, y0: float, y_eq: float, t_eq: float, power: float = 2.4):
    """Curva C1-suave garantizada para procesos que alcanzan equilibrio en t = t_eq."""
    out = []
    for t in t_values:
        if t < t_eq:
            u = max(0.0, 1.0 - float(t) / float(t_eq))
            out.append(y_eq + (y0 - y_eq) * (u ** power))
        else:
            out.append(float(y_eq))
    return out


def _strip_mathtext(s: str) -> str:
    return re.sub(r"\$[^$]*\$", "", s)


def _shrink_bbox(bb, pad: float = 2.0):
    from matplotlib.transforms import Bbox

    if bb.width <= 2 * pad or bb.height <= 2 * pad:
        return bb
    return Bbox.from_extents(bb.x0 + pad, bb.y0 + pad, bb.x1 - pad, bb.y1 - pad)


def _seg_intersects_bbox(x0: float, y0: float, x1: float, y1: float, bb) -> bool:
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - bb.x0), (dx, bb.x1 - x0), (-dy, y0 - bb.y0), (dy, bb.y1 - y0)):
        if p == 0:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                t0 = max(t0, r)
            else:
                if r < t0:
                    return False
                t1 = min(t1, r)
    return t0 <= t1


def assert_clean_figure(
    fig,
    curves_to_protect: Optional[Iterable] = None,
    check_curve_overlap: bool = True,
    check_continuity: bool = True,
    continuity_jump_ratio: float = 0.08,
) -> None:
    """Valida 5 reglas de calidad sobre una figura Matplotlib antes de fig.savefig()."""
    from matplotlib.text import Text

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_bb = fig.bbox
    errors: list[str] = []

    tick_ids, offrange_tick_ids, axis_title_ids, legend_text_ids = set(), set(), set(), set()
    for ax in fig.axes:
        for obj in (ax.title, ax._left_title, ax._right_title, ax.xaxis.label, ax.yaxis.label):
            axis_title_ids.add(id(obj))
        xmin, xmax = sorted(ax.get_xlim())
        ymin, ymax = sorted(ax.get_ylim())
        xpad, ypad = 1e-6 * (xmax - xmin or 1.0), 1e-6 * (ymax - ymin or 1.0)
        for tick in ax.xaxis.get_major_ticks() + ax.xaxis.get_minor_ticks():
            loc = tick.get_loc()
            for t in (tick.label1, tick.label2):
                tick_ids.add(id(t))
                if not (xmin - xpad <= loc <= xmax + xpad):
                    offrange_tick_ids.add(id(t))
        for tick in ax.yaxis.get_major_ticks() + ax.yaxis.get_minor_ticks():
            loc = tick.get_loc()
            for t in (tick.label1, tick.label2):
                tick_ids.add(id(t))
                if not (ymin - ypad <= loc <= ymax + ypad):
                    offrange_tick_ids.add(id(t))
        leg = ax.get_legend()
        if leg is not None:
            for t in leg.get_texts():
                legend_text_ids.add(id(t))
            if leg.get_title() is not None:
                legend_text_ids.add(id(leg.get_title()))
    if getattr(fig, "_suptitle", None) is not None:
        axis_title_ids.add(id(fig._suptitle))

    all_visible, body_texts = [], []
    for txt in fig.findobj(Text):
        if not txt.get_visible() or id(txt) in offrange_tick_ids:
            continue
        raw = txt.get_text()
        if not raw or not raw.strip():
            continue
        try:
            bb = txt.get_window_extent(renderer=renderer)
        except Exception:
            continue
        if bb.width <= 0.5 or bb.height <= 0.5:
            continue
        label = raw.replace("\n", " | ").strip()
        all_visible.append((label, txt, bb))
        if id(txt) not in tick_ids and id(txt) not in axis_title_ids and id(txt) not in legend_text_ids:
            body_texts.append((label, txt, bb))

    for label, txt, _ in all_visible:
        if _RAW_UNDERSCORE_RE.search(_strip_mathtext(txt.get_text())):
            errors.append(f"[Check 1] '{label}' contiene '_' crudo fuera de $...$.")

    margin = 2.0
    for label, _, bb in all_visible:
        if bb.x0 < fig_bb.x0 - margin or bb.y0 < fig_bb.y0 - margin or bb.x1 > fig_bb.x1 + margin or bb.y1 > fig_bb.y1 + margin:
            errors.append(f"[Check 2] Texto recortado fuera del lienzo: '{label}'.")

    for i in range(len(body_texts)):
        lbl_i, txt_i, bb_i = body_texts[i]
        s_i = _shrink_bbox(bb_i, 2.0)
        for j in range(i + 1, len(body_texts)):
            lbl_j, txt_j, bb_j = body_texts[j]
            if txt_i.axes is txt_j.axes and s_i.overlaps(_shrink_bbox(bb_j, 2.0)):
                errors.append(f"[Check 3] Choque texto-texto: '{lbl_i}' vs '{lbl_j}'.")

    for ax in fig.axes:
        leg = ax.get_legend()
        if leg is None or not leg.get_visible():
            continue
        leg_bb = _shrink_bbox(leg.get_window_extent(renderer=renderer), 2.0)
        for lbl, txt, bb in body_texts:
            if txt.axes is ax and _shrink_bbox(bb, 2.0).overlaps(leg_bb):
                errors.append(f"[Check 3] Choque texto-leyenda: '{lbl}'.")

    if check_curve_overlap:
        protected_set = set(curves_to_protect) if curves_to_protect is not None else None
        for ax in fig.axes:
            ax_texts = [(lbl, txt, bb) for (lbl, txt, bb) in body_texts if txt.axes is ax]
            if not ax_texts:
                continue
            for line in ax.get_lines():
                if not line.get_visible():
                    continue
                if protected_set is not None and line not in protected_set:
                    continue
                if protected_set is None and (len(line.get_xdata(orig=False)) < 3 or line.get_linestyle() in (":", "None", " ", "")):
                    continue
                xy = line.get_xydata()
                if len(xy) < 2:
                    continue
                pix = ax.transData.transform(xy)
                line_name = line.get_label() or "curva"
                for lbl, txt, bb in ax_texts:
                    if txt.get_gid() == "allow_overlap":
                        continue
                    patch = txt.get_bbox_patch()
                    t_bb = patch.get_window_extent(renderer=renderer) if (patch is not None and patch.get_visible()) else bb
                    s_bb = _shrink_bbox(t_bb, 2.5)
                    for k in range(len(pix) - 1):
                        x0, y0, x1, y1 = float(pix[k, 0]), float(pix[k, 1]), float(pix[k + 1, 0]), float(pix[k + 1, 1])
                        if not any(math.isnan(v) for v in (x0, y0, x1, y1)) and _seg_intersects_bbox(x0, y0, x1, y1, s_bb):
                            errors.append(f"[Check 4] Choque texto-curva: '{lbl}' cruza '{line_name}'.")
                            break

    if check_continuity:
        for ax in fig.axes:
            ymin, ymax = ax.get_ylim()
            xmin, xmax = ax.get_xlim()
            yrange, xrange = abs(ymax - ymin) or 1.0, abs(xmax - xmin) or 1.0
            for line in ax.get_lines():
                if not line.get_visible() or line.get_gid() == "allow_jump":
                    continue
                xy = line.get_xydata()
                if len(xy) < 20:
                    continue
                pts = [(abs(float(xy[k + 1, 0]) - float(xy[k, 0])), abs(float(xy[k + 1, 1]) - float(xy[k, 1])), k)
                       for k in range(len(xy) - 1)
                       if not (math.isnan(xy[k, 0]) or math.isnan(xy[k, 1]) or math.isnan(xy[k + 1, 0]) or math.isnan(xy[k + 1, 1]))]
                if len(pts) < 10:
                    continue
                med_dy = sorted(p[1] for p in pts)[len(pts) // 2]
                for dx, dy, k in pts:
                    if dx <= 0.03 * xrange and dy >= continuity_jump_ratio * yrange and dy > max(6.0 * med_dy, 0.04 * yrange):
                        errors.append(f"[Check 5] Discontinuidad/escalón en '{line.get_label() or 'curva'}' (x={xy[k, 0]:.3g}).")
                        break

    if errors:
        raise AssertionError(f"QA Matplotlib FALLÓ ({len(errors)} errores):\n" + "\n".join(f" - {e}" for e in errors))
