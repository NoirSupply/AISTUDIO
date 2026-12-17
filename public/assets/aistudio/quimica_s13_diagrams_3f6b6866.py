#!/usr/bin/env python3
"""
quimica_s13_diagrams.py — Generador determinista de figuras SVG embebidas,
simulaciones 2D interactivas y controladores JS para Química S13
(Soluciones, Cinética y Equilibrio Químico I).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

import math
from typing import Any

from .svg_components import SvgCanvas, WorldTransform


def _kno3_sol(t_c: float) -> float:
    """Interpolación suave que pasa por (0,14), (20,30), (40,60), (60,110)."""
    # Polinomio cúbico exacto que pasa por (0,14), (20,30), (40,60), (60,110):
    # S(t) = 14 + (11/30)t + (11/400)t^2? Probemos Lagrange:
    pts = [(0.0, 14.0), (20.0, 30.0), (40.0, 60.0), (60.0, 110.0)]
    val = 0.0
    for i, (xi, yi) in enumerate(pts):
        num, den = 1.0, 1.0
        for j, (xj, _) in enumerate(pts):
            if i != j:
                num *= (t_c - xj)
                den *= (xi - xj)
        val += yi * (num / den)
    return val


def render_q13_fig_curvas_solubilidad() -> str:
    cv = SvgCanvas(
        "q13_fig_curvas_solubilidad",
        aria_label="Curvas de solubilidad en agua y clasificación a 20 grados Celsius para nitrato de potasio",
        formula_pill="S_{sto}^{T°C} = m_{sto} / 100 g H_{2}O  •  A,B: insat.  |  C: sat.  |  D: sobresat.",
    )
    ly = cv.base_layer

    wt = WorldTransform(xmin=0.0, xmax=72.0, ymin=0.0, ymax=120.0, px0=58.0, py0=30.0, px1=404.0, py1=250.0)
    ly.axes(
        wt,
        "T (°C)",
        "S (g sto / 100 g H_{2}O)",
        x_ticks=[(20.0, "20"), (40.0, "40"), (60.0, "60")],
        y_ticks=[(30.0, "30"), (60.0, "60"), (90.0, "90"), (110.0, "110")],
        show_grid=True,
    )

    # Curvas exactas con datos de Diap. 3
    pts_kno3 = [wt.to_px(t * 2.0, _kno3_sol(t * 2.0)) for t in range(32)]  # 0..62 °C
    pts_kcl = [wt.to_px(t * 2.0, 27.0 + 0.30 * (t * 2.0)) for t in range(35)]
    pts_nacl = [wt.to_px(t * 2.0, 35.35 + 0.0325 * (t * 2.0)) for t in range(35)]
    pts_ce = [wt.to_px(t * 2.0, 3.0 + 15.0 * math.exp(-0.0432 * (t * 2.0))) for t in range(35)]

    ly.curve(pts_kno3, color="var(--c-curve-1)", width=2.7, obstacle=False)
    ly.curve(pts_kcl, color="var(--c-curve-3)", width=2.2, obstacle=False)
    ly.curve(pts_nacl, color="var(--c-curve-2)", width=2.2, obstacle=False)
    ly.curve(pts_ce, color="var(--c-curve-4)", width=2.3, obstacle=False)

    # Guía vertical T = 20 °C
    p20_b = wt.to_px(20.0, 0.0)
    p20_t = wt.to_px(20.0, 46.0)
    ly.line(p20_b[0], p20_b[1], p20_t[0], p20_t[1], stroke="var(--c-proc)", width=1.2, dashed=True, cls="guide-line", obstacle=False)

    # Puntos de clasificación Diap. 6 en T = 20 °C (A=5, B=20, C=30, D=37)
    p_a = wt.to_px(20.0, 5.0)
    p_b = wt.to_px(20.0, 20.0)
    p_c = wt.to_px(20.0, 30.0)
    p_d = wt.to_px(20.0, 37.0)

    ly.circle(p_a[0], p_a[1], 3.8, fill="var(--c-curve-3)", stroke="var(--node-stroke)", width=1.1, cls="curve-line")
    ly.circle(p_b[0], p_b[1], 3.8, fill="var(--c-curve-3)", stroke="var(--node-stroke)", width=1.1, cls="curve-line")
    ly.circle(p_c[0], p_c[1], 4.4, fill="var(--c-proc)", stroke="var(--node-stroke)", width=1.2, cls="curve-line")
    ly.circle(p_d[0], p_d[1], 3.8, fill="var(--c-curve-1)", stroke="var(--node-stroke)", width=1.1, cls="curve-line")

    ly.label(p_a[0] - 8, p_a[1] + 2, "A (5)", color="var(--c-curve-3)", font_size=7.6, weight="800", anchor="end", auto_place=False)
    ly.label(p_b[0] - 8, p_b[1] + 2, "B (20)", color="var(--c-curve-3)", font_size=7.6, weight="800", anchor="end", auto_place=False)
    ly.label(p_c[0] + 7, p_c[1] + 8, "C (30, Sat.)", color="var(--c-proc)", font_size=7.8, weight="800", anchor="start", auto_place=False)
    ly.label(p_d[0] - 7, p_d[1] - 4, "D (37)", color="var(--c-curve-1)", font_size=7.8, weight="800", anchor="end", auto_place=False)

    # Etiquetas directas de las curvas bien separadas
    lk = wt.to_px(53.0, 96.0)
    ly.label(lk[0] - 8, lk[1], "KNO_{3} (endo)", color="var(--c-curve-1)", font_size=8.4, weight="800", anchor="end", auto_place=False)

    lkcl = wt.to_px(64.0, 48.0)
    ly.label(lkcl[0] - 2, lkcl[1] - 7, "KCl", color="var(--c-curve-3)", font_size=8.3, weight="800", anchor="end", auto_place=False)

    lna = wt.to_px(63.0, 30.0)
    ly.label(lna[0], lna[1], "NaCl (plana)", color="var(--c-curve-2)", font_size=8.1, weight="800", anchor="end", auto_place=False)

    lce = wt.to_px(55.0, 12.0)
    ly.label(lce[0], lce[1], "Ce_{2}(SO_{4})_{3} (exo)", color="var(--c-curve-4)", font_size=8.2, weight="800", auto_place=False)

    return cv.render()


def render_sim_solubilidad() -> str:
    cv = SvgCanvas(
        "svg_solubilidad",
        aria_label="Simulación de clasificación por solubilidad a 20 grados Celsius, factores T y P, y polaridad",
        formula_pill="20 °C: 20 g < S = 30 g  ⇒  Insaturada concentrada (0 g en el fondo)",
        formula_id="lblSolFormula",
    )

    # Capa 1: Slider masa de KNO3 a 20 °C (default 20 g)
    ly_s = cv.add_layer("sol_slider_grp", visible=True)
    ly_s.raw('<text id="solTitle" class="svg-lbl" x="220" y="22" text-anchor="middle" fill="var(--text-main)" font-size="9.2" font-weight="800">KNO<tspan dy="2.2" font-size="6.7">3</tspan><tspan dy="-2.2">&#8203; en 100 g H</tspan><tspan dy="2.2" font-size="6.7">2</tspan><tspan dy="-2.2">&#8203;O a 20 °C (S = 30 g)</tspan></text>')

    wt = WorldTransform(xmin=0.0, xmax=46.0, ymin=0.0, ymax=64.0, px0=50.0, py0=46.0, px1=224.0, py1=236.0)
    ly_s.axes(
        wt,
        "T (°C)",
        "C (g)",
        x_ticks=[(10.0, "10"), (20.0, "20"), (30.0, "30")],
        y_ticks=[(15.0, "15"), (30.0, "30"), (45.0, "45")],
        show_grid=True,
    )
    pts_c = [wt.to_px(t * 2.0, _kno3_sol(t * 2.0)) for t in range(21)]
    ly_s.curve(pts_c, color="var(--c-curve-1)", width=2.5, obstacle=False)
    lc = wt.to_px(33.0, 56.0)
    ly_s.label(lc[0], lc[1], "Curva S", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)

    # Guía horizontal S=30 a T=20
    p20_0 = wt.to_px(20.0, 0.0)
    p20_30 = wt.to_px(20.0, 30.0)
    p0_30 = wt.to_px(0.0, 30.0)
    ly_s.line(p20_0[0], p20_0[1], p20_30[0], p20_30[1], stroke="var(--c-proc)", width=1.2, dashed=True, cls="guide-line", obstacle=False)
    ly_s.line(p0_30[0], p0_30[1], p20_30[0], p20_30[1], stroke="var(--c-proc)", width=1.2, dashed=True, cls="guide-line", obstacle=False)

    p_def = wt.to_px(20.0, 20.0)
    ly_s.interactive_pt(
        p_def[0], p_def[1],
        "Punto de mezcla actual en T = 20 °C respecto a la curva S(KNO₃) = 30 g",
        color="var(--c-curve-3)", allow_float=True, pt_id="solStatePt"
    )

    # Vaso de precipitados a la derecha (x=244..424, y=42..246)
    ly_s.raw('<rect x="242" y="38" width="184" height="222" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_s.raw('<text id="solStateLbl" class="svg-lbl" x="334" y="58" text-anchor="middle" fill="var(--c-curve-3)" font-size="9.2" font-weight="800">Insaturada concentrada</text>')

    # Vaso
    ly_s.raw('<rect x="284" y="76" width="100" height="114" rx="5" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.8"/>')
    ly_s.raw('<rect id="solLiqRect" x="286" y="108" width="96" height="80" rx="2" fill="var(--fill-info)"/>')
    # Precipitado sólido (oculto por defecto cuando m <= 30)
    ly_s.raw('<path id="solPrecipPath" class="iso-plane" d="M 290 187 Q 312 169 334 176 Q 356 167 378 187 Z" fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="1.5" visibility="hidden"/>')
    ly_s.label(334, 134, "100 g H_{2}O", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_s.raw('<text id="solDissLbl" class="svg-lbl" x="334" y="210" text-anchor="middle" fill="var(--text-main)" font-size="8.2" font-weight="700">Disuelto: 20 g KNO₃</text>')
    ly_s.raw('<text id="solExcLbl" class="svg-lbl" x="334" y="228" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.2" font-weight="800">Sin exceso (admite +10 g)</text>')
    ly_s.raw('<text id="solMetaLbl" class="svg-lbl" x="334" y="246" text-anchor="middle" fill="var(--text-sub)" font-size="7.7" font-weight="600">Debajo de la curva (C &lt; S)</text>')

    # Capa 2: Factores T y P (gases vs sólidos)
    ly_f = cv.add_layer("sol_fact_grp", visible=False)
    ly_f.label(220, 24, "Efecto de Temperatura (T) y Presión (P) sobre solubilidad", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    # Panel izquierdo: Gases vs T
    ly_f.raw('<rect x="16" y="38" width="196" height="224" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.3"/>')
    ly_f.label(114, 54, "1. Temperatura en Gases", color="var(--c-curve-1)", font_size=8.7, weight="800", auto_place=False)
    wt_g = WorldTransform(xmin=0.0, xmax=118.0, ymin=0.0, ymax=4.0, px0=48.0, py0=84.0, px1=192.0, py1=186.0)
    ly_f.axes(wt_g, "T (°C)", "S_{gas}", x_ticks=[(0, "0"), (40, "40"), (80, "80")], y_ticks=[(1, "1"), (3, "3")], show_grid=False)
    pts_o2 = [wt_g.to_px(t * 5.0, 0.45 + 1.05 * math.exp(-0.032 * t * 5.0)) for t in range(21)]
    pts_n2 = [wt_g.to_px(t * 5.0, 0.90 + 1.45 * math.exp(-0.030 * t * 5.0)) for t in range(21)]
    ly_f.curve(pts_n2, color="var(--c-curve-1)", width=2.3, obstacle=False)
    ly_f.curve(pts_o2, color="var(--c-curve-3)", width=2.3, obstacle=False)
    ly_f.label(144, 140, "N_{2}", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)
    ly_f.label(144, 170, "O_{2}", color="var(--c-curve-3)", font_size=8.0, weight="800", auto_place=False)
    ly_f.label(114, 218, "Gases: ↑T ⇒ ↓S (siempre)", color="var(--c-curve-1)", font_size=8.1, weight="800", auto_place=False)
    ly_f.label(114, 236, "Disolución exotérmica", color="var(--c-proc)", font_size=8.0, weight="700", auto_place=False)
    ly_f.label(114, 252, "(corrige errata de Diap. 8)", color="var(--text-sub)", font_size=7.4, auto_place=False)

    # Panel derecho: Gases vs P (Ley de Henry)
    ly_f.raw('<rect x="228" y="38" width="196" height="224" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_f.label(326, 54, "2. Presión en Gases (Henry)", color="var(--c-curve-2)", font_size=8.7, weight="800", auto_place=False)
    wt_p = WorldTransform(xmin=0.0, xmax=12.0, ymin=0.0, ymax=70.0, px0=260.0, py0=84.0, px1=404.0, py1=186.0)
    ly_f.axes(wt_p, "P (atm)", "S_{gas}", x_ticks=[(0, "0"), (4, "4"), (8, "8")], y_ticks=[(30, "30"), (60, "60")], show_grid=False)
    ly_f.curve([wt_p.to_px(0, 0), wt_p.to_px(10, 62)], color="var(--c-curve-1)", width=2.3, obstacle=False)
    ly_f.curve([wt_p.to_px(0, 0), wt_p.to_px(10, 46)], color="var(--c-curve-2)", width=2.3, obstacle=False)
    ly_f.curve([wt_p.to_px(0, 0), wt_p.to_px(10, 19)], color="var(--c-curve-3)", width=2.3, obstacle=False)
    ly_f.label(384, 86, "NO", color="var(--c-curve-1)", font_size=7.8, weight="800", auto_place=False)
    ly_f.label(384, 114, "O_{2}", color="var(--c-curve-2)", font_size=7.8, weight="800", auto_place=False)
    ly_f.label(384, 152, "N_{2}", color="var(--c-curve-3)", font_size=7.8, weight="800", auto_place=False)
    ly_f.label(326, 218, "Gases: ↑P ⇒ ↑S proporcional", color="var(--c-curve-2)", font_size=8.1, weight="800", auto_place=False)
    ly_f.label(326, 236, "Sólidos y líquidos:", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)
    ly_f.label(326, 252, "No afectados por presión", color="var(--text-sub)", font_size=7.7, auto_place=False)

    p_fg = wt_g.to_px(40.0, 0.90 + 1.45 * math.exp(-0.030 * 40.0))
    p_fp = wt_p.to_px(6.0, 0.6 * 46.0)
    ly_f.interactive_pt(p_fg[0], p_fg[1], "En gases, subir T expulsa el gas disuelto (menor solubilidad)", color="var(--c-curve-1)")
    ly_f.interactive_pt(p_fp[0], p_fp[1], "En gases, mayor presión parcial aumenta linealmente la solubilidad", color="var(--c-curve-2)")

    # Capa 3: Polaridad (semejante disuelve a lo semejante)
    ly_p = cv.add_layer("sol_pol_grp", visible=False)
    ly_p.label(220, 24, "Principio: «Semejante disuelve a lo semejante» (Diap. 9–10)", color="var(--c-proc)", font_size=9.1, weight="800", auto_place=False)

    # Izquierda: Iónico/polar en H2O
    ly_p.raw('<rect x="16" y="40" width="196" height="222" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
    ly_p.label(114, 60, "Soluto iónico/polar + H_{2}O", color="var(--c-curve-3)", font_size=8.7, weight="800", auto_place=False)
    # Catión Na+ solvatado por 4 aguas
    cx_i, cy_i = 114.0, 126.0
    ly_p.circle(cx_i, cy_i, 12, fill="var(--fill-forbid)", stroke="var(--c-curve-1)", width=1.8, cls="curve-line")
    ly_p.label(cx_i, cy_i + 3.5, "+", color="var(--c-curve-1)", font_size=11.0, weight="800", auto_place=False)
    for dx, dy, lbl in ((0, -30, "O(δ-)"), (0, 30, "O(δ-)"), (-36, 0, "H_{2}O"), (36, 0, "H_{2}O")):
        ly_p.circle(cx_i + dx, cy_i + dy, 9.5, fill="var(--fill-info)", stroke="var(--c-curve-3)", width=1.3, cls="curve-line")
        ly_p.label(cx_i + dx, cy_i + dy + 2.8, lbl, color="var(--c-curve-3)", font_size=6.8, weight="700", auto_place=False)
    ly_p.label(114, 192, "Ej. NaCl (iónico) y sacarosa", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly_p.label(114, 212, "se disuelven en agua (polar)", color="var(--text-sub)", font_size=7.9, auto_place=False)
    ly_p.label(114, 236, "Solvatación ion–dipolo", color="var(--c-curve-3)", font_size=8.2, weight="800", auto_place=False)

    # Derecha: Apolar en apolar
    ly_p.raw('<rect x="228" y="40" width="196" height="222" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_p.label(326, 60, "Soluto apolar + solv. apolar", color="var(--c-curve-2)", font_size=8.7, weight="800", auto_place=False)
    # Cadenas apolares entre óvalos
    for wy in (98, 138):
        pts_w = [(266.0 + k * 12.0, wy + 5.0 * math.sin(k * 1.4)) for k in range(11)]
        ly_p.curve(pts_w, color="var(--c-curve-2)", width=4.0, obstacle=False)
    for ox, oy in ((262, 118), (308, 118), (354, 118), (392, 118), (284, 158), (332, 158), (376, 158)):
        ly_p.raw(f'<ellipse cx="{ox}" cy="{oy}" rx="10" ry="5" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.2"/>')
    ly_p.label(326, 192, "Ej. aceite / alcanos en", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly_p.label(326, 212, "gasolina (ambos apolares)", color="var(--text-sub)", font_size=7.9, auto_place=False)
    ly_p.label(326, 236, "Fuerzas de London similares", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)

    ly_p.interactive_pt(114, 174, "Los polos negativos (O) del agua atraen al catión y los positivos (H) al anión", color="var(--c-curve-1)", allow_float=True)
    ly_p.interactive_pt(326, 174, "Sustancias apolares se dispersan entre solventes apolares por afinidad intermolecular", color="var(--c-curve-2)", allow_float=True)

    return cv.render()


def render_sim_operaciones_sol() -> str:
    cv = SvgCanvas(
        "svg_operaciones_sol",
        aria_label="Mini-lab de dilución hiperbólica, mezcla de igual soluto y dilatación térmica",
        formula_pill="Dilución: M_{1}V_{1} = M_{2}V_{2}  •  n_{sto} = 0,20 mol (cte)",
        formula_id="lblDilFormula",
    )

    # Capa 1: Dilución con slider (+V_ste de 0 a 300 mL)
    ly_d = cv.add_layer("dil_slider_grp", visible=True)
    ly_d.label(220, 22, "Dilución desde V_{1} = 100 mL, M_{1} = 2,00 M  (n_{sto} = 0,20 mol)", color="var(--text-main)", font_size=8.9, weight="800", auto_place=False)

    wt = WorldTransform(xmin=80.0, xmax=475.0, ymin=0.0, ymax=2.4, px0=48.0, py0=46.0, px1=224.0, py1=236.0)
    ly_d.axes(
        wt,
        "V_{2} (mL)",
        "M_{2} (M)",
        x_ticks=[(100.0, "100"), (200.0, "200"), (300.0, "300"), (400.0, "400")],
        y_ticks=[(0.5, "0,5"), (1.0, "1,0"), (2.0, "2,0")],
        show_grid=True,
    )
    pts_hip = [wt.to_px(100.0 + k * 10.0, 200.0 / (100.0 + k * 10.0)) for k in range(31)]
    ly_d.curve(pts_hip, color="var(--c-curve-3)", width=2.6, obstacle=False)
    l_hip = wt.to_px(290.0, 1.38)
    ly_d.label(l_hip[0], l_hip[1], "M_{2} = n_{sto} / V_{2}", color="var(--c-curve-3)", font_size=8.0, weight="800", auto_place=False)

    p_def = wt.to_px(200.0, 1.0)
    ly_d.interactive_pt(
        p_def[0], p_def[1],
        "Al agregar solvente puro, V₂ sube y M₂ baja manteniendo constantes los moles n_sto",
        color="var(--c-curve-3)", allow_float=True, pt_id="dilStatePt"
    )

    # Vaso graduado a la derecha (x=242..426, y=38..260)
    ly_d.raw('<rect x="242" y="38" width="184" height="222" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_d.raw('<text id="dilStateLbl" class="svg-lbl" x="334" y="58" text-anchor="middle" fill="var(--c-curve-3)" font-size="9.0" font-weight="800">Dilución: +100 mL H₂O</text>')
    ly_d.raw('<rect x="284" y="76" width="100" height="114" rx="5" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.8"/>')
    ly_d.raw('<rect id="dilLiqRect" x="286" y="135" width="96" height="53" rx="2" fill="var(--fill-info)"/>')
    ly_d.label(334, 176, "n_{sto} = 0,20 mol", color="var(--text-main)", font_size=7.9, weight="800", auto_place=False)
    ly_d.raw('<text id="dilV2Lbl" class="svg-lbl" x="334" y="210" text-anchor="middle" fill="var(--text-main)" font-size="8.2" font-weight="700">V₂ = 200 mL (solución)</text>')
    ly_d.raw('<text id="dilM2Lbl" class="svg-lbl" x="334" y="228" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.4" font-weight="800">M₂ = 1,00 mol/L</text>')
    ly_d.raw('<text id="dilRuleLbl" class="svg-lbl" x="334" y="246" text-anchor="middle" fill="var(--text-sub)" font-size="7.6" font-weight="600">M₁V₁ = M₂V₂ = 200 mmol</text>')

    # Capa 2: Mezcla de igual soluto sin reacción
    ly_m = cv.add_layer("dil_mezcla_grp", visible=False)
    ly_m.label(220, 24, "Mezcla de soluciones del mismo soluto sin reacción (Diap. 29)", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)

    ly_m.raw('<rect x="20" y="64" width="76" height="88" rx="6" fill="var(--bg-card)" stroke="var(--c-curve-3)" stroke-width="1.5"/>')
    ly_m.raw('<rect x="22" y="106" width="72" height="44" rx="2" fill="var(--fill-info)"/>')
    ly_m.label(58, 86, "Sol. 1", color="var(--c-curve-3)", font_size=8.3, weight="800", auto_place=False)
    ly_m.label(58, 122, "100 mL", color="var(--text-main)", font_size=7.9, weight="700", auto_place=False)
    ly_m.label(58, 138, "1,00 M", color="var(--c-curve-3)", font_size=8.2, weight="800", auto_place=False)

    ly_m.label(110, 112, "+", color="var(--text-main)", font_size=13.0, weight="800", auto_place=False)

    ly_m.raw('<rect x="124" y="64" width="76" height="88" rx="6" fill="var(--bg-card)" stroke="var(--c-curve-1)" stroke-width="1.5"/>')
    ly_m.raw('<rect x="126" y="88" width="72" height="62" rx="2" fill="var(--fill-forbid)"/>')
    ly_m.label(162, 80, "Sol. 2", color="var(--c-curve-1)", font_size=8.3, weight="800", auto_place=False)
    ly_m.label(162, 116, "300 mL", color="var(--text-main)", font_size=7.9, weight="700", auto_place=False)
    ly_m.label(162, 134, "3,00 M", color="var(--c-curve-1)", font_size=8.2, weight="800", auto_place=False)

    ly_m.arrow(208, 108, 240, 108, color="var(--c-curve-2)", width=2.4)

    ly_m.raw('<rect x="248" y="48" width="174" height="114" rx="8" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.6"/>')
    ly_m.raw('<rect x="252" y="64" width="166" height="94" rx="4" fill="var(--fill-ok)"/>')
    ly_m.label(335, 76, "Mezcla Final (3)", color="var(--c-curve-2)", font_size=8.7, weight="800", auto_place=False)
    ly_m.label(335, 102, "V_{3} = 100 + 300 = 400 mL", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)
    ly_m.label(335, 124, "n_{3} = 0,10 + 0,90 = 1,00 mol", color="var(--text-sub)", font_size=7.8, auto_place=False)
    ly_m.label(335, 146, "M_{3} = 2,50 M  (1,00 < 2,50 < 3,00)", color="var(--c-proc)", font_size=8.0, weight="800", auto_place=False)

    ly_m.raw('<rect x="20" y="180" width="402" height="78" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_m.label(221, 200, "M_{1}V_{1} + M_{2}V_{2} = M_{3}V_{3}   |   N_{1}V_{1} + N_{2}V_{2} = N_{3}V_{3}   |   %m_{1}m_{1} + %m_{2}m_{2} = %m_{3}m_{3}", color="var(--text-main)", font_size=7.8, weight="800", auto_place=False)
    ly_m.label(221, 224, "M_{3} siempre resulta intermedia entre C_{1} y C_{2}", color="var(--c-curve-2)", font_size=8.1, weight="700", auto_place=False)
    ly_m.interactive_pt(335, 246, "Los moles totales de soluto se suman sin pérdida ni reacción", color="var(--c-curve-2)", allow_float=True)

    # Capa 3: Efecto térmico y parámetro θ
    ly_t = cv.add_layer("dil_temp_grp", visible=False)
    ly_t.label(220, 24, "Dependencia de temperatura (T) y puente con densidad (ρ_{sol})", color="var(--c-proc)", font_size=8.9, weight="800", auto_place=False)

    ly_t.raw('<rect x="16" y="42" width="196" height="148" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.3"/>')
    ly_t.label(114, 62, "CAMBIAN con T (usan V_{sol})", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly_t.label(114, 92, "M,  N,  %v/v,  %m/v", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    ly_t.label(114, 120, "Al subir T, el volumen se", color="var(--text-sub)", font_size=8.0, auto_place=False)
    ly_t.label(114, 138, "dilata ⇒ M y N disminuyen", color="var(--c-curve-1)", font_size=8.0, weight="700", auto_place=False)

    ly_t.raw('<rect x="228" y="42" width="196" height="148" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_t.label(326, 62, "INVARIANTES con T (masas/mol)", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_t.label(326, 92, "%m/m,  m (molal),  X", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    ly_t.label(326, 120, "Ni las masas ni los moles", color="var(--text-sub)", font_size=8.0, auto_place=False)
    ly_t.label(326, 138, "dependen de la temperatura", color="var(--c-curve-2)", font_size=8.0, weight="700", auto_place=False)

    ly_t.raw('<rect x="20" y="200" width="400" height="60" rx="10" fill="var(--bg-header)" stroke="var(--c-proc)" stroke-width="1.3"/>')
    ly_t.label(220, 220, "Puente rápido (%m/m + ρ_{sol} → M): fija base V_{sol} = 1 L = 1000 mL", color="var(--c-proc)", font_size=8.3, weight="800", auto_place=False)
    ly_t.label(220, 240, "m_{sol} = 1000·ρ_{sol}  →  m_{sto} = (%m/m)·m_{sol}/100  →  n_{sto} = m_{sto}/M_{bar} = M", color="var(--text-main)", font_size=7.9, weight="700", auto_place=False)

    ly_t.interactive_pt(114, 170, "Toda unidad con volumen en el denominador cambia con T", color="var(--c-curve-1)", allow_float=True)
    ly_t.interactive_pt(326, 170, "Molalidad (m), %m/m y fracción molar (X) son independientes de T", color="var(--c-curve-2)", allow_float=True)

    return cv.render()


def render_q13_fig_dilucion_mezcla() -> str:
    cv = SvgCanvas(
        "q13_fig_dilucion_mezcla",
        aria_label="Operaciones físicas con soluciones: dilución y mezcla del mismo soluto",
        formula_pill="Dilución: M_{1}V_{1} = M_{2}V_{2}   •   Mezcla: M_{1}V_{1} + M_{2}V_{2} = M_{3}V_{3}",
    )
    ly = cv.base_layer

    # Panel superior: Dilución (Diap. 25)
    ly.raw('<rect x="14" y="12" width="412" height="122" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.2"/>')
    ly.label(220, 29, "1. Dilución: se agrega solvente puro (n_{sto1} = n_{sto2})", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False)

    ly.raw('<rect x="34" y="44" width="64" height="68" rx="5" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.4"/>')
    ly.raw('<rect x="36" y="76" width="60" height="34" rx="2" fill="var(--fill-forbid)"/>')
    ly.label(66, 95, "C_{1}, V_{1}", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)

    ly.arrow(108, 78, 178, 78, color="var(--c-curve-3)", width=2.2)
    ly.label(143, 66, "+ V_{ste} (H_{2}O)", color="var(--c-curve-3)", font_size=8.1, weight="800", auto_place=False)

    ly.raw('<rect x="188" y="44" width="64" height="68" rx="5" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.4"/>')
    ly.raw('<rect x="190" y="54" width="60" height="56" rx="2" fill="var(--fill-info)"/>')
    ly.label(220, 86, "C_{2}, V_{2}", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)

    ly.label(336, 58, "M_{1}V_{sol1} = M_{2}V_{sol2}", color="var(--text-main)", font_size=8.4, weight="800", auto_place=False)
    ly.label(336, 78, "N_{1}V_{sol1} = N_{2}V_{sol2}", color="var(--text-main)", font_size=8.4, weight="800", auto_place=False)
    ly.label(336, 98, "%m_{1}·m_{sol1} = %m_{2}·m_{sol2}", color="var(--c-proc)", font_size=8.1, weight="800", auto_place=False)
    ly.label(336, 118, "m_{2} = m_{1} + m_{ste} (V_{2} ≅ V_{1}+V_{ste})", color="var(--text-sub)", font_size=7.4, auto_place=False)

    # Panel inferior: Mezcla (Diap. 29)
    ly.raw('<rect x="14" y="144" width="412" height="128" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.2"/>')
    ly.label(220, 162, "2. Mezcla de igual soluto sin reacción (n_{sto1} + n_{sto2} = n_{sto3})", color="var(--c-curve-2)", font_size=8.9, weight="800", auto_place=False)

    ly.raw('<rect x="28" y="178" width="52" height="54" rx="5" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.4"/>')
    ly.raw('<rect x="30" y="202" width="48" height="28" rx="2" fill="var(--fill-forbid)"/>')
    ly.label(54, 218, "C_{1}, V_{1}", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)

    ly.label(91, 208, "+", color="var(--text-main)", font_size=12.0, weight="800", auto_place=False)

    ly.raw('<rect x="102" y="178" width="52" height="54" rx="5" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.4"/>')
    ly.raw('<rect x="104" y="196" width="48" height="34" rx="2" fill="var(--fill-warn)"/>')
    ly.label(128, 215, "C_{2}, V_{2}", color="var(--c-proc)", font_size=8.0, weight="800", auto_place=False)

    ly.arrow(160, 205, 192, 205, color="var(--c-curve-2)", width=2.2)

    ly.raw('<rect x="198" y="178" width="56" height="54" rx="5" fill="var(--bg-card)" stroke="var(--c-curve-2)" stroke-width="1.6"/>')
    ly.raw('<rect x="200" y="186" width="52" height="44" rx="2" fill="var(--fill-ok)"/>')
    ly.label(226, 212, "C_{3}, V_{3}", color="var(--c-curve-2)", font_size=8.1, weight="800", auto_place=False)

    ly.label(338, 190, "M_{1}V_{1} + M_{2}V_{2} = M_{3}V_{3}", color="var(--text-main)", font_size=8.2, weight="800", auto_place=False)
    ly.label(338, 210, "N_{1}V_{1} + N_{2}V_{2} = N_{3}V_{3}", color="var(--text-main)", font_size=8.2, weight="800", auto_place=False)
    ly.label(338, 230, "%m_{1}m_{1} + %m_{2}m_{2} = %m_{3}m_{3}", color="var(--c-curve-2)", font_size=8.0, weight="800", auto_place=False)
    ly.label(220, 256, "C_{3} siempre queda intermedia entre C_{1} y C_{2}  (V_{3} = V_{1} + V_{2})", color="var(--text-sub)", font_size=7.8, auto_place=False)

    return cv.render()


def render_sim_cinetica_perfiles() -> str:
    cv = SvgCanvas(
        "svg_cinetica_perfiles",
        aria_label="Simulación de velocidad promedio y perfiles energéticos endotérmico y exotérmico",
        formula_pill="v_{x} = ±Δ[x]/Δt > 0   •   A → B: [A] baja 10→7→5 M, [B] sube 0→3→5 M",
        formula_id="lblCinFormula",
    )

    # Capa 1: Velocidad promedio y cilindros Diap. 6
    ly_v = cv.add_layer("cin_vel_grp", visible=True)
    ly_v.label(220, 24, "Velocidad promedio en A → B (Diap. 5–6): evolución discreta", color="var(--c-curve-3)", font_size=9.1, weight="800", auto_place=False)

    cyls = [
        (78, "t_{0} = 0 min", 10, 0, "[A]=10 M, [B]=0"),
        (220, "t_{1} = 10 min", 7, 3, "[A]=7 M, [B]=3 M"),
        (362, "t_{2} = 30 min", 5, 5, "[A]=5 M, [B]=5 M"),
    ]
    for cx, t_lbl, na, nb, sub_lbl in cyls:
        ly_v.label(cx, 46, t_lbl, color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
        ly_v.raw(f'<rect x="{cx - 38}" y="56" width="76" height="96" rx="8" fill="var(--bg-header)" stroke="var(--axis)" stroke-width="1.5"/>')
        # 10 bolitas en grilla 2x5
        for k in range(10):
            col_b = k % 5
            row_b = k // 5
            bx = cx - 24 + col_b * 12
            by = 86 + row_b * 34
            is_a = k < na
            fcol = "var(--c-curve-1)" if is_a else "var(--c-curve-2)"
            ly_v.circle(bx, by, 4.3, fill=fcol, stroke="var(--node-stroke)", width=0.9, cls="curve-line")
        ly_v.label(cx, 170, sub_lbl, color="var(--text-main)", font_size=7.9, weight="700", auto_place=False)

    ly_v.raw('<rect x="22" y="186" width="396" height="80" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_v.label(220, 206, "v_{A}(0→10 min) = −(7 − 10)/10 = +0,30 mol/(L·min)   |   v_{B} = +(3 − 0)/10 = +0,30 mol/(L·min)", color="var(--text-main)", font_size=8.1, weight="800", auto_place=False)
    ly_v.label(220, 228, "Para a A + b B → c C + d D:   v_{A}/a = v_{B}/b = v_{C}/c = v_{D}/d   (siempre v > 0)", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)
    ly_v.label(220, 249, "Ley elemental (Diap. 8):  v = k [A]^{a}[B]^{b}", color="var(--c-curve-3)", font_size=8.3, weight="800", auto_place=False)
    ly_v.interactive_pt(220, 104, "El signo (−) en reactivos cancela Δ[A] < 0 para obtener rapidez siempre positiva", color="var(--c-curve-1)", allow_float=True)

    # Helper perfil energético
    def build_profile_layer(grp_id: str, title: str, r_lbl: str, p_lbl: str,
                            r_lvl: float, peak_lvl: float, p_lvl: float,
                            ea_val: str, dh_val: str, dh_col: str, pt_msg: str) -> None:
        ly_e = cv.add_layer(grp_id, visible=False)
        ly_e.label(220, 20, title, color=dh_col, font_size=8.9, weight="800", auto_place=False)
        wt_e = WorldTransform(xmin=0.0, xmax=10.0, ymin=0.0, ymax=100.0, px0=54.0, py0=50.0, px1=412.0, py1=242.0)
        ly_e.axes(wt_e, "Avance de la reacción", "E_{p} (kJ/mol)", x_ticks=[], y_ticks=[], show_grid=False)

        pts = []
        for k in range(81):
            x = 0.4 + k * (9.1 / 80.0)
            if x <= 2.6:
                y = r_lvl
            elif x <= 5.0:
                u = (x - 2.6) / 2.4
                y = r_lvl + (peak_lvl - r_lvl) * 0.5 * (1.0 - math.cos(math.pi * u))
            elif x <= 7.4:
                u = (x - 5.0) / 2.4
                y = peak_lvl - (peak_lvl - p_lvl) * 0.5 * (1.0 - math.cos(math.pi * u))
            else:
                y = p_lvl
            pts.append(wt_e.to_px(x, y))

        # Guías horizontales
        g_r0 = wt_e.to_px(0.5, r_lvl)
        g_r1 = wt_e.to_px(8.8, r_lvl)
        ly_e.line(g_r0[0], g_r0[1], g_r1[0], g_r1[1], stroke="var(--guide)", width=1.1, dashed=True, cls="guide-line", obstacle=False)

        g_p0 = wt_e.to_px(1.2, peak_lvl)
        g_p1 = wt_e.to_px(5.0, peak_lvl)
        ly_e.line(g_p0[0], g_p0[1], g_p1[0], g_p1[1], stroke="var(--c-proc)", width=1.1, dashed=True, cls="guide-line", obstacle=False)

        g_pr0 = wt_e.to_px(6.8, p_lvl)
        g_pr1 = wt_e.to_px(8.8, p_lvl)
        ly_e.line(g_pr0[0], g_pr0[1], g_pr1[0], g_pr1[1], stroke="var(--guide)", width=1.1, dashed=True, cls="guide-line", obstacle=False)

        ly_e.curve(pts, color=dh_col, width=2.8, obstacle=False)

        # Cota Ea
        ea_b = wt_e.to_px(1.5, r_lvl)
        ea_t = wt_e.to_px(1.5, peak_lvl)
        ly_e.arrow(ea_b[0], ea_b[1] - 2, ea_t[0], ea_t[1] + 2, color="var(--c-proc)", width=1.9, head=6.0)
        ly_e.arrow(ea_t[0], ea_t[1] + 2, ea_b[0], ea_b[1] - 2, color="var(--c-proc)", width=1.9, head=6.0)
        ly_e.label(ea_b[0] + 7, (ea_b[1] + ea_t[1]) * 0.5, f"E_{{a}} = {ea_val}", color="var(--c-proc)", font_size=8.4, weight="800", anchor="start", auto_place=False)

        # Cota ΔH
        dh_b = wt_e.to_px(8.5, r_lvl)
        dh_t = wt_e.to_px(8.5, p_lvl)
        ly_e.arrow(dh_b[0], dh_b[1], dh_t[0], dh_t[1], color="var(--c-curve-3)", width=2.0, head=6.0)
        ly_e.label(dh_b[0] - 8, (dh_b[1] + dh_t[1]) * 0.5 + 3, f"ΔH = {dh_val}", color="var(--c-curve-3)", font_size=8.5, weight="800", anchor="end", auto_place=False)

        pk = wt_e.to_px(5.0, peak_lvl)
        ly_e.label(pk[0], pk[1] - 11, "[*] Complejo activado", color="var(--text-main)", font_size=8.3, weight="800", auto_place=False)
        rloc = wt_e.to_px(1.5, r_lvl)
        ly_e.label(rloc[0], rloc[1] + 14, r_lbl, color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
        ploc = wt_e.to_px(8.3, p_lvl)
        ly_e.label(ploc[0], ploc[1] + (14 if p_lvl < r_lvl else -11), p_lbl, color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)

        ly_e.interactive_pt(pk[0], pk[1], pt_msg, color="var(--c-proc)")

    build_profile_layer(
        "cin_endo_grp",
        "Perfil endotérmico (Diap. 10): N_{2}(g) + NO_{2}(g) → N_{2}O(g) + NO(g)",
        "N_{2} + NO_{2}", "N_{2}O + NO",
        24.0, 86.0, 52.0,
        "348 kJ/mol", "+139 kJ/mol", "var(--c-curve-1)",
        "Reacción endotérmica: los productos tienen mayor energía potencial (+139 kJ/mol)"
    )

    build_profile_layer(
        "cin_exo_grp",
        "Perfil exotérmico (Diap. 11): N_{2}O(g) + NO(g) → N_{2}(g) + NO_{2}(g)",
        "N_{2}O + NO", "N_{2} + NO_{2}",
        56.0, 86.0, 22.0,
        "209 kJ/mol", "−139 kJ/mol", "var(--c-curve-2)",
        "Reacción exotérmica: libera 139 kJ/mol y tiene menor Ea que la inversa (348 - 139 = 209)"
    )

    return cv.render()


def render_sim_equilibrio_1() -> str:
    cv = SvgCanvas(
        "svg_equilibrio_1",
        aria_label="Curvas reales de equilibrio N2O4/NO2, igualdad dinámica de velocidades y relación Kp/Kc",
        formula_pill="t_{eq} = 200 s: [N_{2}O_{4}] = 1,15 M y [NO_{2}] = 2,90 M (constantes, NO iguales)",
        formula_id="lblEq1Formula",
    )

    # Capa 1: Curva oficial Diap. 14
    ly_c = cv.add_layer("eq1_conc_grp", visible=True)
    ly_c.label(220, 22, "Equilibrio N_{2}O_{4}(g) ⇌ 2 NO_{2}(g) (tabla oficial Diap. 14)", color="var(--text-main)", font_size=8.9, weight="800", auto_place=False)

    wt = WorldTransform(xmin=0.0, xmax=340.0, ymin=0.0, ymax=3.4, px0=56.0, py0=42.0, px1=404.0, py1=238.0)
    ly_c.axes(
        wt,
        "t (s)",
        "[M]",
        x_ticks=[(50, "50"), (100, "100"), (150, "150"), (200, "200"), (250, "250"), (300, "300")],
        y_ticks=[(1.15, "1,15"), (2.6, "2,60"), (2.9, "2,90")],
        show_grid=True,
    )

    # Línea vertical t_eq = 200 s
    teq_b = wt.to_px(200.0, 0.0)
    teq_t = wt.to_px(200.0, 3.3)
    ly_c.line(teq_b[0], teq_b[1], teq_t[0], teq_t[1], stroke="var(--c-proc)", width=1.4, dashed=True, cls="guide-line", obstacle=False)
    ly_c.label(teq_t[0] + 6, teq_t[1] + 2, "t_{eq} = 200 s", color="var(--c-proc)", font_size=8.2, weight="800", anchor="start", auto_place=False)

    # Datos exactos de Diap. 14: (0, 2.6/0), (50, 2.0/1.2), (100, 1.6/2.0), (150, 1.3/2.6), (200, 1.15/2.9), (300, 1.15/2.9)
    n2o4_raw = [(0, 2.6), (25, 2.26), (50, 2.0), (75, 1.78), (100, 1.6), (125, 1.44), (150, 1.3), (175, 1.19), (200, 1.15), (250, 1.15), (300, 1.15)]
    no2_raw = [(0, 0.0), (25, 0.68), (50, 1.2), (75, 1.64), (100, 2.0), (125, 2.32), (150, 2.6), (175, 2.82), (200, 2.9), (250, 2.9), (300, 2.9)]

    ly_c.curve([wt.to_px(t, v) for t, v in n2o4_raw], color="var(--c-curve-3)", width=2.7, obstacle=False)
    ly_c.curve([wt.to_px(t, v) for t, v in no2_raw], color="var(--c-curve-1)", width=2.7, obstacle=False)

    l_no2 = wt.to_px(252.0, 3.08)
    l_n2o4 = wt.to_px(252.0, 1.34)
    ly_c.label(l_no2[0], l_no2[1], "NO_{2}(g) = 2,90 M", color="var(--c-curve-1)", font_size=8.2, weight="800", auto_place=False)
    ly_c.label(l_n2o4[0], l_n2o4[1], "N_{2}O_{4}(g) = 1,15 M", color="var(--c-curve-3)", font_size=8.2, weight="800", auto_place=False)

    pe1 = wt.to_px(200.0, 2.9)
    pe2 = wt.to_px(200.0, 1.15)
    ly_c.interactive_pt(pe1[0], pe1[1], "En t_eq = 200 s: [NO₂] se estabiliza en 2,90 M", color="var(--c-curve-1)")
    ly_c.interactive_pt(pe2[0], pe2[1], "En t_eq = 200 s: [N₂O₄] se estabiliza en 1,15 M (≠ 2,90 M)", color="var(--c-curve-3)")

    # Capa 2: Dinámico vd = vi e independencia del camino (Diap. 15–17)
    ly_d = cv.add_layer("eq1_din_grp", visible=False)
    ly_d.label(220, 22, "Equilibrio dinámico (v_{d} = v_{i} > 0) e independencia del camino", color="var(--c-curve-2)", font_size=8.9, weight="800", auto_place=False)

    wt_v = WorldTransform(xmin=0.0, xmax=10.0, ymin=0.0, ymax=1.2, px0=54.0, py0=42.0, px1=258.0, py1=236.0)
    ly_d.axes(wt_v, "Tiempo", "v", x_ticks=[], y_ticks=[], show_grid=False)
    pts_vd = [wt_v.to_px(t * 0.5, 0.42 + 0.62 * math.exp(-0.78 * t * 0.5)) for t in range(21)]
    pts_vi = [wt_v.to_px(t * 0.5, 0.42 * (1.0 - math.exp(-0.78 * t * 0.5))) for t in range(21)]
    ly_d.curve(pts_vd, color="var(--c-curve-1)", width=2.5, obstacle=False)
    ly_d.curve(pts_vi, color="var(--c-curve-3)", width=2.5, obstacle=False)

    tv_b = wt_v.to_px(5.2, 0.0)
    tv_t = wt_v.to_px(5.2, 1.05)
    ly_d.line(tv_b[0], tv_b[1], tv_t[0], tv_t[1], stroke="var(--c-curve-2)", width=1.3, dashed=True, cls="guide-line", obstacle=False)
    ly_d.label(wt_v.to_px(2.4, 0.86)[0], wt_v.to_px(2.4, 0.86)[1], "v_{d} (→)", color="var(--c-curve-1)", font_size=8.3, weight="800", auto_place=False)
    ly_d.label(wt_v.to_px(2.4, 0.14)[0], wt_v.to_px(2.4, 0.14)[1], "v_{i} (←)", color="var(--c-curve-3)", font_size=8.3, weight="800", auto_place=False)
    ly_d.label(wt_v.to_px(7.6, 0.54)[0], wt_v.to_px(7.6, 0.54)[1], "v_{d} = v_{i} > 0", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)

    # Panel derecho: 4 características clave
    ly_d.raw('<rect x="272" y="42" width="154" height="196" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_d.label(349, 64, "4 rasgos (Diap. 15–17)", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)
    ly_d.label(349, 94, "1. Prop. macro ctes.", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)
    ly_d.label(349, 126, "2. Mismo eq. desde", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)
    ly_d.label(349, 142, "N_{2}O_{4}, NO_{2} o mezcla", color="var(--c-curve-3)", font_size=7.8, weight="700", auto_place=False)
    ly_d.label(349, 174, "3. Dinámico (no para)", color="var(--c-curve-2)", font_size=8.0, weight="800", auto_place=False)
    ly_d.label(349, 206, "4. Espontáneo (cerrado)", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)

    pm = wt_v.to_px(7.5, 0.42)
    ly_d.interactive_pt(pm[0], pm[1], "En equilibrio las velocidades directa e inversa se igualan sin hacerse cero", color="var(--c-curve-2)")

    # Capa 3: Kp = Kc(RT)^Δn y reglas algebraicas de Keq (Diap. 22–24)
    ly_k = cv.add_layer("eq1_kp_grp", visible=False)
    ly_k.label(220, 24, "Relación K_{p} = K_{c}(RT)^{Δn} y operaciones con K_{eq} (Diap. 22–24)", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)

    ly_k.raw('<rect x="16" y="42" width="196" height="218" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
    ly_k.label(114, 62, "Ejemplo oficial (Diap. 22)", color="var(--c-curve-3)", font_size=8.7, weight="800", auto_place=False)
    ly_k.label(114, 92, "2 A(s) + 3 B(g)  ⇌  2 C(g)", color="var(--text-main)", font_size=8.6, weight="800", auto_place=False)
    ly_k.label(114, 120, "Excluye sólido A(s)", color="var(--c-curve-1)", font_size=8.0, weight="700", auto_place=False)
    ly_k.label(114, 146, "Δn = 2 − 3 = −1", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_k.label(114, 176, "K_{p} / K_{c} = (RT)^{-1}", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)
    ly_k.label(114, 210, "Si Δn = 0 ⇒ K_{p} = K_{c}", color="var(--c-curve-2)", font_size=8.1, weight="800", auto_place=False)
    ly_k.label(114, 232, "T(K) = T_{C} + 273; R = 0,082", color="var(--text-sub)", font_size=7.4, auto_place=False)

    ly_k.raw('<rect x="228" y="42" width="196" height="218" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-4)" stroke-width="1.3"/>')
    ly_k.label(326, 62, "Reglas de K_{eq} (Diap. 24)", color="var(--c-curve-4)", font_size=8.7, weight="800", auto_place=False)
    ly_k.label(326, 92, "Base: A+B ⇌ C+D  (K_{1})", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)
    ly_k.label(326, 126, "1) Invierte ⇒ 1 / K_{1}", color="var(--text-main)", font_size=8.4, weight="800", auto_place=False)
    ly_k.label(326, 158, "2) Multiplica × n ⇒ (K_{1})^{n}", color="var(--text-main)", font_size=8.4, weight="800", auto_place=False)
    ly_k.label(326, 190, "3) Suma etapas ⇒ K_{1} · K_{2}", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_k.label(326, 224, "Solo T cambia a K_{eq}", color="var(--c-curve-1)", font_size=8.4, weight="800", auto_place=False)

    ly_k.interactive_pt(114, 248, "En Δn solo se cuentan moles de gases (sólidos y líquidos puros quedan fuera)", color="var(--c-curve-3)", allow_float=True)
    ly_k.interactive_pt(326, 248, "Regla de equilibrios múltiples: sumar ecuaciones a igual T multiplica sus constantes", color="var(--c-curve-2)", allow_float=True)

    return cv.render()


FIGURE_RENDERERS: dict[str, Any] = {
    "q13_fig_curvas_solubilidad": render_q13_fig_curvas_solubilidad,
    "sim_solubilidad": render_sim_solubilidad,
    "sim_operaciones_sol": render_sim_operaciones_sol,
    "q13_fig_dilucion_mezcla": render_q13_fig_dilucion_mezcla,
    "sim_cinetica_perfiles": render_sim_cinetica_perfiles,
    "sim_equilibrio_1": render_sim_equilibrio_1,
}


_CTRL_SOLUBILIDAD_JS = r"""
(() => {
  function subH2O(txt) {
    return txt
      .replaceAll('KNO3', 'KNO<tspan dy="2.2" font-size="6.8">3</tspan><tspan dy="-2.2">&#8203;</tspan>')
      .replaceAll('H2O', 'H<tspan dy="2.2" font-size="6.8">2</tspan><tspan dy="-2.2">&#8203;</tspan>O')
      .replaceAll('sto', '<tspan dy="2.2" font-size="6.8">sto</tspan><tspan dy="-2.2">&#8203;</tspan>');
  }

  function updateSolubilidad() {
    const mEl = document.getElementById('sld_kno3_m');
    if (!mEl || !window.SvgPlot2D) return;
    const m = parseFloat(mEl.value);
    const s = 30.0;
    const valSpan = document.getElementById('sld_kno3_m_val');
    if (valSpan) valSpan.textContent = `${m.toFixed(0)} g`;

    const wt = window.SvgPlot2D.worldTransform(0.0, 46.0, 0.0, 64.0, 50.0, 46.0, 224.0, 236.0);
    const [px, py] = wt.toPx(20.0, m);

    const ptEl = document.getElementById('solStatePt');
    const stLbl = document.getElementById('solStateLbl');
    const liqRect = document.getElementById('solLiqRect');
    const precip = document.getElementById('solPrecipPath');
    const dissLbl = document.getElementById('solDissLbl');
    const excLbl = document.getElementById('solExcLbl');
    const metaLbl = document.getElementById('solMetaLbl');
    const pill = document.getElementById('lblSolFormula');

    let col = 'var(--c-curve-3)';
    let fill = 'var(--fill-info)';
    let stateTxt = 'Insaturada concentrada';
    let dissTxt = `Disuelto: ${m.toFixed(0)} g KNO₃`;
    let excTxt = `Sin exceso (admite +${(s - m).toFixed(0)} g)`;
    let metaTxt = 'Debajo de la curva (C < S)';
    let pillTxt = `20 °C: ${m.toFixed(0)} g < S = 30 g  ⇒  Insaturada concentrada`;

    if (m <= 12) {
      stateTxt = 'Insaturada diluida';
      pillTxt = `20 °C: ${m.toFixed(0)} g < S = 30 g  ⇒  Insaturada diluida`;
    } else if (Math.abs(m - s) < 1e-6) {
      col = 'var(--c-proc)';
      fill = 'var(--fill-warn)';
      stateTxt = 'Saturada exacta';
      excTxt = 'Tope máximo (0 g en el fondo)';
      metaTxt = 'Exactamente sobre la curva (C = S)';
      pillTxt = '20 °C: 30 g = S = 30 g  ⇒  Solución saturada exacta';
    } else if (m > s) {
      col = 'var(--c-curve-1)';
      fill = 'var(--fill-forbid)';
      stateTxt = 'Saturada con exceso';
      dissTxt = 'Fase líquida: 30 g KNO₃ disueltos';
      excTxt = `Exceso precipitado: ${(m - s).toFixed(0)} g sólido`;
      metaTxt = 'Solo enfriando desde ≥ 30 °C sería sobresaturada';
      pillTxt = `20 °C: ${m.toFixed(0)} g > 30 g  ⇒  30 g disueltos + ${(m - s).toFixed(0)} g sólido`;
    }

    if (ptEl) {
      window.SvgPlot2D.movePt(ptEl, px, py);
      const ring = ptEl.querySelector('.pt-ring');
      const dot = ptEl.querySelector('.pt-dot');
      if (ring) ring.setAttribute('stroke', col);
      if (dot) dot.setAttribute('fill', col);
    }
    if (stLbl) {
      stLbl.textContent = stateTxt;
      stLbl.setAttribute('fill', col);
    }
    if (liqRect) liqRect.setAttribute('fill', fill);
    if (precip) precip.setAttribute('visibility', m > s ? 'visible' : 'hidden');
    if (dissLbl) dissLbl.textContent = dissTxt;
    if (excLbl) {
      excLbl.textContent = excTxt;
      excLbl.setAttribute('fill', m > s ? 'var(--c-curve-1)' : 'var(--c-curve-2)');
    }
    if (metaLbl) metaLbl.textContent = metaTxt;

    const sGrp = document.getElementById('sol_slider_grp');
    if (pill && (!sGrp || sGrp.style.display !== 'none')) {
      pill.innerHTML = subH2O(pillTxt);
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS.solubilidad = updateSolubilidad;
  const sldM = document.getElementById('sld_kno3_m');
  if (sldM) {
    sldM.addEventListener('input', updateSolubilidad);
    updateSolubilidad();
  }
})();
"""


_CTRL_DILUCION_JS = r"""
(() => {
  function subDil(txt) {
    return txt
      .replaceAll('nsto', 'n<tspan dy="2.2" font-size="6.8">sto</tspan><tspan dy="-2.2">&#8203;</tspan>')
      .replaceAll('H2O', 'H<tspan dy="2.2" font-size="6.8">2</tspan><tspan dy="-2.2">&#8203;</tspan>O');
  }

  function updateDilucion() {
    const sld = document.getElementById('sld_dil_vste');
    if (!sld || !window.SvgPlot2D) return;
    const vste = parseFloat(sld.value);
    const v2 = 100.0 + vste;
    const m2 = 200.0 / v2;
    const valSpan = document.getElementById('sld_dil_vste_val');
    if (valSpan) valSpan.textContent = `${vste.toFixed(0)} mL`;

    const wt = window.SvgPlot2D.worldTransform(80.0, 475.0, 0.0, 2.4, 48.0, 46.0, 224.0, 236.0);
    const [px, py] = wt.toPx(v2, m2);
    const pt = document.getElementById('dilStatePt');
    if (pt) window.SvgPlot2D.movePt(pt, px, py);

    const hLiq = 28.0 + 76.0 * ((v2 - 100.0) / 300.0);
    const yLiq = 188.0 - hLiq;
    const rect = document.getElementById('dilLiqRect');
    if (rect) {
      rect.setAttribute('y', yLiq.toFixed(2));
      rect.setAttribute('height', hLiq.toFixed(2));
    }

    const stLbl = document.getElementById('dilStateLbl');
    const v2Lbl = document.getElementById('dilV2Lbl');
    const m2Lbl = document.getElementById('dilM2Lbl');
    if (stLbl) stLbl.textContent = vste <= 0 ? 'Solución inicial concentrada' : `Dilución: +${vste.toFixed(0)} mL H₂O`;
    if (v2Lbl) v2Lbl.textContent = `V₂ = ${v2.toFixed(0)} mL (solución)`;
    if (m2Lbl) m2Lbl.textContent = `M₂ = ${m2.toFixed(2).replace('.', ',')} mol/L`;

    const pill = document.getElementById('lblDilFormula');
    const grp = document.getElementById('dil_slider_grp');
    if (pill && (!grp || grp.style.display !== 'none')) {
      const mTxt = m2.toFixed(2).replace('.', ',');
      pill.innerHTML = subDil(`V₂ = ${v2.toFixed(0)} mL  ⇒  M₂ = ${mTxt} mol/L  •  nsto = 0,20 mol (cte)`);
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS.dilucion = updateDilucion;
  const sldD = document.getElementById('sld_dil_vste');
  if (sldD) {
    sldD.addEventListener('input', updateDilucion);
    updateDilucion();
  }
})();
"""


CONTROLLERS_JS: dict[str, str] = {
    "solubilidad": _CTRL_SOLUBILIDAD_JS,
    "dilucion": _CTRL_DILUCION_JS,
}
