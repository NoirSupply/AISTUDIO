#!/usr/bin/env python3
"""
aritmetica_s14_diagrams.py — Generador determinista de diagramas SVG 2D y controladores
para Aritmética Semana 14 (Divisibilidad, Restos Potenciales, Criterios y Diofánticas).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

import math
from typing import Any

from .svg_components import (
    SvgCanvas,
    WorldTransform,
    svg_math_tspans,
)


def render_sim_multiplos_venn() -> str:
    cv = SvgCanvas(
        "sim_multiplos_venn",
        aria_label="Conjunto de múltiplos de 9 y diagramas de Venn para múltiplos de 11 y 7 en {1, ..., 484}",
        formula_pill="A = 9k (k ∈ Z)  •  0 = n × 0 es múltiplo de todo entero",
        formula_id="lblMultFormula",
    )

    # Modo 1: Recta de múltiplos de 9 y cero como múltiplo universal (Diap. 4)
    ly_r = cv.add_layer("mult_recta_grp", visible=True)
    ly_r.label(
        220,
        28,
        "Conjunto infinito de múltiplos de 9:  A = 9 × k = 9°  (k ∈ Z)",
        color="var(--text-main)",
        font_size=9.2,
        weight="800",
        auto_place=False,
    )
    ly_r.box_pill(
        220,
        54,
        "0 = 7×0 = (−3)×0 = 0×0  ⇒  0 es múltiplo de todo entero",
        bg="var(--fill-warn)",
        border="var(--c-proc)",
        text_color="var(--c-proc)",
        font_size=8.6,
        min_width=384,
        height=22,
    )

    # Recta numérica centrada en 0
    ly_r.line(30, 134, 410, 134, stroke="var(--axis)", width=1.9, cls="axis-line", obstacle=False)
    ly_r.raw('<polygon points="22,134 31,130 31,138" fill="var(--axis)"/>')
    ly_r.raw('<polygon points="418,134 409,130 409,138" fill="var(--axis)"/>')

    xs = [56.0, 110.6, 165.3, 220.0, 274.7, 329.4, 384.0]
    ks = [-3, -2, -1, 0, 1, 2, 3]
    for tx, kv in zip(xs, ks):
        is_zero = kv == 0
        col = "var(--c-proc)" if is_zero else "var(--c-curve-3)"
        ly_r.line(tx, 128, tx, 140, stroke=col, width=2.2 if is_zero else 1.6, cls="axis-line", obstacle=False)
        k_lbl = f"k={kv}".replace("-", "−")
        ly_r.label(tx, 112, k_lbl, color="var(--text-muted)", font_size=8.0, weight="700", auto_place=False)
        val_str = str(9 * kv).replace("-", "−")
        ly_r.label(
            tx,
            156,
            val_str,
            color=col,
            font_size=10.5 if is_zero else 9.2,
            weight="800",
            auto_place=False,
        )

    ly_r.label(30, 156, "⋯", color="var(--text-muted)", font_size=10.0, weight="800", auto_place=False)
    ly_r.label(410, 156, "⋯", color="var(--text-muted)", font_size=10.0, weight="800", auto_place=False)

    ly_r.interactive_pt(
        110.6,
        134,
        "k = −2 ⇒ 9(−2) = −18 (múltiplo negativo de 9)",
        color="var(--c-curve-3)",
        allow_float=True,
    )
    ly_r.interactive_pt(
        220.0,
        134,
        "0 = n × 0 es múltiplo de todo entero, pero la división exacta B | A exige B ≠ 0",
        color="var(--c-proc)",
        allow_float=True,
    )
    ly_r.interactive_pt(
        329.4,
        134,
        "k = +2 ⇒ 9(2) = 18 (múltiplo positivo de 9)",
        color="var(--c-curve-3)",
        allow_float=True,
    )

    ly_r.raw(
        '<rect x="24" y="180" width="392" height="84" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_r.label(
        220,
        201,
        "Equivalencias:  B | A   ⇔   A = B°   ⇔   A = B · k  (k ∈ Z)",
        color="var(--text-main)",
        font_size=8.8,
        weight="800",
        auto_place=False,
    )
    ly_r.label(
        220,
        223,
        "Solo cuando B ≠ 0 se interpreta B | A como división entera exacta",
        color="var(--c-curve-1)",
        font_size=8.4,
        weight="700",
        auto_place=False,
    )
    ly_r.label(
        220,
        245,
        "Ejemplo oficial:  85 = 5 × 17   ⇒   5 | 85   y   85 = 5°",
        color="var(--c-curve-2)",
        font_size=8.5,
        weight="800",
        auto_place=False,
    )

    # Modo 2: Unión inclusiva 11° U 7° = 107 en {1, ..., 484} (Diap. 5)
    ly_u = cv.add_layer("mult_union_grp", visible=False)
    ly_u.label(
        220,
        28,
        "En {1; 2; ...; 484}: múltiplos de 11 o de 7 (Unión inclusiva)",
        color="var(--text-main)",
        font_size=9.2,
        weight="800",
        auto_place=False,
    )
    ly_u.raw(
        '<rect x="24" y="40" width="392" height="184" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_u.label(
        404,
        56,
        "U = {1, ..., 484}",
        color="var(--text-muted)",
        font_size=8.1,
        weight="700",
        anchor="end",
        auto_place=False,
    )

    # Círculos Venn: cx1=180, cx2=260, cy=136, r=68 -> lente de ancho 56px [192..248]
    ly_u.circle(180, 136, 68, fill="var(--fill-info)", stroke="var(--c-curve-3)", width=2.2)
    ly_u.circle(260, 136, 68, fill="var(--fill-ok)", stroke="var(--c-curve-2)", width=2.2)
    ly_u.label(136, 58, "11° (44)", color="var(--c-curve-3)", font_size=9.4, weight="800", auto_place=False)
    ly_u.label(304, 58, "7° (69)", color="var(--c-curve-2)", font_size=9.4, weight="800", auto_place=False)

    ly_u.label(140, 122, "38", color="var(--c-curve-3)", font_size=14.0, weight="800", auto_place=False)
    ly_u.label(140, 138, "solo 11°", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    ly_u.label(220, 122, "6", color="var(--c-proc)", font_size=14.0, weight="800", auto_place=False)
    ly_u.label(220, 138, "77°", color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)

    ly_u.label(300, 122, "63", color="var(--c-curve-2)", font_size=14.0, weight="800", auto_place=False)
    ly_u.label(300, 138, "solo 7°", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    ly_u.interactive_pt(140, 166, "Solo múltiplos de 11: 44 − 6 = 38 números", color="var(--c-curve-3)", allow_float=True)
    ly_u.interactive_pt(220, 166, "Intersección (77° = MCM(11,7)): ⌊484/77⌋ = 6 números incluidos 1 vez", color="var(--c-proc)", allow_float=True)
    ly_u.interactive_pt(300, 166, "Solo múltiplos de 7: 69 − 6 = 63 números", color="var(--c-curve-2)", allow_float=True)

    ly_u.box_pill(
        220,
        248,
        "Unión inclusiva:  44 + 69 − 6 = 38 + 6 + 63 = 107 números",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.9,
        min_width=384,
        height=22,
    )

    # Modo 3: Diferencia simétrica "11° o 7°, pero no de 77°" = 101 (Diap. 5)
    ly_s = cv.add_layer("mult_sym_grp", visible=False)
    ly_s.label(
        220,
        28,
        "En {1; 2; ...; 484}: múltiplos de 11 o de 7, pero NO de 77",
        color="var(--text-main)",
        font_size=9.2,
        weight="800",
        auto_place=False,
    )
    ly_s.raw(
        '<rect x="24" y="40" width="392" height="184" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_s.label(
        404,
        56,
        "U = {1, ..., 484}",
        color="var(--text-muted)",
        font_size=8.1,
        weight="700",
        anchor="end",
        auto_place=False,
    )

    ly_s.circle(180, 136, 68, fill="var(--fill-forbid)", stroke="var(--c-curve-1)", width=2.2)
    ly_s.circle(260, 136, 68, fill="var(--fill-forbid)", stroke="var(--c-curve-1)", width=2.2)
    # Lente central excluida (top: 220, 81.01; bot: 220, 190.99)
    ly_s.raw(
        '<path class="arc-line" d="M 220.00 81.01 A 68 68 0 0 1 220.00 190.99 '
        'A 68 68 0 0 1 220.00 81.01 Z" fill="var(--bg-page)" stroke="var(--c-curve-4)" '
        'stroke-width="2.0" stroke-dasharray="4,3"/>'
    )

    ly_s.label(136, 58, "11° (44)", color="var(--c-curve-1)", font_size=9.4, weight="800", auto_place=False)
    ly_s.label(304, 58, "7° (69)", color="var(--c-curve-1)", font_size=9.4, weight="800", auto_place=False)

    ly_s.label(140, 122, "38", color="var(--c-curve-1)", font_size=14.0, weight="800", auto_place=False)
    ly_s.label(140, 138, "solo 11°", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    ly_s.label(220, 122, "6", color="var(--c-curve-4)", font_size=13.5, weight="800", auto_place=False)
    ly_s.label(220, 138, "no 77°", color="var(--c-curve-4)", font_size=7.9, weight="800", auto_place=False)

    ly_s.label(300, 122, "63", color="var(--c-curve-1)", font_size=14.0, weight="800", auto_place=False)
    ly_s.label(300, 138, "solo 7°", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    ly_s.interactive_pt(140, 166, "Región válida izquierda: 44 − 6 = 38 números", color="var(--c-curve-1)", allow_float=True)
    ly_s.interactive_pt(220, 166, "Intersección excluida por completo: se resta 2 veces (una de cada círculo)", color="var(--c-curve-4)", allow_float=True)
    ly_s.interactive_pt(300, 166, "Región válida derecha: 69 − 6 = 63 números", color="var(--c-curve-1)", allow_float=True)

    ly_s.box_pill(
        220,
        248,
        "Sin intersección:  (44 + 69) − 2(6) = 38 + 63 = 101 números",
        bg="var(--fill-forbid)",
        border="var(--c-curve-1)",
        text_color="var(--c-curve-1)",
        font_size=8.9,
        min_width=384,
        height=22,
    )

    return cv.render()


def render_sim_defecto_arquimedes() -> str:
    cv = SvgCanvas(
        "sim_defecto_arquimedes",
        aria_label="División inexacta por defecto y exceso, principio del MCM y teorema de Arquímedes",
        formula_pill="61 = 7° + 5 = 7° − 2  •  r + r_e = 5 + 2 = 7",
        formula_id="lblDefArqFormula",
    )

    # Modo 1: División inexacta (controlado por slider sld_num_a en [50..75])
    ly_d = cv.add_layer("da_def_exc_grp", visible=True)
    ly_d.raw(
        '<text id="daTitle" class="svg-lbl" x="220" y="28" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.4" font-weight="800">'
        'División inexacta de A = 61 entre módulo B = 7</text>'
    )

    # Cajas de resumen por defecto y por exceso (w=186, h=48)
    ly_d.raw(
        '<rect x="22" y="40" width="186" height="48" rx="8" '
        'fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.3"/>'
    )
    ly_d.raw(
        '<text id="daDefLine1" class="svg-lbl" x="115" y="59" text-anchor="middle" '
        'fill="var(--text-main)" font-size="8.6" font-weight="700">Defecto: 61 = 7 × 8 + 5</text>'
    )
    ly_d.raw(
        '<text id="daDefLine2" class="svg-lbl" x="115" y="77" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="9.0" font-weight="800">61 = 7° + 5  (r = +5)</text>'
    )

    ly_d.raw(
        '<rect x="232" y="40" width="186" height="48" rx="8" '
        'fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.3"/>'
    )
    ly_d.raw(
        '<text id="daExcLine1" class="svg-lbl" x="325" y="59" text-anchor="middle" '
        'fill="var(--text-main)" font-size="8.6" font-weight="700">Exceso: 61 = 7 × 9 − 2</text>'
    )
    exc_re = svg_math_tspans("61 = 7° − 2  (r_e = 2)", base_size=9.0)
    ly_d.raw(
        f'<text id="daExcLine2" class="svg-lbl" x="325" y="77" text-anchor="middle" '
        f'fill="var(--c-curve-1)" font-size="9.0" font-weight="800">{exc_re}</text>'
    )

    # Recta numérica fija [48, 78] -> px0=26, px1=414, y=158
    def to_x(val: float) -> float:
        return 26.0 + ((val - 48.0) / 30.0) * 388.0

    ly_d.line(22, 158, 418, 158, stroke="var(--axis)", width=1.8, cls="axis-line", obstacle=False)
    for m in (49, 56, 63, 70, 77):
        mx = to_x(m)
        ly_d.line(mx, 152, mx, 164, stroke="var(--c-curve-3)", width=1.9, cls="axis-line", obstacle=False)
        ly_d.label(mx, 177, f"{m}", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)

    # Valores iniciales para A = 61 (q=8, def=56, exc=63)
    x_def = to_x(56)
    x_a = to_x(61)
    x_exc = to_x(63)

    ly_d.raw(
        f'<line id="daPtGuide" class="guide-line" x1="{x_a:.2f}" y1="114" x2="{x_a:.2f}" y2="158" '
        'stroke="var(--c-proc)" stroke-width="1.2" stroke-dasharray="3,3"/>'
    )
    ly_d.raw(
        f'<text id="daPtALbl" class="svg-lbl" x="{x_a:.2f}" y="108" text-anchor="middle" '
        'fill="var(--c-proc)" font-size="9.5" font-weight="800">A = 61</text>'
    )

    # Flecha defecto (arriba, y=142) y etiqueta (+5, y=128)
    ly_d.raw(f'<line id="daDefArrowLine" class="arrow-line" x1="{x_def:.2f}" y1="142" x2="{x_a - 7:.2f}" y2="142" stroke="var(--c-curve-2)" stroke-width="2.4"/>')
    ly_d.raw(f'<polygon id="daDefArrowHead" points="{x_a:.2f},142 {x_a - 7:.2f},138.5 {x_a - 7:.2f},145.5" fill="var(--c-curve-2)"/>')
    ly_d.raw(
        f'<text id="daDefLbl" class="svg-lbl" x="{(x_def + x_a)/2:.2f}" y="128" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.9" font-weight="800">+5</text>'
    )

    # Flecha exceso (abajo, y=198) y etiqueta (-2, y=215)
    ly_d.raw(f'<line id="daExcArrowLine" class="arrow-line" x1="{x_exc:.2f}" y1="198" x2="{x_a + 7:.2f}" y2="198" stroke="var(--c-curve-1)" stroke-width="2.4"/>')
    ly_d.raw(f'<polygon id="daExcArrowHead" points="{x_a:.2f},198 {x_a + 7:.2f},194.5 {x_a + 7:.2f},201.5" fill="var(--c-curve-1)"/>')
    ly_d.raw(
        f'<text id="daExcLbl" class="svg-lbl" x="{(x_a + x_exc)/2:.2f}" y="215" text-anchor="middle" '
        'fill="var(--c-curve-1)" font-size="8.9" font-weight="800">−2</text>'
    )

    # Cota inferior entre x_def y x_exc en y=236
    ly_d.raw(f'<line id="daCotaL1" class="guide-line" x1="{x_def:.2f}" y1="224" x2="{x_def:.2f}" y2="239" stroke="var(--guide)" stroke-width="1.1"/>')
    ly_d.raw(f'<line id="daCotaL2" class="guide-line" x1="{x_exc:.2f}" y1="224" x2="{x_exc:.2f}" y2="239" stroke="var(--guide)" stroke-width="1.1"/>')
    ly_d.raw(f'<line id="daCotaBar" class="cota-line" x1="{x_def:.2f}" y1="234" x2="{x_exc:.2f}" y2="234" stroke="var(--c-proc)" stroke-width="1.6" stroke-dasharray="4,3"/>')
    sum_inner = svg_math_tspans("B = r + r_e = 5 + 2 = 7  (salto entre 56 y 63)", base_size=8.8)
    ly_d.raw(
        f'<text id="daSumLbl" class="svg-lbl" x="220" y="256" text-anchor="middle" '
        f'fill="var(--c-proc)" font-size="8.8" font-weight="800">{sum_inner}</text>'
    )

    ly_d.interactive_pt(
        x_a,
        158,
        "Posición de A respecto a los múltiplos de 7 adyacentes: r + r(exceso) = 7",
        color="var(--c-proc)",
        pt_id="daPtA",
        allow_float=True,
    )

    # Modo 2: Principio del MCM (Diap. 11)
    ly_m = cv.add_layer("da_mcm_grp", visible=False)
    ly_m.label(
        220,
        28,
        "Principio del MCM: coincidencia de módulos y residuo común",
        color="var(--text-main)",
        font_size=9.2,
        weight="800",
        auto_place=False,
    )

    for py_b, txt_b in ((68, "N = 6° + 2"), (108, "N = 4° + 2"), (148, "N = 10° + 2")):
        ly_m.box_pill(
            88,
            py_b,
            txt_b,
            bg="var(--fill-info)",
            border="var(--c-curve-3)",
            text_color="var(--c-curve-3)",
            font_size=9.2,
            min_width=114,
            height=24,
        )
        ly_m.line(148, py_b, 186, 108, stroke="var(--c-curve-3)", width=1.6, dashed=True, cls="guide-line", obstacle=False)

    ly_m.arrow(186, 108, 224, 108, color="var(--c-curve-2)", width=2.5, head=7.0)
    ly_m.label(203, 92, "+2", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_m.box_pill(
        324,
        108,
        "N = MCM(6;4;10)° + 2 = 60° + 2",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.5,
        min_width=184,
        height=28,
    )
    ly_m.interactive_pt(
        205,
        108,
        "Al compartir el mismo residuo y signo (+2), los tres módulos se unifican en MCM(6;4;10) = 60",
        color="var(--c-curve-2)",
    )

    ly_m.raw(
        '<rect x="22" y="182" width="396" height="82" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_m.label(
        220,
        203,
        "Condición clave: el residuo x debe coincidir en VALOR y SIGNO",
        color="var(--c-proc)",
        font_size=8.7,
        weight="800",
        auto_place=False,
    )
    ly_m.label(
        220,
        225,
        "Ejemplo:  62 = 6° + 2 = 4° + 2 = 10° + 2   ⇒   62 = 60° + 2",
        color="var(--text-main)",
        font_size=8.5,
        weight="700",
        auto_place=False,
    )
    ly_m.label(
        220,
        247,
        "Si difieren en signo, convierte primero defecto ↔ exceso",
        color="var(--text-sub)",
        font_size=8.3,
        weight="700",
        auto_place=False,
    )

    # Modo 3: Arquímedes PESI vs No PESI (Diap. 11)
    ly_a = cv.add_layer("da_arq_grp", visible=False)
    ly_a.label(
        220,
        28,
        "Propiedad de Arquímedes: exige PESI (MCD = 1)",
        color="var(--text-main)",
        font_size=9.3,
        weight="800",
        auto_place=False,
    )

    # Panel superior: PESI directo
    ly_a.raw(
        '<rect x="20" y="42" width="400" height="96" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_a.label(220, 60, "Caso 1 (PESI directo):   8N = 7°", color="var(--c-curve-2)", font_size=9.1, weight="800", auto_place=False)
    ly_a.box_pill(116, 90, "MCD(8, 7) = 1  (PESI)", bg="var(--fill-ok)", border="var(--c-curve-2)", text_color="var(--c-curve-2)", font_size=8.5, min_width=150, height=24)
    ly_a.arrow(198, 90, 266, 90, color="var(--c-curve-2)", width=2.4, head=7.0)
    ly_a.label(232, 79, "Arquímedes", color="var(--text-sub)", font_size=7.9, weight="700", auto_place=False)
    ly_a.box_pill(340, 90, "N = 7°", bg="var(--fill-ok)", border="var(--c-curve-2)", text_color="var(--c-curve-2)", font_size=9.5, min_width=106, height=24)
    ly_a.label(220, 124, "8 no aporta factores de 7  ⇒  todo el módulo 7 recae en N", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)
    ly_a.interactive_pt(232, 90, "MCD(8, 7) = 1: Arquímedes se aplica de forma inmediata", color="var(--c-curve-2)")

    # Panel inferior: No PESI (trampa)
    ly_a.raw(
        '<rect x="20" y="150" width="400" height="114" rx="10" '
        'fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.2"/>'
    )
    ly_a.label(220, 169, "Caso 2 (Trampa no PESI):   6N = 8°   ⇒   ¿N = 8°?  ¡FALSO!", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_a.box_pill(72, 204, "6N = 8°", bg="var(--fill-forbid)", border="var(--c-curve-1)", text_color="var(--c-curve-1)", font_size=8.8, min_width=76, height=24)
    ly_a.arrow(114, 204, 152, 204, color="var(--c-proc)", width=2.2, head=6.5)
    ly_a.label(133, 193, "÷2", color="var(--c-proc)", font_size=8.2, weight="800", auto_place=False)
    ly_a.box_pill(212, 204, "3N = 4° (PESI)", bg="var(--fill-warn)", border="var(--c-proc)", text_color="var(--c-proc)", font_size=8.4, min_width=110, height=24)
    ly_a.arrow(271, 204, 309, 204, color="var(--c-curve-2)", width=2.2, head=6.5)
    ly_a.label(290, 193, "Arq.", color="var(--c-curve-2)", font_size=8.0, weight="800", auto_place=False)
    ly_a.box_pill(364, 204, "N = 4°", bg="var(--fill-ok)", border="var(--c-curve-2)", text_color="var(--c-curve-2)", font_size=9.2, min_width=84, height=24)
    ly_a.label(220, 244, "MCD(6, 8) = 2: primero simplifica ÷2; ej. N = 4 cumple 6(4) = 24 = 8°", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)
    ly_a.interactive_pt(133, 204, "Antes de Arquímedes, divide coeficiente y módulo entre MCD(6, 8) = 2", color="var(--c-proc)")

    return cv.render()


def render_sim_restos_gaussiano() -> str:
    cv = SvgCanvas(
        "sim_restos_gaussiano",
        aria_label="Restos potenciales, ciclos del gaussiano y caso no PESI",
        formula_pill="MCD(13, 8) = 1  ⇒  g = 2  ⇒  13^152 = 8° + 1",
        formula_id="lblGaussFormula",
    )

    # Modo 1: g = 2 (13^k mod 8, Diap. 16)
    ly_2 = cv.add_layer("rg_g2_grp", visible=True)
    ly_2.label(220, 28, "Restos potenciales de 13 módulo 8  (MCD(13, 8) = 1 ⇒ g = 2)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    # Curvas del ciclo de 2 estados
    ly_2.curve([(146, 98), (180, 148), (146, 198)], color="var(--c-curve-2)", width=2.2, mid_arrow=True, arrow_at=0.5)
    ly_2.curve([(98, 198), (64, 148), (98, 98)], color="var(--c-curve-3)", width=2.2, mid_arrow=True, arrow_at=0.5)
    ly_2.label(198, 150, "×13", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    ly_2.label(44, 150, "×13", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)

    ly_2.circle(122, 90, 26, fill="var(--fill-ok)", stroke="var(--c-curve-2)", width=2.1)
    ly_2.label(122, 88, "r = 1", color="var(--c-curve-2)", font_size=10.5, weight="800", auto_place=False)
    ly_2.label(122, 103, "k par (2q)", color="var(--text-sub)", font_size=7.6, weight="700", auto_place=False)

    ly_2.circle(122, 206, 26, fill="var(--fill-warn)", stroke="var(--c-proc)", width=2.1)
    ly_2.label(122, 204, "r = 5", color="var(--c-proc)", font_size=10.5, weight="800", auto_place=False)
    ly_2.label(122, 219, "k impar", color="var(--text-sub)", font_size=7.6, weight="700", auto_place=False)

    ly_2.interactive_pt(180, 148, "1 × 13 = 13 ≡ 5 (mod 8): salta al residuo impar", color="var(--c-curve-2)")
    ly_2.interactive_pt(64, 148, "5 × 13 = 65 ≡ 1 (mod 8): regresa a +1 en g = 2 pasos", color="var(--c-curve-3)")

    ly_2.raw('<rect x="224" y="46" width="198" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_2.label(323, 66, "Tabla de potencias (g = 2)", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)
    ly_2.label(323, 90, "13^0 = 8° + 1   (inicio)", color="var(--text-main)", font_size=8.6, weight="700", auto_place=False)
    ly_2.label(323, 110, "13^1 = 8° + 5", color="var(--text-sub)", font_size=8.6, weight="700", auto_place=False)
    ly_2.label(323, 130, "13^2 = 8° + 1   ⇐ g = 2", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_2.label(323, 150, "13^3 = 8° + 5", color="var(--text-sub)", font_size=8.6, weight="700", auto_place=False)
    ly_2.line(240, 166, 406, 166, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_2.label(323, 186, "Exponente:  152 = 2° (par)", color="var(--text-main)", font_size=8.5, weight="700", auto_place=False)
    ly_2.label(323, 206, "13^{152} = 13^{2q} = 8° + 1", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_2.box_pill(323, 238, "Residuo final:  r = 1", bg="var(--fill-ok)", border="var(--c-curve-2)", text_color="var(--c-curve-2)", font_size=9.0, min_width=158, height=24)

    # Modo 2: g = 5 (16^k mod 25, Resumen p. 2-3)
    ly_5 = cv.add_layer("rg_g5_grp", visible=False)
    ly_5.label(220, 28, "Restos de 16 módulo 25  (MCD(16, 25) = 1 ⇒ g = 5)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    cx5, cy5, r5 = 128.0, 154.0, 66.0
    rems5 = ["1", "16", "6", "21", "11"]
    angs = [-90, -18, 54, 126, 198]
    verts = [(cx5 + r5 * math.cos(math.radians(a)), cy5 + r5 * math.sin(math.radians(a))) for a in angs]
    for i in range(5):
        x_a, y_a = verts[i]
        x_b, y_b = verts[(i + 1) % 5]
        dx, dy = x_b - x_a, y_b - y_a
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        ly_5.arrow(x_a + ux * 18, y_a + uy * 18, x_b - ux * 18, y_b - uy * 18, color="var(--c-curve-3)" if i != 2 else "var(--c-proc)", width=2.0, head=6.5)

    for i, ((vx, vy), rstr) in enumerate(zip(verts, rems5)):
        is_target = i == 3
        is_zero = i == 0
        col = "var(--c-proc)" if is_target else ("var(--c-curve-2)" if is_zero else "var(--c-curve-3)")
        fill = "var(--fill-warn)" if is_target else ("var(--fill-ok)" if is_zero else "var(--fill-info)")
        ly_5.circle(vx, vy, 16, fill=fill, stroke=col, width=2.1)
        ly_5.label(vx, vy + 3.5, rstr, color=col, font_size=9.8, weight="800", auto_place=False)
        # Etiqueta de exponente módulo 5 hacia afuera
        rad = math.radians(angs[i])
        lx = cx5 + (r5 + 27) * math.cos(rad)
        ly_pos = cy5 + (r5 + 25) * math.sin(rad) + 3.0
        ly_5.label(lx, ly_pos, f"16^{i}", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)

    # Punto interactivo sobre la flecha amarilla de 16^2 -> 16^3 (sin tapar el texto "21")
    mid_23_x = 0.5 * (verts[2][0] + verts[3][0])
    mid_23_y = 0.5 * (verts[2][1] + verts[3][1])
    ly_5.interactive_pt(mid_23_x, mid_23_y, "Exponente 8293 = 5° + 3 cae en 16^3 ≡ 21 (mod 25)", color="var(--c-proc)")

    ly_5.raw('<rect x="242" y="46" width="182" height="218" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_5.label(333, 66, "Cálculo 16^{8293} mod 25", color="var(--c-curve-3)", font_size=8.9, weight="800", auto_place=False)
    ly_5.label(333, 90, "16^0 ≡ 1  •  16^3 ≡ 21", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_5.label(333, 110, "16^1 ≡ 16  •  16^4 ≡ 11", color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
    ly_5.label(333, 130, "16^2 ≡ 6  •  16^5 ≡ 1 (g=5)", color="var(--c-curve-2)", font_size=8.3, weight="800", auto_place=False)
    ly_5.line(256, 148, 410, 148, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_5.label(333, 168, "8293 = 5° + 3  (resto 3)", color="var(--text-main)", font_size=8.5, weight="800", auto_place=False)
    ly_5.label(333, 190, "16^{8293} = 16^{5°} · 16^3", color="var(--text-sub)", font_size=8.3, weight="700", auto_place=False)
    ly_5.label(333, 210, "= (25° + 1)(25° + 21)", color="var(--text-sub)", font_size=8.3, weight="700", auto_place=False)
    ly_5.box_pill(333, 240, "Resto final:  r = 21", bg="var(--fill-warn)", border="var(--c-proc)", text_color="var(--c-proc)", font_size=9.0, min_width=152, height=24)

    # Modo 3: Caso no PESI 30^p mod 72 (Resumen p. 3)
    ly_np = cv.add_layer("rg_nopesi_grp", visible=False)
    ly_np.label(220, 24, "Caso No PESI: 30^p módulo 72  (MCD(30, 72) = 6 ≠ 1)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)
    wt = WorldTransform(xmin=-0.4, xmax=5.9, ymin=-4.0, ymax=42.0, px0=60.0, py0=58.0, px1=404.0, py1=204.0)
    ly_np.axes(
        wt,
        x_label="p",
        y_label="Resto (mod 72)",
        x_ticks=[(0, "0"), (1, "1"), (2, "2"), (3, "3"), (4, "4"), (5, "5")],
        y_ticks=[(0, "0"), (15, "15"), (30, "30"), (40, "40")],
    )
    seq_np = [(0, 1), (1, 30), (2, 36), (3, 0), (4, 0), (5, 0)]
    pts_px = [wt.to_px(px_v, py_v) for px_v, py_v in seq_np]
    ly_np.curve(pts_px, color="var(--c-curve-1)", width=2.4)
    msgs_np = [
        "30^0 = 72° + 1 (todo entero ≠ 0 elevado a 0 deja resto 1)",
        "30^1 = 72° + 30",
        "30^2 = 900 = 72 × 12 + 36  ⇒  resto 36",
        "30^3 = 27000 = 72 × 375  ⇒  colapsa a resto 0",
        "30^4 = 72°  (permanece en 0)",
        "30^p = 72° para todo p ≥ 3: jamás regresa a +1",
    ]
    lbl_offsets = [(10, -10), (-12, -11), (0, -12), (0, -12), (0, -12), (0, -12)]
    for (p_val, r_val), (px_p, py_p), msg, (dx_l, dy_l) in zip(seq_np, pts_px, msgs_np, lbl_offsets):
        ly_np.interactive_pt(px_p, py_p, msg, color="var(--c-curve-1)" if r_val == 0 else "var(--c-proc)")
        ly_np.label(px_p + dx_l, py_p + dy_l, str(r_val), color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)

    ly_np.box_pill(
        220,
        248,
        "Sin gaussiano: desde p = 3,  30^p = 72°  (residuo 0 constante)",
        bg="var(--fill-forbid)",
        border="var(--c-curve-1)",
        text_color="var(--c-curve-1)",
        font_size=8.8,
        min_width=384,
        height=24,
    )

    return cv.render()


def render_sim_criterios_pesos() -> str:
    cv = SvgCanvas(
        "sim_criterios_pesos",
        aria_label="Pesos de criterios del 7, 13 y divisibilidad en base 7",
        formula_pill="m(7): pesos +1, +3, +2, −1, −3, −2, +1 (der. → izq.)",
        formula_id="lblCritFormula",
    )

    def build_weights_panel(ly, title_txt: str, weights: list[tuple[str, str]], ex_title: str, ex_step: str, ex_res: str, res_col: str, pt_msg: str) -> None:
        ly.label(220, 28, title_txt, color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)
        xs = [64, 116, 168, 220, 272, 324, 376]
        digits = ["a", "b", "c", "d", "e", "f", "g"]
        # Barra superior del numeral abcdefg
        ly.line(46, 46, 394, 46, stroke="var(--text-main)", width=1.9, cls="axis-line", obstacle=False)
        for xc, dig, (w_str, w_col) in zip(xs, digits, weights):
            ly.raw(
                f'<rect x="{xc - 18}" y="52" width="36" height="32" rx="6" '
                'fill="var(--bg-header)" stroke="var(--border)" stroke-width="1.3"/>'
            )
            ly.label(xc, 72, dig, color="var(--text-main)", font_size=11.0, weight="800", auto_place=False)
            ly.label(xc, 104, w_str, color=w_col, font_size=9.8, weight="800", auto_place=False)

        # Flecha derecha -> izquierda
        ly.arrow(376, 126, 64, 126, color="var(--c-proc)", width=2.2, head=7.0)
        ly_msg = "← Orden de pesos: inicia en unidades g (+1 = 10^0)"
        ly.label(220, 144, ly_msg, color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)
        ly.interactive_pt(376, 126, pt_msg, color="var(--c-proc)")

        # Ejemplo verificado en caja amplia (392px)
        ly.raw('<rect x="24" y="160" width="392" height="104" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
        ly.label(220, 182, ex_title, color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
        ly.label(220, 208, ex_step, color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)
        ly.label(220, 236, ex_res, color=res_col, font_size=9.1, weight="800", auto_place=False)

    # Modo 1: Criterio del 7 (Diap. 21)
    ly_7 = cv.add_layer("crit_7_grp", visible=True)
    w7 = [
        ("+1", "var(--c-curve-2)"),
        ("−2", "var(--c-curve-1)"),
        ("−3", "var(--c-curve-1)"),
        ("−1", "var(--c-curve-1)"),
        ("+2", "var(--c-curve-2)"),
        ("+3", "var(--c-curve-2)"),
        ("+1", "var(--c-curve-2)"),
    ]
    build_weights_panel(
        ly_7,
        "Divisibilidad por 7: pesos de derecha a izquierda (Diap. 21)",
        w7,
        "Ejemplo verificado:  N = 2058  (4 cifras de derecha a izquierda)",
        "8(+1) + 5(+3) + 0(+2) + 2(−1)  =  8 + 15 + 0 − 2  =  21",
        "21 = 7°   ⇒   2058 es divisible por 7   (2058 = 7 × 294)",
        "var(--c-curve-2)",
        "Cifra de unidades (g): siempre lleva peso +1; luego +3, +2, −1, −3, −2, ...",
    )

    # Modo 2: Criterio del 13 (Diap. 21)
    ly_13 = cv.add_layer("crit_13_grp", visible=False)
    w13 = [
        ("+1", "var(--c-curve-3)"),
        ("+4", "var(--c-curve-3)"),
        ("+3", "var(--c-curve-3)"),
        ("−1", "var(--c-curve-1)"),
        ("−4", "var(--c-curve-1)"),
        ("−3", "var(--c-curve-1)"),
        ("+1", "var(--c-curve-3)"),
    ]
    build_weights_panel(
        ly_13,
        "Divisibilidad por 13: pesos de derecha a izquierda (Diap. 21)",
        w13,
        "Ejemplo verificado:  N = 169  (3 cifras de derecha a izquierda)",
        "9(+1) + 6(−3) + 1(−4)  =  9 − 18 − 4  =  −13",
        "−13 = 13°   ⇒   169 es divisible por 13   (169 = 13^2)",
        "var(--c-curve-3)",
        "Cifra de unidades (g): +1; decenas (f): −3; centenas (e): −4; luego −1, +3, +4, ...",
    )

    # Modo 3: Base n = 7 (Diap. 18 y 24)
    ly_b7 = cv.add_layer("crit_base7_grp", visible=False)
    ly_b7.label(220, 28, "Divisibilidad en base n = 7: criterios 6°, 8° y bloques 7^k", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    # Panel superior: 3416(7) mod 6 y mod 8 (Diap. 24)
    ly_b7.raw('<rect x="20" y="42" width="400" height="106" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_b7.label(220, 60, "Criterios de (n − 1) = 6  y  (n + 1) = 8  en base 7", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    for dx, dg in ((130, "3"), (174, "4"), (218, "1"), (262, "6")):
        ly_b7.raw(f'<rect x="{dx - 16}" y="68" width="32" height="24" rx="5" fill="var(--bg-card)" stroke="var(--border)" stroke-width="1.2"/>')
        ly_b7.label(dx, 84, dg, color="var(--text-main)", font_size=10.2, weight="800", auto_place=False)
    ly_b7.label(283, 87, "_{(7)}", color="var(--text-muted)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_b7.label(220, 112, "Módulo 6 = (7 − 1):   6 + 1 + 4 + 3 = 14 = 6° + 2", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_b7.label(220, 132, "Módulo 8 = (7 + 1):   6 − 1 + 4 − 3 = 6 = 8° + 6", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_b7.interactive_pt(
        390,
        122,
        "Suma de cifras en base 7 da criterio de 6; suma alternada (+, −, +, −) da criterio de 8",
        color="var(--c-proc)",
        label="nota",
        allow_float=True,
        label_dx=0,
        label_dy=-11,
    )

    # Panel inferior: 4152(7) respecto a 7, 7^2, 7^3 (Diap. 18)
    ly_b7.raw('<rect x="20" y="158" width="400" height="108" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_b7.label(220, 178, "Divisibilidad respecto a la base:  4152_{(7)}", color="var(--text-main)", font_size=8.9, weight="800", auto_place=False)
    ly_b7.label(220, 200, "Respecto a 7^1:   7° + 2   (última cifra)", color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
    ly_b7.label(220, 222, "Respecto a 7^2:   49° + 52_{(7)} = 49° + 37   (2 últimas)", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_b7.label(220, 244, "Respecto a 7^3:   343° + 152_{(7)} = 343° + 86   (3 últimas)", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)

    return cv.render()


def render_sim_diofantica() -> str:
    cv = SvgCanvas(
        "sim_diofantica",
        aria_label="Puntos reticulares de la ecuación diofántica 2x + 5y = 11 y caso sin solución entera",
        formula_pill="t = 0  ⇒  (x, y) = (3, 1)  •  2(3) + 5(1) = 11",
        formula_id="lblDiofFormula",
    )

    # Modo 1: 6x + 15y = 33 -> 2x + 5y = 11 (slider sld_t_diof in [-2..2])
    ly_s = cv.add_layer("diof_sol_grp", visible=True)
    ly_s.label(220, 26, "6x + 15y = 33  ⇔  2x + 5y = 11   |   x = 3 + 5t,  y = 1 − 2t", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    wt = WorldTransform(xmin=-9.0, xmax=15.0, ymin=-5.0, ymax=7.0, px0=44.0, py0=44.0, px1=412.0, py1=230.0)
    ox, oy = wt.to_px(0.0, 0.0)
    qx1, qy1 = wt.to_px(15.0, 7.0)

    # Sombreado primer cuadrante Z+ x Z+
    ly_s.raw(
        f'<rect x="{ox:.2f}" y="{qy1:.2f}" width="{qx1 - ox:.2f}" height="{oy - qy1:.2f}" '
        'fill="var(--fill-ok)" stroke="none"/>'
    )
    ly_s.label(396, 60, "Z^+ × Z^+", color="var(--c-curve-2)", font_size=8.4, weight="800", anchor="end", auto_place=False)

    # Grilla discreta
    for gx_w in (-5, 0, 5, 10):
        gx_p, _ = wt.to_px(float(gx_w), 0.0)
        ly_s.line(gx_p, wt.py0, gx_p, wt.py1, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_s.label(gx_p, wt.py1 + 12, str(gx_w).replace("-", "−"), color="var(--text-sub)", font_size=8.0, weight="600", auto_place=False)
    for gy_w in (-4, -2, 0, 2, 4, 6):
        _, gy_p = wt.to_px(0.0, float(gy_w))
        ly_s.line(wt.px0, gy_p, wt.px1, gy_p, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_s.label(wt.px0 - 6, gy_p + 3, str(gy_w).replace("-", "−"), color="var(--text-sub)", font_size=8.0, weight="600", anchor="end", auto_place=False)

    # Ejes en origen
    ly_s.arrow(ox, wt.py1, ox, wt.py0 - 8.0, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_s.arrow(wt.px0, oy, wt.px1 + 8.0, oy, color="var(--axis)", width=1.5, head=6.0, cls="axis-line")
    ly_s.label(ox + 8, wt.py0 - 5, "y", color="var(--axis)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_s.label(wt.px1 + 14, oy + 4, "x", color="var(--axis)", font_size=8.8, weight="800", anchor="start", auto_place=False)

    # Recta 2x + 5y = 11 en [-9, 15]
    p_left = wt.to_px(-9.0, (11.0 - 2.0 * (-9.0)) / 5.0)
    p_right = wt.to_px(15.0, (11.0 - 2.0 * 15.0) / 5.0)
    ly_s.curve([p_left, p_right], color="var(--c-curve-3)", width=2.3)

    # Guías y punto activo controlado por slider (default t=0 -> (3, 1))
    px0, py0 = wt.to_px(3.0, 1.0)
    ly_s.raw(f'<line id="diofGuideV" class="guide-line" x1="{px0:.2f}" y1="{py0:.2f}" x2="{px0:.2f}" y2="{oy:.2f}" stroke="var(--c-proc)" stroke-width="1.3" stroke-dasharray="3,3"/>')
    ly_s.raw(f'<line id="diofGuideH" class="guide-line" x1="{px0:.2f}" y1="{py0:.2f}" x2="{ox:.2f}" y2="{py0:.2f}" stroke="var(--c-proc)" stroke-width="1.3" stroke-dasharray="3,3"/>')
    ly_s.raw(f'<circle id="diofActiveRing" cx="{px0:.2f}" cy="{py0:.2f}" r="11.5" fill="none" stroke="var(--c-proc)" stroke-width="2.1"/>')

    # Puntos reticulares t = -2..2
    pts_meta = [
        (-2, -7, 5, (0, 19)),
        (-1, -2, 3, (-4, -15)),
        (0, 3, 1, (4, -15)),
        (1, 8, -1, (0, 20)),
        (2, 13, -3, (0, -15)),
    ]
    for tv, xv, yv, (dx_l, dy_l) in pts_meta:
        px_i, py_i = wt.to_px(float(xv), float(yv))
        is_pos = xv > 0 and yv > 0
        col = "var(--c-curve-2)" if is_pos else "var(--c-curve-3)"
        coord_s = f"({xv}, {yv})".replace("-", "−")
        msg = (
            f"t = {tv} ⇒ {coord_s} ∈ Z+ × Z+ (única solución entera positiva)"
            if is_pos
            else f"t = {tv} ⇒ {coord_s} en Z × Z: 2({xv}) + 5({yv}) = 11"
        ).replace("-", "−")
        ly_s.interactive_pt(px_i, py_i, msg, color=col)
        ly_s.label(px_i + dx_l, py_i + dy_l, coord_s, color=col, font_size=8.2, weight="800", auto_place=False)

    ly_s.raw(
        '<text id="diofReadout" class="svg-lbl" x="220" y="266" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.9" font-weight="800">'
        't = 0  ⇒  (3, 1) ∈ Z⁺ × Z⁺  (única solución positiva)</text>'
    )

    # Modo 2: Caso sin solución 6x + 15y = 34 (d = 3 no divide a 34)
    ly_n = cv.add_layer("diof_nosol_grp", visible=False)
    ly_n.label(220, 26, "Sin solución entera: 6x + 15y = 34   (MCD(6, 15) = 3 ∤ 34)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    wtn = WorldTransform(xmin=0.4, xmax=4.6, ymin=0.4, ymax=2.6, px0=56.0, py0=46.0, px1=404.0, py1=212.0)
    ly_n.axes(
        wtn,
        x_label="x",
        y_label="y",
        x_ticks=[(1, "1"), (2, "2"), (3, "3"), (4, "4")],
        y_ticks=[(1, "1"), (2, "2")],
    )

    # Rectas 6x + 15y = 33 (pasa por (3,1)), 36 (pasa por (1,2)), y 34 (ningún nodo entero)
    for c_val, col, dash, width in (
        (33.0, "var(--c-curve-2)", False, 2.0),
        (34.0, "var(--c-curve-1)", True, 2.6),
        (36.0, "var(--c-curve-2)", False, 2.0),
    ):
        p1 = wtn.to_px(0.5, (c_val - 6.0 * 0.5) / 15.0)
        p2 = wtn.to_px(4.5, (c_val - 6.0 * 4.5) / 15.0)
        ly_n.curve([p1, p2], color=col, width=width, dashed=dash)

    # Nodos reticulares en [1..4] x [1..2]
    for gx in (1, 2, 3, 4):
        for gy in (1, 2):
            px_g, py_g = wtn.to_px(float(gx), float(gy))
            val_xy = 6 * gx + 15 * gy
            if val_xy in (33, 36):
                ly_n.interactive_pt(
                    px_g,
                    py_g,
                    f"({gx}, {gy}) da 6({gx}) + 15({gy}) = {val_xy} (múltiplo de 3)",
                    color="var(--c-curve-2)",
                )
                if val_xy == 36:
                    ly_n.label(px_g + 4, py_g - 15, f"({gx},{gy}): {val_xy}", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
                else:
                    ly_n.label(px_g - 18, py_g + 22, f"({gx},{gy}): {val_xy}", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
            else:
                ly_n.circle(px_g, py_g, 4.2, fill="var(--bg-pill)", stroke="var(--text-muted)", width=1.4)

    p_mid = wtn.to_px(2.7, (34.0 - 6.0 * 2.7) / 15.0)
    ly_n.line(p_mid[0], p_mid[1], 313.0, 68.0, stroke="var(--c-curve-1)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_n.interactive_pt(
        p_mid[0],
        p_mid[1],
        "6x + 15y = 34 pasa entre las rectas 33 y 36 sin tocar ningún punto de Z × Z",
        color="var(--c-curve-1)",
    )
    ly_n.label(
        313.0,
        62.0,
        "6x + 15y = 34 (vacía)",
        color="var(--c-curve-1)",
        font_size=8.7,
        weight="800",
        auto_place=False,
    )

    ly_n.box_pill(
        220,
        250,
        "6x + 15y = 3(2x + 5y) = 3°  ≠  34 = 3° + 1  ⇒  0 soluciones en Z^2",
        bg="var(--fill-forbid)",
        border="var(--c-curve-1)",
        text_color="var(--c-curve-1)",
        font_size=8.6,
        min_width=392,
        height=24,
    )

    return cv.render()


DEFECTO_EXCESO_JS = r"""
(() => {
  function updateDefectoExceso() {
    const aEl = document.getElementById('sld_num_a');
    if (!aEl || !window.SvgPlot2D) return;
    const a = Math.round(parseFloat(aEl.value));
    const valLbl = document.getElementById('sld_num_a_val');
    if (valLbl) valLbl.textContent = String(a);

    const q = Math.floor(a / 7);
    const r = a % 7;
    const re = r === 0 ? 0 : 7 - r;
    const xMin = 48.0, xMax = 78.0, px0 = 26.0, px1 = 414.0;
    const toX = (v) => px0 + ((v - xMin) / (xMax - xMin)) * (px1 - px0);

    const xDef = toX(7 * q);
    const xA = toX(a);
    const xExc = toX(7 * (q + 1));

    const titleEl = document.getElementById('daTitle');
    const def1 = document.getElementById('daDefLine1');
    const def2 = document.getElementById('daDefLine2');
    const exc1 = document.getElementById('daExcLine1');
    const exc2 = document.getElementById('daExcLine2');
    const guide = document.getElementById('daPtGuide');
    const ptLbl = document.getElementById('daPtALbl');
    const dLine = document.getElementById('daDefArrowLine');
    const dHead = document.getElementById('daDefArrowHead');
    const dLbl = document.getElementById('daDefLbl');
    const eLine = document.getElementById('daExcArrowLine');
    const eHead = document.getElementById('daExcArrowHead');
    const eLbl = document.getElementById('daExcLbl');
    const cL1 = document.getElementById('daCotaL1');
    const cL2 = document.getElementById('daCotaL2');
    const cBar = document.getElementById('daCotaBar');
    const sumLbl = document.getElementById('daSumLbl');

    SvgPlot2D.movePt(document.getElementById('daPtA'), xA, 158);
    if (guide) {
      guide.setAttribute('x1', xA.toFixed(2));
      guide.setAttribute('x2', xA.toFixed(2));
    }
    if (ptLbl) {
      ptLbl.textContent = `A = ${a}`;
      SvgPlot2D.clampLabel(ptLbl, xA, 108, 34, 406, 95, 118);
    }

    if (r === 0) {
      if (titleEl) titleEl.textContent = `División exacta: A = ${a} es múltiplo de B = 7`;
      if (def1) def1.textContent = `Exacta: ${a} = 7 × ${q} + 0`;
      if (def2) def2.textContent = `${a} = 7°  (r = 0)`;
      if (exc1) exc1.textContent = `Múltiplo exacto de 7`;
      if (exc2) exc2.innerHTML = 'Sin residuo por exceso';
      SvgPlot2D.updateArrow(dLine, dHead, xA, 142, xA, 142, 7.0);
      SvgPlot2D.updateArrow(eLine, eHead, xA, 198, xA, 198, 7.0);
      if (dLbl) dLbl.textContent = '';
      if (eLbl) eLbl.textContent = '';
      [cL1, cL2, cBar].forEach((el) => { if (el) el.setAttribute('visibility', 'hidden'); });
      if (sumLbl) sumLbl.textContent = `${a} = 7°  (división exacta, sin residuo)`;
    } else {
      if (titleEl) titleEl.textContent = `División inexacta de A = ${a} entre módulo B = 7`;
      if (def1) def1.textContent = `Defecto: ${a} = 7 × ${q} + ${r}`;
      if (def2) def2.textContent = `${a} = 7° + ${r}  (r = +${r})`;
      if (exc1) exc1.textContent = `Exceso: ${a} = 7 × ${q + 1} − ${re}`;
      if (exc2) exc2.innerHTML = `${a} = 7° − ${re}  (r<tspan dy="2.2" font-size="6.8">e</tspan><tspan dy="-2.2">&#8203;</tspan> = ${re})`;
      SvgPlot2D.updateArrow(dLine, dHead, xDef, 142, xA, 142, 7.0);
      SvgPlot2D.updateArrow(eLine, eHead, xExc, 198, xA, 198, 7.0);
      if (dLbl) {
        dLbl.textContent = `+${r}`;
        SvgPlot2D.clampLabel(dLbl, (xDef + xA) * 0.5, 128, 24, 416, 118, 136);
      }
      if (eLbl) {
        eLbl.textContent = `−${re}`;
        SvgPlot2D.clampLabel(eLbl, (xA + xExc) * 0.5, 215, 24, 416, 206, 224);
      }
      [cL1, cL2, cBar].forEach((el) => { if (el) el.setAttribute('visibility', 'visible'); });
      if (cL1) { cL1.setAttribute('x1', xDef.toFixed(2)); cL1.setAttribute('x2', xDef.toFixed(2)); }
      if (cL2) { cL2.setAttribute('x1', xExc.toFixed(2)); cL2.setAttribute('x2', xExc.toFixed(2)); }
      if (cBar) { cBar.setAttribute('x1', xDef.toFixed(2)); cBar.setAttribute('x2', xExc.toFixed(2)); }
      if (sumLbl) {
        sumLbl.innerHTML = `B = r + r<tspan dy="2.2" font-size="6.8">e</tspan><tspan dy="-2.2">&#8203;</tspan> = ${r} + ${re} = 7  (salto entre ${7 * q} y ${7 * (q + 1)})`;
      }
    }

    const grp = document.getElementById('da_def_exc_grp');
    const pill = document.getElementById('lblDefArqFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      if (r === 0) {
        pill.textContent = `${a} = 7 × ${q} = 7°  •  división exacta (r = 0)`;
      } else {
        pill.innerHTML = `${a} = 7° + ${r} = 7° − ${re}  •  r + r<tspan dy="2.2" font-size="6.8">e</tspan><tspan dy="-2.2">&#8203;</tspan> = ${r} + ${re} = 7`;
      }
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['defecto_exceso'] = updateDefectoExceso;
  const sld = document.getElementById('sld_num_a');
  if (sld) {
    sld.addEventListener('input', updateDefectoExceso);
    updateDefectoExceso();
  }
})();
"""


DIOFANTICA_JS = r"""
(() => {
  function updateDiofantica() {
    const tEl = document.getElementById('sld_t_diof');
    if (!tEl || !window.SvgPlot2D) return;
    const t = Math.round(parseFloat(tEl.value));
    const valLbl = document.getElementById('sld_t_diof_val');
    if (valLbl) valLbl.textContent = t < 0 ? `−${Math.abs(t)}` : String(t);

    const x = 3 + 5 * t;
    const y = 1 - 2 * t;
    const wt = SvgPlot2D.worldTransform(-9.0, 15.0, -5.0, 7.0, 44.0, 44.0, 412.0, 230.0);
    const [px, py] = wt.toPx(x, y);
    const [ox, oy] = wt.toPx(0.0, 0.0);

    const ring = document.getElementById('diofActiveRing');
    const gV = document.getElementById('diofGuideV');
    const gH = document.getElementById('diofGuideH');
    const rOut = document.getElementById('diofReadout');

    if (ring) {
      ring.setAttribute('cx', px.toFixed(2));
      ring.setAttribute('cy', py.toFixed(2));
    }
    if (gV) {
      gV.setAttribute('x1', px.toFixed(2));
      gV.setAttribute('y1', py.toFixed(2));
      gV.setAttribute('x2', px.toFixed(2));
      gV.setAttribute('y2', oy.toFixed(2));
    }
    if (gH) {
      gH.setAttribute('x1', px.toFixed(2));
      gH.setAttribute('y1', py.toFixed(2));
      gH.setAttribute('x2', ox.toFixed(2));
      gH.setAttribute('y2', py.toFixed(2));
    }

    const tStr = t < 0 ? `−${Math.abs(t)}` : String(t);
    const xStr = x < 0 ? `−${Math.abs(x)}` : String(x);
    const yStr = y < 0 ? `−${Math.abs(y)}` : String(y);

    if (rOut) {
      if (t === 0) {
        rOut.textContent = 't = 0  ⇒  (3, 1) ∈ Z⁺ × Z⁺  (única solución positiva)';
        rOut.setAttribute('fill', 'var(--c-curve-2)');
      } else {
        rOut.textContent = `t = ${tStr}  ⇒  (${xStr}, ${yStr})  |  2(${xStr}) + 5(${yStr}) = 11`;
        rOut.setAttribute('fill', 'var(--c-curve-3)');
      }
    }

    const grp = document.getElementById('diof_sol_grp');
    const pill = document.getElementById('lblDiofFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.textContent = `t = ${tStr}  ⇒  (x, y) = (${xStr}, ${yStr})  •  2(${xStr}) + 5(${yStr}) = 11`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['diofantica'] = updateDiofantica;
  const sld = document.getElementById('sld_t_diof');
  if (sld) {
    sld.addEventListener('input', updateDiofantica);
    updateDiofantica();
  }
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_multiplos_venn": render_sim_multiplos_venn,
    "sim_defecto_arquimedes": render_sim_defecto_arquimedes,
    "sim_restos_gaussiano": render_sim_restos_gaussiano,
    "sim_criterios_pesos": render_sim_criterios_pesos,
    "sim_diofantica": render_sim_diofantica,
}

CONTROLLERS_JS: dict[str, str] = {
    "defecto_exceso": DEFECTO_EXCESO_JS,
    "diofantica": DIOFANTICA_JS,
}
