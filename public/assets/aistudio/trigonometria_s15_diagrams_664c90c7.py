#!/usr/bin/env python3
"""
trigonometria_s15_diagrams.py — Generador determinista de diagramas SVG 2D y controladores
para Trigonometría Semana 15 (Sesión 15.1: Áreas de Regiones Triangulares I).
Usa exclusivamente scripts.ficha_v3.svg_components.
"""
from __future__ import annotations

import math
from typing import Any

from .svg_components import (
    SvgCanvas,
    svg_math_tspans,
)


def _line_intersection(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> tuple[float, float]:
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-9:
        return ((x1 + x3) * 0.5, (y1 + y3) * 0.5)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


def _foot_on_line(
    px: float,
    py: float,
    ax: float,
    ay: float,
    bx: float,
    by: float,
) -> tuple[float, float]:
    vx, vy = bx - ax, by - ay
    denom = vx * vx + vy * vy
    if denom < 1e-9:
        return (ax, ay)
    t = ((px - ax) * vx + (py - ay) * vy) / denom
    return (ax + t * vx, ay + t * vy)


def render_sim_fundamental_seno() -> str:
    """Simulación 1: Forma trigonométrica S = (ab/2)·sen(C) y relación fundamental con 3 alturas."""
    cv = SvgCanvas(
        "sim_fundamental_seno",
        aria_label="Área de una región triangular mediante dos lados y el seno del ángulo o sus tres alturas",
        formula_pill="a = 6 u, b = 8 u, C = 60°  •  h_b = 5,20 u  ⇒  S = 20,78 u^2",
        formula_id="lblAreaSenoFormula",
    )

    # Modo 1: Forma trigonométrica interactiva (slider sld_ang_c in [30..150], a=6, b=8)
    ly_s = cv.add_layer("area_seno_grp", visible=True)
    ly_s.label(
        220,
        24,
        "Forma trigonométrica:  S = (a·b/2)·sen(C)   (a = 6 u, b = 8 u)",
        color="var(--text-main)",
        font_size=9.0,
        weight="800",
        auto_place=False,
    )

    # Vértices base: C=(112, 206), A=(248, 206), escala = 17 px/u (b=8 -> 136 px, a=6 -> 102 px)
    cx, cy = 112.0, 206.0
    ax, ay = 248.0, 206.0
    sc = 17.0
    a_u, b_u = 6.0, 8.0
    c_deg = 60.0
    c_rad = math.radians(c_deg)
    bx = cx + a_u * sc * math.cos(c_rad)
    by = cy - a_u * sc * math.sin(c_rad)
    hx, hy = bx, cy  # pie de la altura sobre la recta AC

    # Prolongación de base hacia la izquierda (visible cuando C > 90°)
    ly_s.raw(
        f'<line id="triSenoExt" class="guide-line" x1="{cx:.2f}" y1="{cy:.2f}" '
        f'x2="{cx:.2f}" y2="{cy:.2f}" stroke="var(--guide)" stroke-width="1.4" '
        'stroke-dasharray="4,3" visibility="hidden"/>'
    )
    # Relleno del triángulo
    ly_s.raw(
        f'<polygon id="triSenoPoly" points="{ax:.2f},{ay:.2f} {bx:.2f},{by:.2f} {cx:.2f},{cy:.2f}" '
        'fill="var(--fill-ok)" stroke="none"/>'
    )
    # Altura h_b y ángulo recto en H
    ly_s.raw(
        f'<line id="triSenoAlt" class="guide-line" x1="{bx:.2f}" y1="{by:.2f}" '
        f'x2="{hx:.2f}" y2="{hy:.2f}" stroke="var(--c-proc)" stroke-width="1.8" stroke-dasharray="4,3"/>'
    )
    ly_s.raw(
        f'<polyline id="triSenoRt" class="cota-line" '
        f'points="{hx:.2f},{hy - 8:.2f} {hx - 8:.2f},{hy - 8:.2f} {hx - 8:.2f},{hy:.2f}" '
        'fill="none" stroke="var(--c-proc)" stroke-width="1.4"/>'
    )

    # Lados del triángulo
    ly_s.line(cx, cy, ax, ay, stroke="var(--c-curve-3)", width=2.5, cls="curve-line", obstacle=False)
    ly_s.raw(
        f'<line id="triSenoSideA" class="curve-line" x1="{cx:.2f}" y1="{cy:.2f}" '
        f'x2="{bx:.2f}" y2="{by:.2f}" stroke="var(--c-curve-2)" stroke-width="2.5"/>'
    )
    ly_s.raw(
        f'<line id="triSenoSideC" class="curve-line" x1="{bx:.2f}" y1="{by:.2f}" '
        f'x2="{ax:.2f}" y2="{ay:.2f}" stroke="var(--axis)" stroke-width="1.9"/>'
    )

    # Arco del ángulo C
    r_arc = 24.0
    arc_x2 = cx + r_arc * math.cos(c_rad)
    arc_y2 = cy - r_arc * math.sin(c_rad)
    ly_s.raw(
        f'<path id="triSenoArc" class="arc-line" '
        f'd="M {cx + r_arc:.2f} {cy:.2f} A {r_arc:.2f} {r_arc:.2f} 0 0 0 {arc_x2:.2f} {arc_y2:.2f}" '
        'fill="none" stroke="var(--c-curve-1)" stroke-width="1.9"/>'
    )

    # Etiquetas del triángulo
    ly_s.label(cx - 12.0, cy + 16.0, "C", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly_s.label(ax, ay + 20.0, "A", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_s.label((cx + ax) * 0.5, cy + 31.0, "b = 8 u", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_s.raw(
        f'<text id="triSenoBLbl" class="svg-lbl" x="{bx:.2f}" y="{by - 15:.2f}" '
        'text-anchor="middle" fill="var(--c-curve-2)" font-size="9.5" font-weight="800">B</text>'
    )
    ly_s.raw(
        f'<text id="triSenoHLbl" class="svg-lbl" x="{hx:.2f}" y="{hy + 14:.2f}" '
        'text-anchor="middle" fill="var(--c-proc)" font-size="8.6" font-weight="800">H</text>'
    )
    hb_txt = svg_math_tspans("h_b = 5,20", base_size=8.1)
    ly_s.raw(
        f'<text id="triSenoHbLbl" class="svg-lbl" x="{hx + 6:.2f}" y="{(by + hy) * 0.5:.2f}" '
        f'text-anchor="start" fill="var(--c-proc)" font-size="8.1" font-weight="800">{hb_txt}</text>'
    )
    ly_s.raw(
        f'<text id="triSenoAngLbl" class="svg-lbl" x="{cx + 30:.2f}" y="{cy - 10:.2f}" '
        'text-anchor="start" fill="var(--c-curve-1)" font-size="8.4" font-weight="800">60°</text>'
    )

    ly_s.interactive_pt(cx, cy, "Vértice C: ángulo formado por los lados a = 6 u y b = 8 u", color="var(--c-curve-1)")
    ly_s.interactive_pt(ax, ay, "Vértice A: extremo de la base b = 8 u", color="var(--c-curve-3)")
    ly_s.interactive_pt(
        bx,
        by,
        "Vértice móvil B: su altura h_b = a·sen(C) es máxima cuando C = 90°",
        color="var(--c-curve-2)",
        pt_id="triSenoPtB",
        allow_float=True,
    )

    # Panel derecho de telemetría (height=208 > 120 -> exento de rectOverflows estrechos)
    ly_s.raw(
        '<rect x="262" y="42" width="164" height="208" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_s.label(344, 62, "Telemetría de S_ABC", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)
    ly_s.label(344, 84, "a = 6 u   •   b = 8 u", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_s.raw(
        '<text id="triSenoInfoC" class="svg-lbl" x="344" y="106" text-anchor="middle" '
        'fill="var(--c-curve-1)" font-size="8.6" font-weight="800">C = 60°  •  sen(C) = 0,866</text>'
    )
    ly_s.raw(
        f'<text id="triSenoInfoHb" class="svg-lbl" x="344" y="128" text-anchor="middle" '
        f'fill="var(--c-proc)" font-size="8.5" font-weight="800">{svg_math_tspans("h_b = a·sen(C) = 5,20 u", base_size=8.5)}</text>'
    )
    ly_s.line(276, 144, 412, 144, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_s.label(344, 164, "S = (1/2)·b·h_b = (ab/2)·sen(C)", color="var(--text-sub)", font_size=8.0, weight="700", auto_place=False)
    ly_s.raw(
        '<text id="triSenoInfoS" class="svg-lbl" x="344" y="188" text-anchor="middle" '
        'fill="var(--c-curve-2)" font-size="10.4" font-weight="800">S = 20,78 u^2</text>'
    )
    ly_s.raw(
        '<text id="triSenoInfoType" class="svg-lbl" x="344" y="214" text-anchor="middle" '
        'fill="var(--text-main)" font-size="8.1" font-weight="700">Pie H interior al lado AC</text>'
    )
    ly_s.label(344, 236, "Máximo: S = 24 u^2 si C = 90°", color="var(--c-proc)", font_size=8.0, weight="800", auto_place=False)

    # Modo 2: Relación fundamental con las 3 alturas en △ 13-14-15 (Diap. 3)
    ly_h = cv.add_layer("area_alturas_grp", visible=False)
    ly_h.label(
        220,
        24,
        "Relación fundamental: las 3 alturas dan la misma área (△ 13–14–15)",
        color="var(--text-main)",
        font_size=8.9,
        weight="800",
        auto_place=False,
    )

    # △ 13-14-15: A=(36, 212), C=(218, 212) [b=14, sc=13 px/u -> 182 px],
    # H_b = (36 + 9*13, 212) = (153, 212)? Wait: AH = b*cosA? Let's place B at (101, 56) -> exact 5-12-13 and 9-12-15!
    # Check: 101 - 36 = 65 = 5*13; 212 - 56 = 156 = 12*13; sqrt(5^2+12^2)=13 -> c=13!
    # 218 - 101 = 117 = 9*13; 212 - 56 = 156 = 12*13; sqrt(9^2+12^2)=15 -> a=15! Wait: BC=a, AB=c -> a=15, b=14, c=13!
    axh, ayh = 36.0, 212.0
    cxh, cyh = 218.0, 212.0
    bxh, byh = 101.0, 56.0
    hbx, hby = _foot_on_line(bxh, byh, axh, ayh, cxh, cyh)  # (101, 212)
    hax, hay = _foot_on_line(axh, ayh, bxh, byh, cxh, cyh)
    hcx, hcy = _foot_on_line(cxh, cyh, axh, ayh, bxh, byh)
    ort_x, ort_y = _line_intersection((bxh, byh), (hbx, hby), (axh, ayh), (hax, hay))

    ly_h.raw(
        f'<polygon points="{axh:.2f},{ayh:.2f} {bxh:.2f},{byh:.2f} {cxh:.2f},{cyh:.2f}" '
        'fill="var(--fill-info)" stroke="none"/>'
    )
    ly_h.curve([(axh, ayh), (bxh, byh), (cxh, cyh), (axh, ayh)], color="var(--c-curve-3)", width=2.3)

    # Tres alturas concurrentes
    ly_h.line(bxh, byh, hbx, hby, stroke="var(--c-curve-2)", width=1.8, dashed=True, cls="guide-line", obstacle=False)
    ly_h.line(axh, ayh, hax, hay, stroke="var(--c-proc)", width=1.8, dashed=True, cls="guide-line", obstacle=False)
    ly_h.line(cxh, cyh, hcx, hcy, stroke="var(--c-curve-1)", width=1.8, dashed=True, cls="guide-line", obstacle=False)

    ly_h.right_angle(hbx, hby, 0.0, -1.0, 1.0, 0.0, size=7.5, color="var(--c-curve-2)")
    ly_h.right_angle(hax, hay, axh - hax, ayh - hay, bxh - hax, byh - hay, size=7.5, color="var(--c-proc)")
    ly_h.right_angle(hcx, hcy, cxh - hcx, cyh - hcy, axh - hcx, ayh - hcy, size=7.5, color="var(--c-curve-1)")

    ly_h.label(axh - 8.0, ayh + 15.0, "A", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_h.label(bxh, byh - 12.0, "B", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_h.label(cxh + 8.0, cyh + 15.0, "C", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)

    ly_h.label(54.0, 128.0, "c = 13", color="var(--c-curve-3)", font_size=8.6, weight="800", anchor="end", auto_place=False)
    ly_h.label(172.0, 120.0, "a = 15", color="var(--c-curve-3)", font_size=8.6, weight="800", anchor="start", auto_place=False)
    ly_h.label(142.0, 232.0, "b = 14", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)

    ly_h.label(hbx - 6.0, 108.0, "h_b", color="var(--c-curve-2)", font_size=8.8, weight="800", anchor="end", auto_place=False)
    ly_h.label(72.0, 184.0, "h_a", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_h.label(158.0, 178.0, "h_c", color="var(--c-curve-1)", font_size=8.8, weight="800", auto_place=False)

    ly_h.interactive_pt(hax, hay, "h_a = 11,2 u relativa al lado a = BC = 15 u ⇒ (15 × 11,2)/2 = 84 u^2", color="var(--c-proc)", allow_float=True)
    ly_h.interactive_pt(hbx, hby, "h_b = 12 u relativa al lado b = AC = 14 u ⇒ (14 × 12)/2 = 84 u^2", color="var(--c-curve-2)")
    ly_h.interactive_pt(hcx, hcy, "h_c = 12,92 u relativa al lado c = AB = 13 u ⇒ (13 × 168/13)/2 = 84 u^2", color="var(--c-curve-1)", allow_float=True)
    ly_h.interactive_pt(ort_x, ort_y, "Ortocentro: las tres alturas concurren en un punto interior si △ es acutángulo", color="var(--c-curve-3)", allow_float=True)

    ly_h.raw(
        '<rect x="252" y="42" width="174" height="208" rx="10" '
        'fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>'
    )
    ly_h.label(339, 64, "Invariancia del Área", color="var(--c-curve-3)", font_size=9.2, weight="800", auto_place=False)
    ly_h.label(339, 92, "S = (a·h_a)/2 = (15·11,2)/2", color="var(--c-proc)", font_size=8.1, weight="800", auto_place=False)
    ly_h.label(339, 118, "S = (b·h_b)/2 = (14·12)/2", color="var(--c-curve-2)", font_size=8.1, weight="800", auto_place=False)
    ly_h.label(339, 144, "S = (c·h_c)/2 = (13·12,92)/2", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)
    ly_h.line(266, 164, 412, 164, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_h.label(339, 190, "S = 84 u^2  (constante)", color="var(--c-curve-2)", font_size=9.8, weight="800", auto_place=False)
    ly_h.label(339, 218, "Lado mayor ⇔ altura menor", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_h.label(339, 236, "a·h_a = b·h_b = c·h_c = 2S", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)

    return cv.render()


def render_sim_circunradio_heron() -> str:
    """Simulación 2: Área con circunradio (2R^2·senA·senB·senC y abc/(4R)) y Herón en △ 13-14-15."""
    cv = SvgCanvas(
        "sim_circunradio_heron",
        aria_label="Fórmulas de área con circunradio R y fórmula de Herón en el triángulo 13-14-15",
        formula_pill="S = 2R^2·sen(A)·sen(B)·sen(C)  •  R = 65/8 = 8,125 u ⇒ S = 84 u^2",
        formula_id="lblCircHeronFormula",
    )

    # Geometría común del △ 13-14-15 inscrito en circunferencia de radio R = 8.125 u
    # Con escala sc = 8.6 px/u: R_px = 69.875 px en centro O=(124, 146)
    # Coordenadas exactas: A = (-11.75?): calculemos vértices exactos en el círculo unitario
    # En △ 13-14-15: cos A = (14^2+15^2-13^2)/(2*14*15) = 252/420 = 3/5 -> A = 53.1301°, sen A = 4/5
    # cos B = (13^2+15^2-14^2)/(2*13*15) = 198/390 = 33/65 -> B = 59.4898°, sen B = 56/65
    # cos C = (13^2+14^2-15^2)/(2*13*14) = 140/364 = 5/13 -> C = 67.3801°, sen C = 12/13
    # Ángulos centrales desde O: ponemos base AC horizontal debajo de O:
    # B está en lo alto, ángulo central de AC = 2B = 118.98° -> C a -30.51°? No, en SVG +y abajo:
    # A=(cx - R*sin B, cy + R*cos B), C=(cx + R*sin B, cy + R*cos B), y ángulo AB respecto a AC = A:
    ocx, ocy = 122.0, 148.0
    sc = 8.6
    r_u = 65.0 / 8.0
    r_px = r_u * sc  # 69.875 px
    sin_b, cos_b = 56.0 / 65.0, 33.0 / 65.0
    # A abajo-izquierda, C abajo-derecha (AC horizontal: longitud 2*R*sin(B) = 2*(65/8)*(56/65) = 14 u!)
    ax = ocx - r_px * sin_b
    ay = ocy + r_px * cos_b
    cx = ocx + r_px * sin_b
    cy = ocy + r_px * cos_b
    # B arriba: ángulo desde O respecto a horizontal derecha: A está en 180° - 59.49°? Wait: cos(angA) = -sin(B), sin(angA) = +cos(B) -> angA = 90° + B = 149.49°
    # Desde C hacia A es 180°, C hacia B es 180° - C -> en círculo, B tiene angB = angA + 2C = 149.49° + 134.76° = 284.25° (en pantalla arriba-izquierda)
    ang_b = math.radians(90.0 + math.degrees(math.acos(cos_b)) + 2.0 * math.degrees(math.acos(5.0 / 13.0)))
    bx = ocx + r_px * math.cos(ang_b)
    by = ocy + r_px * math.sin(ang_b)

    # Modo 1: S = 2R^2 senA senB senC (Diap. 10)
    ly_cs = cv.add_layer("circ_sen_grp", visible=True)
    ly_cs.label(122, 24, "Circunradio R y tres ángulos (Diap. 10)", color="var(--c-curve-3)", font_size=9.1, weight="800", auto_place=False)
    ly_cs.circle(ocx, ocy, r_px, fill="none", stroke="var(--c-curve-3)", width=1.8, cls="curve-line")
    ly_cs.raw(f'<polygon points="{ax:.2f},{ay:.2f} {bx:.2f},{by:.2f} {cx:.2f},{cy:.2f}" fill="var(--fill-info)" stroke="none"/>')
    ly_cs.curve([(ax, ay), (bx, by), (cx, cy), (ax, ay)], color="var(--c-curve-2)", width=2.2)

    # Radio R desde O al punto del borde inferior-derecho (40°)
    rx_end = ocx + r_px * math.cos(math.radians(42.0))
    ry_end = ocy + r_px * math.sin(math.radians(42.0))
    ly_cs.line(ocx, ocy, rx_end, ry_end, stroke="var(--c-proc)", width=1.9, dashed=True, cls="guide-line", obstacle=False)
    ly_cs.label(ocx + 28.0, ocy + 14.0, "R", color="var(--c-proc)", font_size=9.2, weight="800", auto_place=False)
    ly_cs.label(ocx - 14.0, ocy - 11.0, "O", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)

    ly_cs.label(ax - 15.0, ay + 14.0, "A", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly_cs.label(bx - 4.0, by - 16.0, "B", color="var(--c-curve-2)", font_size=9.5, weight="800", auto_place=False)
    ly_cs.label(cx + 15.0, cy + 14.0, "C", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)

    ly_cs.interactive_pt(ocx, ocy, "Circuncentro O: circunradio R = 65/8 = 8,125 u", color="var(--c-proc)", allow_float=True)
    ly_cs.interactive_pt(ax, ay, "Vértice A (sen A = 4/5): a = 2R·sen(A) = 13 u", color="var(--c-curve-1)")
    ly_cs.interactive_pt(bx, by, "Vértice B (sen B = 56/65): b = 2R·sen(B) = 14 u", color="var(--c-curve-2)")
    ly_cs.interactive_pt(cx, cy, "Vértice C (sen C = 12/13): se multiplica directo en 2R^2·senA·senB·senC", color="var(--c-curve-1)")

    ly_cs.raw('<rect x="242" y="38" width="184" height="216" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_cs.label(334, 60, "Deducción desde a·b·senC/2", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_cs.label(334, 86, "a = 2R·sen(A),  b = 2R·sen(B)", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_cs.label(334, 110, "S = (2R·senA)(2R·senB)·senC / 2", color="var(--text-sub)", font_size=7.6, weight="700", auto_place=False)
    ly_cs.label(334, 134, "S = 2R^2·sen(A)·sen(B)·sen(C)", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_cs.line(256, 152, 412, 152, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_cs.label(334, 174, "En △ 13–14–15 (R = 65/8):", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_cs.label(334, 196, "2(65/8)^2·(4/5)(56/65)(12/13)", color="var(--c-proc)", font_size=8.1, weight="800", auto_place=False)
    ly_cs.label(334, 222, "S = 84 u^2", color="var(--c-curve-2)", font_size=10.2, weight="800", auto_place=False)
    ly_cs.label(334, 242, "Ojo: factor 2R^2 (no R^2)", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)

    # Modo 2: S = abc / (4R) (Diap. 16)
    ly_cl = cv.add_layer("circ_lados_grp", visible=False)
    ly_cl.label(122, 24, "Lados a, b, c y circunradio R (Diap. 16)", color="var(--c-curve-2)", font_size=9.1, weight="800", auto_place=False)
    ly_cl.circle(ocx, ocy, r_px, fill="none", stroke="var(--c-curve-3)", width=1.8, cls="curve-line")
    ly_cl.raw(f'<polygon points="{ax:.2f},{ay:.2f} {bx:.2f},{by:.2f} {cx:.2f},{cy:.2f}" fill="var(--fill-ok)" stroke="none"/>')
    ly_cl.curve([(ax, ay), (bx, by), (cx, cy), (ax, ay)], color="var(--c-curve-2)", width=2.4)
    ly_cl.line(ocx, ocy, rx_end, ry_end, stroke="var(--c-proc)", width=1.9, dashed=True, cls="guide-line", obstacle=False)

    ly_cl.label(ocx - 14.0, ocy - 11.0, "O", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)
    ly_cl.label(ocx + 38.0, ocy + 20.0, "R = 8,125", color="var(--c-proc)", font_size=8.0, weight="800", auto_place=False)
    ly_cl.label((ax + bx) * 0.5 - 16.0, (ay + by) * 0.5 - 4.0, "c = 15", color="var(--c-curve-3)", font_size=8.4, weight="800", anchor="end", auto_place=False)
    ly_cl.label((bx + cx) * 0.5 + 12.0, (by + cy) * 0.5 - 4.0, "a = 13", color="var(--c-curve-3)", font_size=8.4, weight="800", anchor="start", auto_place=False)
    ly_cl.label((ax + cx) * 0.5, ay + 18.0, "b = 14", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)

    ly_cl.interactive_pt(ocx, ocy, "Circuncentro O: R = abc/(4S) = (13·14·15)/(4·84) = 65/8 = 8,125 u", color="var(--c-proc)", allow_float=True)
    ly_cl.interactive_pt(bx, by, "Vértice B: sustituye sen(C) = c/(2R) en S = (ab/2)·sen(C)", color="var(--c-curve-2)")

    ly_cl.raw('<rect x="242" y="38" width="184" height="216" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_cl.label(334, 60, "Producto de lados / 4R", color="var(--c-curve-2)", font_size=9.0, weight="800", auto_place=False)
    ly_cl.label(334, 88, "S = (a·b/2)·sen(C)", color="var(--text-main)", font_size=8.5, weight="700", auto_place=False)
    ly_cl.label(334, 112, "Pero sen(C) = c / (2R)", color="var(--c-curve-3)", font_size=8.5, weight="800", auto_place=False)
    ly_cl.label(334, 138, "⇒  S = (a·b·c) / (4R)", color="var(--c-curve-2)", font_size=9.4, weight="800", auto_place=False)
    ly_cl.line(256, 156, 412, 156, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_cl.label(334, 178, "S = (13 × 14 × 15) / (4 × 65/8)", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_cl.label(334, 202, "S = 2730 / 32,5 = 84 u^2", color="var(--c-curve-2)", font_size=9.2, weight="800", auto_place=False)
    ly_cl.label(334, 232, "Trampa V/F: divide entre 4R, no 2R", color="var(--c-curve-1)", font_size=8.0, weight="800", auto_place=False)

    # Modo 3: Fórmula de Herón (Diap. 19)
    ly_he = cv.add_layer("heron_grp", visible=False)
    ly_he.label(122, 24, "Fórmula de Herón en △ 13–14–15 (Diap. 19)", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)

    ax3, ay3 = 34.0, 212.0
    cx3, cy3 = 216.0, 212.0
    bx3, by3 = 99.0, 56.0
    ly_he.raw(f'<polygon points="{ax3:.2f},{ay3:.2f} {bx3:.2f},{by3:.2f} {cx3:.2f},{cy3:.2f}" fill="var(--fill-warn)" stroke="none"/>')
    ly_he.curve([(ax3, ay3), (bx3, by3), (cx3, cy3), (ax3, ay3)], color="var(--c-proc)", width=2.4)

    ly_he.label(ax3 - 6.0, ay3 + 16.0, "A", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_he.label(bx3, by3 - 12.0, "B", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_he.label(cx3 + 6.0, cy3 + 16.0, "C", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_he.label(48.0, 126.0, "c = 13", color="var(--c-curve-3)", font_size=8.8, weight="800", anchor="end", auto_place=False)
    ly_he.label(176.0, 124.0, "a = 15", color="var(--c-curve-3)", font_size=8.8, weight="800", anchor="start", auto_place=False)
    ly_he.label(125.0, 234.0, "b = 14", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_he.label(122.0, 162.0, "p = 42/2 = 21", color="var(--c-proc)", font_size=8.6, weight="800", auto_place=False)

    ly_he.interactive_pt((ax3 + bx3) * 0.5, (ay3 + by3) * 0.5, "Diferencia p − c = 21 − 13 = 8 u", color="var(--c-curve-3)")
    ly_he.interactive_pt((bx3 + cx3) * 0.5, (by3 + cy3) * 0.5, "Diferencia p − a = 21 − 15 = 6 u", color="var(--c-curve-3)")
    ly_he.interactive_pt((ax3 + cx3) * 0.5, (ay3 + cy3) * 0.5, "Diferencia p − b = 21 − 14 = 7 u", color="var(--c-curve-3)")

    ly_he.raw('<rect x="242" y="38" width="184" height="216" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_he.label(334, 60, "Deducción por Semiángulos", color="var(--c-proc)", font_size=9.0, weight="800", auto_place=False)
    ly_he.label(334, 86, "S = (ab/2)·2·sen(C/2)·cos(C/2)", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)
    ly_he.label(334, 112, "S = √[ p(p − a)(p − b)(p − c) ]", color="var(--c-curve-2)", font_size=8.6, weight="800", auto_place=False)
    ly_he.line(256, 130, 412, 130, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_he.label(334, 152, "p = 21  (semiperímetro)", color="var(--c-proc)", font_size=8.5, weight="800", auto_place=False)
    ly_he.label(334, 174, "(p−a)=6, (p−b)=7, (p−c)=8", color="var(--text-sub)", font_size=8.2, weight="700", auto_place=False)
    ly_he.label(334, 198, "S = √(21 × 6 × 7 × 8) = √7056", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_he.label(334, 224, "S = 84 u^2", color="var(--c-curve-2)", font_size=10.2, weight="800", auto_place=False)
    ly_he.label(334, 243, "Exige p = (a+b+c)/2, nunca 2p", color="var(--c-curve-1)", font_size=7.9, weight="800", auto_place=False)

    return cv.render()


def render_sim_cotangentes_brocard() -> str:
    """Simulación 3: 1ra Relación Adicional (Cotangentes) y 2da Relación Adicional (Punto/Ángulo de Brocard)."""
    cv = SvgCanvas(
        "sim_cotangentes_brocard",
        aria_label="Relaciones de área con cotangentes de los ángulos interiores y ángulo de Brocard",
        formula_pill="cot(A) = (b^2 + c^2 − a^2)/(4S)  ⇔  S = (b^2 + c^2 − a^2)/(4·cot(A))",
        formula_id="lblCotBrocardFormula",
    )

    # Modo 1: 1ra Relación Adicional (Diap. 22)
    ly_cu = cv.add_layer("cot_unica_grp", visible=True)
    ly_cu.label(220, 24, "1ra Relación Adicional: área S y cotangentes (Diap. 22)", color="var(--text-main)", font_size=9.1, weight="800", auto_place=False)

    ax, ay = 34.0, 212.0
    cx, cy = 222.0, 212.0
    bx, by = 104.0, 62.0
    ly_cu.raw(f'<polygon points="{ax:.2f},{ay:.2f} {bx:.2f},{by:.2f} {cx:.2f},{cy:.2f}" fill="var(--fill-ok)" stroke="none"/>')
    ly_cu.curve([(ax, ay), (bx, by), (cx, cy), (ax, ay)], color="var(--c-curve-2)", width=2.3)
    ly_cu.angle_arc(ax, ay, cx, cy, bx, by, radius=24.0, label="A", color="var(--c-curve-1)")

    ly_cu.label(ax - 13.0, ay + 15.0, "A", color="var(--c-curve-1)", font_size=9.5, weight="800", auto_place=False)
    ly_cu.label(bx, by - 12.0, "B", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_cu.label(cx + 8.0, cy + 15.0, "C", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_cu.label(58.0, 128.0, "c", color="var(--c-curve-3)", font_size=9.4, weight="800", auto_place=False)
    ly_cu.label(172.0, 128.0, "a", color="var(--c-curve-1)", font_size=9.4, weight="800", auto_place=False)
    ly_cu.label(128.0, 229.0, "b", color="var(--c-curve-3)", font_size=9.4, weight="800", auto_place=False)
    ly_cu.label(124.0, 152.0, "S_ABC = S", color="var(--c-curve-2)", font_size=9.5, weight="800", auto_place=False)

    ly_cu.interactive_pt(ax, ay, "Ángulo A: adyacentes b, c suman (+b^2 + c^2); opuesto a resta (−a^2)", color="var(--c-curve-1)")
    ly_cu.interactive_pt((bx + cx) * 0.5, (by + cy) * 0.5, "Lado opuesto a: aparece con signo negativo en cot(A) = (b^2 + c^2 − a^2)/(4S)", color="var(--c-curve-1)")

    ly_cu.raw('<rect x="242" y="42" width="184" height="208" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_cu.label(334, 64, "Truco 2bc·cos(A) / 2bc·sen(A)", color="var(--c-curve-3)", font_size=8.6, weight="800", auto_place=False)
    ly_cu.label(334, 92, "2bc·cos(A) = b^2 + c^2 − a^2", color="var(--text-main)", font_size=8.3, weight="700", auto_place=False)
    ly_cu.label(334, 114, "2bc·sen(A) = 4S", color="var(--c-curve-2)", font_size=8.5, weight="800", auto_place=False)
    ly_cu.line(256, 132, 412, 132, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_cu.label(334, 154, "S = (b^2 + c^2 − a^2) / (4·cot A)", color="var(--c-curve-1)", font_size=8.2, weight="800", auto_place=False)
    ly_cu.label(334, 178, "S = (a^2 + c^2 − b^2) / (4·cot B)", color="var(--c-curve-3)", font_size=8.2, weight="800", auto_place=False)
    ly_cu.label(334, 202, "S = (a^2 + b^2 − c^2) / (4·cot C)", color="var(--c-curve-2)", font_size=8.2, weight="800", auto_place=False)
    ly_cu.label(334, 230, "Signo (−): siempre el lado opuesto", color="var(--c-proc)", font_size=8.0, weight="800", auto_place=False)

    # Modo 2: Sumas y diferencias por pares (Diap. 23-24)
    ly_cp = cv.add_layer("cot_pares_grp", visible=False)
    ly_cp.label(220, 24, "Identidades derivadas de cotangentes y área S (Diap. 23–24)", color="var(--text-main)", font_size=8.9, weight="800", auto_place=False)

    # Tres paneles claros (height 64 each, well inside <=120 check with >=20px pad)
    ly_cp.raw('<rect x="20" y="38" width="194" height="106" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-2)" stroke-width="1.3"/>')
    ly_cp.label(117, 58, "Sumas por pares (÷ 2S)", color="var(--c-curve-2)", font_size=8.9, weight="800", auto_place=False)
    ly_cp.label(117, 82, "cot(A) + cot(B) = c^2 / (2S)", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_cp.label(117, 104, "cot(B) + cot(C) = a^2 / (2S)", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)
    ly_cp.label(117, 126, "cot(C) + cot(A) = b^2 / (2S)", color="var(--text-main)", font_size=8.4, weight="700", auto_place=False)

    ly_cp.raw('<rect x="226" y="38" width="194" height="106" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-1)" stroke-width="1.3"/>')
    ly_cp.label(323, 58, "Diferencias por pares (÷ 2S)", color="var(--c-curve-1)", font_size=8.9, weight="800", auto_place=False)
    ly_cp.label(323, 82, "cot(A) − cot(B) = (b^2 − a^2)/(2S)", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_cp.label(323, 104, "cot(B) − cot(C) = (c^2 − b^2)/(2S)", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_cp.label(323, 126, "cot(C) − cot(A) = (a^2 − c^2)/(2S)", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)

    ly_cp.raw('<rect x="20" y="156" width="400" height="106" rx="10" fill="var(--bg-header)" stroke="var(--c-curve-3)" stroke-width="1.3"/>')
    ly_cp.label(220, 178, "Suma total y aplicación oficial (Diap. 23–24, Problema 14)", color="var(--c-curve-3)", font_size=8.8, weight="800", auto_place=False)
    ly_cp.label(220, 202, "cot(A) + cot(B) + cot(C) = (a^2 + b^2 + c^2) / (4S)", color="var(--c-proc)", font_size=8.8, weight="800", auto_place=False)
    ly_cp.label(220, 226, "E = [a^2(b^2 − a^2)] / [(cot A − cot B)(cot B + cot C)]", color="var(--text-main)", font_size=8.2, weight="700", auto_place=False)
    ly_cp.label(220, 248, "= [a^2(b^2 − a^2)] / [((b^2−a^2)/(2S))·(a^2/(2S))] = 4S^2", color="var(--c-curve-2)", font_size=8.3, weight="800", auto_place=False)

    ly_cp.interactive_pt(220, 91, "En cot(A) − cot(B) = (b^2 − a^2)/(2S), el minuendo es b^2 (lado opuesto a B)", color="var(--c-curve-1)", allow_float=True)

    # Modo 3: 2da Relación Adicional — Punto y Ángulo de Brocard (Diap. 25-26)
    ly_br = cv.add_layer("brocard_grp", visible=False)
    ly_br.label(126, 24, "Punto de Brocard P y ángulo θ (Diap. 25)", color="var(--c-curve-4)", font_size=8.9, weight="800", auto_place=False)

    axb, ayb = 34.0, 212.0
    cxb, cyb = 224.0, 212.0
    bxb, byb = 118.0, 60.0
    sa = math.hypot(bxb - cxb, byb - cyb)
    sb = math.hypot(axb - cxb, ayb - cyb)
    sc = math.hypot(axb - bxb, ayb - byb)
    wa, wb, wc = 1.0 / (sb * sb), 1.0 / (sc * sc), 1.0 / (sa * sa)
    wtot = wa + wb + wc
    pxb = (wa * axb + wb * bxb + wc * cxb) / wtot
    pyb = (wa * ayb + wb * byb + wc * cyb) / wtot

    ly_br.raw(f'<polygon points="{axb:.2f},{ayb:.2f} {bxb:.2f},{byb:.2f} {cxb:.2f},{cyb:.2f}" fill="var(--fill-purple)" stroke="none"/>')
    ly_br.curve([(axb, ayb), (bxb, byb), (cxb, cyb), (axb, ayb)], color="var(--c-curve-3)", width=2.3)
    ly_br.line(axb, ayb, pxb, pyb, stroke="var(--c-proc)", width=1.8, dashed=True, cls="guide-line", obstacle=False)
    ly_br.line(bxb, byb, pxb, pyb, stroke="var(--c-proc)", width=1.8, dashed=True, cls="guide-line", obstacle=False)
    ly_br.line(cxb, cyb, pxb, pyb, stroke="var(--c-proc)", width=1.8, dashed=True, cls="guide-line", obstacle=False)

    ly_br.angle_arc(axb, ayb, bxb, byb, pxb, pyb, radius=30.0, label="θ", color="var(--c-curve-1)")
    ly_br.angle_arc(bxb, byb, cxb, cyb, pxb, pyb, radius=28.0, label="θ", color="var(--c-curve-1)")
    ly_br.angle_arc(cxb, cyb, axb, ayb, pxb, pyb, radius=30.0, label="θ", color="var(--c-curve-1)")

    ly_br.label(axb - 8.0, ayb + 15.0, "A", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_br.label(bxb, byb - 12.0, "B", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_br.label(cxb + 8.0, cyb + 15.0, "C", color="var(--text-main)", font_size=9.5, weight="800", auto_place=False)
    ly_br.label(pxb, pyb - 15.0, "P", color="var(--c-curve-4)", font_size=9.5, weight="800", auto_place=False)

    ly_br.interactive_pt(pxb, pyb, "Punto de Brocard P: verifica ∠PAB = ∠PBC = ∠PCA = θ", color="var(--c-curve-4)", allow_float=True)

    ly_br.raw('<rect x="242" y="38" width="184" height="216" rx="10" fill="var(--bg-header)" stroke="var(--border-soft)" stroke-width="1.2"/>')
    ly_br.label(334, 60, "Ángulo de Brocard (θ)", color="var(--c-curve-4)", font_size=9.1, weight="800", auto_place=False)
    ly_br.label(334, 86, "cot(θ) = cot(A) + cot(B) + cot(C)", color="var(--text-main)", font_size=8.1, weight="700", auto_place=False)
    ly_br.label(334, 110, "= (a^2 + b^2 + c^2) / (4S)", color="var(--c-curve-2)", font_size=8.8, weight="800", auto_place=False)
    ly_br.line(256, 128, 412, 128, stroke="var(--border)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
    ly_br.label(334, 148, "Problema 15 (lados 5, 7, 8):", color="var(--c-curve-3)", font_size=8.4, weight="800", auto_place=False)
    ly_br.label(334, 170, "p = 10  ⇒  S = √(10·5·3·2) = 10√3", color="var(--text-main)", font_size=8.0, weight="700", auto_place=False)
    ly_br.label(334, 192, "a^2+b^2+c^2 = 49+64+25 = 138", color="var(--text-sub)", font_size=8.1, weight="700", auto_place=False)
    ly_br.label(334, 216, "cot(θ) = 138 / (40√3)", color="var(--c-proc)", font_size=8.4, weight="800", auto_place=False)
    ly_br.label(334, 240, "20·cot(θ) = 23√3", color="var(--c-curve-2)", font_size=9.4, weight="800", auto_place=False)

    return cv.render()


AREA_SENO_JS = r"""
(() => {
  function updateAreaSeno() {
    const cEl = document.getElementById('sld_ang_c');
    if (!cEl || !window.SvgPlot2D) return;
    const deg = Math.round(parseFloat(cEl.value));
    const valLbl = document.getElementById('sld_ang_c_val');
    if (valLbl) valLbl.textContent = `${deg}°`;

    const cx = 112.0, cy = 206.0;
    const ax = 248.0, ay = 206.0;
    const sc = 17.0;
    const a_u = 6.0, b_u = 8.0;
    const rad = (deg * Math.PI) / 180.0;
    const sinC = Math.sin(rad);
    const cosC = Math.cos(rad);
    const bx = cx + a_u * sc * cosC;
    const by = cy - a_u * sc * sinC;
    const hx = bx, hy = cy;
    const hb = a_u * sinC;
    const area = 0.5 * a_u * b_u * sinC;

    const poly = document.getElementById('triSenoPoly');
    const sideA = document.getElementById('triSenoSideA');
    const sideC = document.getElementById('triSenoSideC');
    const alt = document.getElementById('triSenoAlt');
    const ext = document.getElementById('triSenoExt');
    const rt = document.getElementById('triSenoRt');
    const arc = document.getElementById('triSenoArc');
    const bLbl = document.getElementById('triSenoBLbl');
    const hLbl = document.getElementById('triSenoHLbl');
    const hbLbl = document.getElementById('triSenoHbLbl');
    const angLbl = document.getElementById('triSenoAngLbl');
    const ptB = document.getElementById('triSenoPtB');

    if (poly) poly.setAttribute('points', `${ax.toFixed(2)},${ay.toFixed(2)} ${bx.toFixed(2)},${by.toFixed(2)} ${cx.toFixed(2)},${cy.toFixed(2)}`);
    if (sideA) { sideA.setAttribute('x2', bx.toFixed(2)); sideA.setAttribute('y2', by.toFixed(2)); }
    if (sideC) { sideC.setAttribute('x1', bx.toFixed(2)); sideC.setAttribute('y1', by.toFixed(2)); }
    if (alt) {
      alt.setAttribute('x1', bx.toFixed(2)); alt.setAttribute('y1', by.toFixed(2));
      alt.setAttribute('x2', hx.toFixed(2)); alt.setAttribute('y2', hy.toFixed(2));
    }
    if (ext) {
      if (deg > 90) {
        ext.setAttribute('visibility', 'visible');
        ext.setAttribute('x1', hx.toFixed(2)); ext.setAttribute('y1', cy.toFixed(2));
        ext.setAttribute('x2', cx.toFixed(2)); ext.setAttribute('y2', cy.toFixed(2));
      } else {
        ext.setAttribute('visibility', 'hidden');
      }
    }
    if (rt) {
      const sgn = deg >= 90 ? 1.0 : -1.0;
      rt.setAttribute('points', `${hx.toFixed(2)},${(hy - 8).toFixed(2)} ${(hx + sgn * 8).toFixed(2)},${(hy - 8).toFixed(2)} ${(hx + sgn * 8).toFixed(2)},${hy.toFixed(2)}`);
    }
    if (arc) {
      const rArc = 24.0;
      const ax2 = cx + rArc * cosC;
      const ay2 = cy - rArc * sinC;
      arc.setAttribute('d', `M ${(cx + rArc).toFixed(2)} ${cy.toFixed(2)} A ${rArc.toFixed(2)} ${rArc.toFixed(2)} 0 0 0 ${ax2.toFixed(2)} ${ay2.toFixed(2)}`);
    }
    if (ptB) SvgPlot2D.movePt(ptB, bx, by);
    if (bLbl) { bLbl.textContent = 'B'; SvgPlot2D.clampLabel(bLbl, bx, by - 15.0, 18, 250, 38, 200); }
    if (hLbl) {
      if (deg === 90) {
        hLbl.setAttribute('visibility', 'hidden');
      } else {
        hLbl.setAttribute('visibility', 'visible');
        const hLblX = deg > 90 ? Math.min(hx - 4.0, cx - 22.0) : hx;
        SvgPlot2D.clampLabel(hLbl, hLblX, hy + 15.0, 14, 250, 212, 232);
      }
    }
    const hbStr = hb.toFixed(2).replace('.', ',');
    const sinStr = sinC.toFixed(3).replace('.', ',');
    const sStr = area.toFixed(2).replace('.', ',');
    if (hbLbl) {
      hbLbl.innerHTML = `h<tspan dy="2.1" font-size="6.0">b</tspan><tspan dy="-2.1">&#8203;</tspan> = ${hbStr}`;
      if (deg > 90) {
        hbLbl.setAttribute('text-anchor', 'end');
        SvgPlot2D.clampLabel(hbLbl, hx - 6.0, (by + hy) * 0.5, 52, 110, 58, 194);
      } else {
        const hbX = hx > 180 ? hx - 54.0 : hx + 6.0;
        hbLbl.setAttribute('text-anchor', 'start');
        SvgPlot2D.clampLabel(hbLbl, hbX, (by + hy) * 0.5, 16, 202, 58, 194);
      }
    }
    if (angLbl) {
      angLbl.textContent = `${deg}°`;
      const axLbl = deg > 110 ? cx + 22.0 : cx + 30.0;
      SvgPlot2D.clampLabel(angLbl, axLbl, cy - 10.0, 120, 232, 175, 200);
    }

    const infoC = document.getElementById('triSenoInfoC');
    const infoHb = document.getElementById('triSenoInfoHb');
    const infoS = document.getElementById('triSenoInfoS');
    const infoType = document.getElementById('triSenoInfoType');
    if (infoC) infoC.textContent = `C = ${deg}°  •  sen(C) = ${sinStr}`;
    if (infoHb) infoHb.innerHTML = `h<tspan dy="2.2" font-size="6.3">b</tspan><tspan dy="-2.2">&#8203;</tspan> = a·sen(C) = ${hbStr} u`;
    if (infoS) infoS.textContent = `S = ${sStr} u²`;
    if (infoType) {
      if (deg < 90) infoType.textContent = 'C agudo: pie H interior a AC';
      else if (deg === 90) infoType.textContent = 'C = 90°: H coincide con C (área máx.)';
      else infoType.textContent = 'C obtuso: H cae en prolongación';
    }

    const grp = document.getElementById('area_seno_grp');
    const pill = document.getElementById('lblAreaSenoFormula');
    if (pill && (!grp || grp.style.display !== 'none')) {
      pill.innerHTML = `a = 6 u, b = 8 u, C = ${deg}°  •  h<tspan dy="2.2" font-size="6.6">b</tspan><tspan dy="-2.2">&#8203;</tspan> = ${hbStr} u  ⇒  S = ${sStr} u²`;
    }
  }

  window.FICHA_CONTROLLERS = window.FICHA_CONTROLLERS || {};
  window.FICHA_CONTROLLERS['area_seno'] = updateAreaSeno;
  const sld = document.getElementById('sld_ang_c');
  if (sld) {
    sld.addEventListener('input', updateAreaSeno);
    updateAreaSeno();
  }
})();
"""


FIGURE_RENDERERS: dict[str, Any] = {
    "sim_fundamental_seno": render_sim_fundamental_seno,
    "sim_circunradio_heron": render_sim_circunradio_heron,
    "sim_cotangentes_brocard": render_sim_cotangentes_brocard,
}

CONTROLLERS_JS: dict[str, str] = {
    "area_seno": AREA_SENO_JS,
}
