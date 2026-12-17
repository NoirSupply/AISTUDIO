#!/usr/bin/env python3
"""
trigonometria_s14_diagrams.py — Generador determinista de diagramas SVG 2D y controladores
para Trigonometría Semana 14 (Resolución de Triángulos Oblicuángulos, Caso Ambiguo,
Ángulos Horizontales y Semiángulos).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

import math
from typing import Any

from .svg_components import (
    SvgCanvas,
    svg_math_tspans,
)


def render_sim_caso_ambiguo() -> str:
    """Simulación 1: Análisis geométrico del caso ambiguo L-L-A (a vs b·sen A y A obtuso)."""
    cv = SvgCanvas(
        "sim_caso_ambiguo",
        aria_label="Análisis del caso ambiguo L-L-A según la relación entre a y b sen(A)",
        formula_pill="A = 30°, b = 10, h = b·sen(A) = 5  •  a = 6,5 ⇒ 2 soluciones",
        formula_id="lblLlaFormula",
    )

    # Modo 1 (interactivo con slider sld_lla_a): A = 30°, b = 10 -> h = 5, escala 1 u = 10.5 px
    ly_ag = cv.add_layer("lla_agudo_grp", visible=True)
    ly_ag.label(
        220,
        26,
        "Caso L-L-A (A = 30° agudo, b = 10 u): altura crítica h = b·sen(A) = 5 u",
        color="var(--text-main)",
        font_size=8.9,
        weight="800",
        auto_place=False,
    )

    # Geometría base: A = (46, 198), scale = 10.5 px/u
    ax, ay = 46.0, 198.0
    sc = 10.5
    b_len = 10.0
    a_init = 6.5
    ang_rad = math.radians(30.0)
    cx = ax + b_len * sc * math.cos(ang_rad)  # 136.93
    cy = ay - b_len * sc * math.sin(ang_rad)  # 145.50
    hx, hy = cx, ay

    # Rayo horizontal base AB
    ly_ag.arrow(ax, ay, 268.0, ay, color="var(--axis)", width=1.8, head=7.0, cls="axis-line")
    ly_ag.label(264.0, ay - 12.0, "Rayo +", color="var(--text-muted)", font_size=7.8, weight="700", anchor="end", auto_place=False)

    # Altura crítica h = b sen A
    ly_ag.line(cx, cy, hx, hy, stroke="var(--c-proc)", width=1.4, dashed=True, cls="guide-line", obstacle=False)
    ly_ag.right_angle(hx, hy, 0.0, -1.0, 1.0, 0.0, size=7.5, color="var(--c-proc)")
    ly_ag.label(hx + 8.0, (cy + hy) * 0.5 + 3.0, "h = 5", color="var(--c-proc)", font_size=8.2, weight="800", anchor="start", auto_place=False)

    # Lado fijo b = AC
    ly_ag.line(ax, ay, cx, cy, stroke="var(--c-curve-3)", width=2.5, cls="curve-line", obstacle=False)
    ly_ag.label(84.0, 164.0, "b = 10", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_ag.angle_arc(ax, ay, 100.0, ay, cx, cy, radius=24.0, label="30°", color="var(--c-curve-3)")

    # Arco de compás centrado en C con radio a * sc (actualizado por JS)
    r_px = a_init * sc
    arc_pts: list[str] = []
    for k in range(33):
        th = math.radians(24.0 + k * (132.0 / 32.0))
        px_a = cx + r_px * math.cos(th)
        py_a = cy + r_px * math.sin(th)
        arc_pts.append(f"{'M' if k == 0 else 'L'} {px_a:.2f} {py_a:.2f}")
    ly_ag.raw(
        f'<path id="llaArc" class="arc-line" d="{" ".join(arc_pts)}" '
        'fill="none" stroke="var(--c-curve-2)" stroke-width="1.6" stroke-dasharray="4,3"/>'
    )

    # Soluciones iniciales para a = 6.5 -> dx = sqrt(6.5^2 - 5^2)*10.5 = 43.61
    dx_init = math.sqrt(a_init * a_init - 25.0) * sc
    b1x = hx + dx_init  # 180.54 (agudo)
    b2x = hx - dx_init  # 93.32 (obtuso)

    # Sombreado suave y segmentos CB1, CB2
    ly_ag.raw(
        f'<polygon id="llaTriFill" points="{ax:.2f},{ay:.2f} {cx:.2f},{cy:.2f} {b1x:.2f},{ay:.2f}" '
        'fill="var(--fill-ok)" stroke="none"/>'
    )
    ly_ag.raw(
        f'<line id="llaSegB1" class="curve-line" x1="{cx:.2f}" y1="{cy:.2f}" x2="{b1x:.2f}" y2="{ay:.2f}" '
        'stroke="var(--c-curve-2)" stroke-width="2.4"/>'
    )
    ly_ag.raw(
        f'<line id="llaSegB2" class="curve-line" x1="{cx:.2f}" y1="{cy:.2f}" x2="{b2x:.2f}" y2="{ay:.2f}" '
        'stroke="var(--c-curve-4)" stroke-width="2.2" stroke-dasharray="5,3"/>'
    )

    # Etiquetas de vértices y puntos interactivos
    ly_ag.label(ax - 6.0, ay + 15.0, "A", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_ag.label(cx, cy - 14.0, "C", color="var(--c-curve-3)", font_size=9.5, weight="800", auto_place=False)
    ly_ag.raw(
        f'<text id="llaB1Lbl" class="svg-lbl" x="{b1x:.2f}" y="{ay + 18.0:.2f}" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="9.2" font-weight="800">B₁</text>'
    )
    ly_ag.raw(
        f'<text id="llaB2Lbl" class="svg-lbl" x="{b2x:.2f}" y="{ay + 18.0:.2f}" text-anchor="middle" '
        'fill="var(--c-curve-4)" font-size="9.2" font-weight="800">B₂</text>'
    )

    ly_ag.interactive_pt(ax, ay, "Vértice fijo A = 30°; lado adyacente b = 10 u (h = b·sen 30° = 5 u)", color="var(--c-curve-3)")
    ly_ag.interactive_pt(cx, cy, "Centro de giro C: el compás de radio a corta al rayo positivo según a vs h y b", color="var(--c-proc)")
    ly_ag.interactive_pt(b1x, ay, "Solución B₁ (ángulo agudo): sen(B₁) = b·sen(A)/a", color="var(--c-curve-2)", pt_id="llaPtB1", allow_float=True)
    ly_ag.interactive_pt(b2x, ay, "Solución B₂ (suplementario 180° − B₁): válida si b·sen(A) < a < b", color="var(--c-curve-4)", pt_id="llaPtB2", allow_float=True)

    # Panel derecho de telemetría (x=274..426, width=152)
    ly_ag.raw(
        '<rect x="274" y="42" width="152" height="202" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_ag.raw(
        '<text id="llaBoxTitle" class="svg-lbl" x="350" y="64" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="9.6" font-weight="800">2 soluciones (L-L-A)</text>'
    )
    ly_ag.raw(
        '<text id="llaCondLine" class="svg-lbl" x="350" y="88" text-anchor="middle" '
        'fill="var(--c-proc)" font-size="8.6" font-weight="800">b·sen(A) &lt; a &lt; b</text>'
    )
    ly_ag.raw(
        '<text id="llaValsLine" class="svg-lbl" x="350" y="108" text-anchor="middle" '
        'fill="var(--text-main)" font-size="8.6" font-weight="700">5,0 &lt; 6,5 &lt; 10,0</text>'
    )
    ly_ag.line(288, 122, 412, 122, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_ag.raw(
        '<text id="llaSenLine" class="svg-lbl" x="350" y="142" text-anchor="middle" '
        'fill="var(--text-sub)" font-size="8.4" font-weight="700">sen(B) = 5/6,5 ≈ 0,769</text>'
    )
    ly_ag.raw(
        '<text id="llaB1Line" class="svg-lbl" x="350" y="168" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.8" font-weight="800">B₁ ≈ 50,3° (agudo)</text>'
    )
    ly_ag.raw(
        '<text id="llaB2Line" class="svg-lbl" x="350" y="190" text-anchor="middle" '
        'fill="var(--c-curve-4)" font-size="8.8" font-weight="800">B₂ ≈ 129,7° (obtuso)</text>'
    )
    ly_ag.raw(
        '<text id="llaFootLine" class="svg-lbl" x="350" y="224" text-anchor="middle" '
        'fill="var(--text-muted)" font-size="8.0" font-weight="700">B₁ + B₂ = 180°</text>'
    )

    # Modo 2 (estático comparativo): A >= 90° (obtuso o recto)
    ly_ob = cv.add_layer("lla_obtuso_grp", visible=False)
    ly_ob.label(220, 26, "Caso A ≥ 90° (obtuso o recto): sin ambigüedad de dos triángulos", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly_ob.line(220, 38, 220, 262, stroke="var(--guide)", width=1.2, dashed=True, cls="guide-line", obstacle=False)

    # Subpanel izquierdo: a <= b -> 0 soluciones
    ly_ob.label(112, 48, "1. Si a ≤ b  ⇒  0 soluciones", color="var(--c-curve-1)", font_size=9.0, weight="800", auto_place=False)
    ax_l, ay_l = 104.0, 198.0
    cx_l, cy_l = 66.0, 132.0
    ly_ob.arrow(ax_l, ay_l, 202.0, ay_l, color="var(--axis)", width=1.6, head=6.5, cls="axis-line")
    ly_ob.line(ax_l, ay_l, cx_l, cy_l, stroke="var(--c-curve-3)", width=2.3, cls="curve-line", obstacle=False)
    ly_ob.angle_arc(ax_l, ay_l, 146.0, ay_l, cx_l, cy_l, radius=20.0, label="120°", color="var(--c-curve-1)")
    # Arco radio a < d(C, A) = 76 px -> r = 56 px
    arc_l = []
    for k in range(25):
        th = math.radians(-10.0 + k * (120.0 / 24.0))
        arc_l.append((cx_l + 56.0 * math.cos(th), cy_l + 56.0 * math.sin(th)))
    ly_ob.curve(arc_l, color="var(--c-curve-1)", width=1.7, dashed=True)
    ly_ob.label(cx_l - 8.0, cy_l - 8.0, "C", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)
    ly_ob.label(ax_l - 6.0, ay_l + 16.0, "A", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly_ob.label(75.0, 174.0, "b", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_ob.interactive_pt(cx_l, cy_l, "Con A ≥ 90°, a es lado opuesto al ángulo mayor: si a ≤ b no corta el rayo +", color="var(--c-curve-1)")
    ly_ob.box_pill(112, 246, "a ≤ b: no cierra △", bg="var(--fill-forbid)", border="var(--c-curve-1)", text_color="var(--c-curve-1)", font_size=8.4, min_width=156, height=22)

    # Subpanel derecho: a > b -> 1 solución única
    ly_ob.label(328, 48, "2. Si a > b  ⇒  1 única solución", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    ax_r, ay_r = 304.0, 198.0
    cx_r, cy_r = 266.0, 132.0
    bx_r = 398.0
    ly_ob.raw(f'<polygon points="{ax_r:.2f},{ay_r:.2f} {cx_r:.2f},{cy_r:.2f} {bx_r:.2f},{ay_r:.2f}" fill="var(--fill-ok)" stroke="none"/>')
    ly_ob.arrow(ax_r, ay_r, 422.0, ay_r, color="var(--axis)", width=1.6, head=6.5, cls="axis-line")
    ly_ob.line(ax_r, ay_r, cx_r, cy_r, stroke="var(--c-curve-3)", width=2.3, cls="curve-line", obstacle=False)
    ly_ob.line(cx_r, cy_r, bx_r, ay_r, stroke="var(--c-curve-2)", width=2.4, cls="curve-line", obstacle=False)
    ly_ob.angle_arc(ax_r, ay_r, 348.0, ay_r, cx_r, cy_r, radius=18.0, label="120°", color="var(--c-curve-2)")
    ly_ob.label(cx_r - 8.0, cy_r - 8.0, "C", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)
    ly_ob.label(ax_r - 6.0, ay_r + 16.0, "A", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly_ob.label(bx_r, ay_r + 16.0, "B", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    ly_ob.label(346.0, 156.0, "a > b", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    ly_ob.interactive_pt(bx_r, ay_r, "Con A ≥ 90° y a > b, el arco corta al rayo positivo en un único punto B", color="var(--c-curve-2)")
    ly_ob.box_pill(328, 246, "a > b: 1 triángulo único", bg="var(--fill-ok)", border="var(--c-curve-2)", text_color="var(--c-curve-2)", font_size=8.4, min_width=166, height=22)

    return cv.render()


def render_sim_leyes_fundamentales() -> str:
    """Simulación 2: Ley de Senos (2R), Ley de Cosenos (obtuso), Proyecciones y Tangentes/Inradio."""
    cv = SvgCanvas(
        "sim_leyes_fundamentales",
        aria_label="Teoremas fundamentales de resolución de triángulos oblicuángulos e inradio",
        formula_pill="a / sen(A) = b / sen(B) = c / sen(C) = 2R  •  △ABD recto en B",
        formula_id="lblLeyesFormula",
    )

    # Modo 1: Ley de Senos y Corolario 2R (Diap. 6-8)
    ly_s = cv.add_layer("ley_senos_grp", visible=True)
    ly_s.label(132, 26, "Circunferencia circunscrita (R = 5 u)", color="var(--c-curve-3)", font_size=9.1, weight="800", auto_place=False)
    ocx, ocy, cr = 132.0, 146.0, 74.0
    ly_s.circle(ocx, ocy, cr, fill="none", stroke="var(--c-extra)", width=1.8, cls="curve-line")

    def pt_circ(deg: float) -> tuple[float, float]:
        r = math.radians(deg)
        return ocx + cr * math.cos(r), ocy + cr * math.sin(r)

    # A=60°, B=75°, C=45° -> B=-100°, A=170°, C=20°, D=-10° (diametro AD)
    ax, ay = pt_circ(170.0)
    bx, by = pt_circ(-100.0)
    cx, cy = pt_circ(20.0)
    dx, dy = pt_circ(-10.0)

    ly_s.raw(f'<polygon points="{ax:.2f},{ay:.2f} {bx:.2f},{by:.2f} {cx:.2f},{cy:.2f}" fill="var(--fill-info)" stroke="none"/>')
    ly_s.curve([(ax, ay), (bx, by), (cx, cy), (ax, ay)], color="var(--c-curve-3)", width=2.2)
    ly_s.line(ax, ay, dx, dy, stroke="var(--c-proc)", width=2.0, dashed=False, cls="curve-line", obstacle=False)
    ly_s.line(bx, by, dx, dy, stroke="var(--c-curve-2)", width=1.9, dashed=True, cls="guide-line", obstacle=False)
    ly_s.right_angle(bx, by, ax - bx, ay - by, dx - bx, dy - by, size=8.0, color="var(--c-curve-1)")

    ly_s.label(ax - 10.0, ay + 12.0, "A", color="var(--c-proc)", font_size=9.5, weight="800", auto_place=False)
    ly_s.label(bx, by - 14.0, "B (90°)", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    ly_s.label(cx + 12.0, cy + 12.0, "C", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly_s.label(dx + 12.0, dy - 6.0, "D", color="var(--c-proc)", font_size=9.5, weight="800", auto_place=False)
    ly_s.label(ocx + 4.0, ocy + 16.0, "O", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)
    ly_s.label(75.0, 106.0, "c", color="var(--c-curve-1)", font_size=9.4, weight="800", auto_place=False)
    ly_s.label(110.0, 140.0, "2R", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)

    ly_s.interactive_pt(ax, ay, "Vértice A = 60°: extremo del diámetro AD = 2R = 10 u", color="var(--c-proc)")
    ly_s.interactive_pt(bx, by, "Vértice B = 75°; en △ABD el ángulo inscrito ∠ABD = 90°", color="var(--c-curve-2)")
    ly_s.interactive_pt(cx, cy, "Vértice C = 45°: comparte arco AB con ∠ADB ⇒ c = 2R·sen(C)", color="var(--c-curve-1)")
    ly_s.interactive_pt(dx, dy, "Extremo D del diámetro AD: ∠ADB = C ⇒ c/sen(C) = 2R", color="var(--c-proc)")

    ly_s.raw('<rect x="248" y="34" width="178" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_s.label(337, 58, "Senos y Corolario 2R", color="var(--c-curve-3)", font_size=9.5, weight="800", auto_place=False)
    ly_s.label(337, 84, "a/sen(A) = b/sen(B) = c/sen(C)", color="var(--text-main)", font_size=8.3, weight="700", auto_place=False)
    ly_s.label(337, 104, "= 2R = 10,00 u", color="var(--c-proc)", font_size=9.3, weight="800", auto_place=False)
    ly_s.line(262, 120, 412, 120, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_s.label(337, 140, "△ABD recto en B:", color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
    ly_s.label(337, 158, "c = (2R)·sen(C)", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    ly_s.label(337, 182, "Semiperímetro con R:", color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
    ly_s.label(337, 200, "p = 4R·cos(A/2)cos(B/2)cos(C/2)", color="var(--c-curve-4)", font_size=8.0, weight="800", auto_place=False)
    ly_s.label(337, 228, "Trampa: es 2R, nunca R", color="var(--c-curve-1)", font_size=8.2, weight="800", auto_place=False)

    # Modo 2: Ley de Cosenos (caso obtuso B = 120°, a=5, c=3 -> b=7)
    ly_c = cv.add_layer("ley_cosenos_grp", visible=False)
    ly_c.label(132, 26, "Ley de Cosenos (caso obtuso B = 120°)", color="var(--c-curve-1)", font_size=9.1, weight="800", auto_place=False)

    # H=(42,208), B=(76.5,208), C=(191.5,208), A=(42, 148.24) [scale 23 px/u]
    hx2, hy2 = 42.0, 208.0
    bx2, by2 = 76.5, 208.0
    cx2, cy2 = 191.5, 208.0
    ax2, ay2 = 42.0, 148.24

    ly_c.raw(f'<polygon points="{ax2:.2f},{ay2:.2f} {bx2:.2f},{by2:.2f} {cx2:.2f},{cy2:.2f}" fill="var(--fill-forbid)" stroke="none"/>')
    ly_c.curve([(ax2, ay2), (bx2, by2), (cx2, cy2), (ax2, ay2)], color="var(--c-curve-1)", width=2.2)
    ly_c.line(ax2, ay2, hx2, hy2, stroke="var(--c-proc)", width=1.5, dashed=True, cls="guide-line", obstacle=False)
    ly_c.line(hx2, hy2, bx2, by2, stroke="var(--c-proc)", width=1.8, dashed=True, cls="guide-line", obstacle=False)
    ly_c.right_angle(hx2, hy2, 0.0, -1.0, 1.0, 0.0, size=7.5, color="var(--c-proc)")

    ly_c.label(ax2, ay2 - 14.0, "A", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly_c.label(hx2, hy2 + 16.0, "H", color="var(--text-sub)", font_size=9.2, weight="800", auto_place=False)
    ly_c.label(bx2, by2 + 16.0, "B (120°)", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)
    ly_c.label(cx2 + 8.0, cy2 + 15.0, "C", color="var(--c-curve-3)", font_size=9.5, weight="800", auto_place=False)
    ly_c.label(66.0, 174.0, "c = 3", color="var(--text-main)", font_size=8.6, weight="800", anchor="start", auto_place=False)
    ly_c.label(134.0, 166.0, "b = 7", color="var(--c-curve-1)", font_size=9.5, weight="800", anchor="start", auto_place=False)
    ly_c.label(136.0, 198.0, "a = 5", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_c.label(59.0, 232.0, "1,5", color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)

    ly_c.interactive_pt(hx2, hy2, "Pie exterior H: cos(120°) = −0,5 < 0 ⇒ proyección cae fuera de BC", color="var(--text-sub)", allow_float=True)
    ly_c.interactive_pt(bx2, by2, "Ángulo obtuso B = 120°: −2ac·cos(120°) suma +ac = +15", color="var(--c-proc)")
    ly_c.interactive_pt(cx2, cy2, "Pitágoras en △AHC: HC = 5 − (−1,5) = 6,5 ⇒ b = √(6,75 + 42,25) = 7", color="var(--c-curve-3)")
    ly_c.interactive_pt(ax2, ay2, "Altura AH = 3·sen(60°) = (3√3)/2 ≈ 2,60 u", color="var(--c-curve-1)")

    ly_c.raw('<rect x="248" y="34" width="178" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_c.label(337, 58, "Cosenos (a=5, c=3, B=120°)", color="var(--c-curve-1)", font_size=9.1, weight="800", auto_place=False)
    ly_c.label(337, 84, "b^2 = a^2 + c^2 − 2ac·cos(B)", color="var(--text-main)", font_size=8.5, weight="800", auto_place=False)
    ly_c.label(337, 108, "cos(120°) = −1/2 < 0", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    ly_c.line(262, 124, 412, 124, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_c.label(337, 146, "b^2 = 25 + 9 − 30(−1/2)", color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
    ly_c.label(337, 168, "b^2 = 49  ⇒  b = 7 u", color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)
    ly_c.label(337, 198, "Despeje: cos(B) = (a^2+c^2−b^2)/(2ac)", color="var(--text-main)", font_size=7.9, weight="700", auto_place=False)
    ly_c.label(337, 224, "B > 90° ⇔ b^2 > a^2 + c^2", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)

    # Modo 3: Ley de Proyecciones (13–14–15, h=12, BH=5, HC=9)
    ly_p = cv.add_layer("ley_proy_grp", visible=False)
    ly_p.label(132, 26, "Proyecciones en △ 13–14–15 (h = 12)", color="var(--c-curve-2)", font_size=9.1, weight="800", auto_place=False)

    # B=(34,208), H=(96.5,208), C=(209,208), A=(96.5, 58) [scale 12.5 px/u]
    bx3, by3 = 34.0, 208.0
    hx3, hy3 = 96.5, 208.0
    cx3, cy3 = 209.0, 208.0
    ax3, ay3 = 96.5, 58.0

    ly_p.raw(f'<polygon points="{ax3:.2f},{ay3:.2f} {bx3:.2f},{by3:.2f} {cx3:.2f},{cy3:.2f}" fill="var(--fill-ok)" stroke="none"/>')
    ly_p.line(ax3, ay3, bx3, by3, stroke="var(--c-curve-3)", width=2.2, cls="curve-line", obstacle=False)
    ly_p.line(ax3, ay3, cx3, cy3, stroke="var(--c-curve-3)", width=2.2, cls="curve-line", obstacle=False)
    ly_p.line(bx3, by3, hx3, hy3, stroke="var(--c-proc)", width=3.4, cls="curve-line", obstacle=False)
    ly_p.line(hx3, hy3, cx3, cy3, stroke="var(--c-curve-2)", width=3.4, cls="curve-line", obstacle=False)
    ly_p.line(ax3, ay3, hx3, hy3, stroke="var(--axis)", width=1.4, dashed=True, cls="guide-line", obstacle=False)
    ly_p.right_angle(hx3, hy3, 0.0, -1.0, 1.0, 0.0, size=8.0, color="var(--axis)")

    ly_p.label(ax3, ay3 - 13.0, "A", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_p.label(bx3 - 6.0, by3 + 16.0, "B", color="var(--c-proc)", font_size=9.5, weight="800", auto_place=False)
    ly_p.label(hx3, hy3 + 16.0, "H", color="var(--axis)", font_size=9.2, weight="800", auto_place=False)
    ly_p.label(cx3 + 8.0, cy3 + 16.0, "C", color="var(--c-curve-2)", font_size=9.5, weight="800", auto_place=False)
    ly_p.label(54.0, 128.0, "c = 13", color="var(--c-curve-3)", font_size=8.8, weight="800", anchor="end", auto_place=False)
    ly_p.label(164.0, 128.0, "b = 15", color="var(--c-curve-3)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_p.label(65.0, 229.0, "BH = 5", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    ly_p.label(153.0, 229.0, "HC = 9", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)

    ly_p.interactive_pt(bx3, by3, "Proyección BH = c·cos(B) = 13·(5/13) = 5 u", color="var(--c-proc)")
    ly_p.interactive_pt(hx3, hy3, "Pie de altura H: a = BC = BH + HC = 5 + 9 = 14 u", color="var(--axis)")
    ly_p.interactive_pt(cx3, cy3, "Proyección HC = b·cos(C) = 15·(9/15) = 9 u", color="var(--c-curve-2)")
    ly_p.interactive_pt(ax3, ay3, "Altura común AH = 12 u (5–12–13 y 9–12–15)", color="var(--c-curve-3)")

    ly_p.raw('<rect x="248" y="34" width="178" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_p.label(337, 58, "Ley de Proyecciones", color="var(--c-curve-2)", font_size=9.4, weight="800", auto_place=False)
    ly_p.label(337, 84, "a = b·cos(C) + c·cos(B)", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_p.label(337, 108, "BH = 5  •  HC = 9", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_p.line(262, 124, 412, 124, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_p.label(337, 146, "a = 5 + 9 = 14 u", color="var(--c-curve-2)", font_size=9.1, weight="800", auto_place=False)
    ly_p.label(337, 174, "Suma del perímetro:", color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
    ly_p.label(337, 194, "2p = (b+c)cosA + (a+c)cosB", color="var(--text-main)", font_size=7.9, weight="700", auto_place=False)
    ly_p.label(337, 212, "     + (a+b)cosC", color="var(--text-main)", font_size=7.9, weight="700", auto_place=False)
    ly_p.label(337, 234, "Si B > 90°, c·cos(B) < 0", color="var(--c-curve-1)", font_size=8.2, weight="800", auto_place=False)

    # Modo 4: Tangentes + Semiángulos e Inradio (△ 3-4-5, p=6, r=1)
    ly_t = cv.add_layer("ley_tan_grp", visible=False)
    ly_t.label(132, 26, "Semiángulo e inradio en △ 3–4–5 (r = 1)", color="var(--c-curve-4)", font_size=9.0, weight="800", auto_place=False)

    # A=(42,212), C=(202,212), B=(202,92) -> scale 40 px/u; I=(162,172), r=40, Tb=(162,212)
    ax4, ay4 = 42.0, 212.0
    cx4, cy4 = 202.0, 212.0
    bx4, by4 = 202.0, 92.0
    ix4, iy4 = 162.0, 172.0
    tbx, tby = 162.0, 212.0

    ly_t.raw(f'<polygon points="{ax4:.2f},{ay4:.2f} {bx4:.2f},{by4:.2f} {cx4:.2f},{cy4:.2f}" fill="var(--fill-info)" stroke="none"/>')
    ly_t.circle(ix4, iy4, 40.0, fill="var(--fill-ok)", stroke="var(--c-curve-2)", width=1.8, cls="curve-line")
    ly_t.curve([(ax4, ay4), (bx4, by4), (cx4, cy4), (ax4, ay4)], color="var(--c-curve-3)", width=2.2)
    ly_t.line(ax4, ay4, ix4, iy4, stroke="var(--c-proc)", width=2.0, dashed=True, cls="guide-line", obstacle=False)
    ly_t.line(ix4, iy4, tbx, tby, stroke="var(--c-curve-2)", width=2.0, cls="curve-line", obstacle=False)
    ly_t.right_angle(tbx, tby, 0.0, -1.0, -1.0, 0.0, size=7.5, color="var(--c-curve-2)")
    ly_t.angle_arc(ax4, ay4, tbx, tby, ix4, iy4, radius=32.0, label="A/2", color="var(--c-proc)")

    ly_t.label(ax4 - 6.0, ay4 + 16.0, "A", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_t.label(bx4 + 6.0, by4 - 10.0, "B", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_t.label(cx4 + 8.0, cy4 + 16.0, "C", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_t.label(ix4 - 11.0, iy4 - 6.0, "I", color="var(--c-curve-4)", font_size=9.2, weight="800", auto_place=False)
    ly_t.label(102.0, 229.0, "p − a = 3", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_t.label(176.0, 195.0, "r=1", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_t.label(108.0, 140.0, "c = 5", color="var(--text-sub)", font_size=8.6, weight="800", auto_place=False)
    ly_t.label(215.0, 152.0, "a = 3", color="var(--text-sub)", font_size=8.6, weight="800", auto_place=False)

    ly_t.interactive_pt(ax4, ay4, "En △AIT (recto en T): tan(A/2) = r / (p − a) = 1/3", color="var(--c-proc)")
    ly_t.interactive_pt(ix4, iy4, "Incentro I: equidistante r = 1 u de los tres lados (p = 6, S = 6)", color="var(--c-curve-4)")
    ly_t.interactive_pt(tbx, tby, "Segmento tangente AT = p − a = 6 − 3 = 3 u", color="var(--c-curve-2)")

    ly_t.raw('<rect x="248" y="34" width="178" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_t.label(337, 56, "Tangentes y Semiángulos", color="var(--c-curve-4)", font_size=9.2, weight="800", auto_place=False)
    ly_t.label(337, 80, "tan((A−B)/2) = ((a−b)/(a+b))cot(C/2)", color="var(--text-main)", font_size=7.6, weight="800", auto_place=False)
    ly_t.label(337, 100, "Ejemplo a=5, b=3, C=60°: √3/4", color="var(--c-curve-3)", font_size=8.0, weight="700", auto_place=False)
    ly_t.line(262, 114, 412, 114, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_t.label(337, 134, "Semiángulos (△ 3–4–5, p=6):", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)
    ly_t.label(337, 154, "sen(A/2) = √((p−b)(p−c)/bc) = 1/√10", color="var(--c-curve-2)", font_size=7.6, weight="800", auto_place=False)
    ly_t.label(337, 174, "cos(A/2) = √(p(p−a)/bc) = 3/√10", color="var(--c-curve-3)", font_size=7.6, weight="800", auto_place=False)
    ly_t.label(337, 196, "tan(A/2) = r / (p − a) = 1/3", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_t.label(337, 224, "A/2 ∈ ⟨0°; 90°⟩ ⇒ signo (+)", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)

    return cv.render()


def render_sim_rosa_nautica() -> str:
    """Simulación 3: Ángulos Horizontales, Cuartos (11°15′), Rosa de 32 direcciones y Opuestas."""
    cv = SvgCanvas(
        "sim_rosa_nautica",
        aria_label="Ángulos horizontales, rumbos, rosa náutica de 32 direcciones y direcciones opuestas",
        formula_pill="Rumbo N65°E ≡ Dirección E25°N  •  Rumbo siempre agudo desde N–S",
        formula_id="lblRosaFormula",
    )

    def draw_compass_cross(ly, cx: float, cy: float, r: float) -> None:
        ly.arrow(cx, cy, cx, cy - r, color="var(--axis)", width=1.6, head=6.5, cls="axis-line")
        ly.arrow(cx, cy, cx, cy + r, color="var(--axis)", width=1.6, head=6.5, cls="axis-line")
        ly.arrow(cx, cy, cx + r, cy, color="var(--axis)", width=1.6, head=6.5, cls="axis-line")
        ly.arrow(cx, cy, cx - r, cy, color="var(--axis)", width=1.6, head=6.5, cls="axis-line")
        ly.label(cx, cy - r - 9.0, "N", color="var(--c-curve-3)", font_size=9.4, weight="800", auto_place=False)
        ly.label(cx, cy + r + 15.0, "S", color="var(--c-curve-3)", font_size=9.4, weight="800", auto_place=False)
        ly.label(cx + r + 10.0, cy + 3.5, "E", color="var(--text-main)", font_size=9.4, weight="800", auto_place=False)
        ly.label(cx - r - 11.0, cy + 3.5, "O", color="var(--text-main)", font_size=9.4, weight="800", auto_place=False)

    # Modo 1: Dirección vs Rumbo (Diap. 6: E25°N == N65°E)
    ly_d = cv.add_layer("rn_dir_grp", visible=True)
    ly_d.label(132, 24, "Dirección vs. Rumbo desde P", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    px1, py1, r1 = 132.0, 148.0, 82.0
    ly_d.circle(px1, py1, r1, fill="none", stroke="var(--border)", width=1.2, dashed=True, cls="curve-line")
    draw_compass_cross(ly_d, px1, py1, r1)

    # Rayo A a 65° desde N hacia E (= 25° sobre E)
    ang_e = math.radians(25.0)
    ax1 = px1 + r1 * 0.96 * math.cos(ang_e)
    ay1 = py1 - r1 * 0.96 * math.sin(ang_e)
    ly_d.arrow(px1, py1, ax1, ay1, color="var(--c-proc)", width=2.4, head=7.0)
    ly_d.angle_arc(px1, py1, px1, py1 - 40.0, ax1, ay1, radius=32.0, label="65°", color="var(--c-curve-1)")
    ly_d.angle_arc(px1, py1, px1 + 44.0, py1, ax1, ay1, radius=42.0, label="25°", color="var(--c-curve-3)")
    ly_d.label(px1 - 10.0, py1 + 14.0, "P", color="var(--text-sub)", font_size=9.0, weight="800", auto_place=False)
    ly_d.label(ax1 + 8.0, ay1 - 8.0, "A", color="var(--c-proc)", font_size=9.6, weight="800", auto_place=False)
    ly_d.interactive_pt(ax1, ay1, "Objeto A: rumbo N65°E (desde N) equivale a dirección E25°N (desde E)", color="var(--c-proc)", allow_float=True)

    ly_d.raw('<rect x="248" y="34" width="178" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_d.label(337, 58, "Regla Dirección vs Rumbo", color="var(--c-curve-3)", font_size=9.3, weight="800", auto_place=False)
    ly_d.box_pill(337, 90, "Rumbo:  N65°E", bg="var(--fill-forbid)", border="var(--c-curve-1)", text_color="var(--c-curve-1)", font_size=9.2, min_width=142, height=24)
    ly_d.box_pill(337, 126, "Dirección:  E25°N", bg="var(--fill-info)", border="var(--c-curve-3)", text_color="var(--c-curve-3)", font_size=9.0, min_width=142, height=24)
    ly_d.label(337, 162, "Complemento: 65° + 25° = 90°", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_d.label(337, 188, "Todo rumbo es dirección,", color="var(--text-sub)", font_size=8.3, weight="700", auto_place=False)
    ly_d.label(337, 206, "pero E25°N NO es rumbo", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)
    ly_d.label(337, 230, "(exige ángulo desde N–S)", color="var(--text-muted)", font_size=8.0, weight="700", auto_place=False)

    # Modo 2: Primer cuadrante y cuartos 11°15' (N 1/4 NE vs NE 1/4 N)
    ly_q = cv.add_layer("rn_cuartos_grp", visible=False)
    ly_q.label(132, 24, "Primer cuadrante: pasos de 11°15′", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)
    oxq, oyq, rq = 54.0, 232.0, 160.0
    ly_q.arrow(oxq, oyq, oxq, oyq - rq, color="var(--axis)", width=1.8, head=7.0, cls="axis-line")
    ly_q.arrow(oxq, oyq, oxq + rq, oyq, color="var(--axis)", width=1.8, head=7.0, cls="axis-line")
    ly_q.label(oxq, oyq - rq - 10.0, "N (0°)", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_q.label(oxq + rq + 10.0, oyq + 4.0, "E", color="var(--axis)", font_size=9.2, weight="800", anchor="start", auto_place=False)

    rays_q = [
        (11.25, "N 1/4 NE", (86.0, 78.0), "var(--c-curve-2)", "N 1/4 NE = N11°15′E (1 paso desde N)"),
        (22.50, "NNE", (120.0, 104.0), "var(--c-curve-3)", "NNE (Norte noreste) = N22°30′E (2 pasos desde N)"),
        (33.75, "NE 1/4 N", (145.0, 128.0), "var(--c-curve-1)", "NE 1/4 N = N33°45′E (parte de 45° y retrocede 11°15′ hacia N)"),
        (45.00, "NE", (168.0, 152.0), "var(--c-proc)", "NE (Noreste) = N45°E (4 pasos = 45° desde N)"),
    ]
    for deg_n, lbl_q, (lx_q, ly_y), col_q, desc_q in rays_q:
        # En cuadrante N->E, ángulo desde eje N en sentido horario: dx=sin, dy=-cos
        rad = math.radians(deg_n)
        rx = oxq + rq * 0.86 * math.sin(rad)
        ry = oyq - rq * 0.86 * math.cos(rad)
        ly_q.line(oxq, oyq, rx, ry, stroke=col_q, width=2.1, cls="curve-line", obstacle=False)
        ly_q.interactive_pt(rx, ry, desc_q, color=col_q)
        ly_q.label(lx_q, ly_y, lbl_q, color=col_q, font_size=8.3, weight="800", anchor="start", auto_place=False)

    ly_q.raw('<rect x="248" y="34" width="178" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_q.label(337, 58, "Lectura y Rumbo (Diap. 11)", color="var(--c-proc)", font_size=9.1, weight="800", auto_place=False)
    ly_q.label(337, 86, "1 división = 360°/32 = 11°15′", color="var(--text-main)", font_size=8.4, weight="800", auto_place=False)
    ly_q.line(262, 102, 412, 102, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_q.label(337, 124, "N 1/4 NE  →  N11°15′E", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_q.label(337, 148, "NNE       →  N22°30′E", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_q.label(337, 172, "NE 1/4 N  →  N33°45′E", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly_q.label(337, 196, "NE        →  N45°E", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    ly_q.label(337, 228, "Trampa: NE 1/4 N retrocede", color="var(--c-curve-1)", font_size=8.1, weight="800", auto_place=False)

    # Modo 3: Rosa Náutica completa de 32 direcciones
    ly_r = cv.add_layer("rn_rosa_grp", visible=False)
    ly_r.label(132, 24, "Rosa Náutica (32 direcciones)", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    cxr, cyr, rr = 132.0, 148.0, 82.0
    ly_r.circle(cxr, cyr, rr, fill="var(--bg-header)", stroke="var(--border)", width=1.2, cls="curve-line")
    ly_r.circle(cxr, cyr, rr * 0.52, fill="none", stroke="var(--border-soft)", width=1.0, dashed=True, cls="curve-line")

    # Sector resaltado 11°15' entre N y N 1/4 NE
    ang_step = math.radians(11.25)
    sx1, sy1 = cxr, cyr - rr * 0.92
    sx2, sy2 = cxr + rr * 0.92 * math.sin(ang_step), cyr - rr * 0.92 * math.cos(ang_step)
    ly_r.raw(
        f'<polygon points="{cxr:.2f},{cyr:.2f} {sx1:.2f},{sy1:.2f} {sx2:.2f},{sy2:.2f}" '
        'fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="1.2"/>'
    )

    for i in range(32):
        th = math.radians(i * 11.25)
        if i % 8 == 0:
            len_k, col_k, w_k = rr * 0.96, "var(--c-curve-3)", 2.1
        elif i % 4 == 0:
            len_k, col_k, w_k = rr * 0.84, "var(--c-curve-1)", 1.7
        elif i % 2 == 0:
            len_k, col_k, w_k = rr * 0.68, "var(--c-curve-2)", 1.3
        else:
            len_k, col_k, w_k = rr * 0.52, "var(--text-muted)", 1.0
        ex, ey = cxr + len_k * math.sin(th), cyr - len_k * math.cos(th)
        ly_r.line(cxr, cyr, ex, ey, stroke=col_k, width=w_k, cls="axis-line", obstacle=False)

    # 8 etiquetas cardinales e intercardinales bien espaciadas
    card8 = [
        (0.0, "N", "var(--c-curve-3)"),
        (45.0, "NE", "var(--c-curve-1)"),
        (90.0, "E", "var(--c-curve-3)"),
        (135.0, "SE", "var(--c-curve-1)"),
        (180.0, "S", "var(--c-curve-3)"),
        (225.0, "SO", "var(--c-curve-1)"),
        (270.0, "O", "var(--c-curve-3)"),
        (315.0, "NO", "var(--c-curve-1)"),
    ]
    for deg_c, name_c, col_c in card8:
        th = math.radians(deg_c)
        lx_c = cxr + (rr + 14.0) * math.sin(th)
        ly_c = cyr - (rr + 14.0) * math.cos(th) + 3.5
        ly_r.label(lx_c, ly_c, name_c, color=col_c, font_size=8.8, weight="800", auto_place=False)

    ly_r.interactive_pt(cxr + 22.0, cyr - 58.0, "Paso elemental entre dos rayos adyacentes = 360° / 32 = 11°15′", color="var(--c-proc)", allow_float=True)

    ly_r.raw('<rect x="248" y="34" width="178" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_r.label(337, 58, "Estructura de 32 Puntos", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)
    ly_r.label(337, 86, "4 Cardinales: N, E, S, O (90°)", color="var(--c-curve-3)", font_size=8.3, weight="800", auto_place=False)
    ly_r.label(337, 108, "4 Laterales: NE, SE, SO, NO (45°)", color="var(--c-curve-1)", font_size=8.1, weight="800", auto_place=False)
    ly_r.label(337, 130, "8 Colaterales: NNE, ENE... (22°30′)", color="var(--c-curve-2)", font_size=7.9, weight="800", auto_place=False)
    ly_r.label(337, 152, "16 Cuartos: X 1/4 Y (11°15′)", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)
    ly_r.line(262, 170, 412, 170, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_r.label(337, 194, "Regla X 1/4 Y:", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    ly_r.label(337, 214, "Parte en X y gira 11°15′ hacia Y", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)
    ly_r.label(337, 234, "8 divisiones por cuadrante", color="var(--text-muted)", font_size=8.0, weight="700", auto_place=False)

    # Modo 4: Direcciones Opuestas (Alternos internos entre ejes N-S paralelos)
    ly_o = cv.add_layer("rn_opuesta_grp", visible=False)
    ly_o.label(132, 24, "Direcciones opuestas (ejes N–S paralelos)", color="var(--text-main)", font_size=8.9, weight="800", auto_place=False)
    ax_o, ay_o = 84.0, 204.0
    bx_o, by_o = 166.0, 90.0

    # Ejes en A
    ly_o.arrow(ax_o, ay_o + 32.0, ax_o, ay_o - 54.0, color="var(--c-curve-3)", width=1.5, head=6.0, cls="axis-line")
    ly_o.line(ax_o - 36.0, ay_o, ax_o + 44.0, ay_o, stroke="var(--border)", width=1.2, dashed=True, cls="axis-line", obstacle=False)
    ly_o.label(ax_o, ay_o - 62.0, "N", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)

    # Ejes en B
    ly_o.arrow(bx_o, by_o - 32.0, bx_o, by_o + 54.0, color="var(--c-curve-1)", width=1.5, head=6.0, cls="axis-line")
    ly_o.line(bx_o - 44.0, by_o, bx_o + 36.0, by_o, stroke="var(--border)", width=1.2, dashed=True, cls="axis-line", obstacle=False)
    ly_o.label(bx_o, by_o + 66.0, "S", color="var(--c-curve-1)", font_size=8.8, weight="800", auto_place=False)

    # Trayectoria AB
    ly_o.line(ax_o, ay_o, bx_o, by_o, stroke="var(--c-proc)", width=2.5, cls="curve-line", obstacle=False)
    ly_o.angle_arc(ax_o, ay_o, ax_o, ay_o - 36.0, bx_o, by_o, radius=28.0, label="36°", color="var(--c-curve-3)")
    ly_o.angle_arc(bx_o, by_o, bx_o, by_o + 36.0, ax_o, ay_o, radius=28.0, label="36°", color="var(--c-curve-1)")

    ly_o.label(ax_o - 14.0, ay_o + 14.0, "A", color="var(--c-curve-3)", font_size=9.5, weight="800", auto_place=False)
    ly_o.label(bx_o + 14.0, by_o - 10.0, "B", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly_o.interactive_pt(ax_o, ay_o, "Desde A se observa a B en rumbo N36°E", color="var(--c-curve-3)")
    ly_o.interactive_pt(bx_o, by_o, "Desde B se observa a A en rumbo opuesto S36°O (alternos internos)", color="var(--c-curve-1)")

    ly_o.raw('<rect x="248" y="34" width="178" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_o.label(337, 58, "Inversión de Observador", color="var(--c-proc)", font_size=9.3, weight="800", auto_place=False)
    ly_o.box_pill(337, 92, "A → B:  N36°E", bg="var(--fill-info)", border="var(--c-curve-3)", text_color="var(--c-curve-3)", font_size=9.0, min_width=142, height=24)
    ly_o.box_pill(337, 128, "B → A:  S36°O", bg="var(--fill-forbid)", border="var(--c-curve-1)", text_color="var(--c-curve-1)", font_size=9.0, min_width=142, height=24)
    ly_o.label(337, 166, "Regla práctica:", color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
    ly_o.label(337, 186, "Invierte N ↔ S y E ↔ O", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_o.label(337, 206, "Conserva el mismo ángulo θ", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_o.label(337, 230, "Ej: N30°E  ↔  S30°O", color="var(--text-muted)", font_size=8.2, weight="700", auto_place=False)

    return cv.render()


CASO_AMBIGUO_JS = r"""
(() => {
  function updateCasoAmbiguo() {
    const el = document.getElementById('sld_lla_a');
    if (!el || !window.SvgPlot2D) return;
    const a = parseFloat(el.value);
    const valLbl = document.getElementById('sld_lla_a_val');
    if (valLbl) valLbl.textContent = `${a.toFixed(1).replace('.', ',')} u`;

    const ax = 46.0, ay = 198.0, sc = 10.5;
    const cx = 136.93, cy = 145.50, hx = 136.93;
    const h = 5.0, b = 10.0;
    const rPx = a * sc;

    // Actualizar arco del compás centrado en C
    const arcEl = document.getElementById('llaArc');
    if (arcEl) {
      const pts = [];
      for (let k = 0; k <= 32; k++) {
        const th = (24.0 + k * (132.0 / 32.0)) * Math.PI / 180.0;
        const px = cx + rPx * Math.cos(th);
        const py = cy + rPx * Math.sin(th);
        pts.push(`${k === 0 ? 'M' : 'L'} ${px.toFixed(2)} ${py.toFixed(2)}`);
      }
      arcEl.setAttribute('d', pts.join(' '));
    }

    const triFill = document.getElementById('llaTriFill');
    const seg1 = document.getElementById('llaSegB1');
    const seg2 = document.getElementById('llaSegB2');
    const pt1 = document.getElementById('llaPtB1');
    const pt2 = document.getElementById('llaPtB2');
    const lbl1 = document.getElementById('llaB1Lbl');
    const lbl2 = document.getElementById('llaB2Lbl');
    const titleEl = document.getElementById('llaBoxTitle');
    const condEl = document.getElementById('llaCondLine');
    const valsEl = document.getElementById('llaValsLine');
    const senEl = document.getElementById('llaSenLine');
    const b1El = document.getElementById('llaB1Line');
    const b2El = document.getElementById('llaB2Line');
    const footEl = document.getElementById('llaFootLine');

    const aStr = a.toFixed(1).replace('.', ',');
    const sinB = h / a;

    if (a < h - 1e-6) {
      // 0 soluciones
      if (arcEl) arcEl.setAttribute('stroke', 'var(--c-curve-1)');
      if (triFill) triFill.setAttribute('visibility', 'hidden');
      if (seg1) seg1.setAttribute('visibility', 'hidden');
      if (seg2) seg2.setAttribute('visibility', 'hidden');
      if (pt1) pt1.setAttribute('visibility', 'hidden');
      if (pt2) pt2.setAttribute('visibility', 'hidden');
      if (lbl1) lbl1.setAttribute('visibility', 'hidden');
      if (lbl2) lbl2.setAttribute('visibility', 'hidden');

      if (titleEl) { titleEl.textContent = '0 soluciones'; titleEl.setAttribute('fill', 'var(--c-curve-1)'); }
      if (condEl) { condEl.textContent = 'a < b·sen(A)'; condEl.setAttribute('fill', 'var(--c-curve-1)'); }
      if (valsEl) valsEl.textContent = `${aStr} < 5,0`;
      if (senEl) senEl.textContent = `sen(B) = ${sinB.toFixed(2).replace('.', ',')} > 1`;
      if (b1El) { b1El.textContent = 'No corta al rayo +'; b1El.setAttribute('fill', 'var(--c-curve-1)'); }
      if (b2El) { b2El.textContent = 'Triángulo imposible'; b2El.setAttribute('fill', 'var(--text-sub)'); }
      if (footEl) footEl.textContent = 'Exige a ≥ h = 5,0 u';
    } else if (Math.abs(a - h) < 1e-6) {
      // 1 solución (recto B=90°)
      const b1x = hx;
      if (arcEl) arcEl.setAttribute('stroke', 'var(--c-proc)');
      if (triFill) { triFill.setAttribute('visibility', 'visible'); triFill.setAttribute('points', `${ax},${ay} ${cx},${cy} ${b1x.toFixed(2)},${ay}`); triFill.setAttribute('fill', 'var(--fill-warn)'); }
      if (seg1) { seg1.setAttribute('visibility', 'visible'); seg1.setAttribute('x2', b1x.toFixed(2)); seg1.setAttribute('stroke', 'var(--c-proc)'); }
      if (seg2) seg2.setAttribute('visibility', 'hidden');
      if (pt1) { pt1.setAttribute('visibility', 'visible'); SvgPlot2D.movePt(pt1, b1x, ay); }
      if (pt2) pt2.setAttribute('visibility', 'hidden');
      if (lbl1) { lbl1.setAttribute('visibility', 'visible'); lbl1.textContent = 'B = H'; lbl1.setAttribute('x', b1x.toFixed(2)); lbl1.setAttribute('fill', 'var(--c-proc)'); }
      if (lbl2) lbl2.setAttribute('visibility', 'hidden');

      if (titleEl) { titleEl.textContent = '1 solución (recto)'; titleEl.setAttribute('fill', 'var(--c-proc)'); }
      if (condEl) { condEl.textContent = 'a = b·sen(A)'; condEl.setAttribute('fill', 'var(--c-proc)'); }
      if (valsEl) valsEl.textContent = `${aStr} = 5,0`;
      if (senEl) senEl.textContent = 'sen(B) = 1,00';
      if (b1El) { b1El.textContent = 'B = 90,0° (único)'; b1El.setAttribute('fill', 'var(--c-proc)'); }
      if (b2El) { b2El.textContent = 'Tangente en H'; b2El.setAttribute('fill', 'var(--text-sub)'); }
      if (footEl) footEl.textContent = '△ABC rectángulo en B';
    } else if (a < b - 1e-6) {
      // 2 soluciones (L-L-A ambiguo)
      const dx = Math.sqrt(a * a - h * h) * sc;
      const b1x = hx + dx;
      const b2x = hx - dx;
      const degB1 = (Math.asin(sinB) * 180.0 / Math.PI);
      const degB2 = 180.0 - degB1;

      if (arcEl) arcEl.setAttribute('stroke', 'var(--c-curve-2)');
      if (triFill) { triFill.setAttribute('visibility', 'visible'); triFill.setAttribute('points', `${ax},${ay} ${cx},${cy} ${b1x.toFixed(2)},${ay}`); triFill.setAttribute('fill', 'var(--fill-ok)'); }
      if (seg1) { seg1.setAttribute('visibility', 'visible'); seg1.setAttribute('x2', b1x.toFixed(2)); seg1.setAttribute('stroke', 'var(--c-curve-2)'); }
      if (seg2) { seg2.setAttribute('visibility', 'visible'); seg2.setAttribute('x2', b2x.toFixed(2)); }
      if (pt1) { pt1.setAttribute('visibility', 'visible'); SvgPlot2D.movePt(pt1, b1x, ay); }
      if (pt2) { pt2.setAttribute('visibility', 'visible'); SvgPlot2D.movePt(pt2, b2x, ay); }
      if (lbl1) { lbl1.setAttribute('visibility', 'visible'); lbl1.textContent = 'B₁'; lbl1.setAttribute('x', b1x.toFixed(2)); lbl1.setAttribute('fill', 'var(--c-curve-2)'); }
      if (lbl2) { lbl2.setAttribute('visibility', 'visible'); lbl2.textContent = 'B₂'; lbl2.setAttribute('x', Math.max(66.0, b2x).toFixed(2)); }

      if (titleEl) { titleEl.textContent = '2 soluciones (L-L-A)'; titleEl.setAttribute('fill', 'var(--c-curve-2)'); }
      if (condEl) { condEl.textContent = 'b·sen(A) < a < b'; condEl.setAttribute('fill', 'var(--c-proc)'); }
      if (valsEl) valsEl.textContent = `5,0 < ${aStr} < 10,0`;
      if (senEl) senEl.textContent = `sen(B) = 5/${aStr} ≈ ${sinB.toFixed(3).replace('.', ',')}`;
      if (b1El) { b1El.textContent = `B₁ ≈ ${degB1.toFixed(1).replace('.', ',')}° (agudo)`; b1El.setAttribute('fill', 'var(--c-curve-2)'); }
      if (b2El) { b2El.textContent = `B₂ ≈ ${degB2.toFixed(1).replace('.', ',')}° (obtuso)`; b2El.setAttribute('fill', 'var(--c-curve-4)'); }
      if (footEl) footEl.textContent = 'B₁ + B₂ = 180°';
    } else {
      // 1 solución (a >= b)
      const dx = Math.sqrt(a * a - h * h) * sc;
      const b1x = hx + dx;
      const degB1 = (Math.asin(sinB) * 180.0 / Math.PI);

      if (arcEl) arcEl.setAttribute('stroke', 'var(--c-curve-2)');
      if (triFill) { triFill.setAttribute('visibility', 'visible'); triFill.setAttribute('points', `${ax},${ay} ${cx},${cy} ${b1x.toFixed(2)},${ay}`); triFill.setAttribute('fill', 'var(--fill-ok)'); }
      if (seg1) { seg1.setAttribute('visibility', 'visible'); seg1.setAttribute('x2', b1x.toFixed(2)); seg1.setAttribute('stroke', 'var(--c-curve-2)'); }
      if (seg2) seg2.setAttribute('visibility', 'hidden');
      if (pt1) { pt1.setAttribute('visibility', 'visible'); SvgPlot2D.movePt(pt1, b1x, ay); }
      if (pt2) pt2.setAttribute('visibility', 'hidden');
      if (lbl1) { lbl1.setAttribute('visibility', 'visible'); lbl1.textContent = 'B₁'; lbl1.setAttribute('x', b1x.toFixed(2)); lbl1.setAttribute('fill', 'var(--c-curve-2)'); }
      if (lbl2) lbl2.setAttribute('visibility', 'hidden');

      if (titleEl) { titleEl.textContent = '1 única solución'; titleEl.setAttribute('fill', 'var(--c-curve-2)'); }
      if (condEl) { condEl.textContent = 'a ≥ b  (A agudo)'; condEl.setAttribute('fill', 'var(--c-curve-2)'); }
      if (valsEl) valsEl.textContent = `${aStr} ≥ 10,0`;
      if (senEl) senEl.textContent = `sen(B) = ${sinB.toFixed(3).replace('.', ',')}`;
      if (b1El) { b1El.textContent = `B₁ ≈ ${degB1.toFixed(1).replace('.', ',')}° (único)`; b1El.setAttribute('fill', 'var(--c-curve-2)'); }
      if (b2El) { b2El.textContent = '2.° corte cae atrás de A'; b2El.setAttribute('fill', 'var(--text-sub)'); }
      if (footEl) footEl.textContent = 'A + (180° − B₁) ≥ 180°';
    }

    const grp = document.getElementById('lla_agudo_grp');
    const pill = document.getElementById('lblLlaFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      const nSol = a < h - 1e-6 ? '0 soluciones' : (Math.abs(a - h) < 1e-6 ? '1 solución (B = 90°)' : (a < b - 1e-6 ? '2 soluciones' : '1 única solución (a ≥ b)'));
      pill.textContent = `A = 30°, b = 10, h = 5  •  a = ${aStr} ⇒ ${nSol}`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['caso_ambiguo'] = updateCasoAmbiguo;
  const sld = document.getElementById('sld_lla_a');
  if (sld) {
    sld.addEventListener('input', updateCasoAmbiguo);
    updateCasoAmbiguo();
  }
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_caso_ambiguo": render_sim_caso_ambiguo,
    "sim_leyes_fundamentales": render_sim_leyes_fundamentales,
    "sim_rosa_nautica": render_sim_rosa_nautica,
}

CONTROLLERS_JS: dict[str, str] = {
    "caso_ambiguo": CASO_AMBIGUO_JS,
}
