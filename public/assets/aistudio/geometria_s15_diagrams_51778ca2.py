#!/usr/bin/env python3
"""
geometria_s15_diagrams.py — Generador determinista de diagramas SVG 2D y controladores
para Geometría Semana 15 (Poliedros y Teorema de Euler).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

from typing import Any

from .svg_components import (
    SvgCanvas,
    svg_math_tspans,
)


def render_sim_poliedros_euler() -> str:
    cv = SvgCanvas(
        "sim_poliedros_euler",
        aria_label="Teorema de Euler V + C = A + 2, poliedro convexo vs no convexo y conteo de aristas",
        formula_pill="Tetraedro:  V = 4, C = 4, A = 6  ⇒  4 + 4 = 6 + 2",
        formula_id="lblEulerFormula",
    )

    # ------------------------------------------------------------------
    # Modo 1: Poliedros convexos de Diap. 11 (slider sld_poliedro: 1..4)
    # ------------------------------------------------------------------
    ly1 = cv.add_layer("euler_convexos_grp", visible=True)
    ly1.raw(
        '<text id="euTitle" class="svg-lbl" x="220" y="26" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.2" font-weight="800">'
        'Teorema de Euler en poliedros convexos: V + C = A + 2</text>'
    )

    # Contenedor izquierdo para el poliedro (x: 18..218, y: 40..248)
    ly1.raw(
        '<rect x="18" y="40" width="200" height="206" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    # Grupo dinámico que el controlador JS rellena con caras, aristas y vértices
    ly1.raw('<g id="euPolyDraw"></g>')

    # Panel derecho de métricas (w=194, h=206)
    ly1.raw(
        '<rect x="228" y="40" width="194" height="206" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly1.raw(
        '<text id="euName" class="svg-lbl" x="325" y="62" text-anchor="middle" '
        'fill="var(--c-curve-3)" font-size="9.6" font-weight="800">1. Tetraedro</text>'
    )
    ly1.raw(
        '<text id="euFacesDesc" class="svg-lbl" x="325" y="81" text-anchor="middle" '
        'fill="var(--text-sub)" font-size="8.2" font-weight="700">4 caras triangulares</text>'
    )
    ly1.line(242, 92, 408, 92, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)

    ly1.raw(
        '<text id="euVCA" class="svg-lbl" x="325" y="114" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.3" font-weight="800">V = 4  •  C = 4  •  A = 6</text>'
    )
    ly1.raw(
        '<text id="euEulerEq" class="svg-lbl" x="325" y="138" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="9.1" font-weight="800">V + C = 8  =  A + 2</text>'
    )
    ly1.line(242, 152, 408, 152, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)

    ly1.raw(
        '<text id="euDiagEq" class="svg-lbl" x="325" y="174" text-anchor="middle" '
        'fill="var(--c-proc)" font-size="8.6" font-weight="800">Diagonales poliedro: D = 0</text>'
    )
    ly1.raw(
        '<text id="euAngEq" class="svg-lbl" x="325" y="196" text-anchor="middle" '
        'fill="var(--c-curve-4)" font-size="8.6" font-weight="800">Suma ángulos: 360°(2) = 720°</text>'
    )
    ly1.raw(
        '<text id="euCheckBadge" class="svg-lbl" x="325" y="226" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.4" font-weight="800">✓ Cumple Teorema de Euler</text>'
    )

    ly1.raw(
        '<text id="euReadout" class="svg-lbl" x="220" y="266" text-anchor="middle" '
        'fill="var(--text-sub)" font-size="8.3" font-weight="700">'
        'Mueve el selector (1–4) para recorrer los 4 poliedros de la Diapositiva 11</text>'
    )
    ly1.interactive_pt(
        118.0,
        58.0,
        "Vértice superior del poliedro: en todo poliedro convexo V + C = A + 2",
        color="var(--c-proc)",
        pt_id="euPtTop",
        allow_float=True,
    )

    # ------------------------------------------------------------------
    # Modo 2: Convexo vs. No Convexo (Diap. 5, 6, 10) y límite de Euler
    # ------------------------------------------------------------------
    ly2 = cv.add_layer("euler_noconvexo_grp", visible=False)
    ly2.label(
        220,
        25,
        "Poliedro convexo vs. no convexo (Diap. 5–6 y 10)",
        color="var(--text-main)",
        font_size=9.2,
        weight="800",
        auto_place=False,
    )

    # Panel izquierdo: Convexo
    ly2.raw(
        '<rect x="18" y="40" width="196" height="186" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>'
    )
    ly2.label(116, 58, "Convexo (interior convexo)", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    # Tronco hexagonal / hexaedro convexo simplificado (vista frontal/oblicua)
    c_pts = [(70, 96), (138, 86), (176, 118), (156, 174), (86, 182), (56, 146)]
    ly2.raw(
        '<polygon class="iso-plane" points="70,96 138,86 176,118 156,174 86,182 56,146" '
        'fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.8"/>'
    )
    ly2.line(70, 96, 116, 134, stroke="var(--c-curve-2)", width=1.4, cls="curve-line", obstacle=False)
    ly2.line(176, 118, 116, 134, stroke="var(--c-curve-2)", width=1.4, cls="curve-line", obstacle=False)
    ly2.line(86, 182, 116, 134, stroke="var(--c-curve-2)", width=1.4, cls="curve-line", obstacle=False)
    # Segmento PQ interior
    ly2.line(78, 134, 152, 142, stroke="var(--c-proc)", width=2.2, cls="curve-line", obstacle=False)
    ly2.interactive_pt(78, 134, "P interior: todo segmento PQ permanece 100 % dentro del poliedro", color="var(--c-proc)")
    ly2.label(78, 121, "P", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)
    ly2.label(152, 129, "Q", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)
    ly2.label(116, 204, "Todas sus caras son convexas", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly2.label(116, 218, "PQ ⊂ interior  (sin cortes)", color="var(--c-curve-2)", font_size=7.9, weight="800", auto_place=False)

    # Panel derecho: No convexo (Octaedro en L, Diap. 6)
    ly2.raw(
        '<rect x="226" y="40" width="196" height="186" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.3"/>'
    )
    ly2.label(324, 58, "No convexo (octaedro en L)", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    # L 3D estilizada
    ly2.raw(
        '<polygon class="iso-plane" points="258,130 296,130 296,86 356,86 356,178 258,178" '
        'fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.8"/>'
    )
    ly2.raw(
        '<polygon class="iso-plane" points="296,86 318,74 378,74 356,86" '
        'fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.5"/>'
    )
    ly2.raw(
        '<polygon class="iso-plane" points="356,86 378,74 378,164 356,178" '
        'fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.5"/>'
    )
    ly2.raw(
        '<polygon class="iso-plane" points="258,130 280,118 296,118 296,130" '
        'fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.4"/>'
    )
    # Segmento RS que cruza el exterior por la esquina entrante
    ly2.line(274, 152, 326, 102, stroke="var(--c-proc)", width=2.2, dashed=True, cls="curve-line", obstacle=False)
    ly2.interactive_pt(300, 127, "Tramo exterior: RS une dos puntos interiores pero sale fuera del poliedro", color="var(--c-curve-1)")
    ly2.label(270, 166, "R", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)
    ly2.label(334, 102, "S", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)
    ly2.label(324, 204, "Cara en L no convexa (Diap. 10)", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly2.label(324, 218, "V=12, C=8, A=18 (sin túnel)", color="var(--c-curve-1)", font_size=7.9, weight="800", auto_place=False)

    ly2.box_pill(
        220,
        252,
        "Con túnel/perforación (no simplemente conexo) falla Euler: V + C = A",
        bg="var(--fill-warn)",
        border="var(--c-proc)",
        text_color="var(--c-proc)",
        font_size=8.2,
        min_width=404,
        height=24,
    )

    # ------------------------------------------------------------------
    # Modo 3: Conteo de aristas 2A = Σ n_k C_k (T3) y 2A = Vm (T6)
    # ------------------------------------------------------------------
    ly3 = cv.add_layer("euler_aristas_grp", visible=False)
    ly3.label(
        220,
        25,
        "Doble conteo de aristas: Teorema 3 y Teorema 6",
        color="var(--text-main)",
        font_size=9.2,
        weight="800",
        auto_place=False,
    )

    # Panel superior: Teorema 3 (cada arista pertenece a 2 caras)
    ly3.raw(
        '<rect x="20" y="38" width="400" height="110" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly3.label(220, 56, "Teorema 3 (Diap. 12): cada arista se comparte entre 2 caras", color="var(--c-curve-3)", font_size=8.7, weight="800", auto_place=False)

    # Dos caras adyacentes compartiendo arista central
    ly3.raw('<polygon class="iso-plane" points="50,126 112,72 132,126" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.6"/>')
    ly3.raw('<polygon class="iso-plane" points="132,126 112,72 184,76 184,126" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.6"/>')
    ly3.line(112, 72, 132, 126, stroke="var(--c-proc)", width=3.0, cls="curve-line", obstacle=False)
    ly3.interactive_pt(122, 99, "Arista compartida: se cuenta 1 vez en la cara triangular y 1 vez en la cuadrangular (2 veces)", color="var(--c-proc)")
    ly3.label(92, 114, "n_1=3", color="var(--c-curve-3)", font_size=8.1, weight="800", auto_place=False)
    ly3.label(160, 104, "n_2=4", color="var(--c-curve-2)", font_size=8.1, weight="800", auto_place=False)

    ly3.label(304, 84, "n_1 + n_2 + ... + n_C = 2A", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)
    ly3.label(304, 108, "Ejemplo Diap. 12: 8(3) + 2(4) = 32", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)
    ly3.label(304, 130, "⇒  2A = 32  ⇒  A = 16 aristas", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)

    # Panel inferior: Teorema 6 (cada arista conecta 2 vértices)
    ly3.raw(
        '<rect x="20" y="158" width="400" height="110" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly3.label(220, 176, "Teorema 6 (Diap. 21): m aristas por vértice ⇒ V·m = 2A", color="var(--c-curve-4)", font_size=8.7, weight="800", auto_place=False)

    # Esquema vértices u y v conectados por una arista
    u_pt = (72.0, 224.0)
    v_pt = (164.0, 224.0)
    for dx_r, dy_r in ((-22, -24), (-26, 20), (-4, 28)):
        ly3.line(u_pt[0], u_pt[1], u_pt[0] + dx_r, u_pt[1] + dy_r, stroke="var(--guide)", width=1.5, cls="guide-line", obstacle=False)
    for dx_r, dy_r in ((22, -24), (26, 20), (4, 28)):
        ly3.line(v_pt[0], v_pt[1], v_pt[0] + dx_r, v_pt[1] + dy_r, stroke="var(--guide)", width=1.5, cls="guide-line", obstacle=False)
    ly3.line(u_pt[0], u_pt[1], v_pt[0], v_pt[1], stroke="var(--c-curve-4)", width=2.8, cls="curve-line", obstacle=False)
    ly3.interactive_pt(u_pt[0], u_pt[1], "Cada vértice aporta m extremos de arista; al sumar V vértices cada arista se cuenta 2 veces", color="var(--c-curve-4)")
    ly3.interactive_pt(v_pt[0], v_pt[1], "En todo poliedro convexo m ≥ 3 en cada vértice", color="var(--c-curve-4)")
    ly3.label(u_pt[0], 198, "m=4", color="var(--c-curve-4)", font_size=8.1, weight="800", auto_place=False)
    ly3.label(v_pt[0], 198, "m=4", color="var(--c-curve-4)", font_size=8.1, weight="800", auto_place=False)

    ly3.label(304, 204, "A = (V · m) / 2   (m ≥ 3)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)
    ly3.label(304, 226, "Ejemplo Diap. 23: V = 12, m = 4", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)
    ly3.label(304, 248, "⇒  A = 12(4)/2 = 24 aristas", color="var(--c-curve-4)", font_size=8.6, weight="800", auto_place=False)

    return cv.render()


def render_sim_angulos_diagonales() -> str:
    cv = SvgCanvas(
        "sim_angulos_diagonales",
        aria_label="Diagonales del poliedro vs diagonales de cara y suma de ángulos internos",
        formula_pill="Prisma n = 4  •  C(8,2) = 28 = 12(A) + 12(cara) + 4(poliedro)",
        formula_id="lblDiagFormula",
    )

    # ------------------------------------------------------------------
    # Modo 1: Prisma n-gonal (slider sld_n_base: 3..6)
    # ------------------------------------------------------------------
    ly1 = cv.add_layer("diag_prisma_grp", visible=True)
    ly1.raw(
        '<text id="dpTitle" class="svg-lbl" x="220" y="25" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.1" font-weight="800">'
        + svg_math_tspans('Prisma recto de base n = 4: D = C(V,2) − A − ∑ D_cara', base_size=9.1)
        + '</text>'
    )

    # Panel izquierdo: dibujo dinámico del prisma (x: 18..214, y: 38..212)
    ly1.raw(
        '<rect x="18" y="38" width="196" height="172" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly1.raw('<g id="dpPrismaDraw"></g>')

    # Panel derecho: tabla métrica (x: 224..422, y: 38..212)
    ly1.raw(
        '<rect x="224" y="38" width="198" height="172" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly1.raw(
        '<text id="dpCVA" class="svg-lbl" x="323" y="60" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.0" font-weight="800">C = 6  •  V = 8  •  A = 12</text>'
    )
    ly1.raw(
        '<text id="dpComb" class="svg-lbl" x="323" y="84" text-anchor="middle" '
        'fill="var(--text-sub)" font-size="8.4" font-weight="700">Pares totales: C(8, 2) = 28</text>'
    )
    ly1.line(238, 96, 408, 96, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly1.raw(
        '<text id="dpDc" class="svg-lbl" x="323" y="116" text-anchor="middle" '
        'fill="var(--c-curve-3)" font-size="8.5" font-weight="800">'
        + svg_math_tspans('Diagonales de cara: ∑ D_c = 12', base_size=8.5)
        + '</text>'
    )
    ly1.raw(
        '<text id="dpDpol" class="svg-lbl" x="323" y="140" text-anchor="middle" '
        'fill="var(--c-curve-1)" font-size="9.4" font-weight="800">Diagonales poliedro: D = 4</text>'
    )
    ly1.line(238, 154, 408, 154, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly1.raw(
        '<text id="dpAng" class="svg-lbl" x="323" y="176" text-anchor="middle" '
        'fill="var(--c-curve-4)" font-size="8.4" font-weight="800">'
        + svg_math_tspans('S_∠ = 360°(6) = 2160°', base_size=8.4)
        + '</text>'
    )
    ly1.raw(
        '<text id="dpNote" class="svg-lbl" x="323" y="198" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.0" font-weight="700">Diagonal del poliedro: caras distintas</text>'
    )

    # Barra proporcional apilada de C(V,2) abajo (x: 24..416, y: 226..244)
    ly1.raw(
        '<text id="dpBarTitle" class="svg-lbl" x="220" y="222" text-anchor="middle" '
        'fill="var(--text-sub)" font-size="8.0" font-weight="700">'
        'Partición exacta de las C(8,2) = 28 uniones entre vértices:</text>'
    )
    ly1.raw('<rect id="dpBarA" x="24" y="230" width="168" height="16" rx="3" fill="var(--c-curve-2)" opacity="0.82"/>')
    ly1.raw('<rect id="dpBarDc" x="192" y="230" width="168" height="16" rx="0" fill="var(--c-curve-3)" opacity="0.82"/>')
    ly1.raw('<rect id="dpBarD" x="360" y="230" width="56" height="16" rx="3" fill="var(--c-curve-1)" opacity="0.90"/>')
    ly1.raw(
        '<text id="dpBarLegend" class="svg-lbl" x="220" y="264" text-anchor="middle" '
        'fill="var(--text-main)" font-size="8.3" font-weight="800">'
        + svg_math_tspans('Verde: A = 12   •   Azul: ∑ D_cara = 12   •   Rojo: D = 4', base_size=8.3)
        + '</text>'
    )
    ly1.interactive_pt(
        116.0,
        124.0,
        "Una diagonal del poliedro une dos vértices que no comparten ninguna cara",
        color="var(--c-curve-1)",
        pt_id="dpPtDiag",
        allow_float=True,
    )

    # ------------------------------------------------------------------
    # Modo 2: Teorema 4 (Suma de ángulos internos y vértices uniformes)
    # ------------------------------------------------------------------
    ly2 = cv.add_layer("diag_angulos_grp", visible=False)
    ly2.label(
        220,
        25,
        "Suma angular de todas las caras (Teorema 4 — Diap. 13)",
        color="var(--text-main)",
        font_size=9.1,
        weight="800",
        auto_place=False,
    )

    # Panel superior: Demostración por caras -> aristas -> vértices
    ly2.raw(
        '<rect x="20" y="38" width="400" height="106" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-curve-4)" stroke-width="1.3"/>'
    )
    ly2.label(220, 58, "Deducción directa desde las C caras (n_1, n_2, ..., n_C lados):", color="var(--c-curve-4)", font_size=8.6, weight="800", auto_place=False)
    ly2.label(220, 82, "S = ∑ 180°(n_i − 2)  =  180°(∑ n_i − 2C)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly2.label(220, 105, "Como ∑ n_i = 2A:   S = 180°(2A − 2C) = 360°(A − C)", color="var(--c-curve-3)", font_size=8.7, weight="800", auto_place=False)
    ly2.label(220, 129, "Por Euler (A − C = V − 2):   S_∠ = 360°(V − 2)", color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)

    # Panel inferior: Aplicación a vértices uniformes (Diap. 23 y 28)
    ly2.raw(
        '<rect x="20" y="156" width="400" height="112" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-proc)" stroke-width="1.3"/>'
    )
    ly2.label(220, 176, "Atajo UNI para vértices uniformes (Ej. 5 — Diap. 23):", color="var(--c-proc)", font_size=8.7, weight="800", auto_place=False)

    # Dibujo de un vértice con 2 cuadrados (90°) + 2 triángulos equiláteros (60°)
    vx, vy = 96.0, 224.0
    ly2.raw('<polygon class="iso-plane" points="96,224 56,224 56,188 96,188" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.4"/>')
    ly2.raw('<polygon class="iso-plane" points="96,224 96,188 136,188 136,224" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.4"/>')
    ly2.raw('<polygon class="iso-plane" points="96,224 62,248 96,258" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.4"/>')
    ly2.raw('<polygon class="iso-plane" points="96,224 96,258 130,248" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.4"/>')
    ly2.interactive_pt(vx, vy, "Alrededor de cada vértice concurren 2 ángulos de 90° y 2 de 60°: suma = 300° (< 360°)", color="var(--c-proc)", allow_float=True)
    ly2.label(75, 208, "90°", color="var(--c-curve-3)", font_size=7.9, weight="800", auto_place=False)
    ly2.label(117, 208, "90°", color="var(--c-curve-3)", font_size=7.9, weight="800", auto_place=False)
    ly2.label(82, 245, "60°", color="var(--c-curve-2)", font_size=7.7, weight="800", auto_place=False)
    ly2.label(110, 245, "60°", color="var(--c-curve-2)", font_size=7.7, weight="800", auto_place=False)

    ly2.label(278, 202, "Suma por vértice = 90°+90°+60°+60° = 300°", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly2.label(278, 224, "300° · V = 360°(V − 2)   ⇒   60°V = 720°", color="var(--c-proc)", font_size=8.5, weight="800", auto_place=False)
    ly2.label(278, 248, "V = 12  •  A = 12(4)/2 = 24  •  C = 14", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)

    # ------------------------------------------------------------------
    # Modo 3: Ejercicio 4 / Problema 113 oficial (Diap. 20)
    # ------------------------------------------------------------------
    ly3 = cv.add_layer("diag_p113_grp", visible=False)
    ly3.label(
        220,
        25,
        "Aplicación oficial (Diap. 20 / Prob. 113): 5 cuadrangulares + n triangulares",
        color="var(--text-main)",
        font_size=8.7,
        weight="800",
        auto_place=False,
    )

    # 4 cajas de flujo deductivo (w=92 para holgura >= 20px)
    steps_box = [
        (66, 78, 92, "1. Caras", "C = n + 5", "var(--c-curve-3)", "var(--fill-info)"),
        (170, 78, 92, "2. Aristas", "2A = 20+3n", "var(--c-curve-2)", "var(--fill-ok)"),
        (274, 78, 92, "3. Euler", "V = (14+n)/2", "var(--c-curve-4)", "var(--fill-purple)"),
        (377, 78, 90, "4. Dato D=10", "n = 4 (par)", "var(--c-proc)", "var(--fill-warn)"),
    ]
    for bx, by, bw, st_t, st_v, scol, sfill in steps_box:
        ly3.raw(
            f'<rect x="{bx - bw / 2:.1f}" y="{by - 26}" width="{bw}" height="52" rx="8" '
            f'fill="{sfill}" stroke="{scol}" stroke-width="1.4"/>'
        )
        ly3.label(bx, by - 7, st_t, color="var(--text-sub)", font_size=7.4, weight="700", auto_place=False)
        ly3.label(bx, by + 13, st_v, color=scol, font_size=7.6, weight="800", auto_place=False)

    for ax1, ax2 in ((112, 124), (216, 228), (320, 332)):
        ly3.arrow(ax1, 78, ax2, 78, color="var(--text-muted)", width=1.8, head=4.8)

    # Ecuación desarrollada en caja central
    ly3.raw(
        '<rect x="20" y="124" width="400" height="142" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly3.label(220, 146, "Ecuación de diagonales del poliedro (Teorema 5):", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly3.label(220, 170, "D = C(V, 2) − A − ∑ D_cara  =  C(V, 2) − A − 5(2)  =  10", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly3.label(220, 194, "Con n = 4:   C = 9,   A = (20 + 12)/2 = 16,   V = (14 + 4)/2 = 9", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)
    ly3.label(220, 218, "Comprobación:   C(9, 2) − 16 − 10  =  36 − 16 − 10  =  10", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    ly3.box_pill(
        220,
        248,
        "Respuesta oficial:  A = 16 aristas  (4 caras triangulares)",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.6,
        min_width=364,
        height=22,
    )
    ly3.interactive_pt(
        370,
        104,
        "Como 2A = 20 + 3n es par, n debe ser par; al probar n = 4 se obtiene V = 9, A = 16 y D = 10",
        color="var(--c-proc)",
        allow_float=True,
    )

    return cv.render()


EULER_POLIEDROS_JS = r"""
(() => {
  const POLS = {
    1: {
      name: '1. Tetraedro',
      facesDesc: '4 caras triangulares',
      V: 4, C: 4, A: 6, Dc: 0, D: 0,
      check: '✓ V + C = 8  =  A + 2',
      pill: 'Tetraedro:  V = 4, C = 4, A = 6  ⇒  4 + 4 = 6 + 2',
      pts: [[118, 62], [58, 198], [178, 212], [150, 146]],
      faces: [
        { idx: [0, 1, 2], fill: 'var(--fill-info)', stroke: 'var(--c-curve-3)' },
        { idx: [0, 2, 3], fill: 'var(--fill-ok)', stroke: 'var(--c-curve-2)' }
      ],
      edges: [
        [0, 1, false], [1, 2, false], [2, 0, false],
        [0, 3, false], [2, 3, false], [1, 3, true]
      ],
      diag: null
    },
    2: {
      name: '2. Prisma triangular',
      facesDesc: '2 triángulos + 3 cuadriláteros',
      V: 6, C: 5, A: 9, Dc: 6, D: 0,
      check: '✓ V + C = 11  =  A + 2',
      pill: 'Prisma triangular:  V = 6, C = 5, A = 9  ⇒  6 + 5 = 9 + 2',
      pts: [[72, 92], [164, 92], [118, 64], [72, 206], [164, 206], [118, 174]],
      faces: [
        { idx: [0, 1, 2], fill: 'var(--fill-ok)', stroke: 'var(--c-curve-2)' },
        { idx: [0, 1, 4, 3], fill: 'var(--fill-info)', stroke: 'var(--c-curve-3)' }
      ],
      edges: [
        [0, 1, false], [1, 2, false], [2, 0, false],
        [0, 3, false], [1, 4, false], [3, 4, false],
        [2, 5, true], [3, 5, true], [4, 5, true]
      ],
      diag: null
    },
    3: {
      name: '3. Bipirámide triangular',
      facesDesc: '6 caras triangulares (1 diagonal)',
      V: 5, C: 6, A: 9, Dc: 0, D: 1,
      check: '✓ V + C = 11  =  A + 2  (D = 1)',
      pill: 'Bipirámide triangular:  V = 5, C = 6, A = 9  ⇒  D = C(5,2) − 9 = 1',
      pts: [[118, 56], [58, 146], [178, 152], [134, 118], [118, 228]],
      faces: [
        { idx: [0, 1, 2], fill: 'var(--fill-ok)', stroke: 'var(--c-curve-2)' },
        { idx: [4, 1, 2], fill: 'var(--fill-info)', stroke: 'var(--c-curve-3)' }
      ],
      edges: [
        [0, 1, false], [0, 2, false], [1, 2, false],
        [4, 1, false], [4, 2, false],
        [0, 3, true], [1, 3, true], [2, 3, true], [4, 3, true]
      ],
      diag: [0, 4]
    },
    4: {
      name: '4. Pirámide cuadrangular',
      facesDesc: '1 cuadrilátero + 4 triángulos',
      V: 5, C: 5, A: 8, Dc: 2, D: 0,
      check: '✓ V + C = 10  =  A + 2',
      pill: 'Pirámide cuadrangular:  V = 5, C = 5, A = 8  ⇒  5 + 5 = 8 + 2',
      pts: [[118, 60], [50, 210], [148, 216], [186, 174], [94, 168]],
      faces: [
        { idx: [0, 1, 2], fill: 'var(--fill-info)', stroke: 'var(--c-curve-3)' },
        { idx: [0, 2, 3], fill: 'var(--fill-ok)', stroke: 'var(--c-curve-2)' }
      ],
      edges: [
        [0, 1, false], [0, 2, false], [0, 3, false],
        [1, 2, false], [2, 3, false],
        [0, 4, true], [1, 4, true], [3, 4, true]
      ],
      diag: null
    }
  };

  function updateEulerPoliedro() {
    const sld = document.getElementById('sld_poliedro');
    if (!sld) return;
    const idx = Math.max(1, Math.min(4, Math.round(parseFloat(sld.value))));
    const d = POLS[idx];
    const vLbl = document.getElementById('sld_poliedro_val');
    if (vLbl) vLbl.textContent = d.name.replace(/^\d+\.\s*/, '');

    const draw = document.getElementById('euPolyDraw');
    if (draw) {
      let html = '';
      d.faces.forEach((f) => {
        const pStr = f.idx.map((k) => d.pts[k].join(',')).join(' ');
        html += `<polygon class="iso-plane" points="${pStr}" fill="${f.fill}" stroke="none"/>`;
      });
      d.edges.forEach(([i, j, dash]) => {
        const [x1, y1] = d.pts[i];
        const [x2, y2] = d.pts[j];
        const st = dash ? 'var(--guide)' : 'var(--c-curve-3)';
        const da = dash ? ' stroke-dasharray="4,3"' : '';
        const w = dash ? '1.3' : '1.9';
        html += `<line class="${dash ? 'guide-line' : 'curve-line'}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${st}" stroke-width="${w}"${da}/>`;
      });
      if (d.diag) {
        const [x1, y1] = d.pts[d.diag[0]];
        const [x2, y2] = d.pts[d.diag[1]];
        html += `<line class="curve-line" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="var(--c-curve-1)" stroke-width="2.3" stroke-dasharray="5,3"/>`;
      }
      d.pts.forEach(([vx, vy], k) => {
        const col = (d.diag && (k === d.diag[0] || k === d.diag[1])) ? 'var(--c-curve-1)' : 'var(--c-proc)';
        html += `<circle cx="${vx}" cy="${vy}" r="3.6" fill="${col}" stroke="var(--node-stroke)" stroke-width="1.3"/>`;
      });
      draw.innerHTML = html;
    }

    if (window.SvgPlot2D) {
      window.SvgPlot2D.movePt(document.getElementById('euPtTop'), d.pts[0][0], d.pts[0][1]);
    }

    const sAng = 360 * (d.V - 2);
    const setTxt = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };
    setTxt('euName', d.name);
    setTxt('euFacesDesc', d.facesDesc);
    setTxt('euVCA', `V = ${d.V}  •  C = ${d.C}  •  A = ${d.A}`);
    setTxt('euEulerEq', `V + C = ${d.V + d.C}  =  A + 2`);
    setTxt('euDiagEq', `D_cara = ${d.Dc}  ⇒  D = ${d.D}`);
    const diagEl = document.getElementById('euDiagEq');
    if (diagEl) {
      diagEl.innerHTML = `D<tspan dy="2.2" font-size="6.6">cara</tspan><tspan dy="-2.2">&#8203;</tspan> = ${d.Dc}  ⇒  D = ${d.D}`;
    }
    setTxt('euAngEq', `S = 360°(${d.V - 2}) = ${sAng}°`);
    setTxt('euCheckBadge', d.check);

    const grp = document.getElementById('euler_convexos_grp');
    const pill = document.getElementById('lblEulerFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.textContent = d.pill;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['euler_poliedros'] = updateEulerPoliedro;
  const sld = document.getElementById('sld_poliedro');
  if (sld) {
    sld.addEventListener('input', updateEulerPoliedro);
    updateEulerPoliedro();
  }
})();
"""


DIAG_PRISMA_JS = r"""
(() => {
  function updateDiagPrisma() {
    const sld = document.getElementById('sld_n_base');
    if (!sld) return;
    const n = Math.max(3, Math.min(6, Math.round(parseFloat(sld.value))));
    const valLbl = document.getElementById('sld_n_base_val');
    if (valLbl) valLbl.textContent = `n = ${n}`;

    const C = n + 2;
    const V = 2 * n;
    const A = 3 * n;
    const totalPairs = (V * (V - 1)) / 2;
    const Dc = 2 * ((n * (n - 3)) / 2) + n * 2;
    const D = totalPairs - A - Dc;
    const S = 360 * (V - 2);

    // Dibujo isométrico limpio del prisma regular de n lados
    const cx = 116.0;
    const cyTop = 76.0;
    const cyBot = 166.0;
    const rx = 58.0;
    const ry = 20.0;

    const topPts = [];
    const botPts = [];
    for (let k = 0; k < n; k++) {
      const ang = -Math.PI * 0.72 + (2 * Math.PI * k) / n;
      const x = cx + rx * Math.cos(ang);
      const dy = ry * Math.sin(ang);
      topPts.push([x, cyTop + dy]);
      botPts.push([x, cyBot + dy]);
    }

    const draw = document.getElementById('dpPrismaDraw');
    if (draw) {
      let html = '';
      // Base superior rellena
      const topStr = topPts.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(' ');
      html += `<polygon class="iso-plane" points="${topStr}" fill="var(--fill-info)" stroke="none"/>`;

      // Base inferior (punteada donde queda detrás)
      for (let k = 0; k < n; k++) {
        const [x1, y1] = botPts[k];
        const [x2, y2] = botPts[(k + 1) % n];
        const isBack = (y1 < cyBot - 1 && y2 < cyBot - 1);
        html += `<line class="${isBack ? 'guide-line' : 'curve-line'}" x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${isBack ? 'var(--guide)' : 'var(--c-curve-2)'}" stroke-width="${isBack ? 1.2 : 1.8}"${isBack ? ' stroke-dasharray="4,3"' : ''}/>`;
      }
      // Aristas laterales
      for (let k = 0; k < n; k++) {
        const [x1, y1] = topPts[k];
        const [x2, y2] = botPts[k];
        const isBack = (y1 < cyTop - 3);
        html += `<line class="${isBack ? 'guide-line' : 'curve-line'}" x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${isBack ? 'var(--guide)' : 'var(--c-curve-2)'}" stroke-width="${isBack ? 1.2 : 1.7}"${isBack ? ' stroke-dasharray="4,3"' : ''}/>`;
      }
      // Base superior
      for (let k = 0; k < n; k++) {
        const [x1, y1] = topPts[k];
        const [x2, y2] = topPts[(k + 1) % n];
        html += `<line class="curve-line" x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="var(--c-curve-2)" stroke-width="1.9"/>`;
      }

      // Diagonal de cara lateral (siempre existe para n >= 3)
      html += `<line class="curve-line" x1="${topPts[0][0].toFixed(1)}" y1="${topPts[0][1].toFixed(1)}" x2="${botPts[1][0].toFixed(1)}" y2="${botPts[1][1].toFixed(1)}" stroke="var(--c-curve-3)" stroke-width="2.1" stroke-dasharray="4,2"/>`;

      // Diagonal del poliedro (solo si n >= 4: une vértices en caras distintas)
      let ptTarget = [0.5 * (topPts[0][0] + botPts[1][0]), 0.5 * (topPts[0][1] + botPts[1][1])];
      if (n >= 4) {
        const opp = Math.floor(n / 2);
        const pA = topPts[0];
        const pB = botPts[opp];
        html += `<line class="curve-line" x1="${pA[0].toFixed(1)}" y1="${pA[1].toFixed(1)}" x2="${pB[0].toFixed(1)}" y2="${pB[1].toFixed(1)}" stroke="var(--c-curve-1)" stroke-width="2.5"/>`;
        ptTarget = [0.5 * (pA[0] + pB[0]), 0.5 * (pA[1] + pB[1])];
      }

      // Vértices
      [...topPts, ...botPts].forEach(([vx, vy]) => {
        html += `<circle cx="${vx.toFixed(1)}" cy="${vy.toFixed(1)}" r="3.2" fill="var(--c-proc)" stroke="var(--node-stroke)" stroke-width="1.2"/>`;
      });
      draw.innerHTML = html;

      if (window.SvgPlot2D) {
        window.SvgPlot2D.movePt(document.getElementById('dpPtDiag'), ptTarget[0], ptTarget[1]);
      }
    }

    // Actualizar textos y barra apilada
    const titleEl = document.getElementById('dpTitle');
    if (titleEl) {
      titleEl.innerHTML = `Prisma de base n = ${n}: D = C(V,2) − A − ∑ D<tspan dy="2.2" font-size="6.6">cara</tspan><tspan dy="-2.2">&#8203;</tspan>`;
    }
    const setTxt = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };
    setTxt('dpCVA', `C = ${C}  •  V = ${V}  •  A = ${A}`);
    setTxt('dpComb', `Pares totales: C(${V}, 2) = ${totalPairs}`);
    const dcEl = document.getElementById('dpDc');
    if (dcEl) {
      dcEl.innerHTML = `Diagonales de cara: ∑ D<tspan dy="2.2" font-size="6.6">c</tspan><tspan dy="-2.2">&#8203;</tspan> = ${Dc}`;
    }
    setTxt('dpDpol', `Diagonales poliedro: D = ${D}`);
    const angEl = document.getElementById('dpAng');
    if (angEl) {
      angEl.innerHTML = `S<tspan dy="2.2" font-size="6.6">∠</tspan><tspan dy="-2.2">&#8203;</tspan> = 360°(${V - 2}) = ${S}°`;
    }
    setTxt('dpNote', n === 3 ? 'n = 3: todo par comparte cara ⇒ D = 0' : `Roja: une caras distintas (D = ${D})`);

    setTxt('dpBarTitle', `Partición exacta de las C(${V}, 2) = ${totalPairs} uniones entre vértices:`);
    const legEl = document.getElementById('dpBarLegend');
    if (legEl) {
      legEl.innerHTML = `Verde: A = ${A}   •   Azul: ∑ D<tspan dy="2.2" font-size="6.4">cara</tspan><tspan dy="-2.2">&#8203;</tspan> = ${Dc}   •   Rojo: D = ${D}`;
    }

    const totalW = 392.0;
    const x0 = 24.0;
    const wA = (A / totalPairs) * totalW;
    const wDc = (Dc / totalPairs) * totalW;
    const wD = Math.max(0.0, totalW - wA - wDc);

    const bA = document.getElementById('dpBarA');
    const bDc = document.getElementById('dpBarDc');
    const bD = document.getElementById('dpBarD');
    if (bA) { bA.setAttribute('x', x0.toFixed(1)); bA.setAttribute('width', wA.toFixed(1)); }
    if (bDc) { bDc.setAttribute('x', (x0 + wA).toFixed(1)); bDc.setAttribute('width', wDc.toFixed(1)); }
    if (bD) {
      bD.setAttribute('x', (x0 + wA + wDc).toFixed(1));
      bD.setAttribute('width', wD.toFixed(1));
      bD.setAttribute('visibility', D > 0 ? 'visible' : 'hidden');
    }

    const grp = document.getElementById('diag_prisma_grp');
    const pill = document.getElementById('lblDiagFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.textContent = `Prisma n = ${n}  •  C(${V},2) = ${totalPairs} = ${A}(A) + ${Dc}(cara) + ${D}(poliedro)`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['diag_prisma'] = updateDiagPrisma;
  const sld = document.getElementById('sld_n_base');
  if (sld) {
    sld.addEventListener('input', updateDiagPrisma);
    updateDiagPrisma();
  }
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_poliedros_euler": render_sim_poliedros_euler,
    "sim_angulos_diagonales": render_sim_angulos_diagonales,
}

CONTROLLERS_JS: dict[str, str] = {
    "euler_poliedros": EULER_POLIEDROS_JS,
    "diag_prisma": DIAG_PRISMA_JS,
}
