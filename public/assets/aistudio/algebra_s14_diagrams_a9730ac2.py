#!/usr/bin/env python3
"""
algebra_s14_diagrams.py — Generador determinista de diagramas SVG 2D y controladores
para Álgebra Semana 14 (Determinantes, Cofactores, Adjunta, Inversa y Semejanza).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

from typing import Any

from .svg_components import SvgCanvas, svg_math_tspans


def _draw_det_bars(ly: Any, x_left: float, x_right: float, y_top: float, y_bot: float, color: str = "var(--axis)", width: float = 1.9) -> None:
    ly.line(x_left, y_top, x_left, y_bot, stroke=color, width=width, cls="axis-line", obstacle=False)
    ly.line(x_right, y_top, x_right, y_bot, stroke=color, width=width, cls="axis-line", obstacle=False)


def _draw_brackets(ly: Any, x_left: float, x_right: float, y_top: float, y_bot: float, color: str = "var(--axis)", width: float = 1.8) -> None:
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


def render_sim_sarrus_propiedades() -> str:
    cv = SvgCanvas(
        "sim_sarrus_propiedades",
        aria_label="Escalamiento global |rA| = r^n|A|, regla de Sarrus 3x3, Jacobi y Vandermonde",
        formula_pill="1 fila × 2 ⇒ 2|A| = 10   •   Matriz 2A (n=3) ⇒ |2A| = 2^{3}|A| = 40",
        formula_id="lblSarrusFormula",
    )

    # Modo 0 (default, slider sld_esc_r en [-2..3], val=2): Escalamiento 1 fila vs toda la matriz
    ly_e = cv.add_layer("sp_escala_grp", visible=True)
    ly_e.raw(
        '<text id="spEscTitle" class="svg-lbl" x="220" y="27" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.2" font-weight="800">'
        'Orden n = 3 (|A| = 5): factor r = 2 en 1 fila vs matriz rA</text>'
    )

    # Panel izquierdo (height=196 > 120, ancho=196)
    ly_e.raw(
        '<rect x="16" y="40" width="196" height="196" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>'
    )
    ly_e.raw(
        '<text id="spLeftHead" class="svg-lbl" x="114" y="60" text-anchor="middle" '
        'fill="var(--c-curve-3)" font-size="8.8" font-weight="800">Solo Fila 1 × r  (r = 2)</text>'
    )
    _draw_det_bars(ly_e, 38, 190, 72, 148, color="var(--c-curve-3)", width=1.9)
    ly_e.raw(
        f'<text id="spLeftR1" class="svg-lbl" x="114" y="92" text-anchor="middle" '
        f'fill="var(--c-proc)" font-size="8.8" font-weight="800">{svg_math_tspans("2a_{11}   2a_{12}   2a_{13}", 8.8)}</text>'
    )
    ly_e.label(114, 115, "a_{21}    a_{22}    a_{23}", color="var(--text-sub)", font_size=8.6, weight="700", auto_place=False)
    ly_e.label(114, 138, "a_{31}    a_{32}    a_{33}", color="var(--text-sub)", font_size=8.6, weight="700", auto_place=False)
    ly_e.raw(
        '<text id="spLeftDet" class="svg-lbl" x="114" y="176" text-anchor="middle" '
        'fill="var(--c-curve-3)" font-size="9.1" font-weight="800">|B| = 2 · |A| = 10</text>'
    )
    ly_e.label(114, 196, "r sale 1 vez (lineal por fila)", color="var(--text-muted)", font_size=7.9, weight="700", auto_place=False)
    ly_e.interactive_pt(
        114,
        220,
        "Si multiplicas una sola fila (o columna) por r, el determinante se multiplica por r¹ = r",
        color="var(--c-curve-3)",
        allow_float=True,
    )

    # Panel derecho
    ly_e.raw(
        '<rect x="228" y="40" width="196" height="196" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>'
    )
    ly_e.raw(
        '<text id="spRightHead" class="svg-lbl" x="326" y="60" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.8" font-weight="800">Toda la matriz rA  (n = 3)</text>'
    )
    _draw_det_bars(ly_e, 250, 402, 72, 148, color="var(--c-curve-2)", width=1.9)
    ly_e.raw(
        f'<text id="spRightR1" class="svg-lbl" x="326" y="92" text-anchor="middle" '
        f'fill="var(--c-proc)" font-size="8.8" font-weight="800">{svg_math_tspans("2a_{11}   2a_{12}   2a_{13}", 8.8)}</text>'
    )
    ly_e.raw(
        f'<text id="spRightR2" class="svg-lbl" x="326" y="115" text-anchor="middle" '
        f'fill="var(--c-proc)" font-size="8.8" font-weight="800">{svg_math_tspans("2a_{21}   2a_{22}   2a_{23}", 8.8)}</text>'
    )
    ly_e.raw(
        f'<text id="spRightR3" class="svg-lbl" x="326" y="138" text-anchor="middle" '
        f'fill="var(--c-proc)" font-size="8.8" font-weight="800">{svg_math_tspans("2a_{31}   2a_{32}   2a_{33}", 8.8)}</text>'
    )
    ly_e.raw(
        f'<text id="spRightDet" class="svg-lbl" x="326" y="176" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="9.1" font-weight="800">{svg_math_tspans("|2A| = 2^{3}|A| = 40", 9.1)}</text>'
    )
    ly_e.label(326, 196, "Extrae r de cada una de las 3 filas", color="var(--text-muted)", font_size=7.9, weight="700", auto_place=False)
    ly_e.interactive_pt(
        326,
        220,
        "En rA cada una de las n filas tiene factor r: el determinante sale multiplicado por rⁿ",
        color="var(--c-curve-2)",
        allow_float=True,
    )

    ly_e.raw(
        f'<text id="spEscComp" class="svg-lbl" x="220" y="262" text-anchor="middle" '
        f'fill="var(--c-proc)" font-size="8.9" font-weight="800">{svg_math_tspans("Razón:  |2A| / |B| = 40 / 10 = 2^{2} = 4", 8.9)}</text>'
    )

    # Modo 1: Regla de Sarrus 3x3 (+ y -)
    ly_s = cv.add_layer("sp_sarrus_grp", visible=False)
    ly_s.label(220, 27, "Regla de Sarrus (solo orden 3×3): repetir C_{1} y C_{2} a la derecha", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    ly_s.raw('<rect x="16" y="42" width="278" height="148" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_s.raw('<rect x="304" y="42" width="120" height="148" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')

    # Barras de determinante 3x3 y línea divisoria para columnas repetidas
    _draw_det_bars(ly_s, 30, 184, 54, 174, color="var(--axis)", width=1.9)
    ly_s.line(184, 54, 184, 174, stroke="var(--guide)", width=1.2, dashed=True, cls="guide-line", obstacle=False)

    cols_x = [56.0, 108.0, 160.0, 212.0, 264.0]
    rows_y = [78.0, 114.0, 150.0]

    # Diagonales positivas (descendentes) en verde
    for k in range(3):
        x_a, y_a = cols_x[k], rows_y[0]
        x_b, y_b = cols_x[k + 2], rows_y[2]
        ly_s.line(x_a - 6, y_a - 5, x_b + 8, y_b + 6, stroke="var(--c-curve-2)", width=2.0, cls="curve-line", opacity=0.65, obstacle=False)

    # Diagonales negativas (ascendentes) en rojo discontinuo
    for k in range(3):
        x_a, y_a = cols_x[k], rows_y[2]
        x_b, y_b = cols_x[k + 2], rows_y[0]
        ly_s.line(x_a - 6, y_a + 5, x_b + 8, y_b - 6, stroke="var(--c-curve-1)", width=1.8, dashed=True, cls="curve-line", opacity=0.65, obstacle=False)

    mat_s = [
        ["2", "1", "3", "2", "1"],
        ["0", "4", "−1", "0", "4"],
        ["1", "2", "0", "1", "2"],
    ]
    for r_i, row_vals in enumerate(mat_s):
        for c_i, val in enumerate(row_vals):
            col_t = "var(--text-main)" if c_i < 3 else "var(--text-muted)"
            ly_s.label(cols_x[c_i], rows_y[r_i] + 4, val, color=col_t, font_size=10.5, weight="800", auto_place=False)

    # Puntos interactivos sobre las líneas de Sarrus
    ly_s.interactive_pt(108.0, 114.0, "Diagonales descendentes (+): 2·4·0 + 1·(−1)·1 + 3·0·2 = −1", color="var(--c-curve-2)")
    ly_s.interactive_pt(160.0, 114.0, "Diagonales ascendentes (−): −[1·4·3 + 2·(−1)·2 + 0·0·1] = −(12 − 4 + 0) = −8", color="var(--c-curve-1)")

    # Panel derecho de cálculo
    ly_s.label(364, 62, "Productos (+)", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_s.label(364, 80, "0 + (−1) + 0 = −1", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_s.line(316, 94, 412, 94, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_s.label(364, 114, "Productos (−)", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly_s.label(364, 132, "−(12 − 4 + 0) = −8", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_s.line(316, 146, 412, 146, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_s.label(364, 168, "|A| = −1 − 8 = −9", color="var(--c-proc)", font_size=9.2, weight="800", auto_place=False)

    ly_s.box_pill(
        220,
        228,
        "Sarrus solo aplica a 3×3: en 4×4 o mayor debe usarse Jacobi + Laplace",
        bg="var(--fill-warn)",
        border="var(--c-proc)",
        text_color="var(--c-proc)",
        font_size=8.4,
        min_width=404,
        height=24,
    )

    # Modo 2: Jacobi vs Vandermonde
    ly_jv = cv.add_layer("sp_jacvand_grp", visible=False)
    ly_jv.label(220, 26, "Teorema de Jacobi (invariante) y Determinante de Vandermonde", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    # Panel superior Jacobi (h=102, w=408 -> mantener textos < 365px)
    ly_jv.raw('<rect x="16" y="40" width="408" height="102" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.2"/>')
    ly_jv.label(220, 59, "Jacobi: sumar múltiplo de otra fila conserva |A|; intercambiar invierte signo", color="var(--c-curve-2)", font_size=8.3, weight="800", auto_place=False)

    _draw_det_bars(ly_jv, 44, 118, 70, 116, color="var(--axis)", width=1.6)
    ly_jv.label(81, 88, "2    1", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_jv.label(81, 108, "3    5", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_jv.label(81, 131, "|A| = 7", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)

    ly_jv.arrow(130, 94, 198, 94, color="var(--c-curve-2)", width=2.2, head=6.5)
    ly_jv.label(164, 83, "f_{2} ← f_{2}+2f_{1}", color="var(--c-proc)", font_size=7.9, weight="800", auto_place=False)
    ly_jv.interactive_pt(164, 94, "Teorema de Jacobi: sumar α·fila j a la fila i deja |A| idéntico (aquí 2·7 − 7·1 = 7)", color="var(--c-curve-2)")

    _draw_det_bars(ly_jv, 210, 284, 70, 116, color="var(--c-curve-2)", width=1.6)
    ly_jv.label(247, 88, "2    1", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_jv.label(247, 108, "7    7", color="var(--c-curve-2)", font_size=9.5, weight="800", auto_place=False)
    ly_jv.label(247, 131, "|B| = 7", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)

    ly_jv.line(302, 68, 302, 132, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_jv.label(360, 88, "f_{1} ↔ f_{2}", color="var(--c-curve-1)", font_size=8.8, weight="800", auto_place=False)
    ly_jv.label(360, 108, "|A'| = −|A| = −7", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly_jv.label(360, 128, "2 swaps ⇒ +|A|", color="var(--text-sub)", font_size=7.9, weight="700", auto_place=False)

    # Panel inferior Vandermonde (h=114, w=408)
    ly_jv.raw('<rect x="16" y="154" width="408" height="114" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.2"/>')
    ly_jv.label(220, 173, "Vandermonde 4×4:  V(3, 4, 5, 6) = ∏_{j>i} (a_{j} − a_{i})", color="var(--c-curve-3)", font_size=8.7, weight="800", auto_place=False)

    v_xs = [70.0, 166.0, 262.0, 358.0]
    v_vals = [3, 4, 5, 6]
    ly_jv.line(60, 222, 370, 222, stroke="var(--axis)", width=1.6, cls="axis-line", obstacle=False)
    # Arcos superiores (j = i + 1)
    for i in range(3):
        xm = 0.5 * (v_xs[i] + v_xs[i + 1])
        ly_jv.raw(
            f'<path class="arc-line" d="M {v_xs[i]:.1f} 222 Q {xm:.1f} 190 {v_xs[i+1]:.1f} 222" '
            'fill="none" stroke="var(--c-curve-3)" stroke-width="1.5"/>'
        )
        ly_jv.label(xm, 198, f"{v_vals[i+1]}−{v_vals[i]}=1", color="var(--c-curve-3)", font_size=7.7, weight="700", auto_place=False)
    # Arcos largos inferiores: (3,5)=2, (4,6)=2, (3,6)=3
    ly_jv.raw('<path class="arc-line" d="M 70 222 Q 166 248 262 222" fill="none" stroke="var(--c-proc)" stroke-width="1.3" stroke-dasharray="3,2"/>')
    ly_jv.raw('<path class="arc-line" d="M 166 222 Q 262 248 358 222" fill="none" stroke="var(--c-proc)" stroke-width="1.3" stroke-dasharray="3,2"/>')
    for idx, (vx, val) in enumerate(zip(v_xs, v_vals), 1):
        ly_jv.interactive_pt(vx, 222, f"Nodo Vandermonde a{idx} = {val}: aporta diferencias hacia la derecha", color="var(--c-curve-3)", allow_float=True)
        ly_jv.label(vx, 240, f"a_{idx}={val}", color="var(--text-main)", font_size=8.1, weight="800", auto_place=False)

    ly_jv.label(220, 258, "Producto: (6−5)(6−4)(6−3)(5−4)(5−3)(4−3) = 1·2·3·1·2·1 = 12", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)

    return cv.render()


def render_sim_cofactores_laplace() -> str:
    cv = SvgCanvas(
        "sim_cofactores_laplace",
        aria_label="Menores M_ij, cofactores C_ij, errata oficial de diapositiva 19 y desarrollo de Laplace",
        formula_pill="a_{21} = 5  •  M_{21} = −36  •  C_{21} = (−1)^{2+1} M_{21} = +36",
        formula_id="lblCofFormula",
    )

    # Modo 0 (default, slider sld_cof_pos in [1..9], val=4 -> (2,1)): Menor & Cofactor en A oficial
    ly_m = cv.add_layer("cof_menor_grp", visible=True)
    ly_m.raw(
        f'<text id="cofTitle" class="svg-lbl" x="220" y="27" text-anchor="middle" '
        f'fill="var(--text-main)" font-size="9.0" font-weight="800">'
        f'{svg_math_tspans("Matriz oficial A (14.1 diap. 18-19): elemento a_{21} = 5", 9.0)}</text>'
    )

    # Matriz 3x3 a la izquierda: cx=[52, 98, 144], cy=[76, 118, 160]
    ly_m.raw('<rect x="20" y="42" width="160" height="162" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    _draw_brackets(ly_m, 32, 168, 56, 180, color="var(--axis)", width=1.8)

    # Líneas de tachado de fila i y columna j (default i=2 -> y=118, j=1 -> x=52)
    ly_m.raw('<line id="cofRowStrike" class="guide-line" x1="36" y1="118" x2="164" y2="118" stroke="var(--c-curve-1)" stroke-width="10" opacity="0.22"/>')
    ly_m.raw('<line id="cofColStrike" class="guide-line" x1="52" y1="60" x2="52" y2="176" stroke="var(--c-curve-1)" stroke-width="24" opacity="0.18"/>')
    ly_m.raw('<rect id="cofCellRing" x="38" y="104" width="28" height="28" rx="6" fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="2.0"/>')

    mat_a = [[1, 2, 4], [5, 6, 7], [8, 9, 0]]
    cxs = [52.0, 98.0, 144.0]
    cys = [76.0, 118.0, 160.0]
    for r_i in range(3):
        for c_i in range(3):
            ly_m.label(cxs[c_i], cys[r_i] + 4, str(mat_a[r_i][c_i]), color="var(--text-main)", font_size=11.0, weight="800", auto_place=False)

    ly_m.label(100, 194, "Fila y columna tachadas", color="var(--text-muted)", font_size=7.8, weight="700", auto_place=False)

    # Panel derecho de cálculo (height=162 > 120)
    ly_m.raw('<rect x="194" y="42" width="230" height="162" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.2"/>')
    ly_m.raw(
        f'<text id="cofSignLbl" class="svg-lbl" x="309" y="63" text-anchor="middle" '
        f'fill="var(--c-curve-3)" font-size="8.7" font-weight="800">{svg_math_tspans("Signo: (−1)^{2+1} = −1", 8.7)}</text>'
    )
    _draw_det_bars(ly_m, 266, 352, 74, 122, color="var(--c-curve-2)", width=1.8)
    ly_m.raw('<text id="cofSubR1" class="svg-lbl" x="309" y="92" text-anchor="middle" fill="var(--text-main)" font-size="10.2" font-weight="800">2     4</text>')
    ly_m.raw('<text id="cofSubR2" class="svg-lbl" x="309" y="114" text-anchor="middle" fill="var(--text-main)" font-size="10.2" font-weight="800">9     0</text>')

    ly_m.raw(
        f'<text id="cofMinorLbl" class="svg-lbl" x="309" y="144" text-anchor="middle" '
        f'fill="var(--text-main)" font-size="8.6" font-weight="700">{svg_math_tspans("Menor M_{21} = 2(0) − 4(9) = −36", 8.6)}</text>'
    )
    ly_m.raw(
        f'<text id="cofValLbl" class="svg-lbl" x="309" y="166" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="9.4" font-weight="800">{svg_math_tspans("Cofactor C_{21} = (−1)(−36) = +36", 9.4)}</text>'
    )
    ly_m.raw(
        '<text id="cofErrLbl" class="svg-lbl" x="309" y="190" text-anchor="middle" '
        'fill="var(--c-curve-1)" font-size="8.1" font-weight="800">Errata diap. 19: imprime 56 (real +36)</text>'
    )

    ly_m.box_pill(
        220,
        242,
        "Erratas diap. 19 corregidas: C_{21} = 36 (no 56), C_{31} = −10 (no −6), C_{33} = −4 (no −3)",
        bg="var(--fill-forbid)",
        border="var(--c-curve-1)",
        text_color="var(--c-curve-1)",
        font_size=7.9,
        min_width=404,
        height=24,
        text_id="cofBannerLbl",
    )

    # Modo 1: Tablero de signos (-1)^{i+j}
    ly_sg = cv.add_layer("cof_signos_grp", visible=False)
    ly_sg.label(220, 27, "Patrón de signos (−1)^{i+j} para cofactores y regla de Laplace", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    ly_sg.raw('<rect x="18" y="42" width="186" height="170" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    s_xs = [56.0, 111.0, 166.0]
    s_ys = [76.0, 126.0, 176.0]
    for r_i in range(3):
        for c_i in range(3):
            even = (r_i + c_i) % 2 == 0
            bg = "var(--fill-ok)" if even else "var(--fill-forbid)"
            bd = "var(--c-curve-2)" if even else "var(--c-curve-1)"
            sgn = "+" if even else "−"
            ly_sg.raw(
                f'<rect x="{s_xs[c_i] - 21:.1f}" y="{s_ys[r_i] - 19:.1f}" width="42" height="38" rx="7" '
                f'fill="{bg}" stroke="{bd}" stroke-width="1.4"/>'
            )
            ly_sg.label(s_xs[c_i], s_ys[r_i] + 5, sgn, color=bd, font_size=13.5, weight="800", auto_place=False)

    ly_sg.interactive_pt(56.0, 76.0, "i+j = 2 (par) ⇒ (−1)² = +1; toda la diagonal principal lleva signo +", color="var(--c-curve-2)", allow_float=True)
    ly_sg.interactive_pt(111.0, 76.0, "i+j = 3 (impar) ⇒ (−1)³ = −1; las 4 posiciones adyacentes al centro llevan −", color="var(--c-curve-1)", allow_float=True)

    ly_sg.raw('<rect x="216" y="42" width="206" height="170" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.2"/>')
    ly_sg.label(319, 64, "Fórmula de Cofactor", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)
    ly_sg.label(319, 88, "C_{ij} = (−1)^{i+j} M_{ij}", color="var(--c-proc)", font_size=9.5, weight="800", auto_place=False)
    ly_sg.line(232, 106, 406, 106, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_sg.label(319, 128, "Desarrollo de Laplace", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    ly_sg.label(319, 152, "|A| = ∑ a_{i₀j} C_{i₀j}  (fila i₀)", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_sg.label(319, 174, "|A| = ∑ a_{ij₀} C_{ij₀}  (col j₀)", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_sg.label(319, 198, "Elige fila/col con MÁS CEROS", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)

    ly_sg.box_pill(
        220,
        244,
        "Matriz triangular T: Laplace sucesivo da |T| = t_{11}·t_{22}···t_{nn}  (|I_{n}| = 1)",
        bg="var(--fill-info)",
        border="var(--c-curve-3)",
        text_color="var(--c-curve-3)",
        font_size=8.4,
        min_width=404,
        height=24,
    )

    # Modo 2: Estrategia Jacobi + Laplace (4x4 oficial diap. 21 -> 244)
    ly_lp = cv.add_layer("cof_laplace_grp", visible=False)
    ly_lp.label(220, 27, "Estrategia Jacobi + Laplace: reducir fila 2 a [0, 1, 0, 0] (diap. 21)", color="var(--text-main)", font_size=8.8, weight="800", auto_place=False)

    ly_lp.raw('<rect x="16" y="42" width="194" height="164" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_lp.label(113, 59, "Tras Jacobi (f_{2}−f_{3}, C_{2}−C_{1}, C_{2}−C_{3})", color="var(--c-curve-3)", font_size=7.7, weight="800", auto_place=False)
    _draw_det_bars(ly_lp, 34, 192, 68, 174, color="var(--axis)", width=1.7)
    # Resaltar fila 2 [0, 1, 0, 0]
    ly_lp.raw('<rect x="40" y="96" width="146" height="22" rx="4" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.2"/>')
    rows_4 = [
        ("3     2     1     9", "var(--text-main)"),
        ("0     1     0     0", "var(--c-curve-2)"),
        ("−2    5   −10    2", "var(--text-sub)"),
        ("3     3    −1     2", "var(--text-sub)"),
    ]
    for r_i, (r_txt, r_col) in enumerate(rows_4):
        ly_lp.label(113, 86 + r_i * 25, r_txt, color=r_col, font_size=8.8, weight="800", auto_place=False)
    ly_lp.label(113, 192, "Solo sobrevive a_{22} = 1", color="var(--c-curve-2)", font_size=8.1, weight="800", auto_place=False)

    ly_lp.arrow(212, 124, 240, 124, color="var(--c-proc)", width=2.2, head=6.5)
    ly_lp.interactive_pt(226, 124, "Al anular 3 entradas en fila 2, Laplace se reduce a un único determinante 3×3", color="var(--c-proc)")

    ly_lp.raw('<rect x="246" y="42" width="178" height="164" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.2"/>')
    ly_lp.label(335, 62, "Colapsa a 1 solo cofactor", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)
    ly_lp.label(335, 83, "D = 1·(−1)^{2+2} · M_{22}", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    _draw_det_bars(ly_lp, 274, 396, 94, 166, color="var(--c-curve-2)", width=1.6)
    for r_i, r_txt in enumerate(("3     1     9", "−2   −10    2", "3    −1     2")):
        ly_lp.label(335, 112 + r_i * 22, r_txt, color="var(--text-main)", font_size=8.7, weight="700", auto_place=False)
    ly_lp.label(335, 190, "Sarrus 3×3 ⇒ D = +244", color="var(--c-curve-2)", font_size=9.1, weight="800", auto_place=False)

    ly_lp.box_pill(
        220,
        244,
        "Regla UNI: haz 0s con Jacobi antes de aplicar Laplace (ahorras 75% de cálculos)",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.2,
        min_width=404,
        height=24,
    )

    return cv.render()


def render_sim_adjunta_inversa() -> str:
    cv = SvgCanvas(
        "sim_adjunta_inversa",
        aria_label="Atajo 2x2 de adjunta e inversa, caso singular, ruta 3x3 y trampas de exponentes",
        formula_pill="|A| = 6 ≠ 0  •  adj(A) siempre existe  •  A^{-1} = (1/6) adj(A)",
        formula_id="lblAdjFormula",
    )

    # Modo 0 (default, slider sld_adj_d in [1..5], val=4): Atajo 2x2 y caso singular d=2
    ly_2 = cv.add_layer("adj_2x2_grp", visible=True)
    ly_2.raw(
        '<text id="adj2Title" class="svg-lbl" x="220" y="27" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.0" font-weight="800">'
        'Atajo 2×2 con d = 4:  A es NO singular (|A| = 6 ≠ 0)</text>'
    )

    # Caja 1: Matriz A
    ly_2.raw('<rect x="16" y="46" width="114" height="134" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.2"/>')
    ly_2.label(73, 66, "Matriz A", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    _draw_brackets(ly_2, 34, 112, 78, 134, color="var(--axis)", width=1.7)
    ly_2.label(73, 98, "3     2", color="var(--text-main)", font_size=10.5, weight="800", auto_place=False)
    ly_2.raw('<text id="adjMatAR2" class="svg-lbl" x="73" y="124" text-anchor="middle" fill="var(--c-proc)" font-size="10.5" font-weight="800">3     4</text>')
    ly_2.raw('<text id="adjDetLbl" class="svg-lbl" x="73" y="162" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.9" font-weight="800">|A| = 3(4)−6 = 6</text>')

    ly_2.arrow(132, 110, 158, 110, color="var(--c-proc)", width=2.1, head=6.0)
    ly_2.interactive_pt(145, 110, "Atajo 2×2: intercambia la diagonal principal y cambia el signo de la secundaria", color="var(--c-proc)")

    # Caja 2: adj(A)
    ly_2.raw('<rect x="160" y="46" width="120" height="134" rx="10" fill="var(--bg-header)" stroke="var(--c-proc)" stroke-width="1.2"/>')
    ly_2.label(220, 66, "adj(A) (siempre existe)", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)
    _draw_brackets(ly_2, 178, 262, 78, 134, color="var(--c-proc)", width=1.7)
    ly_2.raw('<text id="adjMatAdjR1" class="svg-lbl" x="220" y="98" text-anchor="middle" fill="var(--text-main)" font-size="10.2" font-weight="800">4    −2</text>')
    ly_2.label(220, 124, "−3    3", color="var(--text-main)", font_size=10.2, weight="800", auto_place=False)
    ly_2.label(220, 162, "Intercambia d↔3, −b, −c", color="var(--text-muted)", font_size=7.6, weight="700", auto_place=False)

    ly_2.arrow(282, 110, 308, 110, color="var(--c-curve-2)", width=2.1, head=6.0)
    ly_2.interactive_pt(295, 110, "Dividir entre |A| solo es válido si |A| ≠ 0; si |A| = 0, A⁻¹ no existe", color="var(--c-curve-2)")

    # Caja 3: A^{-1}
    ly_2.raw('<rect id="adjInvBox" x="310" y="46" width="114" height="134" rx="10" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_2.raw(
        f'<text id="adjInvHead" class="svg-lbl" x="367" y="66" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="8.8" font-weight="800">{svg_math_tspans("A^{-1} = adj(A)/|A|", 8.8)}</text>'
    )
    _draw_brackets(ly_2, 326, 408, 78, 134, color="var(--c-curve-2)", width=1.7)
    ly_2.raw('<text id="adjInvR1" class="svg-lbl" x="367" y="98" text-anchor="middle" fill="var(--text-main)" font-size="9.4" font-weight="800">4/6   −2/6</text>')
    ly_2.raw('<text id="adjInvR2" class="svg-lbl" x="367" y="124" text-anchor="middle" fill="var(--text-main)" font_size="9.4" font-weight="800">−3/6   3/6</text>')
    ly_2.raw('<text id="adjInvFoot" class="svg-lbl" x="367" y="162" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.2" font-weight="800">Invertible (1/6)</text>')

    ly_2.raw(
        f'<text id="adjProdLbl" class="svg-lbl" x="220" y="218" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="9.0" font-weight="800">{svg_math_tspans("Teorema fundamental:  A · adj(A) = adj(A) · A = 6 I_{2}", 9.0)}</text>'
    )
    ly_2.label(220, 244, "Desliza d = 2 para comprobar que |A| = 0 anula A^{-1} pero NO adj(A)", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)

    # Modo 1: Ruta 3x3 oficial (14.2 diap. 19)
    ly_r = cv.add_layer("adj_ruta_grp", visible=False)
    ly_r.label(220, 27, "Ruta completa 3×3 (14.2 diap. 19): A → Cof(A) → adj(A) → A^{-1}", color="var(--text-main)", font_size=8.9, weight="800", auto_place=False)

    stages = [
        (16, 102, "1. A (|A|=4)", "var(--c-curve-3)", ("1   1   0", "−1  1   2", "1   0   1")),
        (120, 206, "2. Cof(A)", "var(--c-curve-4)", ("1   3  −1", "−1  1   1", "2  −2   2")),
        (224, 310, "3. adj = Cof^{T}", "var(--c-proc)", ("1  −1   2", "3   1  −2", "−1  1   2")),
        (328, 424, "4. A^{-1}=adj/4", "var(--c-curve-2)", ("1/4 −1/4 1/2", "3/4  1/4 −1/2", "−1/4 1/4 1/2")),
    ]
    for x0, x1, hdr, col, rows_s in stages:
        cx_s = 0.5 * (x0 + x1)
        ly_r.raw(f'<rect x="{x0}" y="46" width="{x1 - x0}" height="142" rx="9" fill="var(--bg-header)" stroke="{col}" stroke-width="1.2"/>')
        ly_r.label(cx_s, 65, hdr, color=col, font_size=7.9, weight="800", auto_place=False)
        _draw_brackets(ly_r, x0 + 8, x1 - 8, 76, 168, color=col, width=1.4)
        for r_i, rt in enumerate(rows_s):
            ly_r.label(cx_s, 99 + r_i * 26, rt, color="var(--text-main)", font_size=7.7 if x0 > 300 else 8.2, weight="700", auto_place=False)

    ly_r.arrow(103, 118, 119, 118, color="var(--c-curve-4)", width=1.9, head=5.5)
    ly_r.arrow(207, 118, 223, 118, color="var(--c-proc)", width=1.9, head=5.5)
    ly_r.arrow(311, 118, 327, 118, color="var(--c-curve-2)", width=1.9, head=5.5)

    ly_r.interactive_pt(215, 118, "Paso crítico: transponer Cof(A) para obtener adj(A) (no olvidar la transpuesta)", color="var(--c-proc)")
    ly_r.interactive_pt(319, 118, "Multiplicar por 1/|A| = 1/4 entrega la inversa exacta A⁻¹", color="var(--c-curve-2)")

    ly_r.box_pill(
        220,
        234,
        "Comprobación:  A · adj(A) = 4 I_{3}   y   |adj(A)| = |A|^{3−1} = 4^{2} = 16",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.4,
        min_width=404,
        height=24,
    )

    # Modo 2: Trampas de adjunta (k^{n-1} vs k^n, -I_3, AB)
    ly_t = cv.add_layer("adj_trampas_grp", visible=False)
    ly_t.label(220, 26, "Trampas frecuentes de examen en Adjunta e Inversa", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    cards_t = [
        (40, "var(--c-proc)", "var(--fill-warn)",
         "1. Exponentes n vs (n−1) en matriz de orden n",
         "|kA| = k^{n}|A|,  pero  adj(kA) = k^{n−1} adj(A)  y  |adj(A)| = |A|^{n−1}"),
        (114, "var(--c-curve-1)", "var(--fill-forbid)",
         "2. Trampa impar (14.2 diap. 12):  adj(A) = I_{n}  ⇏  A = I_{n}",
         "Si n = 3 y A = −I_{3}:  adj(−I_{3}) = (−1)^{3−1} I_{3} = +I_{3}  (A ≠ I_{3})"),
        (188, "var(--c-curve-3)", "var(--fill-info)",
         "3. Inversión de orden e iteración",
         "adj(AB) = adj(B) adj(A)   •   |adj(adj(A))| = |A|^{(n−1)^{2}}"),
    ]
    for cy0, bcol, fcol, head_s, body_s in cards_t:
        ly_t.raw(f'<rect x="16" y="{cy0}" width="408" height="64" rx="9" fill="{fcol}" stroke="{bcol}" stroke-width="1.2"/>')
        ly_t.label(220, cy0 + 23, head_s, color=bcol, font_size=8.5, weight="800", auto_place=False)
        ly_t.label(220, cy0 + 46, body_s, color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)

    ly_t.interactive_pt(38, cy0 + 32, "adj(A) = A tampoco implica orden 2: la identidad de orden n cumple adj(I) = I para todo n ≥ 1", color="var(--c-curve-3)", allow_float=True)

    return cv.render()


def render_sim_semejanza_invariantes() -> str:
    cv = SvgCanvas(
        "sim_semejanza_invariantes",
        aria_label="Semejanza de matrices B = P^-1 A P, potencias A^m y contraejemplo del recíproco",
        formula_pill="m = 5  ⇒  Tr(A^{5}) = Tr(D^{5}) = 5^{5} + (−1)^{5} = 3124",
        formula_id="lblSemFormula",
    )

    # Modo 0 (default, slider sld_sem_m in [1..5], val=5): Potencias A^m ~ D^m (14.2 diap. 29)
    ly_p = cv.add_layer("sem_pot_grp", visible=True)
    ly_p.raw(
        f'<text id="semPowTitle" class="svg-lbl" x="220" y="27" text-anchor="middle" '
        f'fill="var(--text-main)" font-size="9.0" font-weight="800">'
        f'{svg_math_tspans("Semejanza diagonal (diap. 29): A ~ D  ⇒  A^{5} = P D^{5} P^{-1}", 9.0)}</text>'
    )

    # Caja A
    ly_p.raw('<rect x="16" y="46" width="114" height="122" rx="9" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.2"/>')
    ly_p.label(73, 66, "Matriz A", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    _draw_brackets(ly_p, 38, 108, 78, 128, color="var(--axis)", width=1.6)
    ly_p.label(73, 98, "3     4", color="var(--text-main)", font_size=10.2, weight="800", auto_place=False)
    ly_p.label(73, 120, "2     1", color="var(--text-main)", font_size=10.2, weight="800", auto_place=False)
    ly_p.label(73, 152, "Tr(A)=4, |A|=−5", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    ly_p.arrow(132, 104, 162, 104, color="var(--c-proc)", width=2.1, head=6.0)
    ly_p.label(147, 92, "~", color="var(--c-proc)", font_size=11.0, weight="800", auto_place=False)
    ly_p.interactive_pt(147, 104, "A y D son semejantes: comparten traza (3+1 = 5−1 = 4) y determinante (−5)", color="var(--c-proc)")

    # Caja D
    ly_p.raw('<rect x="164" y="46" width="112" height="122" rx="9" fill="var(--bg-header)" stroke="var(--c-curve-4)" stroke-width="1.2"/>')
    ly_p.label(220, 66, "Diagonal D", color="var(--c-curve-4)", font_size=8.8, weight="800", auto_place=False)
    _draw_brackets(ly_p, 184, 256, 78, 128, color="var(--c-curve-4)", width=1.6)
    ly_p.label(220, 98, "5     0", color="var(--c-curve-2)", font_size=10.2, weight="800", auto_place=False)
    ly_p.label(220, 120, "0    −1", color="var(--c-curve-1)", font_size=10.2, weight="800", auto_place=False)
    ly_p.label(220, 152, "Valores propios", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    ly_p.arrow(278, 104, 308, 104, color="var(--c-curve-2)", width=2.1, head=6.0)
    ly_p.raw(
        f'<text id="semPowOp" class="svg-lbl" x="293" y="92" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="8.6" font-weight="800">{svg_math_tspans("(\\cdot)^{5}", 8.6)}</text>'
    )
    ly_p.interactive_pt(293, 104, "Al elevar una matriz diagonal a m, basta elevar cada entrada de su diagonal", color="var(--c-curve-2)")

    # Caja D^m
    ly_p.raw('<rect x="310" y="46" width="114" height="122" rx="9" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_p.raw(
        f'<text id="semDmHead" class="svg-lbl" x="367" y="66" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="8.8" font-weight="800">{svg_math_tspans("D^{5} diagonal", 8.8)}</text>'
    )
    _draw_brackets(ly_p, 326, 408, 78, 128, color="var(--c-curve-2)", width=1.6)
    ly_p.raw('<text id="semDmR1" class="svg-lbl" x="367" y="98" text-anchor="middle" fill="var(--text-main)" font-size="9.2" font-weight="800">3125    0</text>')
    ly_p.raw('<text id="semDmR2" class="svg-lbl" x="367" y="120" text-anchor="middle" fill="var(--text-main)" font-size="9.2" font-weight="800">0      −1</text>')
    ly_p.raw(
        f'<text id="semDmFoot" class="svg-lbl" x="367" y="152" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="8.0" font-weight="800">{svg_math_tspans("diag(5^{5}, (−1)^{5})", 8.0)}</text>'
    )

    ly_p.raw('<rect x="16" y="182" width="408" height="74" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_p.raw(
        f'<text id="semTrOut" class="svg-lbl" x="220" y="209" text-anchor="middle" '
        f'fill="var(--c-curve-2)" font-size="9.2" font-weight="800">{svg_math_tspans("Tr(A^{5}) = Tr(D^{5}) = 3125 + (−1) = 3124", 9.2)}</text>'
    )
    ly_p.raw(
        f'<text id="semDetOut" class="svg-lbl" x="220" y="236" text-anchor="middle" '
        f'fill="var(--c-curve-3)" font-size="8.8" font-weight="800">{svg_math_tspans("|A^{5}| = |D^{5}| = (3125)(−1) = −3125 = (−5)^{5}", 8.8)}</text>'
    )

    # Modo 1: Conjugación AP = PB (14.2 diap. 25)
    ly_c = cv.add_layer("sem_conj_grp", visible=False)
    ly_c.label(220, 27, "Definición operativa (diap. 25):  A ~ B  ⇔  ∃ P invertible: AP = PB", color="var(--text-main)", font_size=8.9, weight="800", auto_place=False)

    # Paneles A, P, B arriba
    mats_c = [
        (18, 128, "A", "var(--c-curve-3)", "1     4", "0     2", "Tr=3, |A|=2"),
        (150, 290, "P (|P| = 2 ≠ 0)", "var(--c-proc)", "2     0", "1     1", "Invertible"),
        (312, 422, "B = P^{-1} A P", "var(--c-curve-2)", "3     2", "−1    0", "Tr=3, |B|=2"),
    ]
    for x0, x1, hdr, col, r1, r2, ft in mats_c:
        cx_m = 0.5 * (x0 + x1)
        ly_c.raw(f'<rect x="{x0}" y="44" width="{x1 - x0}" height="114" rx="9" fill="var(--bg-header)" stroke="{col}" stroke-width="1.2"/>')
        ly_c.label(cx_m, 62, hdr, color=col, font_size=8.3, weight="800", auto_place=False)
        _draw_brackets(ly_c, x0 + 18, x1 - 18, 72, 118, color=col, width=1.5)
        ly_c.label(cx_m, 91, r1, color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
        ly_c.label(cx_m, 111, r2, color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
        ly_c.label(cx_m, 142, ft, color="var(--text-sub)", font_size=7.9, weight="700", auto_place=False)

    # Panel inferior de verificación AP = PB
    ly_c.raw('<rect x="18" y="172" width="404" height="92" rx="10" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.2"/>')
    ly_c.label(220, 194, "Verificación directa sin invertir P:", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_c.label(220, 218, "A·P = [6  4 ; 2  2]    =    P·B = [6  4 ; 2  2]", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    ly_c.label(220, 244, "Misma traza (1+2 = 3+0 = 3) y mismo determinante (2 = 2)", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)
    ly_c.interactive_pt(220, 172, "En exámenes, comprobar AP = PB ahorra calcular P⁻¹ cuando P ya es dato", color="var(--c-curve-2)", allow_float=True)

    # Modo 2: Contraejemplo recíproco falso + Valores propios Av = λv
    ly_x = cv.add_layer("sem_contra_grp", visible=False)
    ly_x.label(220, 26, "Recíproco FALSO en semejanza y ecuación de valores propios", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    ly_x.raw('<rect x="16" y="42" width="408" height="114" rx="10" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.2"/>')
    ly_x.label(220, 61, "Contraejemplo: igual Traza y Determinante NO garantiza semejanza", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)

    _draw_brackets(ly_x, 56, 120, 72, 118, color="var(--c-curve-3)", width=1.6)
    ly_x.label(88, 91, "1    0", color="var(--text-main)", font_size=9.8, weight="800", auto_place=False)
    ly_x.label(88, 111, "0    1", color="var(--text-main)", font_size=9.8, weight="800", auto_place=False)
    ly_x.label(88, 138, "I_{2}: Tr=2, |I_{2}|=1", color="var(--c-curve-3)", font_size=8.0, weight="800", auto_place=False)

    ly_x.label(166, 98, "≁", color="var(--c-curve-1)", font_size=14.0, weight="800", auto_place=False)
    ly_x.interactive_pt(166, 124, "Para todo P invertible, P⁻¹ I₂ P = P⁻¹ P = I₂ ≠ J; luego I₂ y J no son semejantes", color="var(--c-curve-1)", allow_float=True)

    _draw_brackets(ly_x, 212, 276, 72, 118, color="var(--c-curve-1)", width=1.6)
    ly_x.label(244, 91, "1    1", color="var(--text-main)", font_size=9.8, weight="800", auto_place=False)
    ly_x.label(244, 111, "0    1", color="var(--text-main)", font_size=9.8, weight="800", auto_place=False)
    ly_x.label(244, 138, "J: Tr=2, |J|=1", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)

    ly_x.label(350, 92, "P^{-1} I_{2} P = I_{2}", color="var(--text-main)", font_size=8.5, weight="800", auto_place=False)
    ly_x.label(350, 112, "≠ J siempre", color="var(--c-curve-1)", font_size=8.5, weight="800", auto_place=False)

    ly_x.raw('<rect x="16" y="168" width="408" height="96" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.2"/>')
    ly_x.label(220, 188, "Valores propios (14.1 diap. 38 y 14.2 diap. 30-31)", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_x.label(220, 212, "Av = λv (v ≠ O)  ⇔  (A − λI_{n})v = O  ⇒  |A − λI_{n}| = 0", color="var(--c-proc)", font_size=8.7, weight="800", auto_place=False)
    ly_x.label(220, 238, "Consecuencia polinomial:  Q(A)v = Q(λ)v   (ej. (A^{3}+A^{2})v = 12v)", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)

    return cv.render()


ESCALA_SARRUS_JS = r"""
(() => {
  function updateEscalaSarrus() {
    const rEl = document.getElementById('sld_esc_r');
    if (!rEl) return;
    const r = Math.round(parseFloat(rEl.value));
    const rStr = r < 0 ? `−${Math.abs(r)}` : String(r);
    const valLbl = document.getElementById('sld_esc_r_val');
    if (valLbl) valLbl.textContent = rStr;

    const r3 = r * r * r;
    const detB = 5 * r;
    const detRA = 5 * r3;
    const fmt = (v) => (v < 0 ? `−${Math.abs(v)}` : String(v));
    const coeff = r === 1 ? '' : (r === -1 ? '−' : rStr);

    const title = document.getElementById('spEscTitle');
    const lHead = document.getElementById('spLeftHead');
    const lR1 = document.getElementById('spLeftR1');
    const lDet = document.getElementById('spLeftDet');
    const rHead = document.getElementById('spRightHead');
    const rR1 = document.getElementById('spRightR1');
    const rR2 = document.getElementById('spRightR2');
    const rR3 = document.getElementById('spRightR3');
    const rDet = document.getElementById('spRightDet');
    const comp = document.getElementById('spEscComp');

    if (title) title.textContent = `Orden n = 3 (|A| = 5): factor r = ${rStr} en 1 fila vs matriz rA`;
    if (lHead) lHead.textContent = `Solo Fila 1 × r  (r = ${rStr})`;
    const rowHtml = (i) => r === 0
      ? `0     0     0`
      : `${coeff}a<tspan dy="2.2" font-size="6.5">${i}1</tspan><tspan dy="-2.2">&#8203;</tspan>   ${coeff}a<tspan dy="2.2" font-size="6.5">${i}2</tspan><tspan dy="-2.2">&#8203;</tspan>   ${coeff}a<tspan dy="2.2" font-size="6.5">${i}3</tspan><tspan dy="-2.2">&#8203;</tspan>`;
    if (lR1) lR1.innerHTML = rowHtml(1);
    if (lDet) lDet.textContent = `|B| = (${rStr}) · 5 = ${fmt(detB)}`;
    if (rHead) rHead.textContent = `Toda la matriz (${rStr})A  (n = 3)`;
    if (rR1) rR1.innerHTML = rowHtml(1);
    if (rR2) rR2.innerHTML = rowHtml(2);
    if (rR3) rR3.innerHTML = rowHtml(3);
    if (rDet) rDet.innerHTML = `|(${rStr})A| = (${rStr})<tspan dy="-2.8" font-size="6.7">3</tspan><tspan dy="2.8">&#8203;</tspan>(5) = ${fmt(detRA)}`;
    if (comp) {
      if (r === 0) {
        comp.textContent = 'Con r = 0, fila nula y matriz nula anulan ambos determinantes';
      } else {
        comp.innerHTML = `Razón:  |(${rStr})A| / |B| = ${fmt(detRA)} / ${fmt(detB)} = (${rStr})<tspan dy="-2.8" font-size="6.6">2</tspan><tspan dy="2.8">&#8203;</tspan> = ${r * r}`;
      }
    }

    const grp = document.getElementById('sp_escala_grp');
    const pill = document.getElementById('lblSarrusFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.innerHTML = `1 fila × ${rStr} ⇒ ${fmt(detB)}   •   Matriz (${rStr})A ⇒ (${rStr})<tspan dy="-2.8" font-size="6.6">3</tspan><tspan dy="2.8">&#8203;</tspan>|A| = ${fmt(detRA)}`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['escala_sarrus'] = updateEscalaSarrus;
  const sld = document.getElementById('sld_esc_r');
  if (sld) {
    sld.addEventListener('input', updateEscalaSarrus);
    updateEscalaSarrus();
  }
})();
"""


COFACTORES_3X3_JS = r"""
(() => {
  const MAT = [[1, 2, 4], [5, 6, 7], [8, 9, 0]];
  const CXS = [52.0, 98.0, 144.0];
  const CYS = [76.0, 118.0, 160.0];
  const ERRATAS = {
    '21': 'Errata diap. 19: imprime 56 (real +36)',
    '31': 'Errata diap. 19: imprime −6 (real −10)',
    '33': 'Errata diap. 19: imprime −3 (real −4)'
  };
  const fmt = (v) => (v < 0 ? `−${Math.abs(v)}` : String(v));

  function updateCofactores() {
    const pEl = document.getElementById('sld_cof_pos');
    if (!pEl) return;
    const pos = Math.max(1, Math.min(9, Math.round(parseFloat(pEl.value))));
    const r = Math.floor((pos - 1) / 3);
    const c = (pos - 1) % 3;
    const i = r + 1;
    const j = c + 1;
    const valLbl = document.getElementById('sld_cof_pos_val');
    if (valLbl) valLbl.textContent = `(${i},${j})`;

    const sgn = ((i + j) % 2 === 0) ? 1 : -1;
    const rows = [0, 1, 2].filter((x) => x !== r);
    const cols = [0, 1, 2].filter((y) => y !== c);
    const p = MAT[rows[0]][cols[0]];
    const q = MAT[rows[0]][cols[1]];
    const u = MAT[rows[1]][cols[0]];
    const v = MAT[rows[1]][cols[1]];
    const minor = p * v - q * u;
    const cof = sgn * minor;

    const rStrike = document.getElementById('cofRowStrike');
    const cStrike = document.getElementById('cofColStrike');
    const ring = document.getElementById('cofCellRing');
    if (rStrike) {
      rStrike.setAttribute('y1', CYS[r].toFixed(1));
      rStrike.setAttribute('y2', CYS[r].toFixed(1));
    }
    if (cStrike) {
      cStrike.setAttribute('x1', CXS[c].toFixed(1));
      cStrike.setAttribute('x2', CXS[c].toFixed(1));
    }
    if (ring) {
      ring.setAttribute('x', (CXS[c] - 14).toFixed(1));
      ring.setAttribute('y', (CYS[r] - 14).toFixed(1));
    }

    const title = document.getElementById('cofTitle');
    const signLbl = document.getElementById('cofSignLbl');
    const subR1 = document.getElementById('cofSubR1');
    const subR2 = document.getElementById('cofSubR2');
    const minorLbl = document.getElementById('cofMinorLbl');
    const valC = document.getElementById('cofValLbl');
    const errLbl = document.getElementById('cofErrLbl');

    if (title) {
      title.innerHTML = `Matriz oficial A (14.1 diap. 18-19): elemento a<tspan dy="2.2" font-size="6.6">${i}${j}</tspan><tspan dy="-2.2">&#8203;</tspan> = ${MAT[r][c]}`;
    }
    if (signLbl) {
      signLbl.innerHTML = `Signo: (−1)<tspan dy="-2.8" font-size="6.5">${i}+${j}</tspan><tspan dy="2.8">&#8203;</tspan> = ${sgn > 0 ? '+1' : '−1'}`;
    }
    if (subR1) subR1.textContent = `${p}     ${q}`;
    if (subR2) subR2.textContent = `${u}     ${v}`;
    if (minorLbl) {
      minorLbl.innerHTML = `Menor M<tspan dy="2.2" font-size="6.5">${i}${j}</tspan><tspan dy="-2.2">&#8203;</tspan> = ${p}(${v}) − ${q}(${u}) = ${fmt(minor)}`;
    }
    if (valC) {
      const cofTxt = cof > 0 ? `+${cof}` : fmt(cof);
      valC.innerHTML = `Cofactor C<tspan dy="2.2" font-size="6.8">${i}${j}</tspan><tspan dy="-2.2">&#8203;</tspan> = (${sgn > 0 ? '+1' : '−1'})(${fmt(minor)}) = ${cofTxt}`;
    }
    const key = `${i}${j}`;
    if (errLbl) {
      if (ERRATAS[key]) {
        errLbl.textContent = ERRATAS[key];
        errLbl.setAttribute('fill', 'var(--c-curve-1)');
      } else {
        errLbl.textContent = 'Coincide con Cof(A) de diap. 19';
        errLbl.setAttribute('fill', 'var(--c-curve-2)');
      }
    }

    const grp = document.getElementById('cof_menor_grp');
    const pill = document.getElementById('lblCofFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      const cofTxt = cof > 0 ? `+${cof}` : fmt(cof);
      pill.innerHTML = `a<tspan dy="2.2" font-size="6.5">${i}${j}</tspan><tspan dy="-2.2">&#8203;</tspan> = ${MAT[r][c]}  •  M<tspan dy="2.2" font-size="6.5">${i}${j}</tspan><tspan dy="-2.2">&#8203;</tspan> = ${fmt(minor)}  •  C<tspan dy="2.2" font-size="6.5">${i}${j}</tspan><tspan dy="-2.2">&#8203;</tspan> = ${cofTxt}`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['cofactores_3x3'] = updateCofactores;
  const sld = document.getElementById('sld_cof_pos');
  if (sld) {
    sld.addEventListener('input', updateCofactores);
    updateCofactores();
  }
})();
"""


ADJUNTA_2X2_JS = r"""
(() => {
  const fmt = (v) => (v < 0 ? `−${Math.abs(v)}` : String(v));

  function updateAdjunta2x2() {
    const dEl = document.getElementById('sld_adj_d');
    if (!dEl) return;
    const d = Math.round(parseFloat(dEl.value));
    const valLbl = document.getElementById('sld_adj_d_val');
    if (valLbl) valLbl.textContent = String(d);

    const det = 3 * d - 6;
    const title = document.getElementById('adj2Title');
    const matAR2 = document.getElementById('adjMatAR2');
    const detLbl = document.getElementById('adjDetLbl');
    const adjR1 = document.getElementById('adjMatAdjR1');
    const invBox = document.getElementById('adjInvBox');
    const invHead = document.getElementById('adjInvHead');
    const invR1 = document.getElementById('adjInvR1');
    const invR2 = document.getElementById('adjInvR2');
    const invFoot = document.getElementById('adjInvFoot');
    const prodLbl = document.getElementById('adjProdLbl');

    if (matAR2) matAR2.textContent = `3     ${d}`;
    if (adjR1) adjR1.textContent = `${d}    −2`;
    if (detLbl) {
      detLbl.textContent = `|A| = 3(${d})−6 = ${fmt(det)}`;
      detLbl.setAttribute('fill', det === 0 ? 'var(--c-curve-1)' : 'var(--c-curve-2)');
    }

    if (det === 0) {
      if (title) title.textContent = `Atajo 2×2 con d = ${d}:  A es SINGULAR (|A| = 0)`;
      if (invBox) {
        invBox.setAttribute('fill', 'var(--fill-forbid)');
        invBox.setAttribute('stroke', 'var(--c-curve-1)');
      }
      if (invHead) {
        invHead.innerHTML = 'Sin A<tspan dy="-2.8" font-size="6.5">−1</tspan><tspan dy="2.8">&#8203;</tspan> (|A| = 0)';
        invHead.setAttribute('fill', 'var(--c-curve-1)');
      }
      if (invR1) invR1.textContent = 'NO existe';
      if (invR2) invR2.textContent = '1 / 0 indef.';
      if (invFoot) {
        invFoot.textContent = 'adj(A) sí existe';
        invFoot.setAttribute('fill', 'var(--c-curve-1)');
      }
      if (prodLbl) {
        prodLbl.innerHTML = 'Teorema fundamental:  A · adj(A) = 0 · I<tspan dy="2.2" font-size="6.5">2</tspan><tspan dy="-2.2">&#8203;</tspan> = O';
        prodLbl.setAttribute('fill', 'var(--c-curve-1)');
      }
    } else {
      if (title) title.textContent = `Atajo 2×2 con d = ${d}:  A es NO singular (|A| = ${fmt(det)} ≠ 0)`;
      if (invBox) {
        invBox.setAttribute('fill', 'var(--fill-ok)');
        invBox.setAttribute('stroke', 'var(--c-curve-2)');
      }
      if (invHead) {
        invHead.innerHTML = 'A<tspan dy="-2.8" font-size="6.5">−1</tspan><tspan dy="2.8">&#8203;</tspan> = adj(A)/|A|';
        invHead.setAttribute('fill', 'var(--c-curve-2)');
      }
      if (invR1) invR1.textContent = `${fmt(d)}/${fmt(det)}   ${fmt(-2)}/${fmt(det)}`;
      if (invR2) invR2.textContent = `${fmt(-3)}/${fmt(det)}   3/${fmt(det)}`;
      if (invFoot) {
        invFoot.textContent = `Invertible (1/${fmt(det)})`;
        invFoot.setAttribute('fill', 'var(--c-curve-2)');
      }
      if (prodLbl) {
        prodLbl.innerHTML = `Teorema fundamental:  A · adj(A) = adj(A) · A = ${fmt(det)} I<tspan dy="2.2" font-size="6.5">2</tspan><tspan dy="-2.2">&#8203;</tspan>`;
        prodLbl.setAttribute('fill', 'var(--c-curve-2)');
      }
    }

    const grp = document.getElementById('adj_2x2_grp');
    const pill = document.getElementById('lblAdjFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      if (det === 0) {
        pill.innerHTML = '|A| = 0 (singular)  •  adj(A) sí existe  •  A<tspan dy="-2.8" font-size="6.5">−1</tspan><tspan dy="2.8">&#8203;</tspan> NO existe';
      } else {
        pill.innerHTML = `|A| = ${fmt(det)} ≠ 0  •  adj(A) siempre existe  •  A<tspan dy="-2.8" font-size="6.5">−1</tspan><tspan dy="2.8">&#8203;</tspan> = (1/${fmt(det)}) adj(A)`;
      }
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['adjunta_2x2'] = updateAdjunta2x2;
  const sld = document.getElementById('sld_adj_d');
  if (sld) {
    sld.addEventListener('input', updateAdjunta2x2);
    updateAdjunta2x2();
  }
})();
"""


SEMEJANZA_POW_JS = r"""
(() => {
  const fmt = (v) => (v < 0 ? `−${Math.abs(v)}` : String(v));

  function updateSemejanzaPow() {
    const mEl = document.getElementById('sld_sem_m');
    if (!mEl) return;
    const m = Math.max(1, Math.min(5, Math.round(parseFloat(mEl.value))));
    const valLbl = document.getElementById('sld_sem_m_val');
    if (valLbl) valLbl.textContent = `m = ${m}`;

    const d1 = Math.pow(5, m);
    const d2 = (m % 2 === 0) ? 1 : -1;
    const tr = d1 + d2;
    const det = d1 * d2;

    const title = document.getElementById('semPowTitle');
    const op = document.getElementById('semPowOp');
    const dmHead = document.getElementById('semDmHead');
    const dmR1 = document.getElementById('semDmR1');
    const dmR2 = document.getElementById('semDmR2');
    const dmFoot = document.getElementById('semDmFoot');
    const trOut = document.getElementById('semTrOut');
    const detOut = document.getElementById('semDetOut');

    if (title) {
      title.innerHTML = `Semejanza diagonal (diap. 29): A ~ D  ⇒  A<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan> = P D<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan> P<tspan dy="-2.8" font-size="6.5">−1</tspan><tspan dy="2.8">&#8203;</tspan>`;
    }
    if (op) op.innerHTML = `(·)<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan>`;
    if (dmHead) dmHead.innerHTML = `D<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan> diagonal`;
    if (dmR1) dmR1.textContent = `${d1}    0`;
    if (dmR2) dmR2.textContent = `0    ${fmt(d2)}`;
    if (dmFoot) dmFoot.innerHTML = `diag(5<tspan dy="-2.6" font-size="6.0">${m}</tspan><tspan dy="2.6">&#8203;</tspan>, (−1)<tspan dy="-2.6" font-size="6.0">${m}</tspan><tspan dy="2.6">&#8203;</tspan>)`;
    if (trOut) {
      trOut.innerHTML = `Tr(A<tspan dy="-2.8" font-size="6.6">${m}</tspan><tspan dy="2.8">&#8203;</tspan>) = Tr(D<tspan dy="-2.8" font-size="6.6">${m}</tspan><tspan dy="2.8">&#8203;</tspan>) = ${d1} + (${fmt(d2)}) = ${tr}`;
    }
    if (detOut) {
      detOut.innerHTML = `|A<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan>| = |D<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan>| = (${d1})(${fmt(d2)}) = ${fmt(det)} = (−5)<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan>`;
    }

    const grp = document.getElementById('sem_pot_grp');
    const pill = document.getElementById('lblSemFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.innerHTML = `m = ${m}  ⇒  Tr(A<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan>) = Tr(D<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan>) = 5<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan> + (−1)<tspan dy="-2.8" font-size="6.5">${m}</tspan><tspan dy="2.8">&#8203;</tspan> = ${tr}`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['semejanza_pow'] = updateSemejanzaPow;
  const sld = document.getElementById('sld_sem_m');
  if (sld) {
    sld.addEventListener('input', updateSemejanzaPow);
    updateSemejanzaPow();
  }
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_sarrus_propiedades": render_sim_sarrus_propiedades,
    "sim_cofactores_laplace": render_sim_cofactores_laplace,
    "sim_adjunta_inversa": render_sim_adjunta_inversa,
    "sim_semejanza_invariantes": render_sim_semejanza_invariantes,
}

CONTROLLERS_JS: dict[str, str] = {
    "escala_sarrus": ESCALA_SARRUS_JS,
    "cofactores_3x3": COFACTORES_3X3_JS,
    "adjunta_2x2": ADJUNTA_2X2_JS,
    "semejanza_pow": SEMEJANZA_POW_JS,
}
