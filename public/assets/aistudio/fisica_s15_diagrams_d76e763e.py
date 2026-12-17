#!/usr/bin/env python3
"""
fisica_s15_diagrams.py — Generador determinista de simulaciones SVG 2D y controladores
para Física Semana 15 (Capacidad Eléctrica, Condensadores y Energía).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

from typing import Any

from .svg_components import (
    SvgCanvas,
    WorldTransform,
    svg_math_tspans,
)


def render_sim_placas_paralelas() -> str:
    cv = SvgCanvas(
        "sim_placas_paralelas",
        aria_label="Capacitor de placas paralelas con separación y dieléctrico variables, y cancelación exterior de campo",
        formula_pill="C = κ ε_0 A / d  •  ΔV = 12 V cte (conectado)",
        formula_id="lblPlacasFormula",
    )

    # Modo 1 & 2: Capacitor de placas paralelas (ΔV cte vs Q cte) controlado por sliders sld_d y sld_k
    ly_s = cv.add_layer("pp_sim_grp", visible=True)
    ly_s.raw(
        '<text id="ppModeTitle" class="svg-lbl" x="220" y="26" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.4" font-weight="800">'
        'Batería conectada (ΔV = 12 V constante)</text>'
    )

    # Circuito izquierdo (x=48) conectado a placas centradas en x=174 (108..240)
    # Cable superior: de (174, yTop) sube a y=46, va a x=48 pasando por interruptor en x=72..98
    ly_s.raw('<path id="ppWireTopA" class="axis-line" d="M 174 102 L 174 46 L 98 46" fill="none" stroke="var(--c-curve-1)" stroke-width="2.0"/>')
    ly_s.raw('<path class="axis-line" d="M 72 46 L 48 46 L 48 138" fill="none" stroke="var(--c-curve-1)" stroke-width="2.0"/>')
    # Interruptor cerrado vs abierto
    ly_s.raw('<line id="ppSwitchClosed" class="axis-line" x1="72" y1="46" x2="98" y2="46" stroke="var(--c-curve-2)" stroke-width="2.4"/>')
    ly_s.raw('<g id="ppSwitchOpen" style="display:none;"><line class="axis-line" x1="72" y1="46" x2="95" y2="33" stroke="var(--c-proc)" stroke-width="2.3"/><text class="svg-lbl" x="85" y="61" text-anchor="middle" fill="var(--c-proc)" font-size="7.6" font-weight="800">Abierto</text></g>')

    # Fuente en x=48, y=138..154
    ly_s.line(36, 138, 60, 138, stroke="var(--c-curve-1)", width=2.6, cls="axis-line", obstacle=False)
    ly_s.line(42, 152, 54, 152, stroke="var(--c-curve-3)", width=2.8, cls="axis-line", obstacle=False)
    ly_s.label(31, 133, "+", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly_s.label(31, 161, "−", color="var(--c-curve-3)", font_size=9.5, weight="800", auto_place=False)
    ly_s.label(27, 148, "ΔV", color="var(--text-sub)", font_size=8.3, weight="700", anchor="end", auto_place=False)

    # Cable inferior: de (48, 152) a y=250, x=174, sube a placa inferior
    ly_s.raw('<path id="ppWireBot" class="axis-line" d="M 48 152 L 48 250 L 174 250 L 174 198" fill="none" stroke="var(--c-curve-3)" stroke-width="2.0"/>')

    # Dieléctrico entre placas (inicial: d=2.0 -> hg=40, yTop=108, yBot=188)
    ly_s.raw(
        '<rect id="ppDielectric" x="110" y="108" width="128" height="80" rx="2" '
        'fill="var(--fill-purple)" stroke="var(--c-curve-4)" stroke-width="1.4" stroke-dasharray="3,2" opacity="0"/>'
    )

    # Flechas de campo uniforme entre placas (4 flechas en x=130, 158, 188, 216)
    for idx, fx in enumerate((130, 158, 188, 216), 1):
        ly_s.raw(f'<line id="ppELine{idx}" class="arrow-line" x1="{fx}" y1="112" x2="{fx}" y2="177" stroke="var(--c-proc)" stroke-width="2.1"/>')
        ly_s.raw(f'<polygon id="ppEHead{idx}" points="{fx},184 {fx-3.5},177 {fx+3.5},177" fill="var(--c-proc)"/>')

    # Placas paralelas
    ly_s.raw('<rect id="ppTopPlate" x="108" y="98" width="132" height="10" rx="2" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.8"/>')
    ly_s.raw('<rect id="ppBotPlate" x="108" y="188" width="132" height="10" rx="2" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.8"/>')

    # Etiquetas de carga en las placas (desplazadas del cable central x=174)
    ly_s.raw('<text id="ppQPosLbl" class="svg-lbl" x="136" y="88" text-anchor="middle" fill="var(--c-curve-1)" font-size="8.4" font-weight="800">+Q = +24,0 pC</text>')
    ly_s.raw('<text id="ppQNegLbl" class="svg-lbl" x="136" y="213" text-anchor="middle" fill="var(--c-curve-3)" font-size="8.4" font-weight="800">−Q = −24,0 pC</text>')

    # Cota dinámica de separación d en x=254
    ly_s.raw('<line id="ppCotaL1" class="guide-line" x1="242" y1="108" x2="258" y2="108" stroke="var(--guide)" stroke-width="1.1" stroke-dasharray="3,2"/>')
    ly_s.raw('<line id="ppCotaL2" class="guide-line" x1="242" y1="188" x2="258" y2="188" stroke="var(--guide)" stroke-width="1.1" stroke-dasharray="3,2"/>')
    ly_s.raw('<line id="ppCotaBar" class="cota-line" x1="254" y1="108" x2="254" y2="188" stroke="var(--c-proc)" stroke-width="1.5"/>')
    ly_s.raw('<text id="ppCotaLbl" class="svg-lbl" x="260" y="151" text-anchor="start" fill="var(--c-proc)" font-size="8.4" font-weight="800">d</text>')

    # Punto interactivo central sobre el campo uniforme
    ly_s.interactive_pt(
        174,
        148,
        "Campo uniforme entre placas: |E| = ΔV / d = Q / (κ ε₀ A); energía almacenada en este volumen",
        color="var(--c-proc)",
        pt_id="ppPtField",
        allow_float=True,
    )

    # Panel derecho de telemetría (width=136, height=204 > 120)
    ly_s.raw(
        '<rect x="292" y="46" width="136" height="204" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_s.label(360, 64, "Lectura (A = cte)", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_s.line(304, 72, 416, 72, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_s.raw('<text id="ppValK" class="svg-lbl" x="360" y="90" text-anchor="middle" fill="var(--c-curve-4)" font-size="8.4" font-weight="800">κ = 1,0 (vacío)</text>')
    ly_s.raw('<text id="ppValC" class="svg-lbl" x="360" y="112" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.7" font-weight="800">C = 2,00 pF</text>')
    ly_s.raw('<text id="ppValQ" class="svg-lbl" x="360" y="134" text-anchor="middle" fill="var(--c-curve-1)" font-size="8.5" font-weight="800">Q = 24,0 pC</text>')
    ly_s.raw('<text id="ppValV" class="svg-lbl" x="360" y="156" text-anchor="middle" fill="var(--text-main)" font-size="8.5" font-weight="800">ΔV = 12,0 V</text>')
    ly_s.raw('<text id="ppValE" class="svg-lbl" x="360" y="178" text-anchor="middle" fill="var(--c-proc)" font-size="8.5" font-weight="800">|E| = 6,0 kV/m</text>')
    ly_s.raw('<text id="ppValU" class="svg-lbl" x="360" y="200" text-anchor="middle" fill="var(--c-curve-3)" font-size="8.5" font-weight="800">U = 144 pJ</text>')
    ly_s.line(304, 212, 416, 212, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_s.raw('<text id="ppRegimeNote" class="svg-lbl" x="360" y="232" text-anchor="middle" fill="var(--text-sub)" font-size="7.9" font-weight="700">ΔV fijo • Q y C varían</text>')

    # Modo 3: Deducción Diap. 5 — Cancelación exterior y suma interior de E1 y E2
    ly_c = cv.add_layer("pp_campos_grp", visible=False)
    ly_c.label(220, 26, "Superposición de campos de dos placas paralelas (Diap. 5)", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)

    # Placa superior (+Q) y placa inferior (-Q)
    ly_c.raw('<rect x="86" y="106" width="168" height="12" rx="2" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.8"/>')
    ly_c.raw('<rect x="86" y="182" width="168" height="12" rx="2" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.8"/>')
    ly_c.label(264, 115, "+Q", color="var(--c-curve-1)", font_size=9.2, weight="800", anchor="start", auto_place=False)
    ly_c.label(264, 191, "−Q", color="var(--c-curve-3)", font_size=9.2, weight="800", anchor="start", auto_place=False)

    # Signos en caras
    for xs in (114, 170, 226):
        ly_c.label(xs, 102, "+", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
        ly_c.label(xs, 128, "+", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
        ly_c.label(xs, 178, "−", color="var(--c-curve-3)", font_size=10.0, weight="800", auto_place=False)
        ly_c.label(xs, 204, "−", color="var(--c-curve-3)", font_size=10.0, weight="800", auto_place=False)

    # Zona superior (y=46..92): E1 arriba (azul/c1) y E2 abajo (verde/c2) -> suma 0
    for fx in (122, 218):
        ly_c.arrow(fx - 7, 90, fx - 7, 46, color="var(--c-curve-1)", width=2.0, head=6.0)
        ly_c.arrow(fx + 7, 46, fx + 7, 90, color="var(--c-curve-2)", width=2.0, head=6.0)
    ly_c.label(170, 66, "E_1 ↑   E_2 ↓", color="var(--text-sub)", font_size=8.4, weight="800", auto_place=False)

    # Zona interior (y=132..170): E1 y E2 ambos hacia abajo -> se suman
    for fx in (122, 218):
        ly_c.arrow(fx - 7, 132, fx - 7, 170, color="var(--c-curve-1)", width=2.1, head=6.0)
        ly_c.arrow(fx + 7, 132, fx + 7, 170, color="var(--c-curve-2)", width=2.1, head=6.0)
    ly_c.label(170, 154, "E_1 ↓ + E_2 ↓", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)

    # Zona inferior (y=210..256): E1 abajo y E2 arriba -> suma 0
    for fx in (122, 218):
        ly_c.arrow(fx - 7, 210, fx - 7, 256, color="var(--c-curve-1)", width=2.0, head=6.0)
        ly_c.arrow(fx + 7, 256, fx + 7, 210, color="var(--c-curve-2)", width=2.0, head=6.0)
    ly_c.label(170, 236, "E_1 ↓   E_2 ↑", color="var(--text-sub)", font_size=8.4, weight="800", auto_place=False)

    # Cajas resumen a la derecha (x=294..424)
    ly_c.box_pill(360, 68, "E_1 + E_2 = 0 (fuera)", bg="var(--bg-header)", border="var(--border-soft)", text_color="var(--text-sub)", font_size=8.3, min_width=130, height=24)
    ly_c.box_pill(360, 150, "|E| = Q / (A ε_0)", bg="var(--fill-warn)", border="var(--c-proc)", text_color="var(--c-proc)", font_size=8.8, min_width=130, height=26)
    ly_c.box_pill(360, 234, "E_1 + E_2 = 0 (fuera)", bg="var(--bg-header)", border="var(--border-soft)", text_color="var(--text-sub)", font_size=8.3, min_width=130, height=24)

    ly_c.interactive_pt(170, 82, "Fuera (arriba): |E₁| = |E₂| = Q/(2Aε₀) en sentidos opuestos ⇒ campo resultante nulo", color="var(--text-sub)", allow_float=True)
    ly_c.interactive_pt(170, 138, "Entre placas: E₁ y E₂ apuntan hacia la placa −Q ⇒ |E| = 2·Q/(2Aε₀) = Q/(Aε₀) uniforme", color="var(--c-proc)", allow_float=True)
    ly_c.interactive_pt(170, 218, "Fuera (abajo): E₁ saliente (↓) y E₂ entrante (↑) se cancelan exactamente", color="var(--text-sub)", allow_float=True)

    return cv.render()


def render_sim_energia_densidad() -> str:
    cv = SvgCanvas(
        "sim_energia_densidad",
        aria_label="Gráfica ΔV versus carga q para energía almacenada U y densidad de energía en el campo eléctrico",
        formula_pill="U = ½ Q ΔV = ½ C (ΔV)^2 = ½ Q^2 / C  •  U = 36,0 μJ",
        formula_id="lblEnergiaFormula",
    )

    # Modo 1: Gráfica ΔV vs q (Diap. 8-9)
    ly_g = cv.add_layer("en_graph_grp", visible=True)
    ly_g.raw(
        '<text id="enReadout" class="svg-lbl" x="220" y="24" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.0" font-weight="800">'
        'C = 2 μF  •  ΔV = 6 V  ⇒  Q = 12 μC  •  U = 36,0 μJ</text>'
    )

    wt = WorldTransform(xmin=0.0, xmax=65.0, ymin=0.0, ymax=12.0, px0=62.0, py0=44.0, px1=404.0, py1=236.0)
    ly_g.axes(
        wt,
        x_label="q (μC)",
        y_label="ΔV (V)",
        x_ticks=[(15, "15"), (30, "30"), (45, "45"), (60, "60")],
        y_ticks=[(3, "3"), (6, "6"), (9, "9"), (12, "12")],
    )

    # Estado por defecto: C = 2 uF, dV = 6 V -> Q = 12 uC
    x0, y0 = wt.to_px(0.0, 0.0)
    xq, yv = wt.to_px(12.0, 6.0)

    ly_g.raw(f'<polygon id="enTriFill" points="{x0:.2f},{y0:.2f} {xq:.2f},{y0:.2f} {xq:.2f},{yv:.2f}" fill="var(--fill-warn)" stroke="none"/>')
    ly_g.raw(f'<line id="enGuideV" class="guide-line" x1="{xq:.2f}" y1="{yv:.2f}" x2="{xq:.2f}" y2="{y0:.2f}" stroke="var(--c-curve-3)" stroke-width="1.3" stroke-dasharray="3,3"/>')
    ly_g.raw(f'<line id="enGuideH" class="guide-line" x1="{x0:.2f}" y1="{yv:.2f}" x2="{xq:.2f}" y2="{yv:.2f}" stroke="var(--c-curve-3)" stroke-width="1.3" stroke-dasharray="3,3"/>')
    ly_g.raw(f'<line id="enSlopeLine" class="curve-line" x1="{x0:.2f}" y1="{y0:.2f}" x2="{xq:.2f}" y2="{yv:.2f}" stroke="var(--c-proc)" stroke-width="2.6"/>')

    ly_g.raw('<text id="enSlopeLbl" class="svg-lbl" x="288" y="64" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.5" font-weight="800">Pendiente = 1/C = 0,50 V/μC</text>')
    a_lbl_inner = svg_math_tspans("W_Fuente = Área = 36,0 μJ", base_size=8.8)
    ly_g.raw(f'<text id="enAreaLbl" class="svg-lbl" x="288" y="84" text-anchor="middle" fill="var(--c-proc)" font-size="8.8" font-weight="800">{a_lbl_inner}</text>')

    ly_g.interactive_pt(
        xq,
        yv,
        "Equilibrio electrostático: ΔV_placas = ΔV_fuente; trabajo acumulado = área del triángulo = ½ Q ΔV",
        color="var(--c-proc)",
        pt_id="enPtQ",
        allow_float=True,
    )

    # Modo 2: Densidad de energía eléctrica u (Diap. 10-11)
    ly_d = cv.add_layer("en_dens_grp", visible=False)
    ly_d.label(220, 26, "Densidad de energía eléctrica u en el campo entre placas (Diap. 10–11)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)

    # Capacitor con volumen sombreado a la izquierda (x=36..178)
    ly_d.raw('<rect x="44" y="84" width="128" height="122" fill="var(--fill-warn)" stroke="var(--c-proc)" stroke-width="1.2" stroke-dasharray="4,3"/>')
    ly_d.raw('<rect x="42" y="72" width="132" height="12" rx="2" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.8"/>')
    ly_d.raw('<rect x="42" y="206" width="132" height="12" rx="2" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.8"/>')
    ly_d.label(108, 60, "+Q  (área A)", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly_d.label(108, 234, "−Q  (área A)", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)

    for fx in (68, 108, 148):
        ly_d.arrow(fx, 94, fx, 196, color="var(--c-proc)", width=2.2, head=6.5)
    ly_d.label(24, 148, "E", color="var(--c-proc)", font_size=10.5, weight="800", auto_place=False, vec_arrow=True)
    ly_d.cota(182, 84, 182, 206, offset_px=12, label="d", color="var(--text-sub)")
    ly_d.interactive_pt(128, 146, "Volumen confinado Vol = A·d donde reside toda la energía eléctrica U", color="var(--c-proc)", allow_float=True)

    # Panel derecho con deducción paso a paso (x=214..424, width=210, height=204)
    ly_d.raw('<rect x="214" y="46" width="210" height="204" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_d.label(319, 68, "Deducción paso a paso (Diap. 11)", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_d.label(319, 94, "u = U / Volumen = [½ C (ΔV)^2] / (Ad)", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_d.label(319, 120, "Sustituye:  C = ε_0 A/d   y   ΔV = |E| d", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)
    ly_d.label(319, 146, "u = [½ (ε_0 A/d)(|E|d)^2] / (Ad)", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly_d.label(319, 170, "Se cancela (Ad) en numerador y denom.", color="var(--c-curve-2)", font_size=7.9, weight="700", auto_place=False)
    ly_d.box_pill(319, 212, "u = ½ ε_0 |E|^2   (SI: J/m^3)", bg="var(--fill-warn)", border="var(--c-proc)", text_color="var(--c-proc)", font_size=9.1, min_width=184, height=28)

    return cv.render()


def render_sim_asociacion_capacitores() -> str:
    cv = SvgCanvas(
        "sim_asociacion_cap",
        aria_label="Asociación de capacitores en serie y paralelo, capacitancia equivalente e inducción de carga igual en serie",
        formula_pill="Serie: 1/C_eq = 1/C_1 + 1/C_2 = 1/2,00 μF^-1  •  Q = 24,0 μC",
        formula_id="lblAsocFormula",
    )

    # Modo 1: Serie (Diap. 14)
    ly_s = cv.add_layer("asoc_serie_grp", visible=True)
    ly_s.raw(
        '<text id="asSerieTitle" class="svg-lbl" x="220" y="24" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.2" font-weight="800">'
        'Conexión en Serie (ΔV = 12 V): igual carga Q en ambos</text>'
    )

    # Circuito rectangular: x=80..360, rama superior y=74, inferior y=162
    ly_s.line(80, 74, 144, 74, stroke="var(--c-curve-3)", width=2.1, cls="axis-line", obstacle=False)
    # Capacitor C2 en x=144..156
    ly_s.line(144, 56, 144, 92, stroke="var(--c-curve-3)", width=2.8, cls="axis-line", obstacle=False)
    ly_s.line(156, 56, 156, 92, stroke="var(--c-curve-2)", width=2.8, cls="axis-line", obstacle=False)
    # Rama intermedia D: x=156..284
    ly_s.line(156, 74, 284, 74, stroke="var(--c-curve-2)", width=2.1, cls="axis-line", obstacle=False)
    # Capacitor C1 en x=284..296
    ly_s.line(284, 56, 284, 92, stroke="var(--c-curve-2)", width=2.8, cls="axis-line", obstacle=False)
    ly_s.line(296, 56, 296, 92, stroke="var(--c-curve-1)", width=2.8, cls="axis-line", obstacle=False)
    ly_s.line(296, 74, 360, 74, stroke="var(--c-curve-1)", width=2.1, cls="axis-line", obstacle=False)

    # Bajantes y fuente abajo (y=162)
    ly_s.line(80, 74, 80, 162, stroke="var(--c-curve-3)", width=2.1, cls="axis-line", obstacle=False)
    ly_s.line(360, 74, 360, 162, stroke="var(--c-curve-1)", width=2.1, cls="axis-line", obstacle=False)
    ly_s.line(80, 162, 212, 162, stroke="var(--c-curve-3)", width=2.1, cls="axis-line", obstacle=False)
    ly_s.line(228, 162, 360, 162, stroke="var(--c-curve-1)", width=2.1, cls="axis-line", obstacle=False)
    # Fuente: placa corta - en x=212, larga + en x=228
    ly_s.line(212, 152, 212, 172, stroke="var(--c-curve-3)", width=2.8, cls="axis-line", obstacle=False)
    ly_s.line(228, 144, 228, 180, stroke="var(--c-curve-1)", width=2.8, cls="axis-line", obstacle=False)

    ly_s.label(66, 78, "A (−)", color="var(--c-curve-3)", font_size=8.6, weight="800", anchor="end", auto_place=False)
    ly_s.label(374, 78, "B (+)", color="var(--c-curve-1)", font_size=8.6, weight="800", anchor="start", auto_place=False)
    ly_s.label(220, 62, "Nodo D (aislado)", color="var(--c-curve-2)", font_size=8.0, weight="800", auto_place=False)
    ly_s.label(220, 134, "Fuente ΔV = 12 V", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)

    ly_s.raw('<text id="asSerieC2Lbl" class="svg-lbl" x="150" y="109" text-anchor="middle" fill="var(--text-main)" font-size="8.6" font-weight="800">C₂ = 3 μF</text>')
    ly_s.raw('<text id="asSerieC1Lbl" class="svg-lbl" x="290" y="109" text-anchor="middle" fill="var(--text-main)" font-size="8.6" font-weight="800">C₁ = 6 μF</text>')
    ly_s.raw('<text id="asSerieQ2Lbl" class="svg-lbl" x="150" y="47" text-anchor="middle" fill="var(--c-proc)" font-size="8.0" font-weight="800">−Q | +Q</text>')
    ly_s.raw('<text id="asSerieQ1Lbl" class="svg-lbl" x="290" y="47" text-anchor="middle" fill="var(--c-proc)" font-size="8.0" font-weight="800">−Q | +Q</text>')

    ly_s.interactive_pt(220, 74, "Conductor central D aislado: su carga neta (+Q − Q = 0) obliga a que ambos capacitores tengan igual |Q|", color="var(--c-curve-2)", allow_float=True)

    # Caja inferior de cálculos en vivo (x=22..418, y=188..270)
    ly_s.raw('<rect x="22" y="188" width="396" height="82" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    s_ceq_inner = svg_math_tspans("C_eq = 2,00 μF  (< C_1 y < C_2)  •  Q = 24,0 μC", base_size=8.8)
    s_u_inner = svg_math_tspans("U_sist = U_1 + U_2 = 48,0 + 96,0 = 144,0 μJ", base_size=8.4)
    ly_s.raw(f'<text id="asSerieCeq" class="svg-lbl" x="220" y="209" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.8" font-weight="800">{s_ceq_inner}</text>')
    ly_s.raw('<text id="asSerieSplit" class="svg-lbl" x="220" y="231" text-anchor="middle" fill="var(--text-main)" font-size="8.4" font-weight="700">ΔV₁ = 4,00 V  +  ΔV₂ = 8,00 V  =  12,0 V</text>')
    ly_s.raw(f'<text id="asSerieU" class="svg-lbl" x="220" y="254" text-anchor="middle" fill="var(--c-proc)" font-size="8.4" font-weight="800">{s_u_inner}</text>')

    # Modo 2: Paralelo (Diap. 15)
    ly_p = cv.add_layer("asoc_par_grp", visible=False)
    ly_p.raw(
        '<text id="asParTitle" class="svg-lbl" x="220" y="24" text-anchor="middle" '
        'fill="var(--text-main)" font-size="9.2" font-weight="800">'
        'Conexión en Paralelo (ΔV = 12 V): igual potencial ΔV en ambos</text>'
    )

    # Buses verticales A (x=96) y B (x=344) desde y=54 hasta y=166
    ly_p.line(96, 54, 96, 166, stroke="var(--c-curve-3)", width=2.1, cls="axis-line", obstacle=False)
    ly_p.line(344, 54, 344, 166, stroke="var(--c-curve-1)", width=2.1, cls="axis-line", obstacle=False)
    # Rama superior C2 (y=54)
    ly_p.line(96, 54, 214, 54, stroke="var(--c-curve-3)", width=2.0, cls="axis-line", obstacle=False)
    ly_p.line(226, 54, 344, 54, stroke="var(--c-curve-1)", width=2.0, cls="axis-line", obstacle=False)
    ly_p.line(214, 40, 214, 68, stroke="var(--c-curve-3)", width=2.8, cls="axis-line", obstacle=False)
    ly_p.line(226, 40, 226, 68, stroke="var(--c-curve-1)", width=2.8, cls="axis-line", obstacle=False)
    # Rama media C1 (y=102)
    ly_p.line(96, 102, 214, 102, stroke="var(--c-curve-3)", width=2.0, cls="axis-line", obstacle=False)
    ly_p.line(226, 102, 344, 102, stroke="var(--c-curve-1)", width=2.0, cls="axis-line", obstacle=False)
    ly_p.line(214, 88, 214, 116, stroke="var(--c-curve-3)", width=2.8, cls="axis-line", obstacle=False)
    ly_p.line(226, 88, 226, 116, stroke="var(--c-curve-1)", width=2.8, cls="axis-line", obstacle=False)
    # Rama inferior Fuente (y=166)
    ly_p.line(96, 166, 214, 166, stroke="var(--c-curve-3)", width=2.0, cls="axis-line", obstacle=False)
    ly_p.line(226, 166, 344, 166, stroke="var(--c-curve-1)", width=2.0, cls="axis-line", obstacle=False)
    ly_p.line(214, 158, 214, 174, stroke="var(--c-curve-3)", width=2.8, cls="axis-line", obstacle=False)
    ly_p.line(226, 150, 226, 182, stroke="var(--c-curve-1)", width=2.8, cls="axis-line", obstacle=False)

    ly_p.label(82, 110, "A (−)", color="var(--c-curve-3)", font_size=8.6, weight="800", anchor="end", auto_place=False)
    ly_p.label(358, 110, "B (+)", color="var(--c-curve-1)", font_size=8.6, weight="800", anchor="start", auto_place=False)
    ly_p.label(220, 145, "Fuente ΔV = 12 V", color="var(--text-sub)", font_size=7.9, weight="700", auto_place=False)

    ly_p.raw('<text id="asParC2Lbl" class="svg-lbl" x="220" y="79" text-anchor="middle" fill="var(--text-main)" font-size="8.4" font-weight="800">C₂ = 3 μF</text>')
    ly_p.raw('<text id="asParC1Lbl" class="svg-lbl" x="220" y="128" text-anchor="middle" fill="var(--text-main)" font-size="8.4" font-weight="800">C₁ = 6 μF</text>')
    ly_p.raw('<text id="asParQ2Lbl" class="svg-lbl" x="276" y="45" text-anchor="start" fill="var(--c-proc)" font-size="8.0" font-weight="800">+Q₂ = 36 μC</text>')
    ly_p.raw('<text id="asParQ1Lbl" class="svg-lbl" x="276" y="94" text-anchor="start" fill="var(--c-proc)" font-size="8.0" font-weight="800">+Q₁ = 72 μC</text>')

    ly_p.interactive_pt(344, 102, "Todos los capacitores comparten los bornes A y B ⇒ misma diferencia de potencial ΔV = V_B − V_A", color="var(--c-curve-1)", allow_float=True)

    ly_p.raw('<rect x="22" y="188" width="396" height="82" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    p_ceq_inner = svg_math_tspans("C_eq = C_1 + C_2 = 9,00 μF  (> C_1 y > C_2)", base_size=8.8)
    p_split_inner = svg_math_tspans("Q_1 = 72,0 μC  +  Q_2 = 36,0 μC  ⇒  Q_total = 108,0 μC", base_size=8.4)
    p_u_inner = svg_math_tspans("U_sist = U_1 + U_2 = 432,0 + 216,0 = 648,0 μJ", base_size=8.4)
    ly_p.raw(f'<text id="asParCeq" class="svg-lbl" x="220" y="209" text-anchor="middle" fill="var(--c-curve-2)" font-size="8.8" font-weight="800">{p_ceq_inner}</text>')
    ly_p.raw(f'<text id="asParSplit" class="svg-lbl" x="220" y="231" text-anchor="middle" fill="var(--text-main)" font-size="8.4" font-weight="700">{p_split_inner}</text>')
    ly_p.raw(f'<text id="asParU" class="svg-lbl" x="220" y="254" text-anchor="middle" fill="var(--c-proc)" font-size="8.4" font-weight="800">{p_u_inner}</text>')

    # Modo 3: Demostración física de Q = q en serie (Diap. 12)
    ly_i = cv.add_layer("asoc_ind_grp", visible=False)
    ly_i.label(220, 26, "Equilibrio electrostático en cascada: por qué Q = q (Diap. 12)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    # 4 placas apiladas a la izquierda (x=54..186)
    ly_i.raw('<rect x="54" y="54" width="132" height="11" rx="2" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.8"/>')
    ly_i.raw('<rect x="54" y="108" width="132" height="11" rx="2" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.8"/>')
    ly_i.raw('<rect x="54" y="156" width="132" height="11" rx="2" fill="var(--fill-ok)" stroke="var(--c-curve-2)" stroke-width="1.8"/>')
    ly_i.raw('<rect x="54" y="210" width="132" height="11" rx="2" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.8"/>')

    # Cable central que une placas interiores verdes
    ly_i.line(120, 119, 120, 156, stroke="var(--c-curve-2)", width=2.4, cls="axis-line", obstacle=False)
    # Cables hacia fuente derecha (x=280)
    ly_i.raw('<path class="axis-line" d="M 120 54 L 120 40 L 280 40 L 280 124" fill="none" stroke="var(--c-curve-1)" stroke-width="2.0"/>')
    ly_i.raw('<path class="axis-line" d="M 120 221 L 120 238 L 280 238 L 280 144" fill="none" stroke="var(--c-curve-3)" stroke-width="2.0"/>')
    ly_i.line(266, 124, 294, 124, stroke="var(--c-curve-1)", width=2.8, cls="axis-line", obstacle=False)
    ly_i.line(272, 144, 288, 144, stroke="var(--c-curve-3)", width=2.8, cls="axis-line", obstacle=False)

    # Flechas de campo entre placas
    ly_i.arrow(78, 69, 78, 104, color="var(--c-proc)", width=2.1, head=6.0)
    ly_i.arrow(78, 171, 78, 206, color="var(--c-proc)", width=2.1, head=6.0)
    ly_i.label(62, 89, "E", color="var(--c-proc)", font_size=9.5, weight="800", auto_place=False, vec_arrow=True)
    ly_i.label(62, 191, "E", color="var(--c-proc)", font_size=9.5, weight="800", auto_place=False, vec_arrow=True)

    ly_i.label(196, 63, "+Q", color="var(--c-curve-1)", font_size=9.2, weight="800", anchor="start", auto_place=False)
    ly_i.label(196, 117, "−q", color="var(--c-curve-2)", font_size=9.2, weight="800", anchor="start", auto_place=False)
    ly_i.label(196, 165, "+q", color="var(--c-curve-2)", font_size=9.2, weight="800", anchor="start", auto_place=False)
    ly_i.label(196, 219, "−Q", color="var(--c-curve-3)", font_size=9.2, weight="800", anchor="start", auto_place=False)

    # Caja explicativa derecha
    ly_i.raw('<rect x="304" y="64" width="122" height="154" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_i.label(365, 86, "Conductor central", color="var(--c-curve-2)", font_size=8.4, weight="800", auto_place=False)
    ly_i.label(365, 104, "aislado (∑q = 0):", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)
    ly_i.label(365, 128, "Para E_exterior = 0", color="var(--text-main)", font_size=8.3, weight="800", auto_place=False)
    ly_i.label(365, 146, "fuera de las placas:", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)
    ly_i.box_pill(365, 184, "Q = q", bg="var(--fill-ok)", border="var(--c-curve-2)", text_color="var(--c-curve-2)", font_size=10.5, min_width=92, height=28)

    ly_i.interactive_pt(120, 138, "Conductor central aislado: si las cargas inducidas −q y +q no cumplieran q = Q, habría campo eléctrico neto fuera del sistema", color="var(--c-curve-2)", allow_float=True)

    return cv.render()


PLACAS_PARALELAS_JS = r"""
(() => {
  function fmt(num, dec = 2) {
    return num.toFixed(dec).replace('.', ',');
  }
  function updatePlacasParalelas() {
    const dEl = document.getElementById('sld_d');
    const kEl = document.getElementById('sld_k');
    if (!dEl || !kEl || !window.SvgPlot2D) return;

    const d = parseFloat(dEl.value);
    const k = parseFloat(kEl.value);
    const dLbl = document.getElementById('sld_d_val');
    const kLbl = document.getElementById('sld_k_val');
    if (dLbl) dLbl.textContent = `${fmt(d, 1)} mm`;
    if (kLbl) kLbl.textContent = fmt(k, 1);

    const cardEl = document.getElementById('card_placas_paralelas');
    const activeChip = cardEl ? cardEl.querySelector('.chip.active') : null;
    const chipIdx = activeChip ? parseInt(activeChip.getAttribute('data-chip-idx') || '0', 10) : 0;
    const isIsolated = chipIdx === 1;

    // Referencia base (d0 = 2.0 mm, k0 = 1.0): C0 = 2.00 pF, V0 = 12.0 V => Q0 = 24.0 pC
    const C0 = 2.0;
    const V0 = 12.0;
    const Q0 = C0 * V0;
    const d0 = 2.0;

    const C = C0 * k * (d0 / d);
    const V = isIsolated ? (Q0 / C) : V0;
    const Q = isIsolated ? Q0 : (C * V0);
    // d en mm -> E en kV/m = V / d_mm
    const E_kVm = V / d;
    const U_pJ = 0.5 * C * V * V;

    // Geometría vertical centrada en y=148
    const hg = 18 + d * 11.0; // 29..51 px mitad
    const yTopBot = 148 - hg;
    const yTop = yTopBot - 10;
    const yBot = 148 + hg;

    const topPlate = document.getElementById('ppTopPlate');
    const botPlate = document.getElementById('ppBotPlate');
    const diel = document.getElementById('ppDielectric');
    const wireTop = document.getElementById('ppWireTopA');
    const wireBot = document.getElementById('ppWireBot');
    const swClosed = document.getElementById('ppSwitchClosed');
    const swOpen = document.getElementById('ppSwitchOpen');

    if (topPlate) topPlate.setAttribute('y', yTop.toFixed(1));
    if (botPlate) botPlate.setAttribute('y', yBot.toFixed(1));
    if (diel) {
      diel.setAttribute('y', yTopBot.toFixed(1));
      diel.setAttribute('height', (2 * hg).toFixed(1));
      diel.setAttribute('opacity', k > 1.01 ? (0.28 + 0.16 * (k - 1)).toFixed(2) : '0');
    }
    if (wireTop) wireTop.setAttribute('d', `M 174 ${yTop.toFixed(1)} L 174 46 L 98 46`);
    if (wireBot) wireBot.setAttribute('d', `M 48 152 L 48 250 L 174 250 L 174 ${(yBot + 10).toFixed(1)}`);
    if (swClosed) swClosed.style.display = isIsolated ? 'none' : 'inline';
    if (swOpen) swOpen.style.display = isIsolated ? 'inline' : 'none';

    const eStroke = Math.max(1.2, Math.min(3.4, 1.3 + E_kVm * 0.14));
    [130, 158, 188, 216].forEach((fx, i) => {
      const ln = document.getElementById(`ppELine${i + 1}`);
      const hd = document.getElementById(`ppEHead${i + 1}`);
      if (ln) ln.setAttribute('stroke-width', eStroke.toFixed(2));
      SvgPlot2D.updateArrow(ln, hd, fx, yTopBot + 5, fx, yBot - 5, 6.5);
    });

    const qPos = document.getElementById('ppQPosLbl');
    const qNeg = document.getElementById('ppQNegLbl');
    if (qPos) {
      qPos.setAttribute('y', (yTop - 7).toFixed(1));
      qPos.textContent = `+Q = +${fmt(Q, 1)} pC`;
    }
    if (qNeg) {
      qNeg.setAttribute('y', (yBot + 22).toFixed(1));
      qNeg.textContent = `−Q = −${fmt(Q, 1)} pC`;
    }

    const cL1 = document.getElementById('ppCotaL1');
    const cL2 = document.getElementById('ppCotaL2');
    const cBar = document.getElementById('ppCotaBar');
    const cLbl = document.getElementById('ppCotaLbl');
    if (cL1) { cL1.setAttribute('y1', yTopBot.toFixed(1)); cL1.setAttribute('y2', yTopBot.toFixed(1)); }
    if (cL2) { cL2.setAttribute('y1', yBot.toFixed(1)); cL2.setAttribute('y2', yBot.toFixed(1)); }
    if (cBar) { cBar.setAttribute('y1', yTopBot.toFixed(1)); cBar.setAttribute('y2', yBot.toFixed(1)); }
    if (cLbl) cLbl.textContent = `d=${fmt(d, 1)}`;

    const titleEl = document.getElementById('ppModeTitle');
    if (titleEl) {
      titleEl.textContent = isIsolated
        ? 'Capacitor aislado (Q = 24,0 pC constante)'
        : 'Batería conectada (ΔV = 12,0 V constante)';
    }
    const setTxt = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };
    setTxt('ppValK', k > 1.01 ? `κ = ${fmt(k, 1)} (dieléctrico)` : 'κ = 1,0 (vacío)');
    setTxt('ppValC', `C = ${fmt(C, 2)} pF`);
    setTxt('ppValQ', `Q = ${fmt(Q, 1)} pC`);
    setTxt('ppValV', `ΔV = ${fmt(V, 2)} V`);
    setTxt('ppValE', `|E| = ${fmt(E_kVm, 2)} kV/m`);
    setTxt('ppValU', `U = ${fmt(U_pJ, 1)} pJ`);
    setTxt('ppRegimeNote', isIsolated ? 'Q fijo • ΔV = Q/C varía' : 'ΔV fijo • Q = C·ΔV varía');

    const grp = document.getElementById('pp_sim_grp');
    const pill = document.getElementById('lblPlacasFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      const reg = isIsolated ? 'Q = 24,0 pC cte' : 'ΔV = 12,0 V cte';
      pill.innerHTML = `C = ${fmt(C, 2)} pF  •  ${reg}  •  |E| = ${fmt(E_kVm, 2)} kV/m  •  U = ${fmt(U_pJ, 1)} pJ`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['placas_paralelas'] = updatePlacasParalelas;
  ['sld_d', 'sld_k'].forEach((sid) => {
    const el = document.getElementById(sid);
    if (el) el.addEventListener('input', updatePlacasParalelas);
  });
  updatePlacasParalelas();
})();
"""


ENERGIA_DENSIDAD_JS = r"""
(() => {
  function fmt(num, dec = 1) {
    return num.toFixed(dec).replace('.', ',');
  }
  function updateEnergiaDensidad() {
    const cEl = document.getElementById('sld_cap');
    const vEl = document.getElementById('sld_volt');
    if (!cEl || !vEl || !window.SvgPlot2D) return;

    const C = parseFloat(cEl.value);
    const V = parseFloat(vEl.value);
    const cLbl = document.getElementById('sld_cap_val');
    const vLbl = document.getElementById('sld_volt_val');
    if (cLbl) cLbl.textContent = `${C.toFixed(0)} μF`;
    if (vLbl) vLbl.textContent = `${V.toFixed(0)} V`;

    const Q = C * V;
    const U = 0.5 * Q * V;
    const wt = SvgPlot2D.worldTransform(0.0, 65.0, 0.0, 12.0, 62.0, 44.0, 404.0, 236.0);
    const [x0, y0] = wt.toPx(0.0, 0.0);
    const [xq, yv] = wt.toPx(Q, V);

    const tri = document.getElementById('enTriFill');
    const gV = document.getElementById('enGuideV');
    const gH = document.getElementById('enGuideH');
    const sLn = document.getElementById('enSlopeLine');
    if (tri) tri.setAttribute('points', `${x0.toFixed(2)},${y0.toFixed(2)} ${xq.toFixed(2)},${y0.toFixed(2)} ${xq.toFixed(2)},${yv.toFixed(2)}`);
    if (gV) { gV.setAttribute('x1', xq.toFixed(2)); gV.setAttribute('y1', yv.toFixed(2)); gV.setAttribute('x2', xq.toFixed(2)); gV.setAttribute('y2', y0.toFixed(2)); }
    if (gH) { gH.setAttribute('x1', x0.toFixed(2)); gH.setAttribute('y1', yv.toFixed(2)); gH.setAttribute('x2', xq.toFixed(2)); gH.setAttribute('y2', yv.toFixed(2)); }
    if (sLn) { sLn.setAttribute('x1', x0.toFixed(2)); sLn.setAttribute('y1', y0.toFixed(2)); sLn.setAttribute('x2', xq.toFixed(2)); sLn.setAttribute('y2', yv.toFixed(2)); }
    SvgPlot2D.movePt(document.getElementById('enPtQ'), xq, yv);

    const rOut = document.getElementById('enReadout');
    const sLbl = document.getElementById('enSlopeLbl');
    const aLbl = document.getElementById('enAreaLbl');
    if (rOut) rOut.textContent = `C = ${C.toFixed(0)} μF  •  ΔV = ${V.toFixed(0)} V  ⇒  Q = ${Q.toFixed(0)} μC  •  U = ${fmt(U, 1)} μJ`;
    if (sLbl) sLbl.textContent = `Pendiente = 1/C = ${fmt(1.0 / C, 2)} V/μC`;
    if (aLbl) aLbl.innerHTML = `W<tspan dy="2.2" font-size="6.5">Fuente</tspan><tspan dy="-2.2">&#8203; = Área = ${fmt(U, 1)} μJ</tspan>`;

    const grp = document.getElementById('en_graph_grp');
    const pill = document.getElementById('lblEnergiaFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.innerHTML = `U = ½ Q ΔV = ½(${Q.toFixed(0)})(${V.toFixed(0)}) = ${fmt(U, 1)} μJ  •  ½C(ΔV)² = ½Q²/C`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['energia_densidad'] = updateEnergiaDensidad;
  ['sld_cap', 'sld_volt'].forEach((sid) => {
    const el = document.getElementById(sid);
    if (el) el.addEventListener('input', updateEnergiaDensidad);
  });
  updateEnergiaDensidad();
})();
"""


ASOCIACION_CAP_JS = r"""
(() => {
  function fmt(num, dec = 2) {
    return num.toFixed(dec).replace('.', ',');
  }
  function updateAsociacionCap() {
    const c1El = document.getElementById('sld_c1');
    const c2El = document.getElementById('sld_c2');
    if (!c1El || !c2El) return;

    const c1 = parseFloat(c1El.value);
    const c2 = parseFloat(c2El.value);
    const c1Lbl = document.getElementById('sld_c1_val');
    const c2Lbl = document.getElementById('sld_c2_val');
    if (c1Lbl) c1Lbl.textContent = `${c1.toFixed(0)} μF`;
    if (c2Lbl) c2Lbl.textContent = `${c2.toFixed(0)} μF`;

    const V = 12.0;

    // Serie
    const CeqS = (c1 * c2) / (c1 + c2);
    const Qs = CeqS * V;
    const V1s = Qs / c1;
    const V2s = Qs / c2;
    const U1s = 0.5 * Qs * Qs / c1;
    const U2s = 0.5 * Qs * Qs / c2;
    const UsistS = U1s + U2s;

    const setTxt = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };
    setTxt('asSerieC1Lbl', `C₁ = ${c1.toFixed(0)} μF`);
    setTxt('asSerieC2Lbl', `C₂ = ${c2.toFixed(0)} μF`);
    const sCeqEl = document.getElementById('asSerieCeq');
    if (sCeqEl) {
      sCeqEl.innerHTML = `C<tspan dy="2.2" font-size="6.5">eq</tspan><tspan dy="-2.2">&#8203; = ${fmt(CeqS, 2)} μF  (&lt; mín)  •  Q = ${fmt(Qs, 1)} μC</tspan>`;
    }
    setTxt('asSerieSplit', `ΔV₁ = ${fmt(V1s, 2)} V  +  ΔV₂ = ${fmt(V2s, 2)} V  =  12,0 V`);
    const sUEl = document.getElementById('asSerieU');
    if (sUEl) {
      sUEl.innerHTML = `U<tspan dy="2.2" font-size="6.5">sist</tspan><tspan dy="-2.2">&#8203; = U₁ + U₂ = ${fmt(U1s, 1)} + ${fmt(U2s, 1)} = ${fmt(UsistS, 1)} μJ</tspan>`;
    }

    // Paralelo
    const CeqP = c1 + c2;
    const Q1p = c1 * V;
    const Q2p = c2 * V;
    const Qp = Q1p + Q2p;
    const U1p = 0.5 * c1 * V * V;
    const U2p = 0.5 * c2 * V * V;
    const UsistP = U1p + U2p;

    setTxt('asParC1Lbl', `C₁ = ${c1.toFixed(0)} μF`);
    setTxt('asParC2Lbl', `C₂ = ${c2.toFixed(0)} μF`);
    setTxt('asParQ1Lbl', `+Q₁ = ${Q1p.toFixed(0)} μC`);
    setTxt('asParQ2Lbl', `+Q₂ = ${Q2p.toFixed(0)} μC`);
    const pCeqEl = document.getElementById('asParCeq');
    if (pCeqEl) {
      pCeqEl.innerHTML = `C<tspan dy="2.2" font-size="6.5">eq</tspan><tspan dy="-2.2">&#8203; = C₁ + C₂ = ${fmt(CeqP, 2)} μF  (&gt; máx)</tspan>`;
    }
    const pSplitEl = document.getElementById('asParSplit');
    if (pSplitEl) {
      pSplitEl.innerHTML = `Q₁ = ${fmt(Q1p, 1)} μC  +  Q₂ = ${fmt(Q2p, 1)} μC  ⇒  Q<tspan dy="2.2" font-size="6.5">total</tspan><tspan dy="-2.2">&#8203; = ${fmt(Qp, 1)} μC</tspan>`;
    }
    const pUEl = document.getElementById('asParU');
    if (pUEl) {
      pUEl.innerHTML = `U<tspan dy="2.2" font-size="6.5">sist</tspan><tspan dy="-2.2">&#8203; = U₁ + U₂ = ${fmt(U1p, 1)} + ${fmt(U2p, 1)} = ${fmt(UsistP, 1)} μJ</tspan>`;
    }

    const sGrp = document.getElementById('asoc_serie_grp');
    const pGrp = document.getElementById('asoc_par_grp');
    const pill = document.getElementById('lblAsocFormula');
    if (pill) {
      if (!sGrp || sGrp.style.display !== 'none') {
        pill.innerHTML = `Serie: C<tspan dy="2.2" font-size="6.5">eq</tspan><tspan dy="-2.2">&#8203; = ${fmt(CeqS, 2)} μF  •  Q = ${fmt(Qs, 1)} μC  •  U = ${fmt(UsistS, 1)} μJ</tspan>`;
      } else if (pGrp && pGrp.style.display !== 'none') {
        pill.innerHTML = `Paralelo: C<tspan dy="2.2" font-size="6.5">eq</tspan><tspan dy="-2.2">&#8203; = ${fmt(CeqP, 2)} μF  •  Q</tspan><tspan dy="2.2" font-size="6.5">tot</tspan><tspan dy="-2.2">&#8203; = ${fmt(Qp, 1)} μC  •  U = ${fmt(UsistP, 1)} μJ</tspan>`;
      }
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['asociacion_cap'] = updateAsociacionCap;
  ['sld_c1', 'sld_c2'].forEach((sid) => {
    const el = document.getElementById(sid);
    if (el) el.addEventListener('input', updateAsociacionCap);
  });
  updateAsociacionCap();
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_placas_paralelas": render_sim_placas_paralelas,
    "sim_energia_densidad": render_sim_energia_densidad,
    "sim_asociacion_cap": render_sim_asociacion_capacitores,
}

CONTROLLERS_JS: dict[str, str] = {
    "placas_paralelas": PLACAS_PARALELAS_JS,
    "energia_densidad": ENERGIA_DENSIDAD_JS,
    "asociacion_cap": ASOCIACION_CAP_JS,
}
