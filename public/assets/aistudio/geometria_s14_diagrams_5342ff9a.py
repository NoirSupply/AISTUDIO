#!/usr/bin/env python3
"""
geometria_s14_diagrams.py — Generador determinista de diagramas SVG 2D y controladores
para Geometría Semana 14 (Ángulo Diedro, Ángulo Poliedro y Ángulo Triedro).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

import math
from typing import Any

from .svg_components import (
    SvgCanvas,
    svg_math_tspans,
)


def render_sim_diedro_proyeccion() -> str:
    cv = SvgCanvas(
        "sim_diedro_proyeccion",
        aria_label="Ángulo diedro P-AB-Q, ángulo plano rectilíneo, planos perpendiculares y proyección ortogonal S_P = S cos θ",
        formula_pill="m(P–AB–Q) = m∠MON = α  •  0° < α < 180°",
        formula_id="lblDiedroFormula",
    )

    # ------------------------------------------------------------------
    # Modo 1: Ángulo diedro P-AB-Q, ángulo plano ∠MON y plano bisector
    # ------------------------------------------------------------------
    ly1 = cv.add_layer("diedro_rect_grp", visible=True)
    ly1.label(
        220,
        26,
        "Ángulo diedro P–AB–Q, ángulo plano ∠MON y bisector",
        color="var(--text-main)",
        font_size=9.1,
        weight="800",
        auto_place=False,
    )

    # Coordenadas de diedro en perspectiva oblicua
    ax, ay = 114.0, 198.0
    bx, by = 228.0, 134.0
    ox, oy = 171.0, 166.0

    # Cara P (semiplano horizontal hacia la derecha)
    p_fr = (284.0, 222.0)
    p_br = (398.0, 158.0)
    ly1.raw(
        f'<polygon class="iso-plane" points="{ax},{ay} {bx},{by} {p_br[0]},{p_br[1]} {p_fr[0]},{p_fr[1]}" '
        'fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.5"/>'
    )
    ly1.label(358, 174, "Cara P", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)

    # Cara Q (semiplano inclinado hacia arriba)
    q_ft = (130.0, 96.0)
    q_bt = (244.0, 32.0)
    ly1.raw(
        f'<polygon class="iso-plane" points="{ax},{ay} {bx},{by} {q_bt[0]},{q_bt[1]} {q_ft[0]},{q_ft[1]}" '
        'fill="var(--fill-purple)" stroke="var(--c-curve-4)" stroke-width="1.5"/>'
    )
    ly1.label(198, 72, "Cara Q", color="var(--c-curve-4)", font_size=8.8, weight="800", auto_place=False)

    # Plano bisector (semiplano intermedio en dorado suave)
    b_ft = (212.0, 148.0)
    b_bt = (326.0, 84.0)
    ly1.raw(
        f'<polygon class="iso-plane" points="{ax},{ay} {bx},{by} {b_bt[0]},{b_bt[1]} {b_ft[0]},{b_ft[1]}" '
        'fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="1.2" stroke-dasharray="4,3"/>'
    )

    # Arista común AB
    ly1.arrow(ax - 12, ay + 6.7, bx + 16, by - 9.0, color="var(--text-main)", width=2.3, head=7.0, cls="axis-line")
    ly1.label(96, 206, "A", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    ly1.label(250, 121, "B", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    ly1.label(116, 174, "Arista", color="var(--text-muted)", font_size=7.9, weight="700", anchor="end", auto_place=False)

    # Rayos del ángulo plano OM ⊂ P y ON ⊂ Q perpendiculares a AB
    mx, my = 290.0, 184.0
    nx, ny = 184.0, 92.0
    rx, ry = 266.0, 118.0
    ly1.arrow(ox, oy, mx, my, color="var(--c-curve-2)", width=2.2, head=6.5, cls="arrow-line")
    ly1.arrow(ox, oy, nx, ny, color="var(--c-curve-2)", width=2.2, head=6.5, cls="arrow-line")
    ly1.line(ox, oy, rx, ry, stroke="var(--c-proc)", width=1.6, dashed=True, cls="guide-line", obstacle=False)

    # Marcas de perpendicularidad respecto a OB
    ly1.right_angle(ox, oy, bx - ox, by - oy, mx - ox, my - oy, size=8.5, color="var(--c-curve-2)")
    ly1.right_angle(ox, oy, bx - ox, by - oy, nx - ox, ny - oy, size=8.5, color="var(--c-curve-2)")

    # Arco del ángulo plano α = m∠MON
    ly1.angle_arc(ox, oy, mx, my, nx, ny, radius=30.0, label="α", color="var(--c-curve-2)")

    ly1.label(302, 189, "M", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    ly1.label(172, 92, "N", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    ly1.label(330, 96, "Bisector (α/2)", color="var(--c-proc)", font_size=8.2, weight="800", anchor="start", auto_place=False)
    ly1.label(155, 166, "O", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)

    ly1.interactive_pt(ox, oy, "Vértice O ∈ AB: OM ⊥ AB y ON ⊥ AB determinan el ángulo plano ∠MON", color="var(--c-proc)")
    ly1.interactive_pt(mx, my, "OM ⊂ P y OM ⊥ AB: el plano(MON) es perpendicular a la arista AB", color="var(--c-curve-2)", allow_float=True)
    ly1.interactive_pt(rx, ry, "Plano bisector: divide al diedro en α/2 y todo punto suyo equidista de P y Q", color="var(--c-proc)", allow_float=True)

    ly1.box_pill(
        220,
        254,
        "OM ⊥ AB y ON ⊥ AB  ⇒  Plano(MON) ⊥ AB  •  Bisector: d(X, P) = d(X, Q)",
        bg="var(--bg-header)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.4,
        min_width=400,
        height=22,
    )

    # ------------------------------------------------------------------
    # Modo 2: Planos perpendiculares (P ⊥ Q) — Teoremas 1 y 2
    # ------------------------------------------------------------------
    ly2 = cv.add_layer("diedro_perp_grp", visible=False)
    ly2.label(
        220,
        26,
        "Planos perpendiculares (P ⊥ Q): Teoremas 1 y 2",
        color="var(--text-main)",
        font_size=9.1,
        weight="800",
        auto_place=False,
    )

    # Plano P horizontal
    ly2.raw(
        '<polygon class="iso-plane" points="48,208 164,146 394,146 278,208" '
        'fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.5"/>'
    )
    ly2.label(76, 198, "P", color="var(--c-curve-3)", font_size=9.6, weight="800", auto_place=False)

    # Plano Q vertical secante en AB
    pax, pay = 136.0, 208.0
    pbx, pby = 252.0, 146.0
    ly2.raw(
        f'<polygon class="iso-plane" points="{pax},{pay} {pbx},{pby} 252,44 136,106" '
        'fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.5"/>'
    )
    ly2.label(154, 114, "Q", color="var(--c-curve-2)", font_size=9.6, weight="800", auto_place=False)

    # Arista AB = P ∩ Q
    ly2.line(pax - 10, pay + 5.3, pbx + 12, pby - 6.4, stroke="var(--text-main)", width=2.0, cls="axis-line", obstacle=False)
    ly2.label(122, 212, "A", color="var(--text-main)", font_size=8.8, weight="800", auto_place=False)
    ly2.label(264, 143, "B", color="var(--text-main)", font_size=8.8, weight="800", auto_place=False)

    # Recta L ⊂ Q con L ⊥ AB en O, y recta auxiliar OT ⊂ P con OT ⊥ AB
    pox, poy = 194.0, 177.0
    pcx, pcy = 194.0, 74.0
    ptx, pty = 314.0, 177.0
    ly2.arrow(pox, 198.0, pcx, pcy, color="var(--c-curve-1)", width=2.3, head=7.0, cls="arrow-line")
    ly2.arrow(pox, poy, ptx, pty, color="var(--c-proc)", width=2.0, head=6.5, cls="arrow-line")
    ly2.right_angle(pox, poy, 0.0, -1.0, 1.0, 0.0, size=9.5, color="var(--c-proc)")
    ly2.right_angle(pox, poy, 0.0, -1.0, pbx - pox, pby - poy, size=8.5, color="var(--c-curve-1)")

    ly2.label(182, 78, "L", color="var(--c-curve-1)", font_size=9.2, weight="800", auto_place=False)
    ly2.label(183, 102, "C", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly2.label(181, 173, "O", color="var(--text-main)", font_size=8.8, weight="800", auto_place=False)
    ly2.label(322, 180, "T", color="var(--c-proc)", font_size=9.0, weight="800", anchor="start", auto_place=False)

    ly2.interactive_pt(pox, poy, "O = L ∩ AB: Trazando OT ⊂ P con OT ⊥ AB, m∠COT = 90°", color="var(--c-proc)")
    ly2.interactive_pt(194.0, 118.0, "L ⊥ OA y L ⊥ OT (dos secantes en P) ⇒ L ⊥ P", color="var(--c-curve-1)")

    ly2.box_pill(
        220,
        232,
        "Teorema 1:  P ⊥ Q, L ⊂ Q, L ⊥ AB   ⇒   L ⊥ P",
        bg="var(--fill-forbid)",
        border="var(--c-curve-1)",
        text_color="var(--c-curve-1)",
        font_size=8.5,
        min_width=396,
        height=21,
    )
    ly2.box_pill(
        220,
        259,
        "Teorema 2:  L ⊥ P  y  L ⊂ Q   ⇒   Q ⊥ P  (m∠COT = 90°)",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.5,
        min_width=396,
        height=21,
    )

    # ------------------------------------------------------------------
    # Modo 3: Proyección ortogonal S_P = S cos(θ) (controlado por sld_theta)
    # ------------------------------------------------------------------
    ly3 = cv.add_layer("diedro_proy_grp", visible=False)
    ly3.raw(
        '<text id="proyTitle" class="svg-lbl" x="220" y="26" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.0" font-weight="800">'
        'Proyección ortogonal (θ = 60°): S<tspan dy="2.2" font-size="6.8">P</tspan>'
        '<tspan dy="-2.2">&#8203;</tspan> = S · cos 60° = 0,50 S</text>'
    )

    # Plano de proyección P fijo
    ly3.raw(
        '<polygon class="iso-plane" points="50,222 126,174 394,174 318,222" '
        'fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.5"/>'
    )
    ly3.label(66, 212, "P", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)

    # Arista de intersección H0..H1
    ly3.line(86, 222, 162, 174, stroke="var(--text-main)", width=1.8, cls="axis-line", obstacle=False)

    # Elementos dinámicos de plano Q, región S, proyección S_P y rayos verticales (valores iniciales θ = 60°)
    th0 = math.radians(60.0)
    h0 = (86.0, 222.0)
    dv = (76.0, -48.0)
    ux = 192.0 * math.cos(th0)
    uy = -142.0 * math.sin(th0)

    def pt_q(u: float, v: float) -> tuple[float, float]:
        return (h0[0] + v * dv[0] + u * ux, h0[1] + v * dv[1] + u * uy)

    def pt_p(u: float, v: float) -> tuple[float, float]:
        return (h0[0] + v * dv[0] + u * ux, h0[1] + v * dv[1])

    q_corners = [pt_q(0.0, 0.0), pt_q(0.0, 1.0), pt_q(1.0, 1.0), pt_q(1.0, 0.0)]
    q_pts_str = " ".join(f"{x:.2f},{y:.2f}" for x, y in q_corners)
    ly3.raw(
        f'<polygon id="proyPlaneQ" class="iso-plane" points="{q_pts_str}" '
        'fill="var(--fill-purple)" stroke="var(--c-curve-4)" stroke-width="1.5"/>'
    )

    uv_poly = [(0.24, 0.20), (0.78, 0.16), (0.84, 0.72), (0.28, 0.78)]
    s_pts = [pt_q(u, v) for u, v in uv_poly]
    sp_pts = [pt_p(u, v) for u, v in uv_poly]

    # Rayos ortogonales verticales
    for idx_r, ((qx_r, qy_r), (px_r, py_r)) in enumerate(zip(s_pts, sp_pts)):
        ly3.raw(
            f'<line id="proyRay{idx_r}" class="guide-line" x1="{qx_r:.2f}" y1="{qy_r:.2f}" '
            f'x2="{px_r:.2f}" y2="{py_r:.2f}" stroke="var(--guide)" stroke-width="1.2" stroke-dasharray="3,3"/>'
        )

    ly3.raw(
        f'<polygon id="proyPolySP" class="iso-plane" points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in sp_pts)}" '
        'fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.7"/>'
    )
    ly3.raw(
        f'<line id="proySegCollapse" class="curve-line" x1="101.20" y1="212.40" x2="145.28" y2="184.56" '
        'stroke="var(--c-curve-1)" stroke-width="3.0" visibility="hidden"/>'
    )
    ly3.raw(
        f'<polygon id="proyPolyS" class="iso-plane" points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in s_pts)}" '
        'fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="1.7"/>'
    )

    # Etiquetas de S, S_P, Q y ángulo θ
    cx_s = sum(p[0] for p in s_pts) / 4.0
    cy_s = sum(p[1] for p in s_pts) / 4.0
    cx_sp = sum(p[0] for p in sp_pts) / 4.0
    cy_sp = sum(p[1] for p in sp_pts) / 4.0
    ly3.raw(
        f'<text id="proyLblS" class="svg-lbl" x="{cx_s:.2f}" y="{cy_s + 3:.2f}" text-anchor="middle" '
        'fill="var(--c-proc)" font-size="10.0" font-weight="800">S</text>'
    )
    sp_inner = svg_math_tspans("S_P", base_size=9.8)
    ly3.raw(
        f'<text id="proyLblSP" class="svg-lbl" x="{cx_sp:.2f}" y="{cy_sp + 3:.2f}" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="9.8" font-weight="800">{sp_inner}</text>'
    )
    ly3.raw(
        f'<text id="proyLblQ" class="svg-lbl" x="{q_corners[2][0] - 12:.2f}" y="{q_corners[2][1] + 15:.2f}" '
        'text-anchor="end" fill="var(--c-curve-4)" font-size="9.0" font-weight="800">Q</text>'
    )
    ly3.raw(
        '<path id="proyArcTheta" class="arc-line" d="M 116.00 222.00 A 30.00 30.00 0 0 0 101.00 196.02" '
        'fill="none" stroke="var(--c-curve-1)" stroke-width="1.8"/>'
    )
    ly3.raw(
        '<text id="proyLblTheta" class="svg-lbl" x="114.00" y="236.00" text-anchor="middle" '
        'fill="var(--c-curve-1)" font-size="8.9" font-weight="800">θ = 60°</text>'
    )

    ly3.interactive_pt(
        sp_pts[1][0],
        sp_pts[1][1],
        "S_P = S cos θ para 0° ≤ θ < 90°; si Q ⊥ P (θ = 90°), colapsa a un segmento (área 0)",
        color="var(--c-curve-2)",
        pt_id="proyPtSP",
        allow_float=True,
    )

    ly3.raw(
        '<text id="proyReadout" class="svg-lbl" x="220" y="256" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.9" font-weight="800">'
        'θ = 60°  ⇒  cos 60° = 0,500  ⇒  Proyección conserva el 50 % del área</text>'
    )

    return cv.render()


def render_sim_poliedro_convexo() -> str:
    cv = SvgCanvas(
        "sim_poliedro_convexo",
        aria_label="Ángulo poliedro convexo, no convexo y cota de suma de caras menor a 360 grados",
        formula_pill="Ángulo poliedro convexo  ⇒  0° < ∑ c_i < 360°",
        formula_id="lblPoliedroFormula",
    )

    # ------------------------------------------------------------------
    # Modo 1: Ángulo poliedro convexo O-A1A2A3A4 (Diap. 4 y 6)
    # ------------------------------------------------------------------
    ly_c = cv.add_layer("pol_conv_grp", visible=True)
    ly_c.label(
        220,
        26,
        "Ángulo poliedro convexo: polígono secante convexo",
        color="var(--text-main)",
        font_size=9.1,
        weight="800",
        auto_place=False,
    )

    ox, oy = 220.0, 56.0
    a1 = (98.0, 174.0)
    a2 = (188.0, 218.0)
    a3 = (342.0, 178.0)
    a4 = (254.0, 134.0)

    # Relleno de caras frontales
    ly_c.raw(
        f'<polygon class="iso-plane" points="{ox},{oy} {a1[0]},{a1[1]} {a2[0]},{a2[1]}" '
        'fill="var(--fill-info)" stroke="none"/>'
    )
    ly_c.raw(
        f'<polygon class="iso-plane" points="{ox},{oy} {a2[0]},{a2[1]} {a3[0]},{a3[1]}" '
        'fill="var(--fill-ok)" stroke="none"/>'
    )
    ly_c.raw(
        f'<polygon class="iso-plane" points="{a1[0]},{a1[1]} {a2[0]},{a2[1]} {a3[0]},{a3[1]} {a4[0]},{a4[1]}" '
        'fill="var(--fill-warn)" stroke="none"/>'
    )

    # Arista posterior OA4 discontinua y polígono secante
    ly_c.line(ox, oy, a4[0], a4[1], stroke="var(--guide)", width=1.4, dashed=True, cls="guide-line", obstacle=False)
    ly_c.line(a1[0], a1[1], a4[0], a4[1], stroke="var(--c-curve-1)", width=1.4, dashed=True, cls="guide-line", obstacle=False)
    ly_c.line(a4[0], a4[1], a3[0], a3[1], stroke="var(--c-curve-1)", width=1.4, dashed=True, cls="guide-line", obstacle=False)
    ly_c.line(a1[0], a1[1], a2[0], a2[1], stroke="var(--c-curve-1)", width=1.9, cls="curve-line")
    ly_c.line(a2[0], a2[1], a3[0], a3[1], stroke="var(--c-curve-1)", width=1.9, cls="curve-line")

    # Rayos OA1, OA2, OA3 prolongados
    for vx, vy in (a1, a2, a3):
        dx, dy = vx - ox, vy - oy
        ly_c.arrow(ox, oy, ox + dx * 1.14, oy + dy * 1.14, color="var(--c-curve-3)", width=2.0, head=6.5, cls="arrow-line")

    # Arcos de caras a y b en O
    ly_c.angle_arc(ox, oy, a1[0], a1[1], a2[0], a2[1], radius=38.0, label="a", color="var(--c-proc)")
    ly_c.angle_arc(ox, oy, a2[0], a2[1], a3[0], a3[1], radius=38.0, label="b", color="var(--c-curve-2)")

    ly_c.label(220, 44, "O (vértice)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly_c.label(78, 186, "A_1", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_c.label(182, 236, "A_2", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_c.label(362, 188, "A_3", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_c.label(266, 128, "A_4", color="var(--text-sub)", font_size=8.6, weight="800", auto_place=False)

    ly_c.interactive_pt(ox, oy, "Vértice O: todas las caras confluyen sin llegar a 360°", color="var(--c-proc)")
    ly_c.interactive_pt(a2[0], a2[1], "Polígono secante A₁A₂A₃A₄ convexo ⇒ ángulo poliedro convexo", color="var(--c-curve-1)")

    ly_c.box_pill(
        220,
        257,
        "Polígono A_1A_2A_3A_4 convexo  ⇒  0° < a + b + c + d < 360°",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.6,
        min_width=392,
        height=22,
    )

    # ------------------------------------------------------------------
    # Modo 2: Ángulo poliedro NO convexo (Diap. 5 y 31)
    # ------------------------------------------------------------------
    ly_nc = cv.add_layer("pol_noconv_grp", visible=False)
    ly_nc.label(
        220,
        26,
        "Ángulo poliedro NO convexo: ∑ c_i puede ser ≥ 360°",
        color="var(--text-main)",
        font_size=9.1,
        weight="800",
        auto_place=False,
    )

    n1 = (90.0, 174.0)
    n2 = (168.0, 224.0)
    n3 = (220.0, 176.0)
    n4 = (278.0, 222.0)
    n5 = (352.0, 166.0)
    n6 = (232.0, 134.0)

    ly_nc.raw(
        f'<polygon class="iso-plane" points="{n1[0]},{n1[1]} {n2[0]},{n2[1]} {n3[0]},{n3[1]} {n4[0]},{n4[1]} {n5[0]},{n5[1]} {n6[0]},{n6[1]}" '
        'fill="var(--fill-forbid)" stroke="none"/>'
    )
    ly_nc.line(ox, oy, n6[0], n6[1], stroke="var(--guide)", width=1.3, dashed=True, cls="guide-line", obstacle=False)
    ly_nc.line(n1[0], n1[1], n6[0], n6[1], stroke="var(--c-curve-1)", width=1.3, dashed=True, cls="guide-line", obstacle=False)
    ly_nc.line(n6[0], n6[1], n5[0], n5[1], stroke="var(--c-curve-1)", width=1.3, dashed=True, cls="guide-line", obstacle=False)
    ly_nc.curve([n1, n2, n3, n4, n5], color="var(--c-curve-1)", width=2.0, obstacle=True)

    for vx, vy in (n1, n2, n3, n4, n5):
        dx, dy = vx - ox, vy - oy
        col_r = "var(--c-curve-1)" if (vx, vy) == n3 else "var(--c-curve-3)"
        ly_nc.arrow(ox, oy, ox + dx * 1.10, oy + dy * 1.10, color=col_r, width=1.9, head=6.0, cls="arrow-line")

    ly_nc.label(220, 44, "O", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    ly_nc.label(74, 182, "A_1", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_nc.label(162, 240, "A_2", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_nc.label(220, 160, "A_3", color="var(--c-curve-1)", font_size=8.8, weight="800", auto_place=False)
    ly_nc.label(284, 238, "A_4", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_nc.label(368, 174, "A_5", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)

    ly_nc.interactive_pt(n3[0], n3[1], "Vértice entrante A₃: el polígono secante es no convexo (ángulo > 180°)", color="var(--c-curve-1)")

    ly_nc.box_pill(
        220,
        259,
        "No convexo: ∑c_i NO está acotada a < 360° (ej. 8 caras de 40° = 320° ó ≥ 360°)",
        bg="var(--fill-forbid)",
        border="var(--c-curve-1)",
        text_color="var(--c-curve-1)",
        font_size=8.2,
        min_width=404,
        height=22,
    )

    # ------------------------------------------------------------------
    # Modo 3: Despliegue plano y límite 360° (slider sld_ncaras: 3..9, 40° c/u)
    # ------------------------------------------------------------------
    ly_d = cv.add_layer("pol_cota_grp", visible=False)
    ly_d.raw(
        '<text id="polFanTitle" class="svg-lbl" x="220" y="26" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.0" font-weight="800">'
        'Despliegue plano de n = 4 caras iguales de 40°  ⇒  ∑ c<tspan dy="2.2" font-size="6.8">i</tspan>'
        '<tspan dy="-2.2">&#8203;</tspan> = 160° &lt; 360°</text>'
    )

    cx_f, cy_f, r_f = 134.0, 148.0, 82.0
    ly_d.circle(cx_f, cy_f, r_f, fill="none", stroke="var(--guide)", width=1.4, dashed=True)
    ly_d.raw(f'<path id="polFanWedges" class="iso-plane" d="" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.6"/>')
    ly_d.raw(f'<g id="polFanSpokes"></g>')
    ly_d.circle(cx_f, cy_f, 4.5, fill="var(--c-proc)", stroke="var(--node-stroke)", width=1.6)
    ly_d.label(cx_f - 10, cy_f - 6, "O", color="var(--c-proc)", font_size=9.2, weight="800", anchor="end", auto_place=False)
    ly_d.raw(
        f'<text id="polGapLbl" class="svg-lbl" x="{cx_f + 42:.1f}" y="{cy_f + 38:.1f}" text-anchor="middle" '
        'fill="var(--c-proc)" font-size="8.6" font-weight="800">Holgura: 200°</text>'
    )

    # Panel derecho de diagnóstico
    ly_d.raw(
        '<rect x="234" y="54" width="188" height="176" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_d.label(328, 76, "Cierre en el vértice O", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)
    ly_d.raw(
        '<text id="polStatN" class="svg-lbl" x="328" y="106" text-anchor="middle" '
        'fill="var(--text-main)" font-size="8.8" font-weight="700">n = 4 caras × 40°</text>'
    )
    ly_d.raw(
        '<text id="polStatSum" class="svg-lbl" x="328" y="134" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="9.4" font-weight="800">Suma = 160° &lt; 360°</text>'
    )
    ly_d.raw(
        '<text id="polStatGap" class="svg-lbl" x="328" y="162" text-anchor="middle" '
        'fill="var(--c-proc)" font-size="8.7" font-weight="700">Déficit angular: 200°</text>'
    )
    ly_d.raw(
        '<text id="polStatVerdict" class="svg-lbl" x="328" y="198" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.4" font-weight="800">Sí cierra en el espacio (convexo)</text>'
    )
    ly_d.interactive_pt(
        cx_f,
        cy_f - r_f,
        "Si la suma de caras alcanza 360°, el abanico queda plano y deja de formar ángulo poliedro",
        color="var(--c-proc)",
        allow_float=True,
    )

    ly_d.box_pill(
        220,
        258,
        "En n = 9 (9×40° = 360°) se aplana: exige estrictamente ∑c_i < 360°",
        bg="var(--bg-header)",
        border="var(--border)",
        text_color="var(--text-sub)",
        font_size=8.3,
        min_width=396,
        height=21,
    )

    return cv.render()


def render_sim_triedro_suplementario() -> str:
    cv = SvgCanvas(
        "sim_triedro_suplementario",
        aria_label="Cotas de las caras del ángulo triedro, triedro polar suplementario y diedros rectos",
        formula_pill="|a − b| < c < mín(a + b, 360° − a − b)  •  a = 80°, b = 115°",
        formula_id="lblTriedroFormula",
    )

    # ------------------------------------------------------------------
    # Modo 1: Cotas de las caras y criterio mayor cara ↔ mayor diedro
    # ------------------------------------------------------------------
    ly_1 = cv.add_layer("tr_caras_grp", visible=True)
    ly_1.raw(
        '<text id="trCarasTitle" class="svg-lbl" x="220" y="26" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.0" font-weight="800">'
        'Cotas de la 3.ª cara c dados a = 80° y b = 115°</text>'
    )

    # Panel izquierdo: esquema del triedro O-ABC
    ly_1.raw('<rect x="20" y="40" width="184" height="122" rx="9" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    tox, toy = 44.0, 102.0
    ta = (164.0, 96.0)
    tb = (154.0, 144.0)
    tc = (146.0, 58.0)
    ly_1.raw(f'<polygon class="iso-plane" points="{tox},{toy} {tc[0]},{tc[1]} {tb[0]},{tb[1]}" fill="var(--fill-info)" stroke="none"/>')
    ly_1.arrow(tox, toy, tc[0], tc[1], color="var(--c-curve-3)", width=2.0, head=5.5, cls="arrow-line")
    ly_1.arrow(tox, toy, tb[0], tb[1], color="var(--c-curve-3)", width=2.0, head=5.5, cls="arrow-line")
    ly_1.arrow(tox, toy, ta[0], ta[1], color="var(--c-curve-2)", width=1.8, head=5.5, dashed=True, cls="guide-line")
    ly_1.label(34, 106, "O", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly_1.label(172, 100, "A", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_1.label(164, 148, "B", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_1.label(155, 61, "C", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_1.raw('<text id="trCaraALbl" class="svg-lbl" x="98" y="138" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.4" font-weight="800">a=80°</text>')
    ly_1.raw('<text id="trCaraBLbl" class="svg-lbl" x="96" y="75" text-anchor="middle" fill="var(--c-curve-4)" font-size="8.4" font-weight="800">b=115°</text>')
    ly_1.raw('<text id="trCaraCLbl" class="svg-lbl" x="116" y="106" text-anchor="middle" fill="var(--c-proc)" font-size="8.5" font-weight="800">c = x</text>')

    # Panel derecho: teoremas y relación de orden
    ly_1.raw('<rect x="214" y="40" width="206" height="122" rx="9" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_1.label(317, 60, "Condiciones simultáneas", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_1.raw('<text id="trCondTri" class="svg-lbl" x="317" y="84" text-anchor="middle" fill="var(--text-main)" font-size="8.4" font-weight="700">|80 − 115| &lt; x &lt; 80 + 115</text>')
    ly_1.raw('<text id="trCondSum" class="svg-lbl" x="317" y="106" text-anchor="middle" fill="var(--text-main)" font-size="8.4" font-weight="700">x &lt; 360° − (80° + 115°) = 165°</text>')
    ly_1.raw('<text id="trCondOrder" class="svg-lbl" x="317" y="132" text-anchor="middle" fill="var(--c-proc)" font-size="8.3" font-weight="800">b &gt; a  ⇒  diedro β &gt; diedro α</text>')
    ly_1.raw('<text id="trRangeSummary" class="svg-lbl" x="317" y="152" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.5" font-weight="800">35° &lt; x &lt; 165°</text>')

    # Recta numérica [0° .. 360°] en y = 204
    ly_1.line(34, 204, 406, 204, stroke="var(--axis)", width=1.8, cls="axis-line", obstacle=False)
    for deg in (0, 90, 180, 270, 360):
        px_d = 38.0 + (deg / 360.0) * 364.0
        ly_1.line(px_d, 199, px_d, 209, stroke="var(--axis)", width=1.3, cls="axis-line", obstacle=False)
        ly_1.label(px_d, 223, f"{deg}°", color="var(--text-muted)", font_size=7.9, weight="700", auto_place=False)

    # Intervalo válido inicial [35, 165]
    x_lo = 38.0 + (35.0 / 360.0) * 364.0
    x_hi = 38.0 + (165.0 / 360.0) * 364.0
    ly_1.raw(f'<line id="trIntervalBar" class="cota-line" x1="{x_lo:.2f}" y1="204" x2="{x_hi:.2f}" y2="204" stroke="var(--c-curve-2)" stroke-width="5.0"/>')
    ly_1.raw(f'<circle id="trDotLo" cx="{x_lo:.2f}" cy="204" r="4.5" fill="var(--bg-plot)" stroke="var(--c-curve-2)" stroke-width="2.0"/>')
    ly_1.raw(f'<circle id="trDotHi" cx="{x_hi:.2f}" cy="204" r="4.5" fill="var(--bg-plot)" stroke="var(--c-curve-2)" stroke-width="2.0"/>')
    ly_1.raw(f'<text id="trLoLbl" class="svg-lbl" x="{x_lo:.2f}" y="191" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.4" font-weight="800">35°</text>')
    ly_1.raw(f'<text id="trHiLbl" class="svg-lbl" x="{x_hi:.2f}" y="191" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.4" font-weight="800">165°</text>')
    ly_1.interactive_pt((x_lo + x_hi) * 0.5, 204, "El intervalo abierto de la 3.ª cara interseca |a−b|<c<a+b con c<360°−a−b", color="var(--c-curve-2)", pt_id="trPtMid", allow_float=True)

    ly_1.raw(
        '<text id="trCarasReadout" class="svg-lbl" x="220" y="256" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.9" font-weight="800">'
        'Valores enteros válidos: c(mín) = 36°   •   c(máx) = 164°</text>'
    )

    # ------------------------------------------------------------------
    # Modo 2: Triedro polar / suplementario y cotas de diedros
    # ------------------------------------------------------------------
    ly_2 = cv.add_layer("tr_polar_grp", visible=False)
    ly_2.label(
        220,
        26,
        "Triedros suplementarios (polares): O–ABC ↔ O'–A'B'C'",
        color="var(--text-main)",
        font_size=9.0,
        weight="800",
        auto_place=False,
    )

    # Triedro izquierdo O-ABC
    ly_2.raw('<rect x="18" y="42" width="136" height="148" rx="9" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
    ly_2.label(86, 61, "Triedro O–ABC", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_2.arrow(36, 124, 128, 86, color="var(--c-curve-3)", width=1.9, head=5.5, cls="arrow-line")
    ly_2.arrow(36, 124, 134, 158, color="var(--c-curve-3)", width=1.9, head=5.5, cls="arrow-line")
    ly_2.arrow(36, 124, 140, 120, color="var(--c-curve-2)", width=1.6, head=5.0, dashed=True, cls="guide-line")
    ly_2.label(27, 127, "O", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_2.label(84, 96, "b, β", color="var(--c-curve-3)", font_size=8.1, weight="800", auto_place=False)
    ly_2.label(84, 148, "c, θ", color="var(--c-curve-3)", font_size=8.1, weight="800", auto_place=False)
    ly_2.label(112, 114, "a, α", color="var(--c-proc)", font_size=8.1, weight="800", auto_place=False)

    # Triedro derecho O'-A'B'C'
    ly_2.raw('<rect x="286" y="42" width="136" height="148" rx="9" fill="var(--bg-header)" stroke="var(--c-curve-4)" stroke-width="1.3"/>')
    ly_2.label(354, 61, "Polar O'–A'B'C'", color="var(--c-curve-4)", font_size=8.8, weight="800", auto_place=False)
    ly_2.arrow(304, 124, 396, 86, color="var(--c-curve-4)", width=1.9, head=5.5, cls="arrow-line")
    ly_2.arrow(304, 124, 402, 158, color="var(--c-curve-4)", width=1.9, head=5.5, cls="arrow-line")
    ly_2.arrow(304, 124, 408, 120, color="var(--c-proc)", width=1.6, head=5.0, dashed=True, cls="guide-line")
    ly_2.label(295, 127, "O'", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_2.label(352, 96, "b', β'", color="var(--c-curve-4)", font_size=8.1, weight="800", auto_place=False)
    ly_2.label(352, 148, "c', θ'", color="var(--c-curve-4)", font_size=8.1, weight="800", auto_place=False)
    ly_2.label(380, 114, "a', α'", color="var(--c-proc)", font_size=8.1, weight="800", auto_place=False)

    # Caja central de dualidad
    ly_2.raw('<rect x="164" y="48" width="112" height="136" rx="9" fill="var(--fill-purple)" stroke="var(--c-curve-4)" stroke-width="1.3"/>')
    ly_2.label(220, 69, "Dualidad 180°", color="var(--c-curve-4)", font_size=8.6, weight="800", auto_place=False)
    ly_2.label(220, 93, "a + α' = 180°", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_2.label(220, 112, "b + β' = 180°", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_2.label(220, 131, "c + θ' = 180°", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_2.label(220, 152, "a' = 180° − α", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)
    ly_2.label(220, 171, "b' = 180° − β", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)
    ly_2.interactive_pt(220, 184, "Sustituyendo a'=180°−α en 0°<a'+b'+c'<360° y c'<a'+b' nacen los teoremas de diedros", color="var(--c-curve-4)", allow_float=True)

    ly_2.box_pill(
        220,
        216,
        "Suma de diedros:  180° < α + β + θ < 540°",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.7,
        min_width=386,
        height=22,
    )
    ly_2.box_pill(
        220,
        250,
        "Desigualdad de diedros:  α + β < θ + 180°   (¡nunca olvidar +180°!)",
        bg="var(--fill-warn)",
        border="var(--c-proc)",
        text_color="var(--c-proc)",
        font_size=8.5,
        min_width=398,
        height=22,
    )

    # ------------------------------------------------------------------
    # Modo 3: Triedro birrectángulo vs. triedro trirrectángulo (Diap. 20)
    # ------------------------------------------------------------------
    ly_3 = cv.add_layer("tr_rectos_grp", visible=False)
    ly_3.label(
        220,
        26,
        "Triedros con diedros rectos: Birrectángulo vs. Trirrectángulo",
        color="var(--text-main)",
        font_size=8.9,
        weight="800",
        auto_place=False,
    )

    # Panel izquierdo: Birrectángulo
    ly_3.raw('<rect x="18" y="42" width="194" height="196" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
    ly_3.label(115, 62, "Birrectángulo (2 rectos)", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    bo = (56.0, 152.0)
    ba = (56.0, 82.0)
    bb = (170.0, 134.0)
    bc = (146.0, 182.0)
    ly_3.raw(f'<polygon class="iso-plane" points="{bo[0]},{bo[1]} {bb[0]},{bb[1]} {bc[0]},{bc[1]}" fill="var(--fill-info)" stroke="none"/>')
    ly_3.arrow(bo[0], bo[1], ba[0], ba[1], color="var(--c-proc)", width=2.1, head=6.0, cls="arrow-line")
    ly_3.arrow(bo[0], bo[1], bb[0], bb[1], color="var(--c-curve-3)", width=1.8, head=5.5, dashed=True, cls="guide-line")
    ly_3.arrow(bo[0], bo[1], bc[0], bc[1], color="var(--c-curve-3)", width=2.1, head=6.0, cls="arrow-line")
    ly_3.right_angle(bo[0], bo[1], 0.0, -1.0, bb[0] - bo[0], bb[1] - bo[1], size=9.0, color="var(--c-curve-2)")
    ly_3.right_angle(bo[0], bo[1], 0.0, -1.0, bc[0] - bo[0], bc[1] - bo[1], size=9.0, color="var(--c-curve-2)")
    ly_3.angle_arc(bo[0], bo[1], bb[0], bb[1], bc[0], bc[1], radius=24.0, label="α", color="var(--c-proc)")
    ly_3.label(44, 155, "O", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_3.label(44, 86, "A", color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)
    ly_3.label(182, 136, "B", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_3.label(158, 186, "C", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_3.label(115, 206, "2 diedros = 90° (OB, OC)", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)
    ly_3.label(115, 224, "b = c = 90°  y  a = α", color="var(--c-proc)", font_size=8.5, weight="800", auto_place=False)

    # Panel derecho: Trirrectángulo
    ly_3.raw('<rect x="228" y="42" width="194" height="196" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_3.label(325, 62, "Trirrectángulo (3 rectos)", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    to = (270.0, 152.0)
    ta = (270.0, 82.0)
    tb = (384.0, 134.0)
    tc = (348.0, 184.0)
    ly_3.raw(f'<polygon class="iso-plane" points="{to[0]},{to[1]} {tb[0]},{tb[1]} {tc[0]},{tc[1]}" fill="var(--fill-ok)" stroke="none"/>')
    ly_3.arrow(to[0], to[1], ta[0], ta[1], color="var(--c-curve-2)", width=2.1, head=6.0, cls="arrow-line")
    ly_3.arrow(to[0], to[1], tb[0], tb[1], color="var(--c-curve-2)", width=1.8, head=5.5, dashed=True, cls="guide-line")
    ly_3.arrow(to[0], to[1], tc[0], tc[1], color="var(--c-curve-2)", width=2.1, head=6.0, cls="arrow-line")
    ly_3.right_angle(to[0], to[1], 0.0, -1.0, tb[0] - to[0], tb[1] - to[1], size=9.0, color="var(--c-curve-2)")
    ly_3.right_angle(to[0], to[1], 0.0, -1.0, tc[0] - to[0], tc[1] - to[1], size=9.0, color="var(--c-curve-2)")
    ly_3.right_angle(to[0], to[1], tb[0] - to[0], tb[1] - to[1], tc[0] - to[0], tc[1] - to[1], size=10.5, color="var(--c-curve-2)")
    ly_3.label(258, 155, "O", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_3.label(258, 86, "A", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_3.label(396, 136, "B", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_3.label(360, 188, "C", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_3.label(325, 206, "3 diedros = 90° (esquina)", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)
    ly_3.label(325, 224, "a = b = c = 90°", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)

    ly_3.interactive_pt(115, 160, "Birrectángulo: dos caras opuestas a los diedros rectos valen 90°; la tercera iguala al 3.º diedro", color="var(--c-proc)", allow_float=True)
    ly_3.interactive_pt(325, 160, "Trirrectángulo: sus tres caras y sus tres diedros miden exactamente 90°", color="var(--c-curve-2)", allow_float=True)

    ly_3.box_pill(
        220,
        260,
        "Rectángulo: 1 diedro 90°  •  Birrectángulo: 2 (b=c=90°)  •  Trirrectángulo: 3 (90°)",
        bg="var(--bg-header)",
        border="var(--border)",
        text_color="var(--text-main)",
        font_size=8.2,
        min_width=404,
        height=21,
    )

    return cv.render()


DIEDRO_PROY_JS = r"""
(() => {
  function updateDiedroProy() {
    const thEl = document.getElementById('sld_theta');
    if (!thEl) return;
    const deg = Math.round(parseFloat(thEl.value));
    const valLbl = document.getElementById('sld_theta_val');
    if (valLbl) valLbl.textContent = `${deg}°`;

    const rad = (deg * Math.PI) / 180.0;
    const h0 = [86.0, 222.0];
    const dv = [76.0, -48.0];
    const ux = 192.0 * Math.cos(rad);
    const uy = -142.0 * Math.sin(rad);

    const ptQ = (u, v) => [h0[0] + v * dv[0] + u * ux, h0[1] + v * dv[1] + u * uy];
    const ptP = (u, v) => [h0[0] + v * dv[0] + u * ux, h0[1] + v * dv[1]];
    const fmt = (pts) => pts.map(([x, y]) => `${x.toFixed(2)},${y.toFixed(2)}`).join(' ');

    const qCorners = [ptQ(0, 0), ptQ(0, 1), ptQ(1, 1), ptQ(1, 0)];
    const plQ = document.getElementById('proyPlaneQ');
    if (plQ) plQ.setAttribute('points', fmt(qCorners));

    const uvPoly = [[0.24, 0.20], [0.78, 0.16], [0.84, 0.72], [0.28, 0.78]];
    const sPts = uvPoly.map(([u, v]) => ptQ(u, v));
    const spPts = uvPoly.map(([u, v]) => ptP(u, v));

    sPts.forEach(([qx, qy], i) => {
      const [px, py] = spPts[i];
      const ray = document.getElementById(`proyRay${i}`);
      if (ray) {
        ray.setAttribute('x1', qx.toFixed(2));
        ray.setAttribute('y1', qy.toFixed(2));
        ray.setAttribute('x2', px.toFixed(2));
        ray.setAttribute('y2', py.toFixed(2));
        ray.setAttribute('visibility', deg === 0 ? 'hidden' : 'visible');
      }
    });

    const polyS = document.getElementById('proyPolyS');
    const polySP = document.getElementById('proyPolySP');
    const segCol = document.getElementById('proySegCollapse');
    if (polyS) polyS.setAttribute('points', fmt(sPts));
    if (polySP) {
      polySP.setAttribute('points', fmt(spPts));
      polySP.setAttribute('visibility', deg >= 90 ? 'hidden' : 'visible');
    }
    if (segCol) {
      const pLo = ptP(0.0, 0.16);
      const pHi = ptP(0.0, 0.78);
      segCol.setAttribute('x1', pLo[0].toFixed(2));
      segCol.setAttribute('y1', pLo[1].toFixed(2));
      segCol.setAttribute('x2', pHi[0].toFixed(2));
      segCol.setAttribute('y2', pHi[1].toFixed(2));
      segCol.setAttribute('visibility', deg >= 90 ? 'visible' : 'hidden');
    }

    const cxS = sPts.reduce((acc, p) => acc + p[0], 0) / 4.0;
    const cyS = sPts.reduce((acc, p) => acc + p[1], 0) / 4.0;
    const cxSP = spPts.reduce((acc, p) => acc + p[0], 0) / 4.0;
    const cySP = spPts.reduce((acc, p) => acc + p[1], 0) / 4.0;

    const lblS = document.getElementById('proyLblS');
    const lblSP = document.getElementById('proyLblSP');
    const lblQ = document.getElementById('proyLblQ');
    if (lblS) {
      lblS.setAttribute('x', cxS.toFixed(2));
      lblS.setAttribute('y', (cyS + 3.0).toFixed(2));
    }
    if (lblSP) {
      lblSP.setAttribute('x', (deg >= 90 ? cxSP + 18.0 : cxSP).toFixed(2));
      lblSP.setAttribute('y', (deg >= 90 ? cySP + 10.0 : cySP + 3.0).toFixed(2));
      lblSP.innerHTML = deg >= 90
        ? 'seg.'
        : 'S<tspan dy="2.2" font-size="6.8">P</tspan><tspan dy="-2.2">&#8203;</tspan>';
    }
    if (lblQ) {
      lblQ.setAttribute('x', Math.max(184.0, qCorners[2][0] - 12.0).toFixed(2));
      lblQ.setAttribute('y', Math.max(46.0, qCorners[2][1] + 15.0).toFixed(2));
    }
    if (window.SvgPlot2D) {
      window.SvgPlot2D.movePt(document.getElementById('proyPtSP'), spPts[1][0], spPts[1][1]);
    }

    const arcEl = document.getElementById('proyArcTheta');
    const thLbl = document.getElementById('proyLblTheta');
    if (arcEl && thLbl) {
      if (deg <= 0) {
        arcEl.setAttribute('visibility', 'hidden');
        thLbl.textContent = 'P ∥ Q (θ = 0°)';
        thLbl.setAttribute('x', '128');
        thLbl.setAttribute('y', '236');
      } else {
        const rA = 30.0;
        const aEnd = -Math.atan2(-uy, ux);
        const ex = h0[0] + rA * Math.cos(aEnd);
        const ey = h0[1] + rA * Math.sin(aEnd);
        arcEl.setAttribute('visibility', 'visible');
        arcEl.setAttribute('d', `M ${(h0[0] + rA).toFixed(2)} ${h0[1].toFixed(2)} A ${rA} ${rA} 0 0 0 ${ex.toFixed(2)} ${ey.toFixed(2)}`);
        thLbl.textContent = `θ = ${deg}°`;
        thLbl.setAttribute('x', '114');
        thLbl.setAttribute('y', '236');
      }
    }

    const cosV = Math.max(0.0, Math.cos(rad));
    const cosStr = cosV.toFixed(3).replace('.', ',');
    const titleEl = document.getElementById('proyTitle');
    const readEl = document.getElementById('proyReadout');
    if (titleEl) {
      titleEl.innerHTML = `Proyección ortogonal (θ = ${deg}°): S<tspan dy="2.2" font-size="6.8">P</tspan><tspan dy="-2.2">&#8203;</tspan> = S · cos ${deg}° = ${cosV.toFixed(2).replace('.', ',')} S`;
    }
    if (readEl) {
      if (deg >= 90) {
        readEl.textContent = 'Q ⊥ P (θ = 90°)  ⇒  Proyección colapsa a segmento (S = 0)';
        readEl.setAttribute('fill', 'var(--c-curve-1)');
      } else if (deg === 0) {
        readEl.textContent = 'P ∥ Q (θ = 0°)  ⇒  cos 0° = 1,000  ⇒  Área proyectada = S (100 %)';
        readEl.setAttribute('fill', 'var(--c-curve-2)');
      } else {
        readEl.textContent = `θ = ${deg}°  ⇒  cos ${deg}° = ${cosStr}  ⇒  Conserva ${(cosV * 100).toFixed(1).replace('.', ',')}% del área`;
        readEl.setAttribute('fill', 'var(--c-curve-2)');
      }
    }

    const grp = document.getElementById('diedro_proy_grp');
    const pill = document.getElementById('lblDiedroFormula');
    if (pill && grp && grp.style.display !== 'none') {
      pill.innerHTML = deg >= 90
        ? 'Q ⊥ P (θ = 90°)  •  Proyección colapsa a segmento (área nula)'
        : `S<tspan dy="2.2" font-size="6.8">P</tspan><tspan dy="-2.2">&#8203;</tspan> = S cos(${deg}°) = ${cosV.toFixed(2).replace('.', ',')} S`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['diedro_proy'] = updateDiedroProy;
  const slWrap = document.getElementById('card_diedro_2d_sliders');
  if (slWrap) slWrap.style.display = 'none';
  const sld = document.getElementById('sld_theta');
  if (sld) {
    sld.addEventListener('input', updateDiedroProy);
    updateDiedroProy();
  }
})();
"""


POLIEDRO_COTA_JS = r"""
(() => {
  function updatePoliedroCota() {
    const nEl = document.getElementById('sld_ncaras');
    if (!nEl) return;
    const n = Math.round(parseFloat(nEl.value));
    const valLbl = document.getElementById('sld_ncaras_val');
    if (valLbl) valLbl.textContent = `${n} caras`;

    const faceDeg = 40;
    const totalDeg = n * faceDeg;
    const gapDeg = 360 - totalDeg;
    const isFlat = totalDeg >= 360;

    const cx = 134.0, cy = 148.0, r = 82.0;
    const wedges = document.getElementById('polFanWedges');
    const spokes = document.getElementById('polFanSpokes');
    const startRad = -Math.PI / 2.0;
    const endRad = startRad + (totalDeg * Math.PI) / 180.0;

    if (wedges) {
      if (isFlat) {
        wedges.setAttribute('d', `M ${cx} ${cy - r} A ${r} ${r} 0 1 1 ${cx - 0.01} ${cy - r} Z`);
        wedges.setAttribute('fill', 'var(--fill-forbid)');
        wedges.setAttribute('stroke', 'var(--c-curve-1)');
      } else {
        const x1 = cx + r * Math.cos(startRad);
        const y1 = cy + r * Math.sin(startRad);
        const x2 = cx + r * Math.cos(endRad);
        const y2 = cy + r * Math.sin(endRad);
        const largeArc = totalDeg > 180 ? 1 : 0;
        wedges.setAttribute('d', `M ${cx} ${cy} L ${x1.toFixed(2)} ${y1.toFixed(2)} A ${r} ${r} 0 ${largeArc} 1 ${x2.toFixed(2)} ${y2.toFixed(2)} Z`);
        wedges.setAttribute('fill', 'var(--fill-ok)');
        wedges.setAttribute('stroke', 'var(--c-curve-2)');
      }
    }
    if (spokes) {
      let sHtml = '';
      for (let k = 0; k <= n; k++) {
        if (isFlat && k === n) continue;
        const a = startRad + (k * faceDeg * Math.PI) / 180.0;
        const px = cx + r * Math.cos(a);
        const py = cy + r * Math.sin(a);
        sHtml += `<line class="guide-line" x1="${cx}" y1="${cy}" x2="${px.toFixed(2)}" y2="${py.toFixed(2)}" stroke="${isFlat ? 'var(--c-curve-1)' : 'var(--c-curve-2)'}" stroke-width="1.2"/>`;
      }
      spokes.innerHTML = sHtml;
    }

    const gapLbl = document.getElementById('polGapLbl');
    if (gapLbl) {
      if (isFlat) {
        gapLbl.textContent = 'Holgura: 0°';
        gapLbl.setAttribute('fill', 'var(--c-curve-1)');
      } else {
        const midGapRad = endRad + ((360 - totalDeg) * 0.5 * Math.PI) / 180.0;
        gapLbl.textContent = `Holgura: ${gapDeg}°`;
        gapLbl.setAttribute('fill', 'var(--c-proc)');
        gapLbl.setAttribute('x', (cx + 46.0 * Math.cos(midGapRad)).toFixed(2));
        gapLbl.setAttribute('y', (cy + 46.0 * Math.sin(midGapRad) + 3.0).toFixed(2));
      }
    }

    const titleEl = document.getElementById('polFanTitle');
    const stN = document.getElementById('polStatN');
    const stSum = document.getElementById('polStatSum');
    const stGap = document.getElementById('polStatGap');
    const stVerd = document.getElementById('polStatVerdict');
    if (titleEl) {
      const cmp = isFlat ? '= 360° (plano)' : '< 360°';
      titleEl.innerHTML = `Despliegue plano de n = ${n} caras iguales de 40°  ⇒  ∑ c<tspan dy="2.2" font-size="6.8">i</tspan><tspan dy="-2.2">&#8203;</tspan> = ${totalDeg}° ${cmp}`;
    }
    if (stN) stN.textContent = `n = ${n} caras × 40°`;
    if (stSum) {
      stSum.textContent = isFlat ? `Suma = 360° (límite)` : `Suma = ${totalDeg}° < 360°`;
      stSum.setAttribute('fill', isFlat ? 'var(--c-curve-1)' : 'var(--c-curve-2)');
    }
    if (stGap) stGap.textContent = `Déficit angular: ${gapDeg}°`;
    if (stVerd) {
      stVerd.textContent = isFlat ? '¡Colapsa al plano! No es ángulo poliedro' : 'Sí cierra en el espacio (convexo)';
      stVerd.setAttribute('fill', isFlat ? 'var(--c-curve-1)' : 'var(--c-curve-2)');
    }

    const grp = document.getElementById('pol_cota_grp');
    const pill = document.getElementById('lblPoliedroFormula');
    if (pill && grp && grp.style.display !== 'none') {
      pill.innerHTML = isFlat
        ? 'n = 9 (9×40° = 360°)  •  Se aplana: un ángulo poliedro convexo exige ∑c < 360°'
        : `n = ${n} caras de 40°  ⇒  ∑c = ${totalDeg}° < 360°  (holgura ${gapDeg}°)`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['poliedro_cota'] = updatePoliedroCota;
  const slWrap = document.getElementById('card_poliedro_2d_sliders');
  if (slWrap) slWrap.style.display = 'none';
  const sld = document.getElementById('sld_ncaras');
  if (sld) {
    sld.addEventListener('input', updatePoliedroCota);
    updatePoliedroCota();
  }
})();
"""


TRIEDRO_CARAS_JS = r"""
(() => {
  function updateTriedroCaras() {
    const aEl = document.getElementById('sld_a');
    const bEl = document.getElementById('sld_b');
    if (!aEl || !bEl) return;
    const a = Math.round(parseFloat(aEl.value));
    const b = Math.round(parseFloat(bEl.value));
    const aLbl = document.getElementById('sld_a_val');
    const bLbl = document.getElementById('sld_b_val');
    if (aLbl) aLbl.textContent = `${a}°`;
    if (bLbl) bLbl.textContent = `${b}°`;

    const lo = Math.abs(a - b);
    const hiTri = a + b;
    const hiSum = 360 - a - b;
    const hi = Math.min(hiTri, hiSum);
    const valid = hi > lo + 1;

    const toX = (deg) => 38.0 + (deg / 360.0) * 364.0;
    const xLo = toX(lo);
    const xHi = toX(Math.max(lo, hi));

    const bar = document.getElementById('trIntervalBar');
    const dLo = document.getElementById('trDotLo');
    const dHi = document.getElementById('trDotHi');
    const lLo = document.getElementById('trLoLbl');
    const lHi = document.getElementById('trHiLbl');
    if (bar) {
      bar.setAttribute('x1', xLo.toFixed(2));
      bar.setAttribute('x2', xHi.toFixed(2));
      bar.setAttribute('stroke', valid ? 'var(--c-curve-2)' : 'var(--c-curve-1)');
    }
    if (dLo) { dLo.setAttribute('cx', xLo.toFixed(2)); dLo.setAttribute('stroke', valid ? 'var(--c-curve-2)' : 'var(--c-curve-1)'); }
    if (dHi) { dHi.setAttribute('cx', xHi.toFixed(2)); dHi.setAttribute('stroke', valid ? 'var(--c-curve-2)' : 'var(--c-curve-1)'); }
    if (lLo) {
      lLo.textContent = `${lo}°`;
      lLo.setAttribute('x', Math.max(36.0, Math.min(392.0, xLo)).toFixed(2));
    }
    if (lHi) {
      lHi.textContent = `${hi}°`;
      const safeHiX = Math.max(xLo + 28.0, Math.min(404.0, xHi));
      lHi.setAttribute('x', safeHiX.toFixed(2));
    }
    if (window.SvgPlot2D) {
      window.SvgPlot2D.movePt(document.getElementById('trPtMid'), (xLo + xHi) * 0.5, 204.0);
    }

    const tTitle = document.getElementById('trCarasTitle');
    const cA = document.getElementById('trCaraALbl');
    const cB = document.getElementById('trCaraBLbl');
    const cTri = document.getElementById('trCondTri');
    const cSum = document.getElementById('trCondSum');
    const cOrd = document.getElementById('trCondOrder');
    const cRng = document.getElementById('trRangeSummary');
    const rOut = document.getElementById('trCarasReadout');

    if (tTitle) tTitle.textContent = `Cotas de la 3.ª cara c dados a = ${a}° y b = ${b}°`;
    if (cA) cA.textContent = `a=${a}°`;
    if (cB) cB.textContent = `b=${b}°`;
    if (cTri) cTri.textContent = `|${a} − ${b}| < x < ${a} + ${b}  (${lo}° < x < ${hiTri}°)`;
    if (cSum) cSum.textContent = `x < 360° − (${a}° + ${b}°) = ${hiSum}°`;
    if (cOrd) {
      if (a > b) cOrd.textContent = 'a > b  ⇒  diedro α > diedro β';
      else if (a < b) cOrd.textContent = 'b > a  ⇒  diedro β > diedro α';
      else cOrd.textContent = 'a = b  ⇒  diedro α = diedro β (isósceles)';
    }
    if (cRng) {
      cRng.textContent = valid ? `${lo}° < x < ${hi}°` : `Vacío (${lo}° ≥ ${hi}°)`;
      cRng.setAttribute('fill', valid ? 'var(--c-curve-2)' : 'var(--c-curve-1)');
    }
    if (rOut) {
      rOut.textContent = valid
        ? `Valores enteros válidos: c(mín) = ${lo + 1}°   •   c(máx) = ${hi - 1}°`
        : `Imposible formar triedro con a = ${a}° y b = ${b}°`;
      rOut.setAttribute('fill', valid ? 'var(--c-curve-2)' : 'var(--c-curve-1)');
    }

    const grp = document.getElementById('tr_caras_grp');
    const pill = document.getElementById('lblTriedroFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.textContent = valid
        ? `|a − b| < c < mín(a + b, 360° − a − b)  ⇒  ${lo}° < c < ${hi}°`
        : `Sin solución: a + b = ${a + b}° viola cotas del triedro`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['triedro_caras'] = updateTriedroCaras;
  const sA = document.getElementById('sld_a');
  const sB = document.getElementById('sld_b');
  if (sA && sB) {
    sA.addEventListener('input', updateTriedroCaras);
    sB.addEventListener('input', updateTriedroCaras);
    updateTriedroCaras();
  }
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_diedro_proyeccion": render_sim_diedro_proyeccion,
    "sim_poliedro_convexo": render_sim_poliedro_convexo,
    "sim_triedro_suplementario": render_sim_triedro_suplementario,
}

CONTROLLERS_JS: dict[str, str] = {
    "diedro_proy": DIEDRO_PROY_JS,
    "poliedro_cota": POLIEDRO_COTA_JS,
    "triedro_caras": TRIEDRO_CARAS_JS,
}
