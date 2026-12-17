#!/usr/bin/env python3
"""
quimica_s14_diagrams.py — Generador determinista de figuras SVG embebidas,
simulaciones 2D interactivas y controladores JS para Química S14
(Equilibrio Químico II y Ácidos–Bases I y II).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

import math
from typing import Any

from .svg_components import SvgCanvas, WorldTransform


def render_q14_fig_homo_hetero() -> str:
    cv = SvgCanvas(
        "q14_fig_homo_hetero",
        aria_label="Comparación entre equilibrio homogéneo y equilibrio heterogéneo",
        formula_pill="Sólidos y líquidos puros tienen composición cte ⇒ se excluyen de K_{c} y K_{p}",
    )
    ly = cv.base_layer

    # Panel izquierdo: Equilibrio homogéneo (1 fase)
    ly.raw(
        '<rect x="14" y="14" width="198" height="260" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly.label(113, 30, "1. Equilibrio homogéneo (1 fase)", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)
    ly.label(113, 46, "CO(g) + 3H_{2}(g) ⇌ CH_{4}(g) + H_{2}O(g)", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)

    # Cilindro con pistón
    ly.raw('<rect x="46" y="64" width="90" height="114" rx="4" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.6"/>')
    ly.raw('<rect x="88" y="54" width="6" height="20" fill="var(--axis)"/>')
    ly.raw('<rect x="48" y="72" width="86" height="7" rx="2" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.2"/>')

    # Moléculas gaseosas dentro del cilindro
    mols_homo = [
        (68, 102, 5.2, "var(--c-curve-1)"),
        (114, 98, 4.2, "var(--c-curve-3)"),
        (88, 124, 5.8, "var(--c-curve-2)"),
        (118, 144, 4.8, "var(--c-curve-4)"),
        (66, 152, 4.2, "var(--c-curve-3)"),
        (96, 160, 5.2, "var(--c-curve-1)"),
    ]
    for mx, my, mr, mcol in mols_homo:
        ly.circle(mx, my, mr, fill=mcol, stroke="var(--node-stroke)", width=1.1, cls="curve-line")

    # Mini leyenda molecular a la derecha del cilindro
    leg_mols = [
        (98, "var(--c-curve-1)", "CO"),
        (118, "var(--c-curve-3)", "H_{2}"),
        (138, "var(--c-curve-2)", "CH_{4}"),
        (158, "var(--c-curve-4)", "H_{2}O"),
    ]
    for my, mcol, mlbl in leg_mols:
        ly.circle(152, my - 3, 4.0, fill=mcol, stroke="var(--node-stroke)", width=1.0, cls="curve-line")
        ly.label(162, my, mlbl, color="var(--text-sub)", font_size=7.9, weight="700", anchor="start", auto_place=False)

    ly.label(113, 196, "Todas en fase gas (intervienen las 4)", color="var(--text-sub)", font_size=7.9, auto_place=False)
    ly.label(113, 218, "K_{c} = [CH_{4}][H_{2}O] / ([CO][H_{2}]^{3})", color="var(--c-curve-3)", font_size=8.3, weight="800", auto_place=False)
    ly.label(113, 240, "K_{p} = p_{CH4}·p_{H2O} / (p_{CO}·p_{H2}^{3})", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly.label(113, 260, "Δn_{gas} = (1+1) − (1+3) = −2", color="var(--c-curve-2)", font_size=7.9, weight="700", auto_place=False)

    # Panel derecho: Equilibrio heterogéneo (>1 fase)
    ly.raw(
        '<rect x="228" y="14" width="198" height="260" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly.label(327, 30, "2. Equilibrio heterogéneo (>1 fase)", color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)
    ly.label(327, 46, "CaCO_{3}(s) ⇌ CO_{2}(g) + CaO(s)", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)

    # Recipiente cerrado + manómetro en U
    ly.raw('<rect x="256" y="66" width="90" height="112" rx="5" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.6"/>')
    ly.raw('<rect x="266" y="58" width="70" height="8" rx="3" fill="var(--axis)"/>')
    # Manómetro lateral
    ly.raw(
        '<path class="guide-line" d="M 346 108 L 368 108 L 368 158 A 11 11 0 0 0 390 158 L 390 88" '
        'fill="none" stroke="var(--axis)" stroke-width="2.0"/>'
    )
    ly.raw(
        '<path class="curve-line" d="M 368 140 L 368 158 A 11 11 0 0 0 390 158 L 390 104" '
        'fill="none" stroke="var(--c-proc)" stroke-width="3.0"/>'
    )
    ly.label(396, 134, "p", color="var(--c-proc)", font_size=8.2, weight="800", anchor="start", auto_place=False)

    # Montículo sólido en el fondo
    ly.raw(
        '<path class="iso-plane" d="M 260 175 Q 282 146 301 154 Q 320 144 342 175 Z" '
        'fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="1.4"/>'
    )
    ly.label(301, 168, "Sólidos (cte)", color="var(--c-proc)", font_size=7.6, weight="800", auto_place=False)

    # Gas CO2 arriba
    for gx, gy in ((278, 92), (316, 100), (294, 122), (326, 128)):
        ly.circle(gx, gy, 4.3, fill="var(--c-curve-1)", stroke="var(--node-stroke)", width=1.0, cls="curve-line")
    ly.label(301, 83, "CO_{2}(g)", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)

    ly.label(327, 196, "Sólidos CaCO_{3} y CaO se excluyen", color="var(--c-curve-1)", font_size=7.9, weight="700", auto_place=False)
    ly.label(327, 218, "K_{c} = [CO_{2}]   •   K_{p} = p_{CO2}", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly.label(327, 240, "CoO(s)+CO(g) ⇌ CO_{2}(g)+Co(s)", color="var(--text-sub)", font_size=7.8, weight="700", auto_place=False)
    ly.label(327, 260, "K_{c} = [CO_{2}] / [CO]   (Δn_{gas} = 0)", color="var(--c-curve-3)", font_size=8.0, weight="800", auto_place=False)

    return cv.render()


def render_q14_fig_catalizador() -> str:
    cv = SvgCanvas(
        "q14_fig_catalizador",
        aria_label="Perfil energético de reacción con y sin catalizador",
        formula_pill="Catalizador: baja E_{a} por igual (v_{d}↑, v_{i}↑), NO cambia ΔH ni K_{eq}",
    )
    ly = cv.base_layer

    wt = WorldTransform(xmin=0.0, xmax=10.0, ymin=0.0, ymax=100.0, px0=54.0, py0=34.0, px1=414.0, py1=246.0)
    ly.axes(wt, "Coordenada de reacción", "Energía (E)", x_ticks=[], y_ticks=[], show_grid=False)

    def profile_pts(peak_val: float) -> list[tuple[float, float]]:
        pts = []
        for k in range(81):
            x = 0.4 + k * (9.1 / 80.0)
            if x <= 2.7:
                y = 28.0
            elif x <= 5.1:
                u = (x - 2.7) / 2.4
                y = 28.0 + (peak_val - 28.0) * 0.5 * (1.0 - math.cos(math.pi * u))
            elif x <= 7.5:
                u = (x - 5.1) / 2.4
                y = peak_val - (peak_val - 40.0) * 0.5 * (1.0 - math.cos(math.pi * u))
            else:
                y = 40.0
            pts.append(wt.to_px(x, y))
        return pts

    pts_nocat = profile_pts(88.0)
    pts_cat = profile_pts(63.0)

    # Guías horizontales desde reactivos y picos
    g_r0 = wt.to_px(0.5, 28.0)
    g_r1 = wt.to_px(8.9, 28.0)
    ly.line(g_r0[0], g_r0[1], g_r1[0], g_r1[1], stroke="var(--guide)", width=1.1, dashed=True, cls="guide-line", obstacle=False)

    g_p1a = wt.to_px(1.0, 88.0)
    g_p1b = wt.to_px(5.1, 88.0)
    ly.line(g_p1a[0], g_p1a[1], g_p1b[0], g_p1b[1], stroke="var(--c-curve-1)", width=1.0, dashed=True, cls="guide-line", obstacle=False)

    g_p2a = wt.to_px(2.1, 63.0)
    g_p2b = wt.to_px(5.1, 63.0)
    ly.line(g_p2a[0], g_p2a[1], g_p2b[0], g_p2b[1], stroke="var(--c-curve-2)", width=1.0, dashed=True, cls="guide-line", obstacle=False)

    # Curvas
    ly.curve(pts_nocat, color="var(--c-curve-1)", width=2.7, obstacle=False)
    ly.curve(pts_cat, color="var(--c-curve-2)", width=2.5, dashed=True, obstacle=False)

    # Cotas verticales de Ea y E_cat sobre la zona plana izquierda (x=1.0 y x=2.1)
    c1_b = wt.to_px(1.0, 28.0)
    c1_t = wt.to_px(1.0, 88.0)
    ly.arrow(c1_b[0], c1_b[1] - 2, c1_t[0], c1_t[1] + 2, color="var(--c-curve-1)", width=1.8, head=6.0)
    ly.arrow(c1_t[0], c1_t[1] + 2, c1_b[0], c1_b[1] - 2, color="var(--c-curve-1)", width=1.8, head=6.0)
    ly.label(c1_b[0] - 6, (c1_b[1] + c1_t[1]) * 0.5, "E_{a}", color="var(--c-curve-1)", font_size=9.2, weight="800", anchor="end", auto_place=False)

    c2_b = wt.to_px(2.1, 28.0)
    c2_t = wt.to_px(2.1, 63.0)
    ly.arrow(c2_b[0], c2_b[1] - 2, c2_t[0], c2_t[1] + 2, color="var(--c-curve-2)", width=1.8, head=6.0)
    ly.arrow(c2_t[0], c2_t[1] + 2, c2_b[0], c2_b[1] - 2, color="var(--c-curve-2)", width=1.8, head=6.0)
    ly.label(c2_b[0] - 6, (c2_b[1] + c2_t[1]) * 0.5 + 3, "E_{cat}", color="var(--c-curve-2)", font_size=8.8, weight="800", anchor="end", auto_place=False)

    # Cota ΔH constante a la derecha
    dh_b = wt.to_px(8.7, 28.0)
    dh_t = wt.to_px(8.7, 40.0)
    ly.arrow(dh_b[0], dh_b[1], dh_t[0], dh_t[1], color="var(--c-proc)", width=1.8, head=5.5)
    ly.label(dh_b[0], dh_b[1] + 15, "ΔH (igual)", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)

    # Rótulos claros
    pk1 = wt.to_px(5.1, 88.0)
    ly.label(pk1[0], pk1[1] - 10, "Sin catalizador (E_{a} mayor)", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)

    pk2_lbl = wt.to_px(7.4, 67.0)
    ly.label(pk2_lbl[0], pk2_lbl[1], "Con catalizador (v_{d}↑, v_{i}↑)", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)

    rx = wt.to_px(1.5, 19.0)
    ly.label(rx[0], rx[1], "Reactivos", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)

    px_p = wt.to_px(8.4, 47.0)
    ly.label(px_p[0], px_p[1], "Productos", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)

    return cv.render()


def render_sim_q_vs_k() -> str:
    cv = SvgCanvas(
        "svg_q_vs_k",
        aria_label="Simulación de cociente de reacción Q vs K, equilibrio homogéneo y heterogéneo",
        formula_pill="Q_{c} = 10,0 > K_{c} = 4,0  ⇒  Desplazamiento hacia reactantes (←)",
        formula_id="lblQKFormula",
    )

    # Capa 1: Slider Q_c vs K_c = 4.0
    ly_q = cv.add_layer("q_slider_grp", visible=True)
    ly_q.raw('<text id="qkTitle" class="svg-lbl" x="220" y="28" text-anchor="middle" fill="var(--text-main)" font-size="9.8" font-weight="800">Diagnóstico instantáneo: Q<tspan dy="2.2" font-size="7.1">c</tspan><tspan dy="-2.2">&#8203; = 10,0 frente a K</tspan><tspan dy="2.2" font-size="7.1">c</tspan><tspan dy="-2.2">&#8203; = 4,0</tspan></text>')

    # Eje base y guía horizontal de K_c = 4.0 (y_base = 200; scale = 8.5 px/unit => K_c=4 -> height=34 -> y=166)
    ly_q.line(42, 200, 198, 200, stroke="var(--axis)", width=1.7, cls="axis-line", obstacle=False)
    ly_q.line(42, 166, 198, 166, stroke="var(--c-proc)", width=1.2, dashed=True, cls="guide-line", obstacle=False)

    # Barra Q_c dinámica (default Q_c = 10 -> height = 85 -> y = 115)
    ly_q.raw('<rect id="qkBarRect" x="64" y="115" width="42" height="85" rx="4" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="2.0"/>')
    ly_q.raw('<text id="qkBarTopLbl" class="svg-lbl" x="85" y="106" text-anchor="middle" fill="var(--c-curve-1)" font-size="9.4" font-weight="800">10,0</text>')
    ly_q.label(85, 215, "Q_{c} (actual)", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)

    # Barra K_c fija (4.0 -> height = 34 -> y = 166)
    ly_q.raw('<rect x="136" y="166" width="42" height="34" rx="4" fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="2.0"/>')
    ly_q.label(157, 157, "4,0", color="var(--c-proc)", font_size=9.4, weight="800", auto_place=False)
    ly_q.label(157, 215, "K_{c} (cte)", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)

    # Tarjeta derecha de evolución (height=134 > 120, amplia holgura)
    ly_q.raw('<rect x="218" y="48" width="204" height="134" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_q.label(320, 68, "aA(g) + bB(g) ⇌ cC(g) + dD(g)", color="var(--text-sub)", font_size=8.5, weight="700", auto_place=False)
    # Flecha dinámica principal (y=100) + flecha inversa auxiliar para Q=K
    ly_q.raw('<line id="qkDirLine" class="arrow-line" x1="364" y1="98" x2="284" y2="98" stroke="var(--c-curve-1)" stroke-width="3.0"/>')
    ly_q.raw('<polygon id="qkDirHead" points="276,98 286,93 286,103" fill="var(--c-curve-1)"/>')
    ly_q.raw('<line id="qkDirLine2" class="arrow-line" x1="276" y1="106" x2="356" y2="106" stroke="var(--c-curve-3)" stroke-width="2.2" visibility="hidden"/>')
    ly_q.raw('<polygon id="qkDirHead2" points="364,106 354,101 354,111" fill="var(--c-curve-3)" visibility="hidden"/>')

    ly_q.raw('<text id="qkStateTxt" class="svg-lbl" x="320" y="130" text-anchor="middle" fill="var(--c-curve-1)" font-size="9.0" font-weight="800">Q<tspan dy="2.2" font-size="6.6">c</tspan><tspan dy="-2.2">&#8203; &gt; K</tspan><tspan dy="2.2" font-size="6.6">c</tspan><tspan dy="-2.2">&#8203;: exceso de productos</tspan></text>')
    ly_q.raw('<text id="qkActionTxt" class="svg-lbl" x="320" y="149" text-anchor="middle" fill="var(--text-main)" font-size="8.4" font-weight="700">Evoluciona hacia reactantes (←)</text>')
    ly_q.raw('<text id="qkNoteTxt" class="svg-lbl" x="320" y="167" text-anchor="middle" fill="var(--text-sub)" font-size="8.0" font-weight="600">Se consumen C, D hasta Q = 4,0</text>')

    # Escala inferior Q vs K (y=246)
    ly_q.line(48, 246, 392, 246, stroke="var(--guide)", width=2.0, cls="curve-line", obstacle=False)
    ly_q.line(220, 238, 220, 254, stroke="var(--c-proc)", width=1.8, cls="axis-line", obstacle=False)
    ly_q.label(118, 266, "Q < K (→ Productos)", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)
    ly_q.label(220, 266, "Q = K (Eq.)", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)
    ly_q.label(322, 266, "Q > K (← Reactantes)", color="var(--c-curve-1)", font_size=8.2, weight="800", auto_place=False)
    ly_q.interactive_pt(
        306.0, 246.0,
        "Posición instantánea de Q frente al punto de equilibrio K = 4,0",
        color="var(--c-curve-1)", allow_float=True, pt_id="qkMarkerPt"
    )

    # Capa 2: Equilibrio homogéneo
    ly_ho = cv.add_layer("q_homo_grp", visible=False)
    ly_ho.label(220, 28, "Equilibrio homogéneo: todas las especies en la misma fase", color="var(--c-curve-3)", font_size=9.5, weight="800", auto_place=False)
    ly_ho.box_pill(220, 62, "CO(g)  +  3 H_{2}(g)   ⇌   CH_{4}(g)  +  H_{2}O(g)", bg="var(--bg-header)", border="var(--c-curve-3)", text_color="var(--text-main)", font_size=9.2, min_width=320, height=28)

    ly_ho.raw('<rect x="24" y="94" width="184" height="142" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
    ly_ho.label(116, 114, "En concentraciones (mol/L)", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_ho.label(116, 140, "K_{c} = [CH_{4}][H_{2}O] / ([CO][H_{2}]^{3})", color="var(--text-main)", font_size=8.7, weight="800", auto_place=False)
    ly_ho.label(116, 166, "Exponentes = coeficientes", color="var(--text-sub)", font_size=8.1, auto_place=False)
    ly_ho.label(116, 186, "Participan todas las especies", color="var(--c-curve-2)", font_size=8.1, weight="700", auto_place=False)

    ly_ho.raw('<rect x="232" y="94" width="184" height="142" rx="10" fill="var(--bg-header)" stroke="var(--c-proc)" stroke-width="1.3"/>')
    ly_ho.label(324, 114, "En presiones parciales (atm)", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_ho.label(324, 140, "K_{p} = p_{CH4}·p_{H2O} / (p_{CO}·p_{H2}^{3})", color="var(--text-main)", font_size=8.5, weight="800", auto_place=False)
    ly_ho.label(324, 166, "Δn_{gas} = (1+1) − (1+3) = −2", color="var(--text-sub)", font_size=8.1, auto_place=False)
    ly_ho.label(324, 186, "K_{p} = K_{c} · (RT)^{-2}", color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)

    ly_ho.interactive_pt(116, 214, "Kc incluye todas las especies gaseosas elevadas a sus coeficientes", color="var(--c-curve-3)", allow_float=True)
    ly_ho.interactive_pt(324, 214, "Kp usa presiones parciales; aquí Δn = -2 así que Kp = Kc(RT)⁻²", color="var(--c-proc)", allow_float=True)

    # Capa 3: Equilibrio heterogéneo
    ly_he = cv.add_layer("q_hetero_grp", visible=False)
    ly_he.label(220, 28, "Equilibrio heterogéneo: se excluyen sólidos y líquidos puros", color="var(--c-curve-2)", font_size=9.3, weight="800", auto_place=False)

    # Ejemplo 1: CaCO3
    ly_he.raw('<rect x="20" y="46" width="400" height="98" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_he.label(220, 66, "CaCO_{3}(s)  ⇌  CO_{2}(g)  +  CaO(s)", color="var(--text-main)", font_size=9.4, weight="800", auto_place=False)
    ly_he.label(112, 94, "CaCO_{3}(s), CaO(s): excluidos", color="var(--c-curve-1)", font_size=8.3, weight="700", auto_place=False)
    ly_he.label(322, 94, "Solo gas: CO_{2}(g) activo", color="var(--c-curve-2)", font_size=8.3, weight="800", auto_place=False)
    ly_he.label(220, 124, "K_{c} = [CO_{2}]   •   K_{p} = p_{CO2}   •   Δn_{gas} = +1", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)

    # Ejemplo 2: CoO + CO
    ly_he.raw('<rect x="20" y="156" width="400" height="98" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_he.label(220, 176, "CoO(s) + CO(g)  ⇌  CO_{2}(g) + Co(s)", color="var(--text-main)", font_size=9.4, weight="800", auto_place=False)
    ly_he.label(112, 204, "CoO(s), Co(s): densidad cte", color="var(--c-curve-1)", font_size=8.3, weight="700", auto_place=False)
    ly_he.label(322, 204, "Gases activos: CO y CO_{2}", color="var(--c-curve-2)", font_size=8.3, weight="800", auto_place=False)
    ly_he.label(220, 234, "K_{c} = [CO_{2}]/[CO]   •   K_{p} = p_{CO2}/p_{CO}   •   K_{p} = K_{c}", color="var(--c-proc)", font_size=8.7, weight="800", auto_place=False)

    ly_he.interactive_pt(322, 124, "CaCO₃(s) y CaO(s) no aparecen en Kc ni en Kp; solo importa [CO₂]", color="var(--c-curve-2)", allow_float=True)
    ly_he.interactive_pt(322, 234, "En CoO(s)+CO(g) ⇌ CO₂(g)+Co(s), Δn de gases es 1-1 = 0, por lo que Kp = Kc", color="var(--c-proc)", allow_float=True)

    return cv.render()


def render_sim_le_chatelier() -> str:
    cv = SvgCanvas(
        "svg_le_chatelier",
        aria_label="Simulación de perturbaciones de Le Chatelier sobre el equilibrio N2O4/NO2",
        formula_pill="+[N_{2}O_{4}] ⇒ desplazamiento directo (→) manteniendo K_{c} cte",
        formula_id="lblLcFormula",
    )

    # Capa 1: Cambio de concentración (curva C vs t exacta para Kc = 4.0)
    ly_c = cv.add_layer("lc_conc_grp", visible=True)
    ly_c.label(220, 22, "Perturbación +[N_{2}O_{4}] en N_{2}O_{4}(g) ⇌ 2 NO_{2}(g) (K_{c} = 4,0)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    wt = WorldTransform(xmin=0.0, xmax=10.0, ymin=0.0, ymax=3.6, px0=56.0, py0=42.0, px1=404.0, py1=236.0)
    ly_c.axes(wt, "Tiempo (t)", "[M]", x_ticks=[], y_ticks=[(1.0, "1,0"), (2.0, "2,0"), (3.0, "3,0")], show_grid=True)

    # Línea vertical de perturbación en t=3.8
    t_pert = 3.8
    px_p, py_top = wt.to_px(t_pert, 3.45)
    _, py_bot = wt.to_px(t_pert, 0.0)
    ly_c.line(px_p, py_top, px_p, py_bot, stroke="var(--c-proc)", width=1.5, dashed=True, cls="guide-line", obstacle=False)
    ly_c.label(px_p, py_top - 6, "Se inyecta N_{2}O_{4}", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)

    # Curvas exactas:
    # t in [0, 3.8]: [NO2]=2.00, [N2O4]=1.00
    # t in [3.8, 9.6]: salto [N2O4] 1.00 -> 2.60 -> 2.14 ; [NO2] 2.00 -> 2.924
    pts_no2 = [wt.to_px(0.2, 2.0), wt.to_px(t_pert, 2.0)]
    pts_n2o4_pre = [wt.to_px(0.2, 1.0), wt.to_px(t_pert, 1.0)]
    pts_n2o4_jump = [wt.to_px(t_pert, 1.0), wt.to_px(t_pert, 2.60)]
    pts_n2o4_post = []
    for k in range(36):
        t = t_pert + k * ((9.6 - t_pert) / 35.0)
        frac = 1.0 - math.exp(-0.92 * (t - t_pert))
        c_no2 = 2.0 + (2.924 - 2.0) * frac
        c_n2o4 = 2.60 - (2.60 - 2.138) * frac
        pts_no2.append(wt.to_px(t, c_no2))
        pts_n2o4_post.append(wt.to_px(t, c_n2o4))

    ly_c.curve(pts_no2, color="var(--c-curve-1)", width=2.6, obstacle=False)
    ly_c.curve(pts_n2o4_pre, color="var(--c-curve-3)", width=2.6, obstacle=False)
    ly_c.curve(pts_n2o4_jump, color="var(--c-curve-3)", width=2.2, dashed=True, obstacle=False)
    ly_c.curve(pts_n2o4_post, color="var(--c-curve-3)", width=2.6, obstacle=False)

    l1 = wt.to_px(1.8, 2.22)
    ly_c.label(l1[0], l1[1], "[NO_{2}] = 2,00", color="var(--c-curve-1)", font_size=8.2, weight="800", auto_place=False)
    l2 = wt.to_px(1.8, 0.72)
    ly_c.label(l2[0], l2[1], "[N_{2}O_{4}] = 1,00", color="var(--c-curve-3)", font_size=8.2, weight="800", auto_place=False)
    l3 = wt.to_px(7.8, 3.16)
    ly_c.label(l3[0], l3[1], "[NO_{2}] = 2,92 M", color="var(--c-curve-1)", font_size=8.3, weight="800", auto_place=False)
    l4 = wt.to_px(7.8, 1.88)
    ly_c.label(l4[0], l4[1], "[N_{2}O_{4}] = 2,14 M", color="var(--c-curve-3)", font_size=8.3, weight="800", auto_place=False)

    sp_pt = wt.to_px(t_pert, 2.60)
    eq_pt = wt.to_px(8.5, 2.915)
    ly_c.interactive_pt(sp_pt[0], sp_pt[1], "Instante de perturbación: +[N₂O₄] hace Q = 1,54 < Kc = 4,0 → avanza a la derecha", color="var(--c-proc)")
    ly_c.interactive_pt(eq_pt[0], eq_pt[1], "Nuevo equilibrio: [NO₂] = 2,92 M, [N₂O₄] = 2,14 M ⇒ Kc = 2,92²/2,14 = 4,0 (sin cambio)", color="var(--c-curve-1)")

    # Capa 2: Presión / volumen
    ly_p = cv.add_layer("lc_pres_grp", visible=False)
    ly_p.label(220, 26, "Compresión (↑P, ↓V): hacia donde hay menor número de moles de gas", color="var(--c-curve-3)", font_size=9.1, weight="800", auto_place=False)

    # Cilindro izquierdo: volumen mayor V1
    ly_p.label(106, 50, "Estado inicial (V_{1} grande)", color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
    ly_p.raw('<rect x="52" y="64" width="108" height="142" rx="4" fill="var(--bg-header)" stroke="var(--axis)" stroke-width="1.6"/>')
    ly_p.raw('<rect x="54" y="74" width="104" height="8" rx="2" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.2"/>')
    ly_p.raw('<rect x="103" y="58" width="6" height="16" fill="var(--axis)"/>')
    for gx, gy, col in ((76, 112, "var(--c-curve-1)"), (126, 116, "var(--c-curve-1)"), (88, 154, "var(--c-curve-1)"), (132, 168, "var(--c-curve-1)"), (104, 184, "var(--c-curve-3)")):
        ly_p.circle(gx, gy, 5.2, fill=col, stroke="var(--node-stroke)", width=1.1, cls="curve-line")
    ly_p.label(106, 224, "Mayor proporción de 2 NO_{2} (2 mol gas)", color="var(--c-curve-1)", font_size=8.1, weight="700", auto_place=False)

    # Flecha central de compresión
    ly_p.arrow(172, 138, 256, 138, color="var(--c-proc)", width=2.6)
    ly_p.label(214, 124, "↑P (↓V)", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)
    ly_p.label(214, 156, "Desplaza ←", color="var(--c-curve-3)", font_size=8.5, weight="800", auto_place=False)

    # Cilindro derecho: volumen comprimido V2
    ly_p.label(328, 50, "Comprimido (V_{2} menor)", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_p.raw('<rect x="274" y="64" width="108" height="142" rx="4" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.6"/>')
    ly_p.raw('<rect x="276" y="120" width="104" height="8" rx="2" fill="var(--bg-card)" stroke="var(--c-proc)" stroke-width="1.4"/>')
    ly_p.raw('<rect x="325" y="58" width="6" height="62" fill="var(--c-proc)"/>')
    for gx, gy, col in ((298, 154, "var(--c-curve-3)"), (346, 156, "var(--c-curve-3)"), (322, 184, "var(--c-curve-1)")):
        ly_p.circle(gx, gy, 5.4, fill=col, stroke="var(--node-stroke)", width=1.1, cls="curve-line")
    ly_p.label(328, 224, "Predomina N_{2}O_{4} (1 mol gas)", color="var(--c-curve-3)", font_size=8.1, weight="800", auto_place=False)

    ly_p.label(220, 258, "Regla: si Δn_{gas} = 0 (ej. H_{2} + I_{2} ⇌ 2 HI), ΔP no desplaza y K_{eq} no cambia", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_p.interactive_pt(328, 124, "Al bajar V, el sistema alivia presión reduciendo moles gaseosos (2 NO₂ → 1 N₂O₄)", color="var(--c-proc)", allow_float=True)

    # Capa 3: Cambio de temperatura (Slide 19 oficial)
    ly_t = cv.add_layer("lc_temp_grp", visible=False)
    ly_t.label(220, 26, "Equilibrio endotérmico: N_{2}O_{4}(g, incoloro) + calor ⇌ 2 NO_{2}(g, pardo-rojizo)", color="var(--text-main)", font_size=8.7, weight="800", auto_place=False)

    # Izquierda: enfriar
    ly_t.raw('<rect x="20" y="44" width="188" height="196" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.4"/>')
    ly_t.label(114, 64, "Disminución de T (Enfriar)", color="var(--c-curve-3)", font_size=8.9, weight="800", auto_place=False)
    ly_t.raw('<rect x="74" y="80" width="80" height="62" rx="12" fill="var(--bg-card)" stroke="var(--c-curve-3)" stroke-width="1.6"/>')
    ly_t.label(114, 114, "Incoloro", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)
    ly_t.arrow(158, 162, 70, 162, color="var(--c-curve-3)", width=2.4)
    ly_t.label(114, 184, "Sentido exotérmico (←)", color="var(--text-main)", font_size=8.3, weight="700", auto_place=False)
    ly_t.label(114, 204, "Prevalece N_{2}O_{4}", color="var(--c-curve-3)", font_size=8.3, weight="800", auto_place=False)
    ly_t.label(114, 224, "K_{c} disminuye", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)

    # Derecha: calentar
    ly_t.raw('<rect x="232" y="44" width="188" height="196" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.4"/>')
    ly_t.label(326, 64, "Aumento de T (Calentar)", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_t.raw('<rect x="286" y="80" width="80" height="62" rx="12" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.6"/>')
    ly_t.label(326, 114, "Pardo-rojizo", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_t.arrow(282, 162, 370, 162, color="var(--c-curve-1)", width=2.4)
    ly_t.label(326, 184, "Sentido endotérmico (→)", color="var(--text-main)", font_size=8.3, weight="700", auto_place=False)
    ly_t.label(326, 204, "Prevalece 2 NO_{2}", color="var(--c-curve-1)", font_size=8.3, weight="800", auto_place=False)
    ly_t.label(326, 224, "K_{c} aumenta", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)

    ly_t.label(220, 260, "ΔT es el ÚNICO factor que altera el valor numérico de K_{c} y K_{p}", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    ly_t.interactive_pt(114, 80, "Al enfriar un equilibrio endotérmico retrocede (←) y Kc disminuye", color="var(--c-curve-3)", allow_float=True)
    ly_t.interactive_pt(326, 80, "Al calentar un equilibrio endotérmico avanza (→) y Kc aumenta", color="var(--c-curve-1)", allow_float=True)

    # Capa 4: Gas inerte a V constante y Catalizador
    ly_i = cv.add_layer("lc_inerte_grp", visible=False)
    ly_i.line(220, 24, 220, 264, stroke="var(--border)", width=1.4, dashed=True, cls="guide-line", obstacle=True)

    # Mitad izquierda: Gas inerte
    ly_i.label(112, 30, "1. Gas inerte (Ar) a V cte", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)
    ly_i.raw('<rect x="34" y="48" width="156" height="122" rx="8" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.4"/>')
    for gx, gy in ((64, 86), (118, 80), (156, 102), (82, 134), (144, 140)):
        ly_i.circle(gx, gy, 4.5, fill="var(--c-curve-4)", stroke="var(--node-stroke)", width=1.0, cls="curve-line")
    for gx, gy in ((92, 102), (126, 118), (68, 116)):
        ly_i.circle(gx, gy, 4.8, fill="var(--c-curve-1)", stroke="var(--node-stroke)", width=1.0, cls="curve-line")
    ly_i.label(112, 192, "P_{total} ↑, pero p_{i} y [ ] constantes", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly_i.label(112, 214, "⇒ Q = K (no desplaza)", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_i.label(112, 236, "K_{eq} permanece invariante", color="var(--text-sub)", font_size=8.0, auto_place=False)

    # Mitad derecha: Catalizador (mismo equilibrio más rápido)
    ly_i.label(330, 30, "2. Catalizador (mismo equilibrio)", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    wt_i = WorldTransform(xmin=0.0, xmax=10.0, ymin=0.0, ymax=1.2, px0=248.0, py0=56.0, px1=412.0, py1=170.0)
    ly_i.axes(wt_i, "t", "[P]", x_ticks=[], y_ticks=[], show_grid=False)
    pts_fast = [wt_i.to_px(t * 0.5, 0.9 * (1.0 - math.exp(-1.15 * t * 0.5))) for t in range(21)]
    pts_slow = [wt_i.to_px(t * 0.5, 0.9 * (1.0 - math.exp(-0.42 * t * 0.5))) for t in range(21)]
    ly_i.curve(pts_fast, color="var(--c-curve-2)", width=2.4, obstacle=False)
    ly_i.curve(pts_slow, color="var(--c-curve-3)", width=2.2, dashed=True, obstacle=False)
    f_lbl = wt_i.to_px(3.2, 1.04)
    s_lbl = wt_i.to_px(6.4, 0.56)
    ly_i.label(f_lbl[0], f_lbl[1], "Con cat. (antes)", color="var(--c-curve-2)", font_size=8.0, weight="800", auto_place=False)
    ly_i.label(s_lbl[0], s_lbl[1], "Sin cat.", color="var(--c-curve-3)", font_size=8.0, weight="700", auto_place=False)

    ly_i.label(330, 214, "v_{d}↑ = v_{i}↑ ⇒ t_{eq} menor", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_i.label(330, 236, "Mismo rendimiento y K_{eq}", color="var(--text-sub)", font_size=8.0, auto_place=False)
    ly_i.interactive_pt(112, 108, "Gas inerte a V constante: no altera presiones parciales ni concentraciones molares", color="var(--c-curve-3)", allow_float=True)
    p_cat_eq = wt_i.to_px(4.5, 0.9 * (1.0 - math.exp(-1.15 * 4.5)))
    ly_i.interactive_pt(p_cat_eq[0], p_cat_eq[1], "Con catalizador se alcanza la misma meseta de equilibrio en menor tiempo", color="var(--c-curve-2)")

    return cv.render()


def render_sim_teorias_ab() -> str:
    cv = SvgCanvas(
        "svg_teorias_ab",
        aria_label="Alcance comparativo de teorías ácido-base, especies anfipróticas y enlace dativo de Lewis",
        formula_pill="Inclusión teórica: Arrhenius ⊂ Brønsted–Lowry ⊂ Lewis",
        formula_id="lblAbFormula",
    )

    # Capa 1: Inclusión jerárquica Arrhenius ⊂ Brønsted-Lowry ⊂ Lewis
    ly_in = cv.add_layer("ab_incl_grp", visible=True)
    ly_in.circle(220, 146, 118, fill="var(--fill-purple)", stroke="var(--c-curve-4)", width=2.0, cls="arc-line")
    ly_in.circle(220, 168, 86, fill="var(--fill-info)", stroke="var(--c-curve-3)", width=2.0, cls="arc-line")
    ly_in.circle(220, 194, 48, fill="var(--fill-ok)", stroke="var(--c-curve-2)", width=2.0, cls="arc-line")

    # Banda Lewis (y=28..82)
    ly_in.label(220, 53, "3. Lewis (par electrónico)", color="var(--c-curve-4)", font_size=8.8, weight="800", auto_place=False)
    ly_in.label(220, 70, "BF_{3}, Cu^{2+}, Fe^{3+}, SO_{3}, F^{-}", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)

    # Banda Brønsted-Lowry (y=82..146)
    ly_in.label(220, 106, "2. Brønsted–Lowry (H^{+})", color="var(--c-curve-3)", font_size=8.7, weight="800", auto_place=False)
    ly_in.label(220, 124, "NH_{3}(ac), HCO_{3}^{-}, H_{2}PO_{4}^{-}", color="var(--text-main)", font_size=7.9, weight="700", auto_place=False)

    # Círculo interno Arrhenius (y=146..242)
    ly_in.label(220, 178, "1. Arrhenius", color="var(--c-curve-2)", font_size=8.7, weight="800", auto_place=False)
    ly_in.label(220, 196, "H^{+} / OH^{-} acuoso", color="var(--text-main)", font_size=7.8, weight="700", auto_place=False)
    ly_in.label(220, 214, "HCl, NaOH", color="var(--text-sub)", font_size=7.7, auto_place=False)

    ly_in.interactive_pt(102, 146, "Lewis abarca toda reacción con donación/aceptación de par e⁻ (incluye BF₃, Fe³⁺)", color="var(--c-curve-4)", allow_float=True)
    ly_in.interactive_pt(134, 168, "Brønsted–Lowry abarca transferencia protónica incluso fuera de agua (incluye NH₃)", color="var(--c-curve-3)", allow_float=True)
    ly_in.interactive_pt(172, 194, "Arrhenius se restringe a liberación de H⁺ u OH⁻ en solución acuosa", color="var(--c-curve-2)", allow_float=True)

    # Capa 2: Especies anfipróticas (Slide 35)
    ly_an = cv.add_layer("ab_anf_grp", visible=False)
    ly_an.label(220, 26, "Especie anfiprótica: dona o acepta H^{+} según su reactante", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)
    ly_an.label(220, 44, "También el agua (H_{2}O): base con CH_{3}COOH, ácido con NH_{3}", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)

    ly_an.box_pill(220, 78, "Ion bicarbonato: HCO_{3}^{-}(ac)", bg="var(--bg-header)", border="var(--c-proc)", text_color="var(--c-proc)", font_size=9.3, min_width=206, height=26)

    ly_an.arrow(176, 92, 116, 134, color="var(--c-curve-1)", width=2.4)
    ly_an.arrow(264, 92, 324, 134, color="var(--c-curve-2)", width=2.4)
    ly_an.label(116, 112, "Dona H^{+}", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)
    ly_an.label(324, 112, "Acepta H^{+}", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)

    ly_an.raw('<rect x="16" y="138" width="194" height="122" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.3"/>')
    ly_an.label(113, 158, "Actúa como ÁCIDO", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_an.label(113, 184, "HCO_{3}^{-} + OH^{-} ⇌", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_an.label(113, 204, "CO_{3}^{2-} + H_{2}O", color="var(--c-curve-1)", font_size=8.8, weight="800", auto_place=False)
    ly_an.label(113, 232, "Base conjugada: CO_{3}^{2-}", color="var(--text-sub)", font_size=8.0, auto_place=False)

    ly_an.raw('<rect x="230" y="138" width="194" height="122" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_an.label(327, 158, "Actúa como BASE", color="var(--c-curve-2)", font_size=8.9, weight="800", auto_place=False)
    ly_an.label(327, 184, "HCO_{3}^{-} + H_{2}O ⇌", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_an.label(327, 204, "H_{2}CO_{3} + OH^{-}", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    ly_an.label(327, 232, "Ácido conjugado: H_{2}CO_{3}", color="var(--text-sub)", font_size=8.0, auto_place=False)

    ly_an.interactive_pt(113, 248, "Frente a OH⁻ (base fuerte), HCO₃⁻ cede un protón formando carbonato CO₃²⁻", color="var(--c-curve-1)", allow_float=True)
    ly_an.interactive_pt(327, 248, "Frente a H₂O (o un ácido), HCO₃⁻ acepta un protón formando H₂CO₃", color="var(--c-curve-2)", allow_float=True)

    # Capa 3: Enlace coordinado de Lewis BF3 + F- -> [BF4]- (Slide 39)
    ly_lw = cv.add_layer("ab_lewis_grp", visible=False)
    ly_lw.label(220, 26, "Teoría de Lewis (1923): enlace covalente coordinado o dativo", color="var(--c-proc)", font_size=9.2, weight="800", auto_place=False)

    # Molécula BF3 (izquierda: B en (86, 134))
    bx, by = 86.0, 134.0
    for fx, fy, flbl_x, flbl_y in ((86.0, 92.0, 86.0, 76.0), (53.0, 163.0, 41.0, 173.0), (119.0, 163.0, 131.0, 173.0)):
        ly_lw.line(bx, by, fx, fy, stroke="var(--axis)", width=2.0, cls="curve-line", obstacle=False)
        ly_lw.label(flbl_x, flbl_y, "F", color="var(--text-main)", font_size=9.4, weight="800", auto_place=False)
    ly_lw.circle(bx, by, 13, fill="var(--fill-forbid)", stroke="var(--c-curve-1)", width=1.8, cls="curve-line")
    ly_lw.label(bx, by + 3.5, "B", color="var(--c-curve-1)", font_size=10.5, weight="800", auto_place=False)
    ly_lw.label(bx, 206, "BF_{3} (Ácido A)", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly_lw.label(bx, 224, "Acepta par e^{-}", color="var(--text-sub)", font_size=8.0, auto_place=False)

    # Ion fluoruro :F- en (194, 134) con par libre y flecha curva hacia B
    fx0, fy0 = 194.0, 134.0
    ly_lw.circle(fx0, fy0, 13, fill="var(--fill-info)", stroke="var(--c-curve-3)", width=1.8, cls="curve-line")
    ly_lw.label(fx0, fy0 + 3.5, "F^{-}", color="var(--c-curve-3)", font_size=9.8, weight="800", auto_place=False)
    # Par solitario (2 puntos amarillos a la izquierda de F-)
    ly_lw.circle(174, 129, 2.3, fill="var(--c-proc)", stroke="var(--c-proc)", width=0.5, cls="curve-line")
    ly_lw.circle(174, 139, 2.3, fill="var(--c-proc)", stroke="var(--c-proc)", width=0.5, cls="curve-line")
    # Arco curvo de donación hacia el B
    pts_arc = [(172.0 - 72.0 * (k / 16.0), 125.0 - 38.0 * math.sin(math.pi * k / 16.0)) for k in range(17)]
    ly_lw.curve(pts_arc, color="var(--c-proc)", width=2.2, mid_arrow=True, arrow_at=0.65, obstacle=False)
    ly_lw.label(144, 72, "Par e^{-} dativo", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)
    ly_lw.label(fx0, 206, ":F^{-} (Base :B)", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_lw.label(fx0, 224, "Dona par e^{-}", color="var(--text-sub)", font_size=8.0, auto_place=False)

    # Flecha de reacción
    ly_lw.arrow(224, 134, 266, 134, color="var(--axis)", width=2.4)

    # Aducto [BF4]- en (346, 134)
    ax, ay = 346.0, 134.0
    # Corchetes verticales
    ly_lw.raw('<path class="axis-line" d="M 288 76 L 278 76 L 278 190 L 288 190" fill="none" stroke="var(--axis)" stroke-width="1.8"/>')
    ly_lw.raw('<path class="axis-line" d="M 404 76 L 414 76 L 414 190 L 404 190" fill="none" stroke="var(--axis)" stroke-width="1.8"/>')
    ly_lw.label(422, 82, "−", color="var(--c-curve-4)", font_size=12.0, weight="800", auto_place=False)

    for tx, ty, lx_t, ly_t in ((ax, 95, ax, 80), (ax, 173, ax, 188), (384, ay, 400, ay + 3)):
        ly_lw.line(ax, ay, tx, ty, stroke="var(--axis)", width=2.0, cls="curve-line", obstacle=False)
        ly_lw.label(lx_t, ly_t, "F", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    # Enlace dativo resaltado desde F izquierdo -> B
    ly_lw.arrow(304, ay, ax - 14, ay, color="var(--c-proc)", width=2.5, head=6.5)
    ly_lw.label(292, ay + 3, "F", color="var(--c-curve-3)", font_size=9.4, weight="800", auto_place=False)

    ly_lw.circle(ax, ay, 13, fill="var(--fill-purple)", stroke="var(--c-curve-4)", width=1.8, cls="curve-line")
    ly_lw.label(ax, ay + 3.5, "B", color="var(--c-curve-4)", font_size=10.5, weight="800", auto_place=False)
    ly_lw.label(ax, 214, "[BF_{4}]^{-} (Aducto A–B)", color="var(--c-curve-4)", font_size=8.8, weight="800", auto_place=False)
    ly_lw.label(ax, 234, "Enlace covalente dativo B←F", color="var(--c-proc)", font_size=8.0, weight="700", auto_place=False)

    ly_lw.interactive_pt(100, 134, "B en BF₃ acepta el par electrónico libre del ion F⁻ completando su octeto", color="var(--c-proc)", allow_float=True)

    return cv.render()


def render_sim_ka_alpha() -> str:
    cv = SvgCanvas(
        "svg_ka_alpha",
        aria_label="Curva de disociación alfa frente a concentración inicial, pares conjugados y producto iónico del agua",
        formula_pill="HCOOH (K_{a} = 1,8×10^{-4}): C_{o} = 0,10 M ⇒ %α = 4,15% (aprox. ≤ 5%)",
        formula_id="lblKaFormula",
    )

    # Capa 1: Curva %α vs C_o (ácido fórmico HCOOH, Ka = 1.8e-4)
    ly_c = cv.add_layer("ka_curve_grp", visible=True)
    wt = WorldTransform(xmin=0.0, xmax=0.60, ymin=0.0, ymax=12.5, px0=56.0, py0=34.0, px1=404.0, py1=240.0)
    ly_c.axes(
        wt,
        "C_{o} (M)",
        "%α",
        x_ticks=[(0.1, "0,1"), (0.2, "0,2"), (0.3, "0,3"), (0.4, "0,4"), (0.5, "0,5")],
        y_ticks=[(2, "2%"), (5, "5%"), (8, "8%"), (11, "11%")],
        show_grid=True,
    )

    ka = 1.8e-4
    pts_exact = []
    pts_approx = []
    for k in range(49):
        co = 0.014 + k * ((0.54 - 0.014) / 48.0)
        al_ex = (-ka + math.sqrt(ka * ka + 4.0 * ka * co)) / (2.0 * co) * 100.0
        al_ap = min(12.2, math.sqrt(ka / co) * 100.0)
        pts_exact.append(wt.to_px(co, al_ex))
        pts_approx.append(wt.to_px(co, al_ap))

    # Línea umbral %α = 5%
    t5_l = wt.to_px(0.0, 5.0)
    t5_r = wt.to_px(0.58, 5.0)
    ly_c.line(t5_l[0], t5_l[1], t5_r[0], t5_r[1], stroke="var(--c-curve-1)", width=1.4, dashed=True, cls="guide-line", obstacle=False)
    lim_lbl = wt.to_px(0.39, 5.45)
    ly_c.label(lim_lbl[0], lim_lbl[1], "Umbral %α = 5% (aprox.)", color="var(--c-curve-1)", font_size=8.1, weight="800", auto_place=False)

    # Curvas
    ly_c.curve(pts_approx, color="var(--c-proc)", width=2.0, dashed=True, obstacle=False)
    ly_c.curve(pts_exact, color="var(--c-curve-3)", width=2.6, obstacle=False)

    # Etiquetas de curvas y lectura dinámica arriba a la derecha
    ly_c.raw('<text id="kaInfo1" class="svg-lbl" x="282" y="42" text-anchor="middle" fill="var(--text-main)" font-size="9.0" font-weight="800">HCOOH (K<tspan dy="2.2" font-size="6.5">a</tspan><tspan dy="-2.2">&#8203; = 1,8×10⁻⁴) • C</tspan><tspan dy="2.2" font-size="6.5">o</tspan><tspan dy="-2.2">&#8203; = 0,10 M</tspan></text>')
    ly_c.raw('<text id="kaInfo2" class="svg-lbl" x="282" y="60" text-anchor="middle" fill="var(--c-curve-3)" font-size="8.6" font-weight="800">%α exacto = 4,15%  |  aprox. = 4,24%</text>')
    ly_c.raw('<text id="kaInfo3" class="svg-lbl" x="282" y="77" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.2" font-weight="700">Válida aproximación (%α ≤ 5%)</text>')

    p_def = wt.to_px(0.10, (-ka + math.sqrt(ka * ka + 4.0 * ka * 0.10)) / (2.0 * 0.10) * 100.0)
    ly_c.interactive_pt(
        p_def[0], p_def[1],
        "Al diluir (Co ↓), el porcentaje de ionización %α aumenta",
        color="var(--c-curve-3)", pt_id="kaAlphaPt"
    )

    # Capa 2: Pares conjugados Ka * Kb = Kw = 10^-14 (Diap. 23)
    ly_cj = cv.add_layer("ka_conj_grp", visible=False)
    ly_cj.label(220, 26, "Pares conjugados a 25 °C: K_{a} · K_{b} = 1,0×10^{-14} (relación inversa)", color="var(--text-main)", font_size=8.8, weight="800", auto_place=False)
    ly_cj.label(144, 46, "Fuerza del ÁCIDO (K_{a}) ←", color="var(--c-curve-1)", font_size=8.1, weight="800", auto_place=False)
    ly_cj.label(296, 46, "→ Fuerza de la BASE (K_{b})", color="var(--c-curve-3)", font_size=8.1, weight="800", auto_place=False)
    ly_cj.line(220, 54, 220, 224, stroke="var(--border)", width=1.4, dashed=True, cls="guide-line", obstacle=False)

    pairs = [
        ("HF", 10.8, "F^{-}", 3.2),
        ("CH_{3}COOH", 9.3, "CH_{3}COO^{-}", 4.7),
        ("H_{2}CO_{3}", 7.6, "HCO_{3}^{-}", 6.4),
        ("NH_{4}^{+}", 4.7, "NH_{3}", 9.3),
        ("HCO_{3}^{-}", 3.7, "CO_{3}^{2-}", 10.3),
    ]
    for idx, (acid, wa, base, wb) in enumerate(pairs):
        yc = 72.0 + idx * 33.0
        bw_a = wa * 8.4
        bw_b = wb * 8.4
        ly_cj.raw(f'<rect x="{214 - bw_a:.1f}" y="{yc - 9:.1f}" width="{bw_a:.1f}" height="18" rx="4" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.3"/>')
        ly_cj.raw(f'<rect x="226" y="{yc - 9:.1f}" width="{bw_b:.1f}" height="18" rx="4" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
        ly_cj.label(208 - bw_a, yc + 3.2, acid, color="var(--c-curve-1)", font_size=8.3, weight="800", anchor="end", auto_place=False)
        ly_cj.label(232 + bw_b, yc + 3.2, base, color="var(--c-curve-3)", font_size=8.3, weight="800", anchor="start", auto_place=False)

    ly_cj.label(220, 252, "Ej. metilamina (K_{b} = 4×10^{-4}) ⇒ K_{a}(CH_{3}NH_{3}^{+}) = 2,5×10^{-11}", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)
    ly_cj.interactive_pt(220, 72, "HF es el más fuerte de la serie ⇒ su base conjugada F⁻ es la más débil (Kb = 1,5×10⁻¹¹)", color="var(--c-curve-1)", allow_float=True)
    ly_cj.interactive_pt(220, 204, "CO₃²⁻ es la base más fuerte de la serie ⇒ su ácido conjugado HCO₃⁻ es el más débil", color="var(--c-curve-3)", allow_float=True)

    # Capa 3: Autoionización endotérmica del agua Kw(T)
    ly_kw = cv.add_layer("ka_kw_grp", visible=False)
    ly_kw.label(220, 26, "H_{2}O(l) + H_{2}O(l) + calor  ⇌  H_{3}O^{+}(ac) + OH^{-}(ac)", color="var(--c-curve-4)", font_size=9.1, weight="800", auto_place=False)

    # Panel T = 25 °C
    ly_kw.raw('<rect x="18" y="46" width="190" height="194" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.4"/>')
    ly_kw.label(113, 64, "T = 25 °C (298 K)", color="var(--c-curve-3)", font_size=9.1, weight="800", auto_place=False)
    ly_kw.line(42, 172, 184, 172, stroke="var(--axis)", width=1.4, cls="axis-line", obstacle=False)
    ly_kw.raw('<rect x="66" y="122" width="32" height="50" rx="4" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.6"/>')
    ly_kw.raw('<rect x="128" y="122" width="32" height="50" rx="4" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.6"/>')
    ly_kw.label(82, 114, "[H^{+}]", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)
    ly_kw.label(144, 114, "[OH^{-}]", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_kw.label(113, 190, "Ambas = 1,0×10^{-7} M", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly_kw.label(113, 209, "K_{w} = 1,0×10^{-14}", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_kw.label(113, 228, "Agua NEUTRA", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)

    # Panel T > 25 °C
    ly_kw.raw('<rect x="232" y="46" width="190" height="194" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.4"/>')
    ly_kw.label(327, 64, "T > 25 °C (ej. 50 °C / 372 K)", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_kw.line(256, 172, 398, 172, stroke="var(--axis)", width=1.4, cls="axis-line", obstacle=False)
    ly_kw.raw('<rect x="280" y="102" width="32" height="70" rx="4" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.6"/>')
    ly_kw.raw('<rect x="342" y="102" width="32" height="70" rx="4" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.6"/>')
    ly_kw.label(296, 93, "[H^{+}]↑", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)
    ly_kw.label(358, 93, "[OH^{-}]↑", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_kw.label(327, 190, "Ambas iguales > 10^{-7} M", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly_kw.label(327, 209, "K_{w} > 1,0×10^{-14}", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly_kw.label(327, 228, "¡Sigue siendo NEUTRA!", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)

    ly_kw.label(220, 260, "En agua pura a cualquier temperatura siempre [H^{+}] = [OH^{-}]", color="var(--c-proc)", font_size=8.5, weight="800", auto_place=False)
    ly_kw.interactive_pt(113, 146, "A 25 °C (298 K), Kw = 1,0×10⁻¹⁴ y [H⁺] = [OH⁻] = 1,0×10⁻⁷ M", color="var(--c-curve-3)", allow_float=True)
    ly_kw.interactive_pt(327, 136, "Al calentar (endotérmica) crece Kw > 10⁻¹⁴, pero [H⁺] = [OH⁻] sigue neutra", color="var(--c-curve-1)", allow_float=True)

    return cv.render()


FIGURE_RENDERERS: dict[str, Any] = {
    "q14_fig_homo_hetero": render_q14_fig_homo_hetero,
    "q14_fig_catalizador": render_q14_fig_catalizador,
    "sim_q_vs_k": render_sim_q_vs_k,
    "sim_le_chatelier": render_sim_le_chatelier,
    "sim_teorias_ab": render_sim_teorias_ab,
    "sim_ka_alpha": render_sim_ka_alpha,
}


_CTRL_Q_VS_K_JS = r"""
(() => {
  function subC(txt) {
    return txt
      .replaceAll('Qc', 'Q<tspan dy="2.2" font-size="6.8">c</tspan><tspan dy="-2.2">&#8203;</tspan>')
      .replaceAll('Kc', 'K<tspan dy="2.2" font-size="6.8">c</tspan><tspan dy="-2.2">&#8203;</tspan>');
  }

  function updateQvsK() {
    const qEl = document.getElementById('sld_q_val');
    if (!qEl || !window.SvgPlot2D) return;
    const q = parseFloat(qEl.value);
    const k = 4.0;
    const qStr = q.toFixed(1).replace('.', ',');
    const valSpan = document.getElementById('sld_q_val_val');
    if (valSpan) valSpan.textContent = qStr;

    const h = Math.max(6, Math.min(144, (q / 16.0) * 136));
    const yTop = 200 - h;
    const rect = document.getElementById('qkBarRect');
    const topLbl = document.getElementById('qkBarTopLbl');
    const titleEl = document.getElementById('qkTitle');
    const stateEl = document.getElementById('qkStateTxt');
    const actionEl = document.getElementById('qkActionTxt');
    const noteEl = document.getElementById('qkNoteTxt');
    const dirLine = document.getElementById('qkDirLine');
    const dirHead = document.getElementById('qkDirHead');
    const dirLine2 = document.getElementById('qkDirLine2');
    const dirHead2 = document.getElementById('qkDirHead2');
    const pill = document.getElementById('lblQKFormula');

    let col = 'var(--c-curve-2)';
    let fill = 'var(--fill-ok)';
    let stateHtml = 'Qc &lt; Kc: exceso de reactantes';
    let actionTxt = 'Evoluciona hacia productos (→)';
    let noteTxt = 'Aumentan [C], [D] hasta Q = 4,0';
    let pillRaw = `Qc = ${qStr} < Kc = 4,0  ⇒  Desplazamiento hacia productos (→)`;

    if (Math.abs(q - k) < 1e-6) {
      col = 'var(--c-proc)';
      fill = 'var(--fill-warn)';
      stateHtml = 'Qc = Kc: sistema en equilibrio';
      actionTxt = 'Sin desplazamiento neto (vd = vi)';
      noteTxt = 'Concentraciones permanecen ctes';
      pillRaw = `Qc = ${qStr} = Kc = 4,0  ⇒  Sistema en equilibrio químico`;
    } else if (q > k) {
      col = 'var(--c-curve-1)';
      fill = 'var(--fill-forbid)';
      stateHtml = 'Qc &gt; Kc: exceso de productos';
      actionTxt = 'Evoluciona hacia reactantes (←)';
      noteTxt = 'Se consumen C, D hasta Q = 4,0';
      pillRaw = `Qc = ${qStr} > Kc = 4,0  ⇒  Desplazamiento hacia reactantes (←)`;
    }

    if (rect) {
      rect.setAttribute('y', yTop.toFixed(1));
      rect.setAttribute('height', h.toFixed(1));
      rect.setAttribute('stroke', col);
      rect.setAttribute('fill', fill);
    }
    if (topLbl) {
      topLbl.textContent = qStr;
      topLbl.setAttribute('y', Math.max(46, yTop - 8).toFixed(1));
      topLbl.setAttribute('fill', col);
    }
    if (titleEl) {
      titleEl.innerHTML = subC(`Diagnóstico instantáneo: Qc = ${qStr} frente a Kc = 4,0`);
    }
    if (stateEl) {
      stateEl.innerHTML = subC(stateHtml);
      stateEl.setAttribute('fill', col);
    }
    if (actionEl) actionEl.textContent = actionTxt;
    if (noteEl) noteEl.textContent = noteTxt;

    if (dirLine && dirHead && dirLine2 && dirHead2) {
      if (Math.abs(q - k) < 1e-6) {
        dirLine.setAttribute('stroke', 'var(--c-proc)');
        dirHead.setAttribute('fill', 'var(--c-proc)');
        window.SvgPlot2D.updateArrow(dirLine, dirHead, 276, 95, 364, 95, 7.5);
        dirLine2.setAttribute('visibility', 'visible');
        dirHead2.setAttribute('visibility', 'visible');
        dirLine2.setAttribute('stroke', 'var(--c-proc)');
        dirHead2.setAttribute('fill', 'var(--c-proc)');
        window.SvgPlot2D.updateArrow(dirLine2, dirHead2, 364, 108, 276, 108, 7.5);
      } else if (q < k) {
        dirLine.setAttribute('stroke', col);
        dirHead.setAttribute('fill', col);
        window.SvgPlot2D.updateArrow(dirLine, dirHead, 276, 100, 364, 100, 8.5);
        dirLine2.setAttribute('visibility', 'hidden');
        dirHead2.setAttribute('visibility', 'hidden');
      } else {
        dirLine.setAttribute('stroke', col);
        dirHead.setAttribute('fill', col);
        window.SvgPlot2D.updateArrow(dirLine, dirHead, 364, 100, 276, 100, 8.5);
        dirLine2.setAttribute('visibility', 'hidden');
        dirHead2.setAttribute('visibility', 'hidden');
      }
    }

    let mx = 220;
    if (q < k) {
      mx = 58 + ((q - 0.5) / (4.0 - 0.5)) * (220 - 58);
    } else if (q > k) {
      mx = 220 + ((q - 4.0) / (16.0 - 4.0)) * (382 - 220);
    }
    const mkPt = document.getElementById('qkMarkerPt');
    if (mkPt) {
      window.SvgPlot2D.movePt(mkPt, mx, 246);
      const ring = mkPt.querySelector('.pt-ring');
      const dot = mkPt.querySelector('.pt-dot');
      if (ring) ring.setAttribute('stroke', col);
      if (dot) dot.setAttribute('fill', col);
    }

    const qGrp = document.getElementById('q_slider_grp');
    if (pill && (!qGrp || qGrp.style.display !== 'none')) {
      pill.innerHTML = subC(pillRaw);
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS.q_vs_k = updateQvsK;
  const sldQ = document.getElementById('sld_q_val');
  if (sldQ) {
    sldQ.addEventListener('input', updateQvsK);
    updateQvsK();
  }
})();
"""


_CTRL_KA_ALPHA_JS = r"""
(() => {
  function subChem(txt) {
    return txt
      .replaceAll('Ka', 'K<tspan dy="2.2" font-size="6.8">a</tspan><tspan dy="-2.2">&#8203;</tspan>')
      .replaceAll('Co', 'C<tspan dy="2.2" font-size="6.8">o</tspan><tspan dy="-2.2">&#8203;</tspan>')
      .replaceAll('10^-4', '10<tspan dy="-3.0" font-size="6.6">−4</tspan><tspan dy="3.0">&#8203;</tspan>');
  }

  function updateKaAlpha() {
    const coEl = document.getElementById('sld_co_val');
    if (!coEl || !window.SvgPlot2D) return;
    const co = parseFloat(coEl.value);
    const ka = 1.8e-4;
    const coStr = co.toFixed(2).replace('.', ',');
    const valSpan = document.getElementById('sld_co_val_val');
    if (valSpan) valSpan.textContent = `${coStr} M`;

    const alEx = ((-ka + Math.sqrt(ka * ka + 4.0 * ka * co)) / (2.0 * co)) * 100.0;
    const alAp = Math.sqrt(ka / co) * 100.0;
    const alExStr = alEx.toFixed(2).replace('.', ',');
    const alApStr = alAp.toFixed(2).replace('.', ',');
    const valid = alEx <= 5.0;

    const wt = window.SvgPlot2D.worldTransform(0.0, 0.60, 0.0, 12.5, 56.0, 34.0, 404.0, 240.0);
    const [px, py] = wt.toPx(co, Math.min(12.3, alEx));
    const ptEl = document.getElementById('kaAlphaPt');
    const col = valid ? 'var(--c-curve-2)' : 'var(--c-curve-1)';
    if (ptEl) {
      window.SvgPlot2D.movePt(ptEl, px, py);
      const ring = ptEl.querySelector('.pt-ring');
      const dot = ptEl.querySelector('.pt-dot');
      if (ring) ring.setAttribute('stroke', col);
      if (dot) dot.setAttribute('fill', col);
      ptEl.setAttribute(
        'data-title',
        `Para Co = ${coStr} M: %α exacto = ${alExStr}% vs aprox. = ${alApStr}%`
      );
    }

    const i1 = document.getElementById('kaInfo1');
    const i2 = document.getElementById('kaInfo2');
    const i3 = document.getElementById('kaInfo3');
    if (i1) i1.innerHTML = subChem(`HCOOH (Ka = 1,8×10^-4) • Co = ${coStr} M`);
    if (i2) {
      i2.textContent = `%α exacto = ${alExStr}%  |  aprox. = ${alApStr}%`;
      i2.setAttribute('fill', valid ? 'var(--c-curve-3)' : 'var(--c-curve-1)');
    }
    if (i3) {
      i3.textContent = valid ? 'Válida aproximación (%α ≤ 5%)' : 'Supera 5%: usar cuadrática exacta';
      i3.setAttribute('fill', valid ? 'var(--c-curve-2)' : 'var(--c-curve-1)');
    }

    const pill = document.getElementById('lblKaFormula');
    const cGrp = document.getElementById('ka_curve_grp');
    if (pill && (!cGrp || cGrp.style.display !== 'none')) {
      const tag = valid ? 'aprox. ≤ 5%' : '> 5%, usar cuadrática';
      pill.innerHTML = subChem(`HCOOH (Ka = 1,8×10^-4): Co = ${coStr} M ⇒ %α = ${alExStr}% (${tag})`);
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS.ka_alpha = updateKaAlpha;
  const sldCo = document.getElementById('sld_co_val');
  if (sldCo) {
    sldCo.addEventListener('input', updateKaAlpha);
    updateKaAlpha();
  }
})();
"""


CONTROLLERS_JS: dict[str, str] = {
    "q_vs_k": _CTRL_Q_VS_K_JS,
    "ka_alpha": _CTRL_KA_ALPHA_JS,
}
