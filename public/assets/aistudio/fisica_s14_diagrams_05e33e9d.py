#!/usr/bin/env python3
"""
fisica_s14_diagrams.py — Generador determinista de figuras SVG embebidas y
simulaciones 2D interactivas para Física S14 (Electrostática y Potencial).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

import math
from typing import Any

from .svg_components import (
    SvgCanvas,
    SvgLayer,
    WorldTransform,
    integrate_field_line_2d,
)


def render_fig_cuantizacion() -> str:
    cv = SvgCanvas(
        "fig_cuantizacion",
        aria_label="Transferencia de electrones y conservación de la carga eléctrica",
        formula_pill="Q = N q_e (N entero)  •  ΣQ_final = ΣQ_inicial",
    )
    ly = cv.base_layer

    # Panel superior: cuerpo neutro pierde vs gana electrones
    ly.raw(
        '<rect x="16" y="14" width="408" height="122" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly.label(220, 30, "1. Electrización desde estado neutro (transferencia de e^-)", color="var(--c-curve-3)", font_size=9.4, weight="800", auto_place=False)

    ly.charge(78, 72, 0, label="Neutro", r=14, label_dy=24)
    ly.arrow(102, 72, 166, 72, color="var(--c-curve-1)", width=2.2)
    ly.label(134, 61, "pierde |N| e^-", color="var(--c-curve-1)", font_size=8.4, auto_place=False)
    ly.charge(192, 72, +1, label="+Q (N < 0)", r=14, label_dy=24)

    ly.line(225, 38, 225, 126, stroke="var(--border)", width=1.2, dashed=True, cls="guide-line", obstacle=True)

    ly.charge(262, 72, 0, label="Neutro", r=14, label_dy=24)
    ly.arrow(286, 72, 350, 72, color="var(--c-curve-3)", width=2.2)
    ly.label(318, 61, "gana N e^-", color="var(--c-curve-3)", font_size=8.4, auto_place=False)
    ly.charge(376, 72, -1, label="−Q (N > 0)", r=14, label_dy=24)

    # Panel inferior: sistema aislado A <-> B
    ly.raw(
        '<rect x="16" y="146" width="408" height="126" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly.label(220, 162, "2. Sistema aislado: A y B intercambian N electrones", color="var(--c-curve-2)", font_size=9.4, weight="800", auto_place=False)

    # Antes
    ly.label(96, 178, "Estado inicial", color="var(--text-sub)", font_size=8.5, auto_place=False)
    ly.circle(64, 206, 14, fill="var(--bg-card)", stroke="var(--axis)", width=1.6)
    ly.label(64, 210, "A", color="var(--text-main)", font_size=10.5, weight="800", auto_place=False)
    ly.label(64, 234, "Q_{A,i}", color="var(--text-sub)", font_size=8.8, auto_place=False)

    ly.circle(130, 206, 14, fill="var(--bg-card)", stroke="var(--axis)", width=1.6)
    ly.label(130, 210, "B", color="var(--text-main)", font_size=10.5, weight="800", auto_place=False)
    ly.label(130, 234, "Q_{B,i}", color="var(--text-sub)", font_size=8.8, auto_place=False)

    # Flecha transferencia
    ly.arrow(164, 206, 250, 206, color="var(--c-proc)", width=2.2)
    ly.label(207, 196, "N e^- de B → A", color="var(--c-proc)", font_size=8.5, weight="800", auto_place=False)
    ly.label(207, 256, "ΔQ_A = +N q_e   |   ΔQ_B = −N q_e", color="var(--text-main)", font_size=8.4, auto_place=False)

    # Después
    ly.label(334, 178, "Estado final", color="var(--text-sub)", font_size=8.5, auto_place=False)
    ly.circle(300, 206, 14, fill="var(--fill-info)", stroke="var(--c-curve-3)", width=1.8)
    ly.label(300, 210, "A", color="var(--c-curve-3)", font_size=10.5, weight="800", auto_place=False)
    ly.label(300, 234, "Q_{A,f}", color="var(--c-curve-3)", font_size=8.8, auto_place=False)

    ly.circle(368, 206, 14, fill="var(--fill-forbid)", stroke="var(--c-curve-1)", width=1.8)
    ly.label(368, 210, "B", color="var(--c-curve-1)", font_size=10.5, weight="800", auto_place=False)
    ly.label(368, 234, "Q_{B,f}", color="var(--c-curve-1)", font_size=8.8, auto_place=False)

    return cv.render()


def render_fig_induccion_tierra() -> str:
    cv = SvgCanvas(
        "fig_induccion_tierra",
        aria_label="Inducción electrostática con separación y conexión a Tierra",
        formula_pill="Solo acercar reordena; separar o conectar a Tierra carga netamente",
    )
    ly = cv.base_layer

    # Arriba: 3 etapas de inducción
    ly.raw('<rect x="14" y="12" width="412" height="148" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly.label(220, 28, "Electrización por inducción (sin contacto con la barra +)", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)

    # Paso 1: contacto neutro
    ly.label(66, 46, "1. En contacto", color="var(--text-sub)", font_size=8.2, auto_place=False)
    ly.raw('<rect x="34" y="54" width="32" height="44" rx="8" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.6"/>')
    ly.raw('<rect x="66" y="54" width="32" height="44" rx="8" fill="var(--bg-card)" stroke="var(--axis)" stroke-width="1.6"/>')
    ly.label(66, 113, "Neutros", color="var(--text-sub)", font_size=8.0, auto_place=False)

    # Paso 2: barra cerca
    ly.label(212, 46, "2. Barra + cerca", color="var(--c-proc)", font_size=8.2, auto_place=False)
    ly.raw('<rect x="150" y="52" width="16" height="48" rx="4" transform="rotate(14 158 76)" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.5"/>')
    ly.label(158, 70, "+", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly.label(156, 86, "+", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly.raw('<rect x="180" y="54" width="32" height="44" rx="8" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.6"/>')
    ly.raw('<rect x="212" y="54" width="32" height="44" rx="8" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.6"/>')
    ly.label(196, 80, "− −", color="var(--c-curve-3)", font_size=9.5, weight="800", auto_place=False)
    ly.label(228, 80, "+ +", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly.label(212, 113, "e^- pasan al izq.", color="var(--text-sub)", font_size=8.0, auto_place=False)

    # Paso 3: separados
    ly.label(354, 46, "3. Se separan antes", color="var(--c-curve-2)", font_size=8.2, auto_place=False)
    ly.raw('<rect x="314" y="54" width="32" height="44" rx="8" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="1.8"/>')
    ly.raw('<rect x="364" y="54" width="32" height="44" rx="8" fill="var(--fill-forbid)" stroke="var(--c-curve-1)" stroke-width="1.8"/>')
    ly.label(330, 80, "−", color="var(--c-curve-3)", font_size=12, weight="800", auto_place=False)
    ly.label(380, 80, "+", color="var(--c-curve-1)", font_size=12, weight="800", auto_place=False)
    ly.label(355, 113, "Q < 0   y   Q > 0", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)
    ly.label(220, 142, "Si se retira la barra antes de separar, vuelven a quedar neutros.", color="var(--c-curve-1)", font_size=8.2, weight="700", auto_place=False)

    # Abajo: Conexión a Tierra
    ly.raw('<rect x="14" y="168" width="412" height="106" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly.label(220, 185, "Conexión a Tierra (sin inductor próximo)", color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)
    ly.raw('<rect x="52" y="196" width="66" height="54" rx="10" fill="var(--bg-card)" stroke="var(--c-curve-3)" stroke-width="1.8"/>')
    ly.label(85, 227, "Cuerpo", color="var(--text-main)", font_size=9.2, weight="700", auto_place=False)
    ly.line(118, 220, 162, 220, stroke="var(--c-curve-1)", width=2.0, cls="arrow-line")
    ly.line(162, 220, 162, 244, stroke="var(--c-curve-1)", width=2.0, cls="arrow-line")
    # Símbolo de tierra (3 barras horizontales)
    ly.line(146, 244, 178, 244, stroke="var(--c-curve-1)", width=2.2, cls="arrow-line")
    ly.line(152, 251, 172, 251, stroke="var(--c-curve-1)", width=2.2, cls="arrow-line")
    ly.line(157, 258, 167, 258, stroke="var(--c-curve-1)", width=2.2, cls="arrow-line")
    ly.label(292, 214, "Tierra actúa como gran reserva:", color="var(--text-main)", font_size=8.9, weight="700", auto_place=False)
    ly.label(292, 232, "• Cuerpo (+) recibe e^- desde Tierra → neutro", color="var(--text-sub)", font_size=8.3, auto_place=False)
    ly.label(292, 249, "• Cuerpo (−) cede exceso de e^- a Tierra → neutro", color="var(--text-sub)", font_size=8.3, auto_place=False)

    return cv.render()


def render_fig_coulomb_accion_reaccion() -> str:
    cv = SvgCanvas(
        "fig_coulomb_ar",
        aria_label="Pares de acción y reacción en la Ley de Coulomb",
        formula_pill="|F_12| = |F_21| = K_E |Q_1||Q_2| / d^2   •   F_12 = −F_21",
    )
    ly = cv.base_layer

    cases = [
        (56, +1, +1, True, "Igual signo (+, +): Repulsión"),
        (140, -1, -1, True, "Igual signo (−, −): Repulsión"),
        (224, +1, -1, False, "Signos opuestos (+, −): Atracción"),
    ]
    for cy, s1, s2, repulse, tag in cases:
        ly.raw(f'<rect x="20" y="{cy - 34}" width="400" height="72" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.1"/>')
        ly.label(220, cy - 20, tag, color="var(--text-sub)", font_size=8.4, weight="700", auto_place=False)
        x1, x2 = 160.0, 280.0
        ly.line(x1, cy + 4, x2, cy + 4, stroke="var(--guide)", width=1.3, dashed=True, cls="guide-line", obstacle=False)
        ly.label(220, cy + 21, "d", color="var(--c-proc)", font_size=9.2, weight="800", auto_place=False)
        ly.charge(x1, cy + 4, s1, label="", r=12)
        ly.charge(x2, cy + 4, s2, label="", r=12)
        ly.label(x1, cy + 28, "Q_1", color="var(--text-main)", font_size=8.8, weight="800", auto_place=False)
        ly.label(x2, cy + 28, "Q_2", color="var(--text-main)", font_size=8.8, weight="800", auto_place=False)
        if repulse:
            ly.arrow(x1 - 15, cy + 4, x1 - 78, cy + 4, color="var(--c-curve-1)", width=2.5)
            ly.arrow(x2 + 15, cy + 4, x2 + 78, cy + 4, color="var(--c-curve-1)", width=2.5)
            ly.label(x1 - 48, cy - 7, "F_21", color="var(--c-curve-1)", font_size=9.0, weight="800", auto_place=False, vec_arrow=True)
            ly.label(x2 + 48, cy - 7, "F_12", color="var(--c-curve-1)", font_size=9.0, weight="800", auto_place=False, vec_arrow=True)
        else:
            ly.arrow(x1 + 15, cy + 4, x1 + 54, cy + 4, color="var(--c-curve-2)", width=2.5)
            ly.arrow(x2 - 15, cy + 4, x2 - 54, cy + 4, color="var(--c-curve-2)", width=2.5)
            ly.label(x1 + 32, cy - 7, "F_21", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False, vec_arrow=True)
            ly.label(x2 - 32, cy - 7, "F_12", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False, vec_arrow=True)

    return cv.render()


def render_sim_coulomb() -> str:
    cv = SvgCanvas(
        "svg_coulomb",
        aria_label="Simulación de Ley de Coulomb y superposición electrostática",
        formula_pill="|F_12| = K_E |Q_1||Q_2| / d^2  =  12,0 mN",
        formula_id="lblCoulombFormula",
    )

    # Capa interactiva con sliders (rep y att comparten geometría controlada por JS)
    ly_pair = cv.add_layer("coul_pair_grp", visible=True)
    ly_pair.line(24, 150, 416, 150, stroke="var(--grid)", width=1.2, dashed=True, cls="grid-line", obstacle=False)
    # Cota dinámica
    ly_pair.raw('<line id="coulCotaL1" class="guide-line" x1="140" y1="150" x2="140" y2="205" stroke="var(--guide)" stroke-width="1.1" stroke-dasharray="3,3"/>')
    ly_pair.raw('<line id="coulCotaL2" class="guide-line" x1="300" y1="150" x2="300" y2="205" stroke="var(--guide)" stroke-width="1.1" stroke-dasharray="3,3"/>')
    ly_pair.raw('<line id="coulCotaBar" class="cota-line" x1="140" y1="200" x2="300" y2="200" stroke="var(--c-proc)" stroke-width="1.5" stroke-dasharray="4,3"/>')
    ly_pair.raw('<text id="coulDistLbl" class="svg-lbl" x="220" y="218" text-anchor="middle" fill="var(--c-proc)" font-size="9.6" font-weight="800">d = 3,0 m</text>')

    # Flechas de fuerza dinámicas
    ly_pair.raw('<line id="coulF1Line" class="arrow-line" x1="140" y1="150" x2="62" y2="150" stroke="var(--c-curve-1)" stroke-width="2.6"/>')
    ly_pair.raw('<polygon id="coulF1Head" points="54,150 63,146 63,154" fill="var(--c-curve-1)"/>')
    ly_pair.raw('<line id="coulF2Line" class="arrow-line" x1="300" y1="150" x2="378" y2="150" stroke="var(--c-curve-1)" stroke-width="2.6"/>')
    ly_pair.raw('<polygon id="coulF2Head" points="386,150 377,146 377,154" fill="var(--c-curve-1)"/>')

    # Cargas dinámicas
    ly_pair.raw(
        '<g id="coulQ1Grp" class="pt" tabindex="0" data-title="Carga Q1 (ajusta con el slider)" data-allow-float="true">'
        '<circle class="pt-hit" cx="140" cy="150" r="18"/>'
        '<circle class="pt-ring" cx="140" cy="150" r="16" fill="none" stroke="var(--c-curve-1)" stroke-width="1.8"/>'
        '<circle id="coulQ1Circ" class="pt-dot" cx="140" cy="150" r="14" fill="var(--c-curve-1)"/>'
        '<text id="coulQ1Sign" class="svg-lbl" x="140" y="154" text-anchor="middle" fill="#ffffff" font-size="13" font-weight="800">+</text>'
        '</g>'
    )
    ly_pair.raw(
        '<g id="coulQ2Grp" class="pt" tabindex="0" data-title="Carga Q2 (ajusta con el slider)" data-allow-float="true">'
        '<circle class="pt-hit" cx="300" cy="150" r="18"/>'
        '<circle class="pt-ring" cx="300" cy="150" r="16" fill="none" stroke="var(--c-curve-1)" stroke-width="1.8"/>'
        '<circle id="coulQ2Circ" class="pt-dot" cx="300" cy="150" r="14" fill="var(--c-curve-1)"/>'
        '<text id="coulQ2Sign" class="svg-lbl" x="300" y="154" text-anchor="middle" fill="#ffffff" font-size="13" font-weight="800">+</text>'
        '</g>'
    )
    ly_pair.raw('<text id="coulQ1Lbl" class="svg-lbl" x="140" y="122" text-anchor="middle" fill="var(--c-curve-1)" font-size="9.6" font-weight="800">Q₁ = +4 μC</text>')
    ly_pair.raw('<text id="coulQ2Lbl" class="svg-lbl" x="300" y="122" text-anchor="middle" fill="var(--c-curve-1)" font-size="9.6" font-weight="800">Q₂ = +3 μC</text>')
    ly_pair.raw('<text id="coulF1Lbl" class="svg-lbl" x="84" y="138" text-anchor="middle" fill="var(--c-curve-1)" font-size="9.2" font-weight="800">F₂₁</text>')
    ly_pair.raw('<text id="coulF2Lbl" class="svg-lbl" x="356" y="138" text-anchor="middle" fill="var(--c-curve-1)" font-size="9.2" font-weight="800">F₁₂</text>')
    ly_pair.raw('<text id="coulModeTitle" class="svg-lbl" x="220" y="34" text-anchor="middle" fill="var(--text-main)" font-size="10.2" font-weight="800">Interacción electrostática: Repulsión</text>')
    ly_pair.raw('<text id="coulReadout" class="svg-lbl" x="220" y="54" text-anchor="middle" fill="var(--text-sub)" font-size="9.0" font-weight="700">|F₁₂| = |F₂₁| = 12,0 mN • Acción y reacción</text>')

    # Capa 2: Superposición colineal 3 cargas (PDF1 P15)
    ly_sup = cv.add_layer("coul_sup_grp", visible=False)
    ly_sup.label(220, 32, "Principio de superposición colineal sobre Q (+)", color="var(--text-main)", font_size=10.0, weight="800", auto_place=False)
    ly_sup.line(30, 152, 410, 152, stroke="var(--guide)", width=1.4, dashed=True, cls="guide-line", obstacle=False)

    x_q1, x_q2, x_q = 82.0, 198.0, 316.0
    ly_sup.charge(x_q1, 152, +1, label="Q_1 (+)", r=13, label_dy=-20)
    ly_sup.charge(x_q2, 152, -1, label="Q_2 (−)", r=13, label_dy=-20)
    ly_sup.charge(x_q, 152, +1, label="Q (+)", r=13, label_dy=-20, color="var(--c-proc)")

    ly_sup.cota(x_q1, 152, x_q, 152, offset_px=-46, label="d_1", color="var(--c-curve-1)")
    ly_sup.cota(x_q2, 152, x_q, 152, offset_px=42, label="d_2", color="var(--c-curve-3)")

    # Fuerzas sobre Q
    ly_sup.arrow(x_q + 15, 152, x_q + 88, 152, color="var(--c-curve-1)", width=2.6)
    ly_sup.label(x_q + 54, 138, "F_1 (repulsión)", color="var(--c-curve-1)", font_size=8.8, weight="800", auto_place=False, vec_arrow=True)
    ly_sup.arrow(x_q - 15, 152, x_q - 68, 152, color="var(--c-curve-3)", width=2.6)
    ly_sup.label(x_q - 42, 174, "F_2 (atracción)", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False, vec_arrow=True)

    ly_sup.interactive_pt(x_q, 152, "Sobre Q(+): fuerza neta F = F₁ + F₂ (suma vectorial colineal)", color="var(--c-proc)", allow_float=True)
    ly_sup.label(220, 244, "F_E = F_1 + F_2   ⇒   |F_E| = |F_1 − F_2| en el eje horizontal", color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)

    return cv.render()


def render_sim_campo() -> str:
    cv = SvgCanvas(
        "svg_campo",
        aria_label="Simulación de campo eléctrico y líneas de fuerza",
        formula_pill="|E| = K_E |Q| / d^2  •  Saliente de +Q, entrante a −Q",
        formula_id="lblCampoFormula",
    )

    # Modo 1: Campo radial +Q vs -Q
    ly_rad = cv.add_layer("campo_rad_grp", visible=True)
    ly_rad.label(116, 28, "Fuente +Q: radial saliente", color="var(--c-curve-1)", font_size=9.3, weight="800", auto_place=False)
    ly_rad.label(324, 28, "Fuente −Q: radial entrante", color="var(--c-curve-3)", font_size=9.3, weight="800", auto_place=False)
    ly_rad.line(220, 22, 220, 266, stroke="var(--border)", width=1.6, dashed=True, cls="guide-line", obstacle=True)

    for cx, sgn, col in ((116.0, +1, "var(--c-curve-1)"), (324.0, -1, "var(--c-curve-3)")):
        cy = 148.0
        for k in range(8):
            ang = k * math.pi / 4.0
            r_in, r_out = 18.0, 84.0
            x_a, y_a = cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)
            x_b, y_b = cx + r_out * math.cos(ang), cy + r_out * math.sin(ang)
            if sgn > 0:
                ly_rad.arrow(x_a, y_a, x_b, y_b, color=col, width=1.9, head=6.5)
            else:
                ly_rad.arrow(x_b, y_b, x_a, y_a, color=col, width=1.9, head=6.5)
        ly_rad.charge(cx, cy, sgn, r=14, label="+Q" if sgn > 0 else "−Q", label_dx=0, label_dy=-22)

    # Puntos notables en campo radial
    ly_rad.interactive_pt(116 + 56 * math.cos(math.pi / 4), 148 - 56 * math.sin(math.pi / 4), "Punto P cerca de +Q: E apunta radialmente hacia afuera", color="var(--c-proc)", label="P", allow_float=True, label_dx=10, label_dy=-8)
    ly_rad.interactive_pt(324 - 56 * math.cos(math.pi / 4), 148 - 56 * math.sin(math.pi / 4), "Punto M cerca de −Q: E apunta radialmente hacia −Q", color="var(--c-proc)", label="M", allow_float=True, label_dx=-12, label_dy=-8)

    # Modo 2: Fuerza según signo de carga de prueba (+q vs -q)
    ly_fza = cv.add_layer("campo_fza_grp", visible=False)
    ly_fza.label(220, 30, "F_E = q E : orientación según el signo de la carga ingresante q", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    for y_line in (66.0, 108.0, 174.0, 216.0):
        ly_fza.arrow(56, y_line, 384, y_line, color="var(--c-proc)", width=1.8, head=7.0)
    ly_fza.label(392, 66, "E", color="var(--c-proc)", font_size=10.5, weight="800", anchor="start", auto_place=False, vec_arrow=True)
    ly_fza.label(392, 174, "E", color="var(--c-proc)", font_size=10.5, weight="800", anchor="start", auto_place=False, vec_arrow=True)

    # Carga +q
    ly_fza.label(140, 82, "Sobre +q: F_E mismo sentido que E", color="var(--c-curve-2)", font_size=8.8, weight="700", auto_place=False)
    ly_fza.charge(156, 87, +1, r=12)
    ly_fza.arrow(172, 87, 258, 87, color="var(--c-curve-2)", width=2.8, head=8.0)
    ly_fza.label(266, 91, "F_E = +q E", color="var(--c-curve-2)", font_size=9.2, weight="800", anchor="start", auto_place=False, vec_arrow=True)
    ly_fza.interactive_pt(156, 87, "Carga +q: se acelera en el sentido de E", color="var(--c-curve-2)", allow_float=True)

    # Carga -q
    ly_fza.label(260, 190, "Sobre −q: F_E sentido opuesto a E", color="var(--c-curve-1)", font_size=8.8, weight="700", auto_place=False)
    ly_fza.charge(274, 195, -1, r=12)
    ly_fza.arrow(258, 195, 172, 195, color="var(--c-curve-1)", width=2.8, head=8.0)
    ly_fza.label(164, 199, "F_E = −q E", color="var(--c-curve-1)", font_size=9.2, weight="800", anchor="end", auto_place=False, vec_arrow=True)
    ly_fza.interactive_pt(274, 195, "Carga −q: sufre fuerza en sentido opuesto a E", color="var(--c-curve-1)", allow_float=True)

    # Modo 3: Dipolo con integración RK4 real + vector tangente exacto E = E1 + E2
    ly_dip = cv.add_layer("campo_dip_grp", visible=False)
    q1x, q1y, q1 = 128.0, 168.0, 1.0
    q2x, q2y, q2 = 312.0, 168.0, -1.0
    charges_dip = [(q1x, q1y, q1), (q2x, q2y, q2)]

    # Líneas desde +Q (ángulos cuidadosamente escogidos)
    for deg in (0, 24, 52, 85, 128, 170, -24, -52, -85, -128, -170):
        rad = math.radians(deg)
        sx = q1x + 16.0 * math.cos(rad)
        sy = q1y + 16.0 * math.sin(rad)
        pts = integrate_field_line_2d(sx, sy, charges_dip, bounds=(16, 18, 424, 272), direction=1.0, step_px=3.0, max_steps=165, stop_radius=15.0)
        ly_dip.curve(pts, color="var(--c-curve-2)", width=1.8, mid_arrow=True, arrow_at=0.5)

    # Líneas entrantes exteriores a -Q
    for deg in (0, 35, -35, 72, -72):
        rad = math.radians(deg)
        sx = q2x + 16.0 * math.cos(rad)
        sy = q2y + 16.0 * math.sin(rad)
        pts = integrate_field_line_2d(sx, sy, charges_dip, bounds=(16, 18, 424, 272), direction=-1.0, step_px=3.0, max_steps=90, stop_radius=15.0)
        pts_rev = list(reversed(pts))
        ly_dip.curve(pts_rev, color="var(--c-curve-2)", width=1.8, mid_arrow=True, arrow_at=0.45)

    # Punto P sobre la curva superior (deg = -52 en coord pantalla => y menor => arriba)
    pts_upper = integrate_field_line_2d(
        q1x + 16.0 * math.cos(math.radians(-52)),
        q1y + 16.0 * math.sin(math.radians(-52)),
        charges_dip, bounds=(16, 18, 424, 272), direction=1.0, step_px=3.0, max_steps=165, stop_radius=15.0,
    )
    p_idx = int(len(pts_upper) * 0.28)
    px, py = pts_upper[p_idx]

    # Calcular E1 y E2 exactos en (px, py)
    r1x, r1y = px - q1x, py - q1y
    r1 = math.hypot(r1x, r1y)
    e1x, e1y = (420000.0 / (r1 ** 3)) * r1x, (420000.0 / (r1 ** 3)) * r1y

    r2x, r2y = px - q2x, py - q2y
    r2 = math.hypot(r2x, r2y)
    e2x, e2y = (-420000.0 / (r2 ** 3)) * r2x, (-420000.0 / (r2 ** 3)) * r2y

    ex, ey = e1x + e2x, e1y + e2y
    # Escalar para visibilidad limpia
    scale = 48.0 / max(math.hypot(e1x, e1y), 1e-6)
    e1x_p, e1y_p = e1x * scale, e1y * scale
    e2x_p, e2y_p = e2x * scale, e2y * scale
    ex_p, ey_p = e1x_p + e2x_p, e1y_p + e2y_p

    # Guías radiales y paralelogramo vectorial
    ly_dip.line(q1x, q1y, px, py, stroke="var(--c-curve-3)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_dip.line(q2x, q2y, px, py, stroke="var(--c-curve-1)", width=1.1, dashed=True, cls="guide-line", obstacle=False)
    ly_dip.line(px + e1x_p, py + e1y_p, px + ex_p, py + ey_p, stroke="var(--guide)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_dip.line(px + e2x_p, py + e2y_p, px + ex_p, py + ey_p, stroke="var(--guide)", width=1.0, dashed=True, cls="guide-line", obstacle=False)

    ly_dip.arrow(px, py, px + e1x_p, py + e1y_p, color="var(--c-curve-3)", width=2.2, head=6.5)
    ly_dip.arrow(px, py, px + e2x_p, py + e2y_p, color="var(--c-curve-1)", width=2.2, head=6.5)
    ly_dip.arrow(px, py, px + ex_p, py + ey_p, color="var(--c-proc)", width=2.7, head=7.5)

    ly_dip.label(px + e1x_p - 6, py + e1y_p - 6, "E_1", color="var(--c-curve-3)", font_size=9.0, weight="800", auto_place=False, vec_arrow=True)
    ly_dip.label(px + e2x_p + 8, py + e2y_p + 12, "E_2", color="var(--c-curve-1)", font_size=9.0, weight="800", auto_place=False, vec_arrow=True)
    ly_dip.label(px + ex_p + 10, py + ey_p - 4, "E = E_1 + E_2", color="var(--c-proc)", font_size=9.2, weight="800", anchor="start", auto_place=False, vec_arrow=True)

    ly_dip.charge(q1x, q1y, +1, label="q_1 = +q", r=14, label_dy=26)
    ly_dip.charge(q2x, q2y, -1, label="q_2 = −q", r=14, label_dy=26)
    ly_dip.interactive_pt(px, py, "Punto P sobre línea de campo: E = E1 + E2 es exactamente tangente a la línea", color="var(--c-proc)", label="P", label_dx=-12, label_dy=-6)

    # Modo 4: Densidad e imposibilidad de intersección
    ly_dens = cv.add_layer("campo_dens_grp", visible=False)
    ly_dens.label(116, 28, "Concentración de líneas ∝ |E|", color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)
    ly_dens.label(328, 28, "Imposible: líneas jamás se cruzan", color="var(--c-curve-1)", font_size=9.2, weight="800", auto_place=False)
    ly_dens.line(220, 20, 220, 268, stroke="var(--border)", width=1.5, dashed=True, cls="guide-line", obstacle=True)

    # Izquierda: líneas más juntas en A1 que en A2
    for idx_y in (-22, -11, 0, 11, 22):
        pts = [(28.0, 138.0 + idx_y * 0.65), (95.0, 138.0 + idx_y * 0.9), (190.0, 138.0 + idx_y * 1.95)]
        ly_dens.curve(pts, color="var(--c-curve-2)", width=1.8, mid_arrow=True, arrow_at=0.52)
    ly_dens.raw('<rect x="52" y="114" width="12" height="48" rx="2" fill="none" stroke="var(--c-proc)" stroke-width="1.6"/>')
    ly_dens.raw('<rect x="164" y="114" width="12" height="48" rx="2" fill="none" stroke="var(--c-curve-3)" stroke-width="1.6"/>')
    ly_dens.label(58, 102, "A_1 (|E_1| mayor)", color="var(--c-proc)", font_size=8.4, weight="700", auto_place=False)
    ly_dens.label(170, 212, "A_2 (|E_2| menor)", color="var(--c-curve-3)", font_size=8.4, weight="700", auto_place=False)
    ly_dens.interactive_pt(58, 138, "Ventana A1: pasan 5 líneas por unidad de área -> campo más intenso", color="var(--c-proc)")

    # Derecha: contradicción de cruce
    ly_dens.curve([(248, 86), (326, 144), (402, 198)], color="var(--c-curve-1)", width=2.0, dashed=True)
    ly_dens.curve([(248, 200), (326, 144), (402, 86)], color="var(--c-curve-1)", width=2.0, dashed=True)
    ly_dens.arrow(326, 144, 372, 178, color="var(--c-proc)", width=2.3, head=7.0)
    ly_dens.arrow(326, 144, 372, 108, color="var(--c-curve-3)", width=2.3, head=7.0)
    ly_dens.label(376, 182, "E_a", color="var(--c-proc)", font_size=9.0, anchor="start", auto_place=False, vec_arrow=True)
    ly_dens.label(376, 108, "E_b", color="var(--c-curve-3)", font_size=9.0, anchor="start", auto_place=False, vec_arrow=True)
    ly_dens.interactive_pt(326, 144, "Contradicción: en un punto P solo existe un único vector resultante E", color="var(--c-curve-1)", label="P", allow_float=True, label_dx=-16, label_dy=4)
    ly_dens.label(328, 238, "Dos líneas cruzadas darían 2 campos distintos en P", color="var(--c-curve-1)", font_size=8.2, weight="700", auto_place=False)

    return cv.render()


def render_sim_potencial() -> str:
    cv = SvgCanvas(
        "svg_potencial",
        aria_label="Simulación de energía potencial, curva V(d) y trabajo eléctrico",
        formula_pill="V = K_E Q / d (con signo)  •  V(+Q) > 0  y  V(−Q) < 0",
        formula_id="lblPotFormula",
    )

    # Modo 1: Curva V(d) con slider de Q
    ly_curve = cv.add_layer("pot_curve_grp", visible=True)
    wt = WorldTransform(xmin=0.0, xmax=5.0, ymin=-25.0, ymax=25.0, px0=64.0, py0=34.0, px1=382.0, py1=246.0)
    # Ejes centrados en V=0 (py_zero = 140)
    _, py_zero = wt.to_px(0.0, 0.0)
    ly_curve.arrow(wt.px0, wt.py1, wt.px0, wt.py0 - 10.0, color="var(--axis)", width=1.7, head=7.0, cls="axis-line")
    ly_curve.arrow(wt.px0, py_zero, wt.px1 + 10.0, py_zero, color="var(--axis)", width=1.7, head=7.0, cls="axis-line")
    ly_curve.label(wt.px0, wt.py0 - 15.0, "V (kV)", color="var(--axis)", font_size=9.1, anchor="start", auto_place=False)
    ly_curve.label(430.0, py_zero + 3.0, "d (m)", color="var(--axis)", font_size=9.1, anchor="end", auto_place=False)

    for xv in (1, 2, 3, 4, 5):
        tx, _ = wt.to_px(float(xv), 0.0)
        ly_curve.line(tx, wt.py0, tx, wt.py1, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_curve.line(tx, py_zero - 3, tx, py_zero + 3, stroke="var(--axis)", width=1.2, cls="axis-line", obstacle=False)
        ly_curve.label(tx, py_zero + 13.0, str(xv), color="var(--text-sub)", font_size=8.4, auto_place=False)

    for yv in (-20, -10, 0, 10, 20):
        _, ty = wt.to_px(0.0, float(yv))
        ly_curve.line(wt.px0, ty, wt.px1, ty, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
        ly_curve.label(wt.px0 - 7.0, ty + 3.0, f"{yv:+d}" if yv != 0 else "0", color="var(--text-sub)", font_size=8.3, anchor="end", auto_place=False)

    # Curva V(d) = 9*Q/d en kV (default Q = +2 uC => V(1)=+18 kV, V(2)=+9 kV, V(3)=+6 kV)
    q_def = 2.0
    pts_v = []
    for k in range(45):
        d = 0.72 + k * (4.28 / 44.0)
        v_kv = max(-24.5, min(24.5, 9.0 * q_def / d))
        pts_v.append(wt.to_px(d, v_kv))
    d_str = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in pts_v)
    ly_curve.raw(f'<path id="potCurvePath" class="curve-line" d="{d_str}" fill="none" stroke="var(--c-curve-1)" stroke-width="2.6"/>')

    ax_px, ay_px = wt.to_px(1.5, 9.0 * q_def / 1.5)  # +12 kV
    bx_px, by_px = wt.to_px(3.0, 9.0 * q_def / 3.0)  # +6 kV
    ly_curve.raw(f'<text id="potCurveInfo" class="svg-lbl" x="288" y="42" text-anchor="middle" fill="var(--c-curve-1)" font-size="9.2" font-weight="800">Q = +2 μC: V(1,5m) = +12 kV → V(3m) = +6 kV</text>')
    ly_curve.interactive_pt(ax_px, ay_px, "Posición A (d = 1,5 m): potencial V(A) = K·Q / 1,5", color="var(--c-proc)", label="A", pt_id="potPtA", label_dx=10, label_dy=-8)
    ly_curve.interactive_pt(bx_px, by_px, "Posición B (d = 3,0 m): potencial V(B) = K·Q / 3,0", color="var(--c-curve-2)", label="B", pt_id="potPtB", label_dx=10, label_dy=-8)

    # Modo 2: Trabajo conservativo por 2 rutas
    ly_work = cv.add_layer("pot_work_grp", visible=False)
    ly_work.label(220, 28, "Fuerza eléctrica conservativa: W(A→B) = q(V_A − V_B) no depende de la ruta", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    qx, qy = 86.0, 152.0
    ly_work.charge(qx, qy, +1, label="+Q", r=14, label_dy=-22)
    # Equipotenciales punteados en A (r=86) y B (r=214)
    ly_work.raw('<path class="arc-line" d="M 134 74 A 96 96 0 0 1 134 230" fill="none" stroke="var(--c-curve-3)" stroke-width="1.5" stroke-dasharray="4,3"/>')
    ly_work.raw('<path class="arc-line" d="M 274 52 A 210 210 0 0 1 274 252" fill="none" stroke="var(--c-curve-2)" stroke-width="1.5" stroke-dasharray="4,3"/>')
    ax_w, ay_w = 178.0, 134.0
    bx_w, by_w = 290.0, 178.0
    # Ruta 1 recta
    ly_work.curve([(ax_w, ay_w), (bx_w, by_w)], color="var(--c-proc)", width=2.4, mid_arrow=True, arrow_at=0.52)
    ly_work.label(234, 144, "Ruta 1 (recta)", color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)
    # Ruta 2 curva
    pts_r2 = [(ax_w + (bx_w - ax_w) * (t / 24.0), ay_w + (by_w - ay_w) * (t / 24.0) - 52.0 * math.sin(math.pi * t / 24.0)) for t in range(25)]
    ly_work.curve(pts_r2, color="var(--c-curve-4)", width=2.2, dashed=True, mid_arrow=True, arrow_at=0.5)
    ly_work.label(238, 92, "Ruta 2 (curva)", color="var(--c-curve-4)", font_size=8.4, weight="800", auto_place=False)
    ly_work.interactive_pt(ax_w, ay_w, "Punto A: potencial V(A) = +36 kV", color="var(--c-curve-3)", label="A", label_dx=-12, label_dy=-10)
    ly_work.interactive_pt(bx_w, by_w, "Punto B: potencial V(B) = +12 kV", color="var(--c-curve-2)", label="B", label_dx=12, label_dy=12)
    ly_work.label(230, 250, "W₁ = W₂ = q(V_A − V_B) = +0,048 J  (para q = +2 μC)", color="var(--c-curve-2)", font_size=8.9, weight="800", auto_place=False)

    # Modo 3: Trampa E=0 vs V=0
    ly_sup = cv.add_layer("pot_sup_grp", visible=False)
    ly_sup.line(220, 24, 220, 266, stroke="var(--border)", width=1.5, dashed=True, cls="guide-line", obstacle=True)
    ly_sup.label(112, 30, "Cargas iguales (+Q, +Q)", color="var(--c-curve-1)", font_size=9.2, weight="800", auto_place=False)
    ly_sup.label(328, 30, "Dipolo (+Q, −Q)", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)

    # Izquierda: +Q y +Q en (46,144) y (178,144), punto medio M(112,144)
    ly_sup.line(46, 144, 178, 144, stroke="var(--guide)", width=1.2, dashed=True, cls="guide-line", obstacle=False)
    ly_sup.charge(46, 144, +1, label="+Q", r=12, label_dy=-19)
    ly_sup.charge(178, 144, +1, label="+Q", r=12, label_dy=-19)
    ly_sup.arrow(112, 144, 146, 144, color="var(--c-curve-1)", width=2.1, head=6.0)
    ly_sup.arrow(112, 144, 78, 144, color="var(--c-curve-1)", width=2.1, head=6.0)
    ly_sup.interactive_pt(112, 144, "Punto medio M (+Q,+Q): campo E = 0, pero potencial V = 2KQ/d ≠ 0", color="var(--c-proc)", label="M", allow_float=True, label_dy=-14)
    ly_sup.label(112, 206, "E_M = 0  (vectores opuestos)", color="var(--text-main)", font_size=8.5, weight="700", auto_place=False)
    ly_sup.label(112, 224, "V_M = 2K_E Q/d ≠ 0", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)

    # Derecha: +Q y -Q en (262,144) y (394,144), punto medio N(328,144)
    ly_sup.line(262, 144, 394, 144, stroke="var(--guide)", width=1.2, dashed=True, cls="guide-line", obstacle=False)
    ly_sup.charge(262, 144, +1, label="+Q", r=12, label_dy=-19)
    ly_sup.charge(394, 144, -1, label="−Q", r=12, label_dy=-19)
    ly_sup.arrow(328, 144, 368, 144, color="var(--c-proc)", width=2.4, head=6.5)
    ly_sup.interactive_pt(328, 144, "Punto medio N (+Q,−Q): V = 0, pero E = E1 + E2 ≠ 0", color="var(--c-proc)", label="N", allow_float=True, label_dy=-14)
    ly_sup.label(328, 206, "E_N ≠ 0  (apunta hacia −Q)", color="var(--c-curve-1)", font_size=8.5, weight="800", auto_place=False)
    ly_sup.label(328, 224, "V_N = 0  (suma escalar nula)", color="var(--text-main)", font_size=8.8, weight="700", auto_place=False)

    return cv.render()


def render_sim_equipotencial() -> str:
    cv = SvgCanvas(
        "svg_equipotencial",
        aria_label="Campo uniforme, superficies equipotenciales y conductores en equilibrio",
        formula_pill="V_A − V_B = E · Δr_AB  •  Al avanzar con E, V disminuye",
        formula_id="lblEquipFormula",
    )

    # Modo 1: Campo uniforme (PDF2 P09-P10)
    ly_u = cv.add_layer("eq_unif_grp", visible=True)
    ly_u.label(220, 26, "Campo uniforme E = cte: potencial disminuye en el sentido de E", color="var(--text-main)", font_size=9.2, weight="800", auto_place=False)
    for y_e in (54, 108, 162, 216):
        ly_u.arrow(46, y_e, 394, y_e, color="var(--c-proc)", width=1.8, head=7.0)
    ly_u.label(402, 57, "E", color="var(--c-proc)", font_size=10.0, weight="800", anchor="start", auto_place=False, vec_arrow=True)

    # Líneas equipotenciales verticales
    for x_eq, v_lbl in ((110, "80 V"), (220, "50 V"), (330, "20 V")):
        ly_u.line(x_eq, 44, x_eq, 232, stroke="var(--c-curve-3)", width=1.5, dashed=True, cls="guide-line", obstacle=False)
        ly_u.label(x_eq, 248, v_lbl, color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)

    # Desplazamiento paralelo A -> B y perpendicular F -> G
    ly_u.arrow(110, 108, 330, 108, color="var(--c-curve-1)", width=2.4, head=7.5)
    ly_u.label(166, 97, "Δr_AB (θ=0°): V_A > V_B", color="var(--c-curve-1)", font_size=8.6, weight="800", auto_place=False)
    ly_u.arrow(220, 216, 220, 162, color="var(--c-curve-2)", width=2.4, head=7.5)
    ly_u.right_angle(220, 216, 1, 0, 0, -1, size=9.0, color="var(--c-curve-2)")
    ly_u.label(232, 190, "Δr_FG (θ=90°): V_F = V_G", color="var(--c-curve-2)", font_size=8.6, weight="800", anchor="start", auto_place=False)

    ly_u.interactive_pt(110, 108, "Punto A (80 V): mayor potencial aguas arriba del campo", color="var(--c-curve-1)", label="A", allow_float=True, label_dx=-10, label_dy=-10)
    ly_u.interactive_pt(330, 108, "Punto B (20 V): menor potencial en el sentido de E", color="var(--c-curve-1)", label="B", allow_float=True, label_dx=10, label_dy=-10)
    ly_u.interactive_pt(220, 216, "Punto F (50 V): sobre la equipotencial perpendicular a E", color="var(--c-curve-2)", label="F", allow_float=True, label_dx=-12, label_dy=10)
    ly_u.interactive_pt(220, 162, "Punto G (50 V): V(F) = V(G) = 50 V (trabajo cero)", color="var(--c-curve-2)", label="G", allow_float=True, label_dx=-12, label_dy=-8)

    # Modo 2: Cascarones esféricos equipotenciales (PDF2 P12)
    ly_sh = cv.add_layer("eq_shell_grp", visible=False)
    ly_sh.label(220, 26, "Cascarones esféricos concéntricos alrededor de +Q: E ⊥ superficie", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)
    cx, cy = 190.0, 148.0
    for r_sh, lbl_v, col in ((46.0, "V_1 = 90 V", "var(--c-curve-3)"), (78.0, "V_2 = 53 V", "var(--c-curve-2)"), (110.0, "V_3 = 38 V", "var(--c-curve-4)")):
        ly_sh.circle(cx, cy, r_sh, fill="none", stroke=col, width=1.8, dashed=True, cls="arc-line")
        ly_sh.label(cx + r_sh + 8, cy + (r_sh - 78.0) * 0.48, lbl_v, color=col, font_size=8.6, weight="800", anchor="start", auto_place=False)
    for ang_deg in (-150, -90, -35, 25, 90, 150):
        rad = math.radians(ang_deg)
        ly_sh.arrow(cx + 16 * math.cos(rad), cy + 16 * math.sin(rad), cx + 124 * math.cos(rad), cy + 124 * math.sin(rad), color="var(--c-proc)", width=1.6, head=6.0)
    # Marca de perpendicularidad en ángulo -35°
    rad_p = math.radians(-35)
    px_t, py_t = cx + 78 * math.cos(rad_p), cy + 78 * math.sin(rad_p)
    tx_u, ty_u = -math.sin(rad_p), math.cos(rad_p)
    ly_sh.line(px_t - 26 * tx_u, py_t - 26 * ty_u, px_t + 26 * tx_u, py_t + 26 * ty_u, stroke="var(--axis)", width=1.4, cls="guide-line")
    ly_sh.right_angle(px_t, py_t, math.cos(rad_p), math.sin(rad_p), -tx_u, -ty_u, size=8.0, color="var(--c-proc)")
    ly_sh.charge(cx, cy, +1, r=13)
    ly_sh.interactive_pt(px_t, py_t, "Sobre la esfera de radio d₂: V₂ = K·Q / d₂ constante en todo punto", color="var(--c-curve-2)", label="P", allow_float=True, label_dx=-10, label_dy=-12)

    # Modo 3: Conductor en equilibrio + efecto punta (PDF2 P13-P16)
    ly_cond = cv.add_layer("eq_cond_grp", visible=False)
    ly_cond.label(220, 26, "Conductor en equilibrio: carga superficial, E_int = 0, efecto punta", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    # Forma de gota / pera conductora suave centrada en x=210, y=148 con punta derecha en x=326
    drop_pts = []
    for k in range(64):
        th = 2.0 * math.pi * k / 64.0
        # Parametrización tipo lágrima suave
        x_d = 198.0 + 116.0 * math.cos(th) - 24.0 * math.sin(th) ** 2 * (1.0 - math.cos(th)) * 0.45
        y_d = 148.0 + 78.0 * math.sin(th) * (1.0 - 0.52 * math.cos(th)) * 0.72
        drop_pts.append((x_d, y_d))
    d_drop = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in drop_pts) + " Z"
    ly_cond.raw(f'<path class="iso-plane" d="{d_drop}" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="2.3"/>')

    # Normales exteriores y densidad de signos '+' mayor en la punta derecha
    sample_indices = [0, 5, 11, 22, 32, 42, 53, 59]
    for idx in sample_indices:
        x0, y0 = drop_pts[idx]
        xm, ym = drop_pts[(idx - 1) % len(drop_pts)]
        xp, yp = drop_pts[(idx + 1) % len(drop_pts)]
        tx, ty = xp - xm, yp - ym
        # Normal exterior (sentido antihorario en coords SVG => (+ty, -tx) si orient=cw; verificamos hacia afuera del centro (198,148))
        nx, ny = ty, -tx
        nl = math.hypot(nx, ny) or 1.0
        nx, ny = nx / nl, ny / nl
        if nx * (x0 - 198.0) + ny * (y0 - 148.0) < 0:
            nx, ny = -nx, -ny
        # Mayor longitud de flecha en la punta (x0 > 270)
        vlen = 36.0 if x0 > 265 else 24.0
        ly_cond.arrow(x0, y0, x0 + nx * vlen, y0 + ny * vlen, color="var(--c-curve-2)", width=1.8, head=5.8)
        ly_cond.label(x0 - nx * 8.0, y0 - ny * 8.0 + 3.0, "+", color="var(--c-curve-1)", font_size=9.4, weight="800", auto_place=False)

    ly_cond.label(188, 144, "E_int = 0", color="var(--text-main)", font_size=10.2, weight="800", auto_place=False)
    ly_cond.label(188, 162, "V_int = V_sup = cte", color="var(--c-curve-3)", font_size=8.8, weight="700", auto_place=False)
    ly_cond.interactive_pt(308, 148, "Punta (menor radio de curvatura): mayor σ y mayor |E| = σ/ε0", color="var(--c-proc)", label="Punta", allow_float=True, label_dx=-10, label_dy=-28)
    ly_cond.interactive_pt(188, 124, "Interior del conductor: E = 0 y potencial constante igual al de la superficie", color="var(--c-curve-3)", allow_float=True)

    # Modo 4: Placa plana conductora de 2 caras (PDF2 P17)
    ly_pl = cv.add_layer("eq_plate_grp", visible=False)
    ly_pl.label(220, 26, "Placa conductora con carga total Q: se reparte en 2 caras (área total 2A)", color="var(--text-main)", font_size=9.0, weight="800", auto_place=False)
    # Corte transversal de placa en y = 136..158
    ly_pl.raw('<rect x="76" y="136" width="288" height="22" rx="4" fill="var(--fill-info)" stroke="var(--c-curve-3)" stroke-width="2.0"/>')
    ly_pl.label(220, 151, "Placa (área A por cara)  •  E_int = 0", color="var(--text-main)", font_size=8.4, weight="800", auto_place=False)
    for x_c in (102, 148, 194, 240, 286, 332):
        ly_pl.label(x_c, 132, "+", color="var(--c-curve-1)", font_size=9.8, weight="800", auto_place=False)
        ly_pl.label(x_c, 170, "+", color="var(--c-curve-1)", font_size=9.8, weight="800", auto_place=False)
        ly_pl.arrow(x_c, 124, x_c, 58, color="var(--c-curve-2)", width=1.9, head=6.5)
        ly_pl.arrow(x_c, 174, x_c, 238, color="var(--c-curve-2)", width=1.9, head=6.5)
    ly_pl.label(356, 86, "E arriba", color="var(--c-curve-2)", font_size=8.6, weight="800", anchor="start", auto_place=False, vec_arrow=True)
    ly_pl.label(356, 208, "E abajo", color="var(--c-curve-2)", font_size=8.6, weight="800", anchor="start", auto_place=False, vec_arrow=True)
    ly_pl.label(220, 262, "σ = Q / (2A)  ⇒  |E| = σ/ε₀ = Q / (2Aε₀)", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)
    ly_pl.interactive_pt(194, 124, "Cara superior (+Q/2): campo uniforme saliente |E| = Q/(2Aε0)", color="var(--c-proc)", allow_float=True)

    return cv.render()


FIGURE_RENDERERS: dict[str, Any] = {
    "fig_cuantizacion": render_fig_cuantizacion,
    "fig_induccion_tierra": render_fig_induccion_tierra,
    "fig_coulomb_accion_reaccion": render_fig_coulomb_accion_reaccion,
    "sim_coulomb": render_sim_coulomb,
    "sim_campo": render_sim_campo,
    "sim_potencial": render_sim_potencial,
    "sim_equipotencial": render_sim_equipotencial,
}
