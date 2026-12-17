#!/usr/bin/env python3
"""
aritmetica_s15_diagrams.py — Generador determinista de diagramas SVG 2D y controladores
para Aritmética Semana 15 (Números Primos y Compuestos, TFA, Divisores, φ(N), Euler-Fermat-Wilson).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

from typing import Any

from .svg_components import (
    SvgCanvas,
    WorldTransform,
    svg_math_tspans,
)


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            return False
    return True


def render_sim_criba_primalidad() -> str:
    cv = SvgCanvas(
        "sim_criba_primalidad",
        aria_label="Criba de Eratóstenes 1 a 50, algoritmo de primalidad de 337 y comparación PESI",
        formula_pill="Criba 1–50: p ≤ ⌊√50⌋ = 7  ⇒  15 primos menores que 50",
        formula_id="lblCribaFormula",
    )

    # Modo 1: Criba 1..50 (controlada por slider sld_criba_paso en [0..4])
    ly_c = cv.add_layer("criba_grp", visible=True)
    ly_c.raw(
        '<text id="cribaTitle" class="svg-lbl" x="220" y="25" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.1" font-weight="800">'
        'Criba 1–50 (Paso 4): tachados múltiplos de 2, 3, 5 y 7  ⇒  15 primos</text>'
    )

    # Grilla 10 x 5 (x0=25, dx=39, w=35; y0=38, dy=34, h=28) -> celdas w=35 (<50)
    x0, dx, cw = 25.0, 39.0, 35.0
    y0, dy, ch = 38.0, 34.0, 28.0
    for n in range(1, 51):
        row = (n - 1) // 10
        col = (n - 1) % 10
        rx = x0 + col * dx
        ry = y0 + row * dy
        cx = rx + cw / 2.0
        cy = ry + 18.0
        is_p = _is_prime(n)
        if n == 1:
            fill, stroke, tcol, op = "var(--bg-pill)", "var(--border)", "var(--text-muted)", "0.42"
        elif is_p:
            fill, stroke, tcol, op = "var(--fill-ok)", "var(--c-curve-2)", "var(--c-curve-2)", "1.0"
        else:
            fill, stroke, tcol, op = "var(--fill-forbid)", "var(--c-curve-1)", "var(--text-muted)", "0.38"

        ly_c.raw(
            f'<rect id="crBox_{n}" x="{rx:.1f}" y="{ry:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="5" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.2" opacity="{op}"/>'
        )
        ly_c.raw(
            f'<text id="crTxt_{n}" class="svg-lbl" x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" '
            f'fill="{tcol}" font-size="9.5" font-weight="800" opacity="{op}">{n}</text>'
        )

    ly_c.raw(
        '<text id="cribaStatus" class="svg-lbl" x="220" y="226" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.7" font-weight="800">'
        'Basta tachar hasta p = 7 (pues 7² = 49 ≤ 50 y 11² = 121 &gt; 50)</text>'
    )
    ly_c.box_pill(
        220,
        254,
        "1 no es primo • Tachar múltiplos desde p² evita repeticiones",
        bg="var(--fill-warn)",
        border="var(--c-proc)",
        text_color="var(--c-proc)",
        font_size=8.4,
        min_width=384,
        height=22,
    )
    ly_c.interactive_pt(
        396,
        254,
        "Cualquier compuesto c ≤ 50 tiene un factor primo p ≤ √50 ≈ 7,07; los primos 2, 3, 5, 7 bastan",
        color="var(--c-proc)",
        allow_float=True,
    )

    # Modo 2: Algoritmo de primalidad para N = 337 (Diap. 12)
    ly_p = cv.add_layer("prim_337_grp", visible=False)
    ly_p.label(220, 26, "Algoritmo de primalidad para N = 337  (Diap. 12)", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)

    ly_p.box_pill(
        220,
        52,
        "Paso 1: √337 ≈ 18,3575... (no exacta)  ⇒  cota entera ⌊√337⌋ = 18",
        bg="var(--fill-info)",
        border="var(--c-curve-3)",
        text_color="var(--c-curve-3)",
        font_size=8.5,
        min_width=392,
        height=24,
    )

    # Recta [1..20] destacando los 7 primos <= 18
    ly_p.label(220, 82, "Paso 2: primos p ≤ 18  →  {2, 3, 5, 7, 11, 13, 17}", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    wt = WorldTransform(xmin=1.0, xmax=20.0, ymin=0.0, ymax=1.0, px0=28.0, py0=94.0, px1=412.0, py1=114.0)
    ly_p.line(24.0, 108.0, 416.0, 108.0, stroke="var(--axis)", width=1.6, cls="axis-line", obstacle=False)
    primes_18 = {2, 3, 5, 7, 11, 13, 17}
    for v in range(1, 21):
        px_v, _ = wt.to_px(float(v), 0.0)
        if v in primes_18:
            ly_p.circle(px_v, 108.0, 8.5, fill="var(--fill-ok)", stroke="var(--c-curve-2)", width=1.6)
            ly_p.label(px_v, 111.5, str(v), color="var(--c-curve-2)", font_size=7.8, weight="800", auto_place=False)
        elif v == 18:
            ly_p.line(px_v, 96.0, px_v, 122.0, stroke="var(--c-proc)", width=1.8, dashed=True, cls="guide-line", obstacle=False)
            ly_p.label(px_v, 132.0, "⌊√N⌋=18", color="var(--c-proc)", font_size=7.6, weight="800", auto_place=False)
        elif v == 19:
            ly_p.circle(px_v, 108.0, 8.0, fill="var(--fill-forbid)", stroke="var(--c-curve-1)", width=1.2)
            ly_p.label(px_v, 111.0, "19", color="var(--c-curve-1)", font_size=7.4, weight="700", auto_place=False)
        else:
            ly_p.line(px_v, 105.0, px_v, 111.0, stroke="var(--border)", width=1.1, cls="axis-line", obstacle=False)

    ly_p.interactive_pt(
        wt.to_px(18.0, 0.0)[0],
        108.0,
        "No se prueba p = 19 porque 19 > √337; si 337 tuviera un divisor > 18, su pareja sería < 18",
        color="var(--c-proc)",
        allow_float=True,
    )

    # Paso 3: caja grande (height=124 > 120 para evitar rectOverflows) con las 7 divisiones
    ly_p.raw('<rect x="22" y="144" width="396" height="124" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_p.label(220, 163, "Paso 3: dividir 337 entre cada primo ≤ 18 (7 divisiones)", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    divs_l = ["337 = 2° + 1", "337 = 3° + 1", "337 = 5° + 2", "337 = 7° + 1"]
    divs_r = ["337 = 11° + 7", "337 = 13° + 12", "337 = 17° + 14"]
    for idx, dtxt in enumerate(divs_l):
        ly_p.label(122, 184 + idx * 17, dtxt, color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    for idx, dtxt in enumerate(divs_r):
        ly_p.label(318, 184 + idx * 17, dtxt, color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_p.label(220, 255, "Ningún residuo es 0  ⇒  337 es PRIMO absoluto", color="var(--c-curve-2)", font_size=9.1, weight="800", auto_place=False)

    # Modo 3: PESI vs PESI 2 a 2 (Diap. 8 y 19)
    ly_s = cv.add_layer("pesi_cmp_grp", visible=False)
    ly_s.label(220, 25, "PESI 2 a 2 vs PESI en conjunto (Diap. 8 y 19)", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)

    # Panel izquierdo: {4, 9, 25} PESI 2 a 2
    ly_s.raw('<rect x="16" y="42" width="196" height="226" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_s.label(114, 62, "{4; 9; 25}: PESI 2 a 2", color="var(--c-curve-2)", font_size=9.1, weight="800", auto_place=False)
    p1_top, p1_bl, p1_br = (114.0, 98.0), (62.0, 182.0), (166.0, 182.0)
    ly_s.line(*p1_top, *p1_bl, stroke="var(--c-curve-2)", width=2.0, cls="curve-line", obstacle=False)
    ly_s.line(*p1_top, *p1_br, stroke="var(--c-curve-2)", width=2.0, cls="curve-line", obstacle=False)
    ly_s.line(*p1_bl, *p1_br, stroke="var(--c-curve-2)", width=2.0, cls="curve-line", obstacle=False)
    for vx, vy, lbl in ((*p1_top, "4"), (*p1_bl, "9"), (*p1_br, "25")):
        ly_s.circle(vx, vy, 16, fill="var(--fill-ok)", stroke="var(--c-curve-2)", width=2.0)
        ly_s.label(vx, vy + 3.5, lbl, color="var(--c-curve-2)", font_size=9.6, weight="800", auto_place=False)
    ly_s.label(72, 136, "PESI", color="var(--c-curve-2)", font_size=7.6, weight="800", auto_place=False)
    ly_s.label(156, 136, "PESI", color="var(--c-curve-2)", font_size=7.6, weight="800", auto_place=False)
    ly_s.label(114, 198, "MCD = 1", color="var(--c-curve-2)", font_size=7.8, weight="800", auto_place=False)
    ly_s.label(114, 228, "Todas las parejas PESI", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly_s.label(114, 248, "⇒ Conjunto también PESI", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)
    ly_s.interactive_pt(114, 182, "4=2², 9=3², 25=5²: cada pareja tiene MCD = 1, luego son PESI 2 a 2", color="var(--c-curve-2)")

    # Panel derecho: {12, -25, 303} PESI pero NO PESI 2 a 2
    ly_s.raw('<rect x="228" y="42" width="196" height="226" rx="10" fill="var(--bg-header)" stroke="var(--c-proc)" stroke-width="1.3"/>')
    ly_s.label(326, 62, "{12; −25; 303}: solo PESI", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)
    p2_top, p2_bl, p2_br = (326.0, 98.0), (274.0, 182.0), (378.0, 182.0)
    ly_s.line(*p2_top, *p2_bl, stroke="var(--c-curve-2)", width=1.8, cls="curve-line", obstacle=False)
    ly_s.line(*p2_top, *p2_br, stroke="var(--c-curve-2)", width=1.8, cls="curve-line", obstacle=False)
    ly_s.line(*p2_bl, *p2_br, stroke="var(--c-curve-1)", width=2.4, dashed=True, cls="curve-line", obstacle=False)
    for vx, vy, lbl, is_bad in ((*p2_top, "−25", False), (*p2_bl, "12", True), (*p2_br, "303", True)):
        col = "var(--c-curve-1)" if is_bad else "var(--c-curve-2)"
        fill = "var(--fill-forbid)" if is_bad else "var(--fill-ok)"
        ly_s.circle(vx, vy, 16, fill=fill, stroke=col, width=2.0)
        ly_s.label(vx, vy + 3.5, lbl, color=col, font_size=9.0, weight="800", auto_place=False)
    ly_s.label(283, 136, "PESI", color="var(--c-curve-2)", font_size=7.6, weight="800", auto_place=False)
    ly_s.label(369, 136, "PESI", color="var(--c-curve-2)", font_size=7.6, weight="800", auto_place=False)
    ly_s.label(326, 198, "MCD(12,303) = 3", color="var(--c-curve-1)", font_size=7.8, weight="800", auto_place=False)
    ly_s.label(326, 228, "NO son PESI 2 a 2", color="var(--c-curve-1)", font_size=8.2, weight="800", auto_place=False)
    ly_s.label(326, 248, "Sí PESI: MCD(12,−25,303)=1", color="var(--c-proc)", font_size=7.9, weight="800", auto_place=False)
    ly_s.interactive_pt(326, 182, "12 y 303 comparten factor ±3 (falla PESI 2 a 2), pero −25 corta el 3 ⇒ conjunto sí PESI", color="var(--c-curve-1)")

    return cv.render()


def render_sim_mapa_divisores() -> str:
    cv = SvgCanvas(
        "sim_mapa_divisores",
        aria_label="Clasificación de divisores positivos, tabla cartesiana de 200 y parejas N = A por B",
        formula_pill="45 = 3^2 × 5^1  •  CD(45) = 1 + 2 + 3 = 6  (simples = 3, propios = 5)",
        formula_id="lblDivFormula",
    )

    # Modo 1: Clasificación de divisores (controlado por slider sld_div_idx in [0, 1, 2] -> 12, 45, 36)
    ly_d = cv.add_layer("div_clasif_grp", visible=True)
    ly_d.raw(
        '<text id="divTitle" class="svg-lbl" x="220" y="25" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.2" font-weight="800">'
        'Divisores de N = 45 = 3^2 × 5^1  (Diap. 24)</text>'
    )

    # Leyenda compacta superior de roles
    ly_d.label(92, 46, "■ Unidad (1)", color="var(--c-proc)", font_size=8.1, weight="800", auto_place=False)
    ly_d.label(212, 46, "■ Primos (básicos)", color="var(--c-curve-3)", font_size=8.1, weight="800", auto_place=False)
    ly_d.label(346, 46, "■ Compuestos", color="var(--c-curve-1)", font_size=8.1, weight="800", auto_place=False)

    # 9 slots de divisores (máx CD=9 para N=36): x de 24..416, w=38 (<50)
    init_45 = [
        (1, "u"),
        (3, "p"),
        (5, "p"),
        (9, "c"),
        (15, "c"),
        (45, "c"),
    ]
    for idx in range(9):
        rx = 26.0 + idx * 43.5
        cx = rx + 19.0
        if idx < len(init_45):
            val, kind = init_45[idx]
            if kind == "u":
                fill, stroke, col = "var(--fill-warn)", "var(--c-proc)", "var(--c-proc)"
            elif kind == "p":
                fill, stroke, col = "var(--fill-info)", "var(--c-curve-3)", "var(--c-curve-3)"
            else:
                fill, stroke, col = "var(--fill-forbid)", "var(--c-curve-1)", "var(--c-curve-1)"
            vis = "visible"
            txt = str(val)
        else:
            fill, stroke, col = "var(--bg-pill)", "var(--border)", "var(--text-muted)"
            vis = "hidden"
            txt = ""
        ly_d.raw(
            f'<rect id="divSlotBox_{idx}" x="{rx:.1f}" y="60" width="38" height="30" rx="6" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.4" visibility="{vis}"/>'
        )
        ly_d.raw(
            f'<text id="divSlotTxt_{idx}" class="svg-lbl" x="{cx:.1f}" y="79" text-anchor="middle" '
            f'fill="{col}" font-size="10.2" font-weight="800" visibility="{vis}">{txt}</text>'
        )

    # Llave de divisores simples (1 + primos)
    ly_d.raw(
        '<path id="divSimplesBrk" class="cota-line" d="M 28 98 L 28 106 L 150 106 L 150 98" '
        'fill="none" stroke="var(--c-curve-2)" stroke-width="1.5"/>'
    )
    ly_d.raw(
        '<text id="divSimplesLbl" class="svg-lbl" x="89" y="120" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.2" font-weight="800">Divisores simples = 1 + 2 = 3</text>'
    )

    # Panel resumen (height=130 > 120 para evitar rectOverflows)
    ly_d.raw('<rect x="22" y="136" width="396" height="130" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_d.raw(
        '<text id="divSumEq" class="svg-lbl" x="220" y="159" text-anchor="middle" '
        'fill="var(--text-main)" font-size="8.9" font-weight="800">'
        'CD(45) = (2+1)(1+1) = 6  =  1 (unidad) + 2 (primos) + 3 (compuestos)</text>'
    )
    ly_d.raw(
        '<text id="divExtra1" class="svg-lbl" x="220" y="183" text-anchor="middle" '
        'fill="var(--c-curve-3)" font-size="8.6" font-weight="700">'
        'CD propios = 6 − 1 = 5  •  CD enteros (Z) = 2 × 6 = 12</text>'
    )
    ly_d.raw(
        '<text id="divExtra2" class="svg-lbl" x="220" y="207" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.6" font-weight="800">'
        'SD(45) = 78  •  SID(45) = 78/45 = 26/15  •  PD(45) = 45^3</text>'
    )
    ly_d.raw(
        '<text id="divSqNote" class="svg-lbl" x="220" y="233" text-anchor="middle" '
        'fill="var(--c-proc)" font-size="8.6" font-weight="800">'
        'CD(45) = 6 (par)  ⇒  45 NO es cuadrado perfecto</text>'
    )
    ly_d.label(220, 255, "Desliza N ∈ {12, 45, 36} para verificar cambio de paridad en cuadrados perfectos", color="var(--text-muted)", font_size=7.9, weight="700", auto_place=False)
    ly_d.interactive_pt(
        400,
        159,
        "Un número es cuadrado perfecto si y solo si CD(N) es impar (todos sus exponentes en la DC son pares)",
        color="var(--c-proc)",
        allow_float=True,
    )

    # Modo 2: Tabla cartesiana de 200 = 2^3 * 5^2 (Diap. 23)
    ly_t = cv.add_layer("div_tabla200_grp", visible=False)
    ly_t.label(220, 25, "Tabla de divisores de 200 = 2^3 × 5^2  (Diap. 23)", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)

    col_hdrs = ["1", "2^1", "2^2", "2^3"]
    row_hdrs = ["1", "5^1", "5^2"]
    grid_vals = [
        [(1, "u"), (2, "p"), (4, "c"), (8, "c")],
        [(5, "p"), (10, "c"), (20, "c"), (40, "c")],
        [(25, "c"), (50, "c"), (100, "c"), (200, "c")],
    ]
    gx0, gdx, gw = 112.0, 74.0, 64.0
    gy0, gdy, gh = 68.0, 38.0, 30.0

    ly_t.label(66, 54, "5^k \\ 2^j", color="var(--text-muted)", font_size=8.4, weight="800", auto_place=False)
    for c_i, chdr in enumerate(col_hdrs):
        cx = gx0 + c_i * gdx + gw / 2.0
        ly_t.label(cx, 54, chdr, color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)

    for r_i, rhdr in enumerate(row_hdrs):
        ry = gy0 + r_i * gdy
        ly_t.label(66, ry + 19, rhdr, color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)
        for c_i, (val, kind) in enumerate(grid_vals[r_i]):
            rx = gx0 + c_i * gdx
            cx = rx + gw / 2.0
            if kind == "u":
                fill, stroke, col = "var(--fill-warn)", "var(--c-proc)", "var(--c-proc)"
            elif kind == "p":
                fill, stroke, col = "var(--fill-info)", "var(--c-curve-3)", "var(--c-curve-3)"
            else:
                fill, stroke, col = "var(--bg-header)", "var(--border)", "var(--text-main)"
            ly_t.raw(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{gw:.1f}" height="{gh:.1f}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
            ly_t.label(cx, ry + 19, str(val), color=col, font_size=9.8, weight="800", auto_place=False)

    ly_t.interactive_pt(
        gx0 + 3 * gdx + gw / 2.0,
        gy0 + 2 * gdy + gh / 2.0,
        "200 = 2³ × 5² es el divisor máximo de la tabla; hay 4 columnas × 3 filas = 12 divisores positivos",
        color="var(--c-proc)",
        allow_float=True,
    )

    ly_t.box_pill(
        220,
        214,
        "CD(200) = 4 filas? No: 3 filas × 4 columnas = 12 divisores",
        bg="var(--fill-info)",
        border="var(--c-curve-3)",
        text_color="var(--c-curve-3)",
        font_size=8.4,
        min_width=384,
        height=22,
    )
    # Corregir texto conciso y limpio del pill
    ly_t.items.pop()
    ly_t.box_pill(
        220,
        214,
        "CD(200) = 3 filas × 4 columnas = (2+1)(3+1) = 12 divisores",
        bg="var(--fill-info)",
        border="var(--c-curve-3)",
        text_color="var(--c-curve-3)",
        font_size=8.5,
        min_width=388,
        height=22,
    )
    ly_t.box_pill(
        220,
        250,
        "SD(200) = (1+2+4+8)(1+5+25) = 15 × 31 = 465",
        bg="var(--fill-ok)",
        border="var(--c-curve-2)",
        text_color="var(--c-curve-2)",
        font_size=8.8,
        min_width=388,
        height=22,
    )

    # Modo 3: Formas N = A x B (Diap. 31)
    ly_f = cv.add_layer("div_formas_grp", visible=False)
    ly_f.label(220, 25, "Formas de expresar N = A × B con A, B ∈ N  (Diap. 31)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    # Izquierda: 90 (CD = 12 par)
    ly_f.raw('<rect x="16" y="42" width="196" height="226" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
    ly_f.label(114, 62, "90 = 2 × 3^2 × 5  (CD = 12 par)", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    pairs_90 = [
        ("1 × 90", True),
        ("2 × 45", True),
        ("3 × 30", False),
        ("5 × 18", True),
        ("6 × 15", False),
        ("9 × 10", True),
    ]
    for i, (ptxt, pesi) in enumerate(pairs_90):
        col = "var(--c-curve-2)" if pesi else "var(--text-main)"
        tag = "  (PESI)" if pesi else ""
        ly_f.label(114, 88 + i * 20, f"{ptxt}{tag}", color=col, font_size=8.5, weight="800" if pesi else "700", auto_place=False)
    ly_f.label(114, 226, "Total: CD(90)/2 = 6 formas", color="var(--c-curve-3)", font_size=8.3, weight="800", auto_place=False)
    ly_f.label(114, 248, "PESI: 2^{3−1} = 4 formas", color="var(--c-curve-2)", font_size=8.3, weight="800", auto_place=False)
    ly_f.interactive_pt(196, 88, "Para A, B PESI, cada primo completo p^α va a A o a B ⇒ 2^{CD_primos − 1} parejas", color="var(--c-curve-2)", allow_float=True)

    # Derecha: 36 (CD = 9 impar)
    ly_f.raw('<rect x="228" y="42" width="196" height="226" rx="10" fill="var(--bg-header)" stroke="var(--c-proc)" stroke-width="1.3"/>')
    ly_f.label(326, 62, "36 = 2^2 × 3^2  (CD = 9 impar)", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    pairs_36 = [
        ("1 × 36", "PESI", "var(--c-curve-2)"),
        ("2 × 18", "", "var(--text-main)"),
        ("3 × 12", "", "var(--text-main)"),
        ("4 × 9", "PESI", "var(--c-curve-2)"),
        ("6 × 6", "única", "var(--c-proc)"),
    ]
    for i, (ptxt, tag, col) in enumerate(pairs_36):
        suf = f"  ({tag})" if tag else ""
        ly_f.label(326, 94 + i * 22, f"{ptxt}{suf}", color=col, font_size=8.6, weight="800" if tag else "700", auto_place=False)
    ly_f.label(326, 226, "Total: (CD(36)+1)/2 = 5 formas", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)
    ly_f.label(326, 248, "PESI: 2^{2−1} = 2 formas", color="var(--c-curve-2)", font_size=8.3, weight="800", auto_place=False)
    ly_f.interactive_pt(408, 182, "La pareja 6 × 6 es única al invertir orden, por eso suma +1 antes de dividir entre 2", color="var(--c-proc)", allow_float=True)

    return cv.render()


def render_sim_euler_fermat_wilson() -> str:
    cv = SvgCanvas(
        "sim_euler_fermat_wilson",
        aria_label="Indicador de Euler phi(N), teoremas de Fermat-Euler-Wilson y fórmula de Legendre en 47!",
        formula_pill="N = 12  ⇒  φ(12) = 4  •  Suma PESI menores = 12×4/2 = 24",
        formula_id="lblEfwFormula",
    )

    # Modo 1: Indicador de Euler phi(N) (controlado por slider sld_phi_n in [5..15], default 12)
    ly_p = cv.add_layer("efw_phi_grp", visible=True)
    ly_p.raw(
        '<text id="phiTitle" class="svg-lbl" x="220" y="25" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.2" font-weight="800">'
        'Indicador de Euler φ(12) = 4  (números en {1, ..., 12} PESI con 12)</text>'
    )

    # 15 slots horizontales (x0=24, dx=26.5, w=23 -> cabe 1..15 sin solape)
    import math as _m

    for k in range(1, 16):
        rx = 23.0 + (k - 1) * 26.5
        cx = rx + 11.5
        is_active = k <= 12
        is_pesi = is_active and (_m.gcd(k, 12) == 1)
        if not is_active:
            fill, stroke, col, vis = "var(--bg-pill)", "var(--border)", "var(--text-muted)", "hidden"
        elif is_pesi:
            fill, stroke, col, vis = "var(--fill-ok)", "var(--c-curve-2)", "var(--c-curve-2)", "visible"
        else:
            fill, stroke, col, vis = "var(--fill-forbid)", "var(--c-curve-1)", "var(--text-muted)", "visible"
        ly_p.raw(
            f'<rect id="phiCell_{k}" x="{rx:.1f}" y="44" width="23" height="28" rx="5" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.3" visibility="{vis}"/>'
        )
        ly_p.raw(
            f'<text id="phiTxt_{k}" class="svg-lbl" x="{cx:.1f}" y="62" text-anchor="middle" '
            f'fill="{col}" font-size="9.4" font-weight="800" visibility="{vis}">{k}</text>'
        )

    ly_p.raw(
        '<text id="phiListLbl" class="svg-lbl" x="220" y="92" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="8.6" font-weight="800">'
        'PESI con 12: {1, 5, 7, 11}  •  Parejas que suman 12: (1,11) y (5,7) → 4/2 = 2</text>'
    )

    # Bloque de resumen de propiedades de Diap. 36
    ly_p.raw('<rect x="22" y="108" width="396" height="82" rx="9" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_p.raw(
        '<text id="phiProp1" class="svg-lbl" x="220" y="130" text-anchor="middle" '
        'fill="var(--text-main)" font-size="8.7" font-weight="800">'
        'Fórmula DC: 12 = 2^2 × 3^1  ⇒  φ(12) = 12(1 − 1/2)(1 − 1/3) = 4</text>'
    )
    ly_p.raw(
        '<text id="phiProp2" class="svg-lbl" x="220" y="153" text-anchor="middle" '
        'fill="var(--c-curve-3)" font-size="8.5" font-weight="700">'
        'Suma de naturales &lt; 12 y PESI con 12:  12 × φ(12) / 2 = 24  (par ∀ N &gt; 2)</text>'
    )
    ly_p.raw(
        '<text id="phiProp3" class="svg-lbl" x="220" y="175" text-anchor="middle" '
        'fill="var(--text-sub)" font-size="8.2" font-weight="700">'
        'Si a y N son PESI (1 ≤ a &lt; N), entonces (a + N) también es PESI con N</text>'
    )

    # Tira de intervalos periódicos (Diap. 36)
    ly_p.label(220, 210, "Periodicidad entre múltiplos consecutivos de N (Diap. 36):", color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)
    for bx, lbl in ((88, "[1, ..., N−1] → φ(N)"), (220, "[N+1, ..., 2N−1] → φ(N)"), (352, "[2N+1, ..., 3N−1] → φ(N)")):
        ly_p.raw(f'<rect x="{bx - 60}" y="220" width="120" height="32" rx="6" fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="1.2"/>')
        ly_p.label(bx, 240, lbl, color="var(--c-proc)", font_size=7.6, weight="800", auto_place=False)
    ly_p.interactive_pt(
        406,
        236,
        "Entre dos múltiplos consecutivos kN y (k+1)N existen exactamente φ(N) enteros PESI con N",
        color="var(--c-proc)",
        allow_float=True,
    )

    # Modo 2: Fermat, Euler y Wilson (Diap. 38)
    ly_t = cv.add_layer("efw_teoremas_grp", visible=False)
    ly_t.label(220, 25, "Teoremas Modulares: Fermat, Euler y Wilson (Diap. 38)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    # Banda 1: Fermat
    ly_t.raw('<rect x="20" y="38" width="400" height="68" rx="9" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
    ly_t.label(220, 56, "Pequeño Teorema de Fermat (p primo, N ∈ N)", color="var(--c-curve-3)", font_size=8.9, weight="800", auto_place=False)
    ly_t.label(220, 75, "N^p − N = p°   |   Si MCD(N, p) = 1  ⇒  N^{p−1} = p° + 1", color="var(--text-main)", font_size=8.5, weight="700", auto_place=False)
    ly_t.label(220, 94, "Ejemplo oficial:  18^5 − 18 = 5°   (p = 5 primo)", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)

    # Banda 2: Euler
    ly_t.raw('<rect x="20" y="116" width="400" height="68" rx="9" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_t.label(220, 134, "Teorema de Euler–Fermat (MCD(N, n) = 1)", color="var(--c-curve-2)", font_size=8.9, weight="800", auto_place=False)
    ly_t.label(220, 153, "N^{φ(n)} = n° + 1   (donde φ(p^a) = p^{a−1}(p − 1))", color="var(--text-main)", font_size=8.5, weight="700", auto_place=False)
    ly_t.label(220, 172, "Ejemplo oficial:  991^{φ(81)} = 991^{54} = 81° + 1", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)

    # Banda 3: Wilson
    ly_t.raw('<rect x="20" y="194" width="400" height="74" rx="9" fill="var(--bg-header)" stroke="var(--c-proc)" stroke-width="1.3"/>')
    ly_t.label(220, 212, "Teorema de Wilson (test de primalidad: si y solo si)", color="var(--c-proc)", font_size=8.9, weight="800", auto_place=False)
    ly_t.label(220, 231, "p primo  ⇔  (p − 1)! = p° − 1   (ej. 6! = 720 = 7° − 1)", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_t.label(220, 251, "Corolarios (p primo):  (p−2)! = p° + 1  •  (p−3)! = p° + (p−1)/2 (p impar)", color="var(--c-proc)", font_size=8.0, weight="800", auto_place=False)
    ly_t.interactive_pt(404, 153, "Fermat es caso particular de Euler cuando n = p primo pues φ(p) = p − 1", color="var(--c-curve-2)", allow_float=True)

    # Modo 3: Legendre en 47! (Diap. 33)
    ly_l = cv.add_layer("efw_legendre_grp", visible=False)
    ly_l.label(220, 25, "Descomposición canónica de 47! y ceros en base 10 (Diap. 33)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    # 3 tarjetas para p=2, p=3, p=5 (w=124, h=140 > 120)
    cols_leg = [
        (22, "p = 2", ["47 ÷ 2 = 23", "23 ÷ 2 = 11", "11 ÷ 2 = 5", "5 ÷ 2 = 2", "2 ÷ 2 = 1"], "a = 42", "var(--c-curve-3)"),
        (158, "p = 3", ["47 ÷ 3 = 15", "15 ÷ 3 = 5", "5 ÷ 3 = 1", "", ""], "b = 21", "var(--c-curve-2)"),
        (294, "p = 5", ["47 ÷ 5 = 9", "9 ÷ 5 = 1", "", "", ""], "c = 10", "var(--c-curve-1)"),
    ]
    for rx, hdr, lines_st, res_s, col in cols_leg:
        cx = rx + 62.0
        ly_l.raw(f'<rect x="{rx}" y="42" width="124" height="162" rx="9" fill="var(--bg-header)" stroke="{col}" stroke-width="1.3"/>')
        ly_l.label(cx, 62, hdr, color=col, font_size=9.5, weight="800", auto_place=False)
        for idx, st in enumerate(lines_st):
            if st:
                ly_l.label(cx, 84 + idx * 18, st, color="var(--text-main)", font_size=8.3, weight="700", auto_place=False)
        ly_l.line(rx + 16, 174, rx + 108, 174, stroke="var(--border)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
        ly_l.label(cx, 193, res_s, color=col, font_size=9.6, weight="800", auto_place=False)

    ly_l.box_pill(
        220,
        226,
        "a + b + c = 42 + 21 + 10 = 73   (suma de cocientes enteros)",
        bg="var(--fill-info)",
        border="var(--c-curve-3)",
        text_color="var(--c-curve-3)",
        font_size=8.5,
        min_width=392,
        height=22,
    )
    ly_l.box_pill(
        220,
        258,
        "Base 10 = 2 × 5:  47! = 10^{10} × 2^{32} × 3^{21} × 7^6⋯  ⇒  10 ceros",
        bg="var(--fill-warn)",
        border="var(--c-proc)",
        text_color="var(--c-proc)",
        font_size=8.5,
        min_width=392,
        height=22,
    )
    ly_l.interactive_pt(
        356,
        193,
        "Como 10 = 2 × 5 y E_5(47!) = 10 < E_2(47!) = 42, el primo limitante es 5: termina en 10 ceros",
        color="var(--c-curve-1)",
        allow_float=True,
    )

    return cv.render()


CRIBA_S15_JS = r"""
(() => {
  function isPrime(n) {
    if (n < 2) return false;
    for (let d = 2; d * d <= n; d++) {
      if (n % d === 0) return false;
    }
    return true;
  }

  function updateCribaS15() {
    const el = document.getElementById('sld_criba_paso');
    if (!el) return;
    const paso = Math.round(parseFloat(el.value));
    const valLbl = document.getElementById('sld_criba_paso_val');
    if (valLbl) valLbl.textContent = String(paso);

    const primesUsed = [2, 3, 5, 7].slice(0, paso);
    const activePrime = paso > 0 ? primesUsed[paso - 1] : 0;

    let remaining = 0;
    for (let n = 1; n <= 50; n++) {
      const box = document.getElementById(`crBox_${n}`);
      const txt = document.getElementById(`crTxt_${n}`);
      if (!box || !txt) continue;

      let eliminated = false;
      let justElim = false;
      if (paso >= 1 && n === 1) {
        eliminated = true;
        justElim = (paso === 1);
      } else if (n > 1) {
        for (let i = 0; i < primesUsed.length; i++) {
          const p = primesUsed[i];
          if (n >= p * p && n % p === 0) {
            eliminated = true;
            if (p === activePrime) justElim = true;
            break;
          }
        }
      }

      if (!eliminated) remaining++;

      if (paso === 0) {
        box.setAttribute('fill', 'var(--bg-header)');
        box.setAttribute('stroke', 'var(--border)');
        box.setAttribute('opacity', '1');
        txt.setAttribute('fill', 'var(--text-main)');
        txt.setAttribute('opacity', '1');
      } else if (eliminated) {
        box.setAttribute('fill', justElim ? 'var(--fill-forbid)' : 'var(--bg-pill)');
        box.setAttribute('stroke', justElim ? 'var(--c-curve-1)' : 'var(--border)');
        box.setAttribute('opacity', justElim ? '0.68' : '0.35');
        txt.setAttribute('fill', justElim ? 'var(--c-curve-1)' : 'var(--text-muted)');
        txt.setAttribute('opacity', justElim ? '0.78' : '0.38');
      } else if (paso === 4 || (isPrime(n) && n <= activePrime)) {
        box.setAttribute('fill', 'var(--fill-ok)');
        box.setAttribute('stroke', 'var(--c-curve-2)');
        box.setAttribute('opacity', '1');
        txt.setAttribute('fill', 'var(--c-curve-2)');
        txt.setAttribute('opacity', '1');
      } else {
        box.setAttribute('fill', 'var(--fill-info)');
        box.setAttribute('stroke', 'var(--c-curve-3)');
        box.setAttribute('opacity', '1');
        txt.setAttribute('fill', 'var(--text-main)');
        txt.setAttribute('opacity', '1');
      }
    }

    const titles = [
      'Criba 1–50 (Paso 0): conjunto inicial sin tachar (50 números)',
      'Criba 1–50 (Paso 1): se elimina 1 y múltiplos de 2 desde 2² = 4',
      'Criba 1–50 (Paso 2): se tachan múltiplos de 3 desde 3² = 9',
      'Criba 1–50 (Paso 3): se tachan múltiplos de 5 desde 5² = 25',
      'Criba 1–50 (Paso 4): tachados múltiplos de 2, 3, 5 y 7  ⇒  15 primos'
    ];
    const statuses = [
      'Aún no se ha descartado ningún número; empieza eliminando la unidad 1',
      'Quedan sin tachar 25 candidatos (2 ya es primo; siguiente primo: 3)',
      'Quedan sin tachar 17 candidatos (siguientes múltiplos de 5 desde 5² = 25)',
      'Quedan sin tachar 16 candidatos (solo falta tachar 7² = 49)',
      'Basta tachar hasta p = 7 (pues 7² = 49 ≤ 50 y 11² = 121 > 50)'
    ];
    const formulas = [
      'Criba 1–50 (Paso 0): 50 enteros positivos iniciales',
      'Paso 1: elimina 1 y 2° ≥ 4  •  quedan 25 candidatos',
      'Paso 2: elimina 3° ≥ 9  •  quedan 17 candidatos',
      'Paso 3: elimina 5° ≥ 25  •  quedan 16 candidatos',
      'Criba 1–50: p ≤ ⌊√50⌋ = 7  ⇒  15 primos menores que 50'
    ];

    const tEl = document.getElementById('cribaTitle');
    const sEl = document.getElementById('cribaStatus');
    const pill = document.getElementById('lblCribaFormula');
    const grp = document.getElementById('criba_grp');
    if (tEl) tEl.textContent = titles[paso];
    if (sEl) {
      sEl.textContent = statuses[paso];
      sEl.setAttribute('fill', paso === 4 ? 'var(--c-curve-2)' : 'var(--c-curve-3)');
    }
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.textContent = formulas[paso];
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['criba_s15'] = updateCribaS15;
  const sld = document.getElementById('sld_criba_paso');
  if (sld) {
    sld.addEventListener('input', updateCribaS15);
    updateCribaS15();
  }
})();
"""


DIVISORES_S15_JS = r"""
(() => {
  const DATA = [
    {
      n: 12,
      dc: '2^2 × 3^1',
      ref: 'Ejemplo clásico',
      divs: [[1,'u'],[2,'p'],[3,'p'],[4,'c'],[6,'c'],[12,'c']],
      primes: 2,
      comp: 3,
      cdExpr: '(2+1)(1+1) = 6',
      sd: '28',
      sid: '28/12 = 7/3',
      pd: '12^3',
      sq: 'CD(12) = 6 (par)  ⇒  12 NO es cuadrado perfecto',
      sqCol: 'var(--c-proc)'
    },
    {
      n: 45,
      dc: '3^2 × 5^1',
      ref: 'Diap. 24 y 28',
      divs: [[1,'u'],[3,'p'],[5,'p'],[9,'c'],[15,'c'],[45,'c']],
      primes: 2,
      comp: 3,
      cdExpr: '(2+1)(1+1) = 6',
      sd: '78',
      sid: '78/45 = 26/15',
      pd: '45^3',
      sq: 'CD(45) = 6 (par)  ⇒  45 NO es cuadrado perfecto',
      sqCol: 'var(--c-proc)'
    },
    {
      n: 36,
      dc: '2^2 × 3^2',
      ref: 'Diap. 31',
      divs: [[1,'u'],[2,'p'],[3,'p'],[4,'c'],[6,'c'],[9,'c'],[12,'c'],[18,'c'],[36,'c']],
      primes: 2,
      comp: 6,
      cdExpr: '(2+1)(2+1) = 9',
      sd: '91',
      sid: '91/36',
      pd: '36^{9/2} = 6^9',
      sq: 'CD(36) = 9 (impar)  ⇒  36 SÍ es cuadrado perfecto',
      sqCol: 'var(--c-curve-2)'
    }
  ];

  function fmtSup(s) {
    return s.replace(/\^\{([^}]+)\}|\^([0-9A-Za-z]+)/g, (_, g1, g2) => {
      const tok = g1 || g2;
      return `<tspan dy="-3.2" font-size="6.4">${tok}</tspan><tspan dy="3.2">&#8203;</tspan>`;
    });
  }

  function updateDivisoresS15() {
    const el = document.getElementById('sld_div_idx');
    if (!el) return;
    const idx = Math.max(0, Math.min(2, Math.round(parseFloat(el.value))));
    const item = DATA[idx];
    const valLbl = document.getElementById('sld_div_idx_val');
    if (valLbl) valLbl.textContent = `N = ${item.n}`;

    const titleEl = document.getElementById('divTitle');
    if (titleEl) {
      titleEl.innerHTML = `Divisores de N = ${item.n} = ${fmtSup(item.dc)}  (${item.ref})`;
    }

    for (let i = 0; i < 9; i++) {
      const box = document.getElementById(`divSlotBox_${i}`);
      const txt = document.getElementById(`divSlotTxt_${i}`);
      if (!box || !txt) continue;
      if (i < item.divs.length) {
        const [v, kind] = item.divs[i];
        const fill = kind === 'u' ? 'var(--fill-warn)' : (kind === 'p' ? 'var(--fill-info)' : 'var(--fill-forbid)');
        const stroke = kind === 'u' ? 'var(--c-proc)' : (kind === 'p' ? 'var(--c-curve-3)' : 'var(--c-curve-1)');
        box.setAttribute('fill', fill);
        box.setAttribute('stroke', stroke);
        box.setAttribute('visibility', 'visible');
        txt.setAttribute('fill', stroke);
        txt.setAttribute('visibility', 'visible');
        txt.textContent = String(v);
      } else {
        box.setAttribute('visibility', 'hidden');
        txt.setAttribute('visibility', 'hidden');
      }
    }

    const total = item.divs.length;
    const simp = 1 + item.primes;
    const brk = document.getElementById('divSimplesBrk');
    const sLbl = document.getElementById('divSimplesLbl');
    if (brk) {
      const xEnd = 26 + (simp - 1) * 43.5 + 36;
      brk.setAttribute('d', `M 28 98 L 28 106 L ${xEnd.toFixed(1)} 106 L ${xEnd.toFixed(1)} 98`);
    }
    if (sLbl) sLbl.textContent = `Divisores simples = 1 + ${item.primes} = ${simp}`;

    const sumEq = document.getElementById('divSumEq');
    const ex1 = document.getElementById('divExtra1');
    const ex2 = document.getElementById('divExtra2');
    const sqN = document.getElementById('divSqNote');
    if (sumEq) {
      sumEq.textContent = `CD(${item.n}) = ${item.cdExpr}  =  1 (unidad) + ${item.primes} (primos) + ${item.comp} (compuestos)`;
    }
    if (ex1) {
      ex1.textContent = `CD propios = ${total} − 1 = ${total - 1}  •  CD enteros (Z) = 2 × ${total} = ${2 * total}`;
    }
    if (ex2) {
      ex2.innerHTML = `SD(${item.n}) = ${item.sd}  •  SID(${item.n}) = ${item.sid}  •  PD(${item.n}) = ${fmtSup(item.pd)}`;
    }
    if (sqN) {
      sqN.textContent = item.sq;
      sqN.setAttribute('fill', item.sqCol);
    }

    const grp = document.getElementById('div_clasif_grp');
    const pill = document.getElementById('lblDivFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.innerHTML = `${item.n} = ${fmtSup(item.dc)}  •  CD(${item.n}) = 1 + ${item.primes} + ${item.comp} = ${total}  (simples = ${simp})`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['divisores_s15'] = updateDivisoresS15;
  const sld = document.getElementById('sld_div_idx');
  if (sld) {
    sld.addEventListener('input', updateDivisoresS15);
    updateDivisoresS15();
  }
})();
"""


EULER_S15_JS = r"""
(() => {
  function gcd(a, b) {
    let x = Math.abs(a), y = Math.abs(b);
    while (y !== 0) { const t = x % y; x = y; y = t; }
    return x;
  }

  function dcStr(n) {
    let m = n;
    const parts = [];
    for (let p = 2; p * p <= m; p++) {
      if (m % p === 0) {
        let e = 0;
        while (m % p === 0) { m = Math.floor(m / p); e++; }
        parts.push([p, e]);
      }
    }
    if (m > 1) parts.push([m, 1]);
    return parts;
  }

  function updateEulerS15() {
    const el = document.getElementById('sld_phi_n');
    if (!el) return;
    const n = Math.max(5, Math.min(15, Math.round(parseFloat(el.value))));
    const valLbl = document.getElementById('sld_phi_n_val');
    if (valLbl) valLbl.textContent = String(n);

    const coprimes = [];
    const totalW = n * 26.5 - 3.5;
    const startX = 220.0 - totalW / 2.0;

    for (let k = 1; k <= 15; k++) {
      const box = document.getElementById(`phiCell_${k}`);
      const txt = document.getElementById(`phiTxt_${k}`);
      if (!box || !txt) continue;
      if (k <= n) {
        const rx = startX + (k - 1) * 26.5;
        const cx = rx + 11.5;
        box.setAttribute('x', rx.toFixed(1));
        txt.setAttribute('x', cx.toFixed(1));
        const ok = gcd(k, n) === 1;
        if (ok) coprimes.push(k);
        box.setAttribute('fill', ok ? 'var(--fill-ok)' : 'var(--fill-forbid)');
        box.setAttribute('stroke', ok ? 'var(--c-curve-2)' : 'var(--c-curve-1)');
        box.setAttribute('visibility', 'visible');
        txt.setAttribute('fill', ok ? 'var(--c-curve-2)' : 'var(--text-muted)');
        txt.setAttribute('visibility', 'visible');
      } else {
        box.setAttribute('visibility', 'hidden');
        txt.setAttribute('visibility', 'hidden');
      }
    }

    const phi = coprimes.length;
    const sumPesi = (n * phi) / 2;
    const pairs = phi / 2;
    const facs = dcStr(n);
    const dcText = facs.map(([p, e]) => e > 1 ? `${p}<tspan dy="-3" font-size="6.4">${e}</tspan><tspan dy="3">&#8203;</tspan>` : `${p}`).join(' × ');
    const prodText = facs.map(([p]) => `(1 − 1/${p})`).join('');

    const tEl = document.getElementById('phiTitle');
    const lEl = document.getElementById('phiListLbl');
    const p1 = document.getElementById('phiProp1');
    const p2 = document.getElementById('phiProp2');
    if (tEl) tEl.textContent = `Indicador de Euler φ(${n}) = ${phi}  (números en {1, ..., ${n}} PESI con ${n})`;
    if (lEl) lEl.textContent = `PESI con ${n}: {${coprimes.join(', ')}}  •  Parejas que suman ${n}: ${phi}/2 = ${pairs}`;
    if (p1) p1.innerHTML = `Fórmula DC: ${n} = ${dcText}  ⇒  φ(${n}) = ${n}${prodText} = ${phi}`;
    if (p2) p2.textContent = `Suma de naturales < ${n} y PESI con ${n}:  ${n} × ${phi} / 2 = ${sumPesi}  (φ par ∀ N > 2)`;

    const grp = document.getElementById('efw_phi_grp');
    const pill = document.getElementById('lblEfwFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.textContent = `N = ${n}  ⇒  φ(${n}) = ${phi}  •  Suma PESI menores = ${n}×${phi}/2 = ${sumPesi}`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['euler_s15'] = updateEulerS15;
  const sld = document.getElementById('sld_phi_n');
  if (sld) {
    sld.addEventListener('input', updateEulerS15);
    updateEulerS15();
  }
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_criba_primalidad": render_sim_criba_primalidad,
    "sim_mapa_divisores": render_sim_mapa_divisores,
    "sim_euler_fermat_wilson": render_sim_euler_fermat_wilson,
}

CONTROLLERS_JS: dict[str, str] = {
    "criba_s15": CRIBA_S15_JS,
    "divisores_s15": DIVISORES_S15_JS,
    "euler_s15": EULER_S15_JS,
}
