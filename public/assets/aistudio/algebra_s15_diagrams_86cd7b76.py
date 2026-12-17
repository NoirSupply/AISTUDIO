#!/usr/bin/env python3
"""
algebra_s15_diagrams.py — Generador determinista de diagramas SVG 2D y controladores
para Álgebra Semana 15 (Sistemas de Ecuaciones Lineales m×n y 2×2).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

from typing import Any

from .svg_components import SvgCanvas, WorldTransform, svg_math_tspans


def _draw_brackets(
    ly: Any,
    x_left: float,
    x_right: float,
    y_top: float,
    y_bot: float,
    color: str = "var(--axis)",
    width: float = 1.8,
) -> None:
    tick = 5.0
    ly.raw(
        f'<path class="axis-line" d="M {x_left + tick:.2f} {y_top:.2f} L {x_left:.2f} {y_top:.2f} '
        f'L {x_left:.2f} {y_bot:.2f} L {x_left + tick:.2f} {y_bot:.2f}" '
        f'fill="none" stroke="{color}" stroke-width="{width}"/>'
    )
    ly.raw(
        f'<path class="axis-line" d="M {x_right - tick:.2f} {y_top:.2f} L {x_right:.2f} {y_top:.2f} '
        f'L {x_right:.2f} {y_bot:.2f} L {x_right - tick:.2f} {y_bot:.2f}" '
        f'fill="none" stroke="{color}" stroke-width="{width}"/>'
    )


def render_sim_matriz_equivalencia() -> str:
    cv = SvgCanvas(
        "sim_matriz_equivalencia",
        aria_label="Matriz aumentada, sistemas equivalentes por filas y restricción de matriz nula",
        formula_pill="A' = P A,  b' = P b  (P invertible)   ⇒   mismo conjunto solución",
        formula_id="lblMatEqFormula",
    )

    # Modo 0: Matriz aumentada y sistemas equivalentes (Diap. 4, 5, 10, 27)
    ly_a = cv.add_layer("eq_aumento_grp", visible=True)
    ly_a.label(
        220,
        26,
        "Matriz aumentada [A | b] y equivalencia por filas (Diap. 5, 10, 27)",
        color="var(--text-main)",
        font_size=9.0,
        weight="800",
        auto_place=False,
    )

    # Caja izquierda: sistema original
    ly_a.raw(
        '<rect x="14" y="42" width="132" height="142" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>'
    )
    ly_a.label(80, 62, "Sistema 2×2", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_a.label(80, 92, "5x − 2y = 4", color="var(--text-main)", font_size=8.9, weight="700", auto_place=False)
    ly_a.label(80, 114, "3x + y = 9", color="var(--text-main)", font_size=8.9, weight="700", auto_place=False)
    ly_a.line(30, 134, 130, 134, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_a.label(80, 158, "Forma:  AX = b", color="var(--c-proc)", font_size=8.5, weight="800", auto_place=False)

    # Flecha sistema -> matriz aumentada
    ly_a.arrow(150, 112, 184, 112, color="var(--c-curve-3)", width=2.2, head=6.5)
    ly_a.label(167, 96, "[A | b]", color="var(--c-curve-3)", font_size=8.0, weight="800", auto_place=False)

    # Caja derecha: equivalencia por filas
    ly_a.raw(
        '<rect x="188" y="42" width="238" height="142" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>'
    )
    ly_a.label(307, 62, "Equivalencia:  f_{1} → f_{1} + 2f_{2}", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)

    # Matriz [A | b]
    _draw_brackets(ly_a, 202, 276, 76, 128, color="var(--c-curve-3)", width=1.7)
    ly_a.line(252, 78, 252, 126, stroke="var(--guide)", width=1.2, dashed=True, cls="guide-line", obstacle=False)
    ly_a.label(216, 95, "5", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
    ly_a.label(238, 95, "−2", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
    ly_a.label(264, 95, "4", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_a.label(216, 118, "3", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
    ly_a.label(238, 118, "1", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
    ly_a.label(264, 118, "9", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)

    # Flecha P invertible
    ly_a.arrow(282, 102, 314, 102, color="var(--c-proc)", width=2.2, head=6.5)
    ly_a.label(298, 88, "P·", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)

    # Matriz [A' | b']
    _draw_brackets(ly_a, 320, 412, 76, 128, color="var(--c-curve-2)", width=1.7)
    ly_a.line(380, 78, 380, 126, stroke="var(--guide)", width=1.2, dashed=True, cls="guide-line", obstacle=False)
    ly_a.label(337, 95, "11", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    ly_a.label(364, 95, "0", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    ly_a.label(396, 95, "22", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_a.label(337, 118, "3", color="var(--text-sub)", font_size=8.8, weight="700", auto_place=False)
    ly_a.label(364, 118, "1", color="var(--text-sub)", font_size=8.8, weight="700", auto_place=False)
    ly_a.label(396, 118, "9", color="var(--text-sub)", font_size=8.8, weight="700", auto_place=False)

    ly_a.label(307, 158, "P = [1 2; 0 1] invertible  ⇒  A' = PA,  b' = Pb", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    ly_a.interactive_pt(
        298,
        102,
        "Multiplicar por la izquierda por P invertible equivale a operar filas y conserva el C.S.",
        color="var(--c-proc)",
    )

    # Panel inferior de cierre
    ly_a.raw(
        '<rect x="14" y="196" width="412" height="72" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_a.label(220, 220, "11x = 22  ⇒  x = 2,    3(2) + y = 9  ⇒  y = 3", color="var(--text-main)", font_size=8.9, weight="700", auto_place=False)
    ly_a.label(220, 246, "Mismo conjunto solución:  C.S. = {(2, 3)}", color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)

    # Modo 1: Sistemas 3x2 Compatible vs Incompatible (Diap. 7 y 8)
    ly_c = cv.add_layer("eq_comp3x2_grp", visible=False)
    ly_c.label(220, 26, "Sistemas 3×2 oficiales: compatible vs. incompatible (Diap. 7 y 8)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    # Panel superior: Compatible (Diap. 7)
    ly_c.raw('<rect x="16" y="40" width="408" height="106" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_c.label(220, 58, "Compatible (Diap. 7):   x+2y=3,   2x+y=3,   x+y=2", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)
    _draw_brackets(ly_c, 34, 144, 68, 134, color="var(--axis)", width=1.6)
    ly_c.line(112, 70, 112, 132, stroke="var(--guide)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    for ry, rvals in ((83, ("1", "2", "3")), (103, ("2", "1", "3")), (123, ("1", "1", "2"))):
        ly_c.label(54, ry, rvals[0], color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
        ly_c.label(86, ry, rvals[1], color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
        ly_c.label(128, ry, rvals[2], color="var(--c-proc)", font_size=8.4, weight="700", auto_place=False)

    ly_c.arrow(154, 101, 194, 101, color="var(--c-curve-2)", width=2.2, head=6.5)
    _draw_brackets(ly_c, 204, 322, 68, 134, color="var(--c-curve-2)", width=1.6)
    ly_c.line(284, 70, 284, 132, stroke="var(--guide)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    for ry, rvals, col in (
        (83, ("1", "2", "3"), "var(--text-main)"),
        (103, ("0", "−3", "−3"), "var(--text-main)"),
        (123, ("0", "0", "0"), "var(--c-curve-2)"),
    ):
        ly_c.label(224, ry, rvals[0], color=col, font_size=8.4, weight="700", auto_place=False)
        ly_c.label(258, ry, rvals[1], color=col, font_size=8.4, weight="700", auto_place=False)
        ly_c.label(303, ry, rvals[2], color=col, font_size=8.4, weight="800", auto_place=False)

    ly_c.label(374, 92, "Fila 0 = 0", color="var(--c-curve-2)", font_size=8.3, weight="800", auto_place=False)
    ly_c.label(374, 114, "C.S. = {(1, 1)}", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_c.interactive_pt(174, 101, "Tercera ecuación es combinación de las dos primeras (0 = 0): sistema compatible", color="var(--c-curve-2)")

    # Panel inferior: Incompatible (Diap. 8)
    ly_c.raw('<rect x="16" y="158" width="408" height="108" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.3"/>')
    ly_c.label(220, 176, "Incompatible (Diap. 8):   x+2y=6,   2x+y=6,   x+y=0", color="var(--c-curve-1)", font_size=8.5, weight="800", auto_place=False)
    _draw_brackets(ly_c, 34, 144, 186, 252, color="var(--axis)", width=1.6)
    ly_c.line(112, 188, 112, 250, stroke="var(--guide)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    for ry, rvals in ((201, ("1", "2", "6")), (221, ("2", "1", "6")), (241, ("1", "1", "0"))):
        ly_c.label(54, ry, rvals[0], color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
        ly_c.label(86, ry, rvals[1], color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
        ly_c.label(128, ry, rvals[2], color="var(--c-proc)", font_size=8.4, weight="700", auto_place=False)

    ly_c.arrow(154, 219, 194, 219, color="var(--c-curve-1)", width=2.2, head=6.5)
    _draw_brackets(ly_c, 204, 322, 186, 252, color="var(--c-curve-1)", width=1.6)
    ly_c.line(284, 188, 284, 250, stroke="var(--guide)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    for ry, rvals, col in (
        (201, ("1", "2", "6"), "var(--text-main)"),
        (221, ("0", "−3", "−6"), "var(--text-main)"),
        (241, ("0", "0", "−4"), "var(--c-curve-1)"),
    ):
        ly_c.label(224, ry, rvals[0], color=col, font_size=8.4, weight="700", auto_place=False)
        ly_c.label(258, ry, rvals[1], color=col, font_size=8.4, weight="700", auto_place=False)
        ly_c.label(303, ry, rvals[2], color=col, font_size=8.4, weight="800", auto_place=False)

    ly_c.label(374, 210, "0 = −4  (¡!)", color="var(--c-curve-1)", font_size=8.3, weight="800", auto_place=False)
    ly_c.label(374, 232, "C.S. = ∅", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_c.interactive_pt(174, 219, "Fila contradictoria [0  0 | −4] implica 0 = −4 (absurdo): sistema incompatible", color="var(--c-curve-1)")

    # Modo 2: Trampa A = 0_{2x2} (Diap. 19)
    ly_t = cv.add_layer("eq_trampa_a0_grp", visible=False)
    ly_t.label(220, 26, "Restricción A ≠ 0_{2×2} en el criterio con Δ, Δ_{x}, Δ_{y} (Diap. 19)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly_t.box_pill(
        220,
        54,
        "Si A = 0_{2×2}, siempre da Δ = Δ_{x} = Δ_{y} = 0  (el criterio no decide)",
        bg="var(--fill-warn)",
        border="var(--c-proc)",
        text_color="var(--c-proc)",
        font_size=8.4,
        min_width=400,
        height=22,
    )

    ly_t.raw('<rect x="18" y="80" width="192" height="184" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_t.label(114, 102, "Subcaso  b = (0, 0)^{T}", color="var(--c-curve-2)", font_size=8.9, weight="800", auto_place=False)
    ly_t.label(114, 132, "0x + 0y = 0", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
    ly_t.label(114, 152, "0x + 0y = 0", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
    ly_t.label(114, 184, "Δ = Δ_{x} = Δ_{y} = 0", color="var(--text-sub)", font_size=8.5, weight="700", auto_place=False)
    ly_t.label(114, 212, "C.S. = R^{2}  (infinitas)", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    ly_t.interactive_pt(114, 242, "Todo par (x, y) ∈ R² satisface 0 = 0", color="var(--c-curve-2)", allow_float=True)

    ly_t.raw('<rect x="230" y="80" width="192" height="184" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.3"/>')
    ly_t.label(326, 102, "Subcaso  b ≠ (0, 0)^{T}", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_t.label(326, 132, "0x + 0y = 1", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
    ly_t.label(326, 152, "0x + 0y = 0", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
    ly_t.label(326, 184, "Δ = Δ_{x} = Δ_{y} = 0", color="var(--text-sub)", font_size=8.5, weight="700", auto_place=False)
    ly_t.label(326, 212, "C.S. = ∅  (incompatible)", color="var(--c-curve-1)", font_size=9.0, weight="800", auto_place=False)
    ly_t.interactive_pt(326, 242, "Aunque Δ = Δx = Δy = 0, la ecuación 0 = 1 es imposible", color="var(--c-curve-1)", allow_float=True)

    return cv.render()


def render_sim_geo_2x2() -> str:
    cv = SvgCanvas(
        "sim_geo_2x2",
        aria_label="Interpretación geométrica de sistemas lineales 2x2: secantes, coincidentes y paralelas",
        formula_pill="b_{2} = 2  ⇒  P_{0} = (3, 1)  •  Δ = −2 ≠ 0",
        formula_id="lblGeo2x2Formula",
    )

    # Modo 0 (slider sld_b2_2x2 en [-2, 0, 2, 4], default 2): Compatible Determinado
    ly_d = cv.add_layer("geo_det_grp", visible=True)
    ly_d.raw(
        '<text id="geoDetTitle" class="svg-lbl" x="220" y="25" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.0" font-weight="800">'
        'Compatible Determinado: L₁: x + y = 4  y  L₂: x − y = 2  (secantes)</text>'
    )

    wt = WorldTransform(xmin=-1.2, xmax=5.4, ymin=-1.4, ymax=5.2, px0=46.0, py0=44.0, px1=278.0, py1=250.0)
    ox, oy = wt.to_px(0.0, 0.0)

    # Grilla discreta
    for gv in (0, 2, 4):
        gx, _ = wt.to_px(float(gv), 0.0)
        ly_d.line(gx, wt.py0, gx, wt.py1, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        if gv != 0:
            ly_d.label(gx, oy + 12, str(gv), color="var(--text-sub)", font_size=8.0, weight="600", auto_place=False)
        _, gy = wt.to_px(0.0, float(gv))
        ly_d.line(wt.px0, gy, wt.px1, gy, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        if gv != 0:
            ly_d.label(ox - 7, gy + 3, str(gv), color="var(--text-sub)", font_size=8.0, weight="600", anchor="end", auto_place=False)

    ly_d.arrow(ox, wt.py1, ox, wt.py0 - 8.0, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_d.arrow(wt.px0, oy, wt.px1 + 8.0, oy, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_d.label(ox + 8, wt.py0 - 5, "y", color="var(--axis)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_d.label(wt.px1 + 8, oy + 12, "x", color="var(--axis)", font_size=8.8, weight="800", anchor="end", auto_place=False)

    # L1: x + y = 4 -> (-0.8, 4.8) a (5.0, -1.0)
    l1_a = wt.to_px(-0.8, 4.8)
    l1_b = wt.to_px(5.0, -1.0)
    ly_d.curve([l1_a, l1_b], color="var(--c-curve-3)", width=2.4)
    ly_d.label(l1_a[0] + 18, l1_a[1] + 2, "L_{1}", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)

    # L2 inicial (b2 = 2): x - y = 2 -> (0.8, -1.2) a (5.2, 3.2)
    l2_a = wt.to_px(0.8, -1.2)
    l2_b = wt.to_px(5.2, 3.2)
    ly_d.raw(
        f'<path id="geoL2Path" class="curve-line" d="M {l2_a[0]:.2f} {l2_a[1]:.2f} L {l2_b[0]:.2f} {l2_b[1]:.2f}" '
        'fill="none" stroke="var(--c-curve-1)" stroke-width="2.4"/>'
    )
    ly_d.raw(
        f'<text id="geoL2Lbl" class="svg-lbl" x="{l2_b[0] - 8:.2f}" y="{l2_b[1] - 9:.2f}" text-anchor="middle" '
        f'fill="var(--c-curve-1)" font-size="8.6" font-weight="800">{svg_math_tspans("L_{2}", 8.6)}</text>'
    )

    # Punto de intersección inicial (3, 1)
    ipx, ipy = wt.to_px(3.0, 1.0)
    ly_d.raw(f'<line id="geoGuideV" class="guide-line" x1="{ipx:.2f}" y1="{ipy:.2f}" x2="{ipx:.2f}" y2="{oy:.2f}" stroke="var(--c-proc)" stroke-width="1.2" stroke-dasharray="3,3"/>')
    ly_d.raw(f'<line id="geoGuideH" class="guide-line" x1="{ipx:.2f}" y1="{ipy:.2f}" x2="{ox:.2f}" y2="{ipy:.2f}" stroke="var(--c-proc)" stroke-width="1.2" stroke-dasharray="3,3"/>')
    ly_d.interactive_pt(
        ipx,
        ipy,
        "Única intersección P₀ = (3, 1): Δ = −2 ≠ 0",
        color="var(--c-curve-2)",
        pt_id="geoInterPt",
    )
    ly_d.raw(
        f'<text id="geoInterLbl" class="svg-lbl" x="{ipx + 14:.2f}" y="{ipy - 14:.2f}" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.8" font-weight="800">(3, 1)</text>'
    )

    # Panel lateral derecho
    ly_d.raw('<rect x="294" y="42" width="132" height="214" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_d.label(360, 62, "Criterio 2×2", color="var(--c-curve-3)", font_size=8.9, weight="800", auto_place=False)
    ly_d.label(360, 86, "1/1 ≠ 1/(−1)", color="var(--text-main)", font_size=8.5, weight="700", auto_place=False)
    ly_d.label(360, 112, "Δ = −2 ≠ 0", color="var(--c-curve-2)", font_size=8.7, weight="800", auto_place=False)
    ly_d.raw(
        f'<text id="geoDetDx" class="svg-lbl" x="360" y="140" text-anchor="middle" '
        f'fill="var(--text-sub)" font-size="8.5" font-weight="700">{svg_math_tspans("Δ_{x} = −6", 8.5)}</text>'
    )
    ly_d.raw(
        f'<text id="geoDetDy" class="svg-lbl" x="360" y="162" text-anchor="middle" '
        f'fill="var(--text-sub)" font-size="8.5" font-weight="700">{svg_math_tspans("Δ_{y} = −2", 8.5)}</text>'
    )
    ly_d.line(308, 178, 412, 178, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_d.raw(
        '<text id="geoDetSol" class="svg-lbl" x="360" y="204" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.8" font-weight="800">C.S. = {(3, 1)}</text>'
    )
    ly_d.label(360, 234, "Rectas secantes", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)

    # Modo 1: Compatible Indeterminado (Diap. 17)
    ly_i = cv.add_layer("geo_indet_grp", visible=False)
    ly_i.label(220, 25, "Compatible Indeterminado: rectas coincidentes (Diap. 17)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    wti = WorldTransform(xmin=-0.8, xmax=5.2, ymin=-0.8, ymax=3.6, px0=46.0, py0=44.0, px1=278.0, py1=250.0)
    oxi, oyi = wti.to_px(0.0, 0.0)
    for gv in (2, 4):
        gx, _ = wti.to_px(float(gv), 0.0)
        ly_i.line(gx, wti.py0, gx, wti.py1, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_i.label(gx, oyi + 12, str(gv), color="var(--text-sub)", font_size=8.0, weight="600", auto_place=False)
    for gv in (1, 2, 3):
        _, gy = wti.to_px(0.0, float(gv))
        ly_i.line(wti.px0, gy, wti.px1, gy, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_i.label(oxi - 7, gy + 3, str(gv), color="var(--text-sub)", font_size=8.0, weight="600", anchor="end", auto_place=False)

    ly_i.arrow(oxi, wti.py1, oxi, wti.py0 - 8.0, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_i.arrow(wti.px0, oyi, wti.px1 + 8.0, oyi, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_i.label(oxi + 8, wti.py0 - 5, "y", color="var(--axis)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_i.label(wti.px1 + 8, oyi + 12, "x", color="var(--axis)", font_size=8.8, weight="800", anchor="end", auto_place=False)

    # x + 2y = 4 y 2x + 4y = 8 coincidentes
    ci_a = wti.to_px(-0.6, 2.3)
    ci_b = wti.to_px(4.8, -0.4)
    ly_i.line(ci_a[0], ci_a[1], ci_b[0], ci_b[1], stroke="var(--c-curve-3)", width=5.0, cls="curve-line", opacity=0.45, obstacle=False)
    ly_i.line(ci_a[0], ci_a[1], ci_b[0], ci_b[1], stroke="var(--c-curve-1)", width=2.0, dashed=True, cls="curve-line", obstacle=False)
    ly_i.label(184, 96, "L_{1} ≡ L_{2}", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)

    for xv, yv, lbl_s, dx_l, dy_l in ((1, 1.5, "(1, 3/2)", 18, -12), (2, 1, "(2, 1)", 16, -12), (3, 0.5, "(3, 1/2)", 18, -12)):
        px_i, py_i = wti.to_px(float(xv), float(yv))
        ly_i.interactive_pt(px_i, py_i, f"{lbl_s} pertenece a ambas rectas coincidentes", color="var(--c-curve-2)")
        ly_i.label(px_i + dx_l, py_i + dy_l, lbl_s, color="var(--c-curve-2)", font_size=7.9, weight="800", auto_place=False)

    ly_i.raw('<rect x="294" y="42" width="132" height="214" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.2"/>')
    ly_i.label(360, 62, "Proporcionales", color="var(--c-curve-2)", font_size=8.7, weight="800", auto_place=False)
    ly_i.label(360, 88, "x + 2y = 4", color="var(--c-curve-3)", font_size=8.3, weight="700", auto_place=False)
    ly_i.label(360, 108, "2x + 4y = 8", color="var(--c-curve-1)", font_size=8.3, weight="700", auto_place=False)
    ly_i.label(360, 136, "1/2 = 2/4 = 4/8", color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)
    ly_i.label(360, 164, "Δ = Δ_{x} = Δ_{y} = 0", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_i.label(360, 186, "(A ≠ 0_{2×2})", color="var(--text-muted)", font_size=7.9, weight="700", auto_place=False)
    ly_i.label(360, 218, "Infinitas soluciones", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_i.label(360, 238, "(4 − 2t, t), t ∈ R", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    # Modo 2: Sistema Incompatible (Diap. 18)
    ly_p = cv.add_layer("geo_incomp_grp", visible=False)
    ly_p.label(220, 25, "Sistema Incompatible: rectas paralelas disjuntas (Diap. 18)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    wtp = WorldTransform(xmin=-0.8, xmax=5.6, ymin=-0.8, ymax=3.8, px0=46.0, py0=44.0, px1=278.0, py1=250.0)
    oxp, oyp = wtp.to_px(0.0, 0.0)
    for gv in (2, 4):
        gx, _ = wtp.to_px(float(gv), 0.0)
        ly_p.line(gx, wtp.py0, gx, wtp.py1, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_p.label(gx, oyp + 12, str(gv), color="var(--text-sub)", font_size=8.0, weight="600", auto_place=False)
    for gv in (1, 2, 3):
        _, gy = wtp.to_px(0.0, float(gv))
        ly_p.line(wtp.px0, gy, wtp.px1, gy, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_p.label(oxp - 7, gy + 3, str(gv), color="var(--text-sub)", font_size=8.0, weight="600", anchor="end", auto_place=False)

    ly_p.arrow(oxp, wtp.py1, oxp, wtp.py0 - 8.0, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_p.arrow(wtp.px0, oyp, wtp.px1 + 8.0, oyp, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_p.label(oxp + 8, wtp.py0 - 5, "y", color="var(--axis)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_p.label(wtp.px1 + 8, oyp + 12, "x", color="var(--axis)", font_size=8.8, weight="800", anchor="end", auto_place=False)

    # L1: x + 2y = 4
    p1_a = wtp.to_px(-0.6, 2.3)
    p1_b = wtp.to_px(4.8, -0.4)
    ly_p.curve([p1_a, p1_b], color="var(--c-curve-3)", width=2.4)
    ly_p.label(p1_b[0] - 12, p1_b[1] + 15, "L_{1}", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)

    # L2: 2x + 4y = 10 (x + 2y = 5)
    p2_a = wtp.to_px(-0.6, 2.8)
    p2_b = wtp.to_px(5.2, -0.1)
    ly_p.curve([p2_a, p2_b], color="var(--c-curve-1)", width=2.4)
    ly_p.label(p2_b[0] - 10, p2_b[1] - 12, "L_{2}", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)

    g1 = wtp.to_px(1.5, 1.25)
    g2 = wtp.to_px(1.5, 1.75)
    ly_p.line(g1[0], g1[1], g2[0], g2[1], stroke="var(--c-proc)", width=1.6, dashed=True, cls="cota-line", obstacle=False)
    ly_p.interactive_pt(g1[0], g1[1], "En L₁: x + 2y = 4", color="var(--c-curve-3)")
    ly_p.interactive_pt(g2[0], g2[1], "En L₂: x + 2y = 5 (paralela disjunta, sin intersección)", color="var(--c-curve-1)")

    ly_p.raw('<rect x="294" y="42" width="132" height="214" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.2"/>')
    ly_p.label(360, 62, "Paralelas", color="var(--c-curve-1)", font_size=8.7, weight="800", auto_place=False)
    ly_p.label(360, 88, "x + 2y = 4", color="var(--c-curve-3)", font_size=8.3, weight="700", auto_place=False)
    ly_p.label(360, 108, "2x + 4y = 10", color="var(--c-curve-1)", font_size=8.3, weight="700", auto_place=False)
    ly_p.label(360, 136, "1/2 = 2/4 ≠ 4/10", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)
    ly_p.label(360, 164, "Δ = 0", color="var(--text-main)", font_size=8.5, weight="800", auto_place=False)
    ly_p.label(360, 186, "Δ_{x} = −4 ≠ 0", color="var(--c-curve-1)", font_size=8.3, weight="800", auto_place=False)
    ly_p.label(360, 218, "Sin intersección", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)
    ly_p.label(360, 238, "C.S. = ∅", color="var(--c-curve-1)", font_size=9.2, weight="800", auto_place=False)

    return cv.render()


def render_sim_homogeneo_param() -> str:
    cv = SvgCanvas(
        "sim_homogeneo_param",
        aria_label="Sistemas lineales homogéneos 2x2 y análisis paramétrico",
        formula_pill="AX = 0 siempre incluye X = 0 (trivial)   ⇒   nunca es incompatible",
        formula_id="lblHomParamFormula",
    )

    # Modo 0: Homogéneo solución trivial única
    ly_t = cv.add_layer("hom_trivial_grp", visible=True)
    ly_t.label(220, 25, "Sistema Homogéneo AX = 0: solución trivial única (Δ ≠ 0)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    wt = WorldTransform(xmin=-2.8, xmax=2.8, ymin=-2.8, ymax=2.8, px0=46.0, py0=44.0, px1=278.0, py1=250.0)
    ox, oy = wt.to_px(0.0, 0.0)
    for gv in (-2, -1, 1, 2):
        gx, _ = wt.to_px(float(gv), 0.0)
        ly_t.line(gx, wt.py0, gx, wt.py1, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_t.label(gx, oy + 12, str(gv).replace("-", "−"), color="var(--text-sub)", font_size=7.8, weight="600", auto_place=False)
        _, gy = wt.to_px(0.0, float(gv))
        ly_t.line(wt.px0, gy, wtx := wt.px1, gy, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_t.label(ox - 7, gy + 3, str(gv).replace("-", "−"), color="var(--text-sub)", font_size=7.8, weight="600", anchor="end", auto_place=False)

    ly_t.arrow(ox, wt.py1, ox, wt.py0 - 8.0, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_t.arrow(wt.px0, oy, wt.px1 + 8.0, oy, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_t.label(ox + 8, wt.py0 - 5, "y", color="var(--axis)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_t.label(wt.px1 + 8, oy + 12, "x", color="var(--axis)", font_size=8.8, weight="800", anchor="end", auto_place=False)

    # L1: x - y = 0 -> (-2.4, -2.4) a (2.4, 2.4)
    t1_a = wt.to_px(-2.4, -2.4)
    t1_b = wt.to_px(2.4, 2.4)
    ly_t.curve([t1_a, t1_b], color="var(--c-curve-3)", width=2.4)
    ly_t.label(t1_b[0] - 14, t1_b[1] - 6, "x−y=0", color="var(--c-curve-3)", font_size=8.0, weight="800", auto_place=False)

    # L2: 2x + y = 0 -> (-1.2, 2.4) a (1.2, -2.4)
    t2_a = wt.to_px(-1.2, 2.4)
    t2_b = wt.to_px(1.2, -2.4)
    ly_t.curve([t2_a, t2_b], color="var(--c-curve-1)", width=2.4)
    ly_t.label(t2_a[0] - 12, t2_a[1] - 6, "2x+y=0", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)

    ly_t.interactive_pt(ox, oy, "Única solución (0, 0): la solución trivial siempre satisface AX = 0", color="var(--c-curve-2)")
    ly_t.label(ox + 22, oy - 12, "(0, 0)", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)

    ly_t.raw('<rect x="294" y="42" width="132" height="214" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.2"/>')
    ly_t.label(360, 62, "Solución trivial", color="var(--c-curve-2)", font_size=8.7, weight="800", auto_place=False)
    ly_t.label(360, 88, "x − y = 0", color="var(--c-curve-3)", font_size=8.4, weight="700", auto_place=False)
    ly_t.label(360, 108, "2x + y = 0", color="var(--c-curve-1)", font_size=8.4, weight="700", auto_place=False)
    ly_t.label(360, 138, "Δ = 3 ≠ 0", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_t.label(360, 166, "Δ_{x} = Δ_{y} = 0", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)
    ly_t.label(360, 200, "Todo homogéneo", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_t.label(360, 218, "es compatible", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_t.label(360, 240, "C.S. = {(0, 0)}", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)

    # Modo 1: Homogéneo soluciones no triviales (Δ = 0)
    ly_nt = cv.add_layer("hom_notrivial_grp", visible=False)
    ly_nt.label(220, 25, "Homogéneo con Δ = 0 (A ≠ 0): infinitas soluciones no triviales", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    oxn, oyn = wt.to_px(0.0, 0.0)
    for gv in (-2, -1, 1, 2):
        gx, _ = wt.to_px(float(gv), 0.0)
        ly_nt.line(gx, wt.py0, gx, wt.py1, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_nt.label(gx, oyn + 12, str(gv).replace("-", "−"), color="var(--text-sub)", font_size=7.8, weight="600", auto_place=False)
        _, gy = wt.to_px(0.0, float(gv))
        ly_nt.line(wt.px0, gy, wt.px1, gy, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_nt.label(oxn - 7, gy + 3, str(gv).replace("-", "−"), color="var(--text-sub)", font_size=7.8, weight="600", anchor="end", auto_place=False)

    ly_nt.arrow(oxn, wt.py1, oxn, wt.py0 - 8.0, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_nt.arrow(wt.px0, oyn, wt.px1 + 8.0, oyn, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_nt.label(oxn + 8, wt.py0 - 5, "y", color="var(--axis)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_nt.label(wt.px1 + 8, oyn + 12, "x", color="var(--axis)", font_size=8.8, weight="800", anchor="end", auto_place=False)

    # x - 2y = 0 y 2x - 4y = 0
    nt_a = wt.to_px(-2.6, -1.3)
    nt_b = wt.to_px(2.6, 1.3)
    ly_nt.line(nt_a[0], nt_a[1], nt_b[0], nt_b[1], stroke="var(--c-curve-3)", width=5.0, cls="curve-line", opacity=0.45, obstacle=False)
    ly_nt.line(nt_a[0], nt_a[1], nt_b[0], nt_b[1], stroke="var(--c-proc)", width=2.0, dashed=True, cls="curve-line", obstacle=False)

    for xv, yv, lbl_s, dx_l, dy_l, col in (
        (-2, -1, "(−2, −1)", 0, -14, "var(--c-proc)"),
        (0, 0, "(0, 0)", 18, -14, "var(--c-curve-2)"),
        (2, 1, "(2, 1)", 0, -14, "var(--c-proc)"),
    ):
        px_n, py_n = wt.to_px(float(xv), float(yv))
        ly_nt.interactive_pt(px_n, py_n, f"{lbl_s} satisface x − 2y = 0 y 2x − 4y = 0", color=col)
        ly_nt.label(px_n + dx_l, py_n + dy_l, lbl_s, color=col, font_size=8.0, weight="800", auto_place=False)

    ly_nt.raw('<rect x="294" y="42" width="132" height="214" rx="10" fill="var(--bg-header)" stroke="var(--c-proc)" stroke-width="1.2"/>')
    ly_nt.label(360, 62, "No triviales", color="var(--c-proc)", font_size=8.7, weight="800", auto_place=False)
    ly_nt.label(360, 88, "x − 2y = 0", color="var(--c-curve-3)", font_size=8.4, weight="700", auto_place=False)
    ly_nt.label(360, 108, "2x − 4y = 0", color="var(--c-proc)", font_size=8.4, weight="700", auto_place=False)
    ly_nt.label(360, 138, "Δ = 0  (A ≠ 0)", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    ly_nt.label(360, 168, "Recta por el origen", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)
    ly_nt.label(360, 200, "C.S. = {(2t, t)}", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)
    ly_nt.label(360, 222, "t ∈ R (infinitas)", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    # Modo 2: Análisis paramétrico con n (Diap. 23)
    ly_p = cv.add_layer("hom_param_n_grp", visible=False)
    ly_p.label(220, 25, "Análisis paramétrico en n (Diap. 23):  Δ(n) = −(n − 3)(n + 8)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly_p.box_pill(
        220,
        54,
        "Sistema:   3x + (n − 1)y = 12   y   (n + 6)x + 6y = n",
        bg="var(--fill-info)",
        border="var(--c-curve-3)",
        text_color="var(--c-curve-3)",
        font_size=8.5,
        min_width=392,
        height=22,
    )

    # Recta de parámetro n en [-12, 8] -> px in [36, 404], y=114
    def n_to_x(nv: float) -> float:
        return 36.0 + ((nv + 12.0) / 20.0) * 368.0

    ly_p.line(32, 114, 408, 114, stroke="var(--c-curve-3)", width=2.4, cls="axis-line", obstacle=False)
    ly_p.raw('<polygon points="24,114 33,110 33,118" fill="var(--c-curve-3)"/>')
    ly_p.raw('<polygon points="416,114 407,110 407,118" fill="var(--c-curve-3)"/>')

    xn8 = n_to_x(-8.0)
    xn3 = n_to_x(3.0)
    xmid = n_to_x(-2.5)
    ly_p.label(xn8, 92, "n = −8", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    ly_p.label(xn3, 92, "n = 3", color="var(--c-curve-1)", font_size=8.8, weight="800", auto_place=False)
    ly_p.label(xmid, 92, "n ∉ {−8, 3}", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)

    ly_p.interactive_pt(xn8, 114, "n = −8: Δ = Δx = Δy = 0 con A ≠ 0 ⇒ infinitas soluciones", color="var(--c-curve-2)")
    ly_p.interactive_pt(xmid, 114, "n ∉ {−8, 3}: Δ ≠ 0 ⇒ solución única", color="var(--c-curve-3)")
    ly_p.interactive_pt(xn3, 114, "n = 3: Δ = 0 pero Δx = 66 ≠ 0 ⇒ sistema incompatible", color="var(--c-curve-1)")

    ly_p.label(xn8, 136, "Infinitas", color="var(--c-curve-2)", font_size=8.0, weight="800", auto_place=False)
    ly_p.label(xmid, 136, "Solución única", color="var(--c-curve-3)", font_size=8.0, weight="800", auto_place=False)
    ly_p.label(xn3, 136, "C.S. = ∅", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)

    # Cajas inferiores de verificación
    ly_p.raw('<rect x="16" y="156" width="196" height="110" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.2"/>')
    ly_p.label(114, 178, "Caso  n = −8", color="var(--c-curve-2)", font_size=8.9, weight="800", auto_place=False)
    ly_p.label(114, 202, "3/(−2) = (−9)/6 = 12/(−8)", color="var(--text-main)", font_size=8.3, weight="700", auto_place=False)
    ly_p.label(114, 224, "Rectas coincidentes", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)
    ly_p.label(114, 246, "C.S. = {(3y + 4, y)}", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)

    ly_p.raw('<rect x="228" y="156" width="196" height="110" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.2"/>')
    ly_p.label(326, 178, "Caso  n = 3", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_p.label(326, 202, "3/9 = 2/6 ≠ 12/3", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_p.label(326, 224, "Δ = 0,  Δ_{x} = 66 ≠ 0", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)
    ly_p.label(326, 246, "C.S. = ∅  (paralelas)", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)

    return cv.render()


GEO_2X2_JS = r"""
(() => {
  function updateGeo2x2() {
    const bEl = document.getElementById('sld_b2_2x2');
    if (!bEl || !window.SvgPlot2D) return;
    const b2 = Math.round(parseFloat(bEl.value));
    const valLbl = document.getElementById('sld_b2_2x2_val');
    if (valLbl) valLbl.textContent = b2 < 0 ? `−${Math.abs(b2)}` : String(b2);

    // L1: x + y = 4 ; L2: x - y = b2 -> Det = -2, x0 = (4 + b2)/2, y0 = (4 - b2)/2
    const x0 = (4 + b2) / 2;
    const y0 = (4 - b2) / 2;
    const dxVal = -4 - b2;
    const dyVal = b2 - 4;

    const wt = SvgPlot2D.worldTransform(-1.2, 5.4, -1.4, 5.2, 46.0, 44.0, 278.0, 250.0);
    const [ox, oy] = wt.toPx(0.0, 0.0);
    const [ipx, ipy] = wt.toPx(x0, y0);

    // Segmento de L2: y = x - b2 dentro de x in [-1.1, 5.3] e y in [-1.3, 5.1]
    const xStart = Math.max(-1.1, -1.3 + b2);
    const xEnd = Math.min(5.3, 5.1 + b2);
    const [lx1, ly1] = wt.toPx(xStart, xStart - b2);
    const [lx2, ly2] = wt.toPx(xEnd, xEnd - b2);

    const l2Path = document.getElementById('geoL2Path');
    const l2Lbl = document.getElementById('geoL2Lbl');
    const gV = document.getElementById('geoGuideV');
    const gH = document.getElementById('geoGuideH');
    const pt = document.getElementById('geoInterPt');
    const ptLbl = document.getElementById('geoInterLbl');
    const titleEl = document.getElementById('geoDetTitle');
    const dxEl = document.getElementById('geoDetDx');
    const dyEl = document.getElementById('geoDetDy');
    const solEl = document.getElementById('geoDetSol');

    if (l2Path) l2Path.setAttribute('d', `M ${lx1.toFixed(2)} ${ly1.toFixed(2)} L ${lx2.toFixed(2)} ${ly2.toFixed(2)}`);
    if (l2Lbl) {
      SvgPlot2D.clampLabel(l2Lbl, lx2 - 8, ly2 - 9, 54, 270, 52, 240);
    }
    SvgPlot2D.movePt(pt, ipx, ipy);
    if (gV) {
      gV.setAttribute('x1', ipx.toFixed(2));
      gV.setAttribute('y1', ipy.toFixed(2));
      gV.setAttribute('x2', ipx.toFixed(2));
      gV.setAttribute('y2', oy.toFixed(2));
    }
    if (gH) {
      gH.setAttribute('x1', ipx.toFixed(2));
      gH.setAttribute('y1', ipy.toFixed(2));
      gH.setAttribute('x2', ox.toFixed(2));
      gH.setAttribute('y2', ipy.toFixed(2));
    }
    const fmt = (v) => (v < 0 ? `−${Math.abs(v)}` : String(v));
    const bStr = fmt(b2);
    const xStr = fmt(x0);
    const yStr = fmt(y0);
    if (pt) {
      pt.setAttribute('data-title', `Única intersección P₀ = (${xStr}, ${yStr}): Δ = −2 ≠ 0`);
    }
    if (ptLbl) {
      ptLbl.textContent = `(${xStr}, ${yStr})`;
      SvgPlot2D.clampLabel(ptLbl, ipx + 16, ipy - 14, 62, 266, 54, 240);
    }
    if (titleEl) {
      titleEl.textContent = `Compatible Determinado: L₁: x + y = 4  y  L₂: x − y = ${bStr}  (secantes)`;
    }
    if (dxEl) {
      dxEl.innerHTML = `Δ<tspan dy="2.2" font-size="6.3">x</tspan><tspan dy="-2.2">&#8203;</tspan> = ${fmt(dxVal)}`;
    }
    if (dyEl) {
      dyEl.innerHTML = `Δ<tspan dy="2.2" font-size="6.3">y</tspan><tspan dy="-2.2">&#8203;</tspan> = ${fmt(dyVal)}`;
    }
    if (solEl) {
      solEl.textContent = `C.S. = {(${xStr}, ${yStr})}`;
    }

    const grp = document.getElementById('geo_det_grp');
    const pill = document.getElementById('lblGeo2x2Formula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.innerHTML = `b<tspan dy="2.2" font-size="6.6">2</tspan><tspan dy="-2.2">&#8203;</tspan> = ${bStr}  ⇒  P<tspan dy="2.2" font-size="6.6">0</tspan><tspan dy="-2.2">&#8203;</tspan> = (${xStr}, ${yStr})  •  Δ = −2 ≠ 0`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['geo_2x2'] = updateGeo2x2;
  const sld = document.getElementById('sld_b2_2x2');
  if (sld) {
    sld.addEventListener('input', updateGeo2x2);
    updateGeo2x2();
  }
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_matriz_equivalencia": render_sim_matriz_equivalencia,
    "sim_geo_2x2": render_sim_geo_2x2,
    "sim_homogeneo_param": render_sim_homogeneo_param,
}

CONTROLLERS_JS: dict[str, str] = {
    "geo_2x2": GEO_2X2_JS,
}
