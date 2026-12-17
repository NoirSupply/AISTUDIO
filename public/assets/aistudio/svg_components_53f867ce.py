#!/usr/bin/env python3
"""
svg_components.py — Librería determinista de componentes SVG (viewBox="0 0 440 315")
con colocación anti-solape automática y micro-motor JS compartido SvgPlot2D.
"""
from __future__ import annotations

import html
import math
import re
from dataclasses import dataclass
from typing import Callable, Iterable, Optional, Sequence, Tuple

SAFE_BOUNDS = (8.0, 14.0, 432.0, 304.0)  # xmin, ymin, xmax, ymax


def _esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def sanitize_svg_text(text: str) -> str:
    """Elimina glifos riesgosos en móvil y reemplaza '-' ASCII por signo menos tipográfico en prefijos numéricos."""
    s = str(text)
    s = s.replace("⟂", "⊥")
    # Reemplazar subíndices Unicode extendidos riesgosos por texto simple
    repl_sub = str.maketrans("ₐₑₒₓᵢⱼ", "aeoxij")
    s = s.translate(repl_sub)
    return s


def svg_math_tspans(text: str, base_size: float = 9.8) -> str:
    """
    Convierte notación simple con '_' y '^' (ej. 'F_12', 'K_E', 'd^2', 'V_A - V_B')
    en <tspan> seguros sin guiones bajos visibles ni marcas combinantes.
    """
    text = sanitize_svg_text(text)
    sub_size = round(base_size * 0.74, 1)
    parts: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ("_", "^") and i + 1 < n:
            is_sub = ch == "_"
            if text[i + 1] == "{":
                end = text.find("}", i + 2)
                if end != -1:
                    token = text[i + 2 : end]
                    i = end + 1
                else:
                    token = text[i + 1]
                    i += 2
            else:
                # Consumir grupo alfanumérico corto (ej. _12, _AB, ^2, ^+)
                j = i + 1
                while j < n and (text[j].isalnum() or text[j] in "+-"):
                    j += 1
                token = text[i + 1 : j]
                i = j
            dy1 = "2.5" if is_sub else "-3.2"
            dy2 = "-2.5" if is_sub else "3.2"
            parts.append(
                f'<tspan dy="{dy1}" font-size="{sub_size}">{_esc(token)}</tspan>'
                f'<tspan dy="{dy2}" font-size="{base_size}">&#8203;</tspan>'
            )
            continue
        # Texto normal hasta próximo _ o ^
        j = i
        while j < n and text[j] not in ("_", "^"):
            j += 1
        parts.append(_esc(text[i:j]))
        i = j
    return "".join(parts)


def estimate_text_width(text: str, font_size: float = 9.5) -> float:
    clean = re.sub(r"[_^{}]", "", str(text))
    # Estimación conservadora para sans/mono en Linux & Windows
    wide = sum(1 for c in clean if c in "WMQGÓÁÉÍÚÑmw")
    narrow = sum(1 for c in clean if c in "iljt.,:|!1 ")
    normal = max(0, len(clean) - wide - narrow)
    return (wide * 0.78 + normal * 0.62 + narrow * 0.34) * font_size + 4.0


@dataclass
class WorldTransform:
    xmin: float
    xmax: float
    ymin: float
    ymax: float
    px0: float = 58.0
    py0: float = 28.0
    px1: float = 412.0
    py1: float = 256.0

    def to_px(self, x: float, y: float) -> Tuple[float, float]:
        ux = (x - self.xmin) / (self.xmax - self.xmin) if self.xmax != self.xmin else 0.5
        uy = (y - self.ymin) / (self.ymax - self.ymin) if self.ymax != self.ymin else 0.5
        px = self.px0 + ux * (self.px1 - self.px0)
        py = self.py1 - uy * (self.py1 - self.py0)
        return round(px, 2), round(py, 2)

    def to_world(self, px: float, py: float) -> Tuple[float, float]:
        ux = (px - self.px0) / (self.px1 - self.px0)
        uy = (self.py1 - py) / (self.py1 - self.py0)
        return self.xmin + ux * (self.xmax - self.xmin), self.ymin + uy * (self.ymax - self.ymin)


class LabelPlacer:
    """Coloca etiquetas evitando solapamientos con otras etiquetas, cargas y segmentos."""

    def __init__(self, bounds: Tuple[float, float, float, float] = SAFE_BOUNDS) -> None:
        self.bounds = bounds
        self.boxes: list[Tuple[float, float, float, float]] = []
        self.segments: list[Tuple[float, float, float, float]] = []

    def add_obstacle_box(self, x0: float, y0: float, x1: float, y1: float, pad: float = 3.0) -> None:
        self.boxes.append((x0 - pad, y0 - pad, x1 + pad, y1 + pad))

    def add_obstacle_circle(self, cx: float, cy: float, r: float, pad: float = 4.0) -> None:
        self.add_obstacle_box(cx - r, cy - r, cx + r, cy + r, pad=pad)

    def add_obstacle_segment(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.segments.append((x1, y1, x2, y2))

    @staticmethod
    def _bbox_for_anchor(x: float, y: float, w: float, h: float, anchor: str) -> Tuple[float, float, float, float]:
        if anchor == "start":
            x0, x1 = x, x + w
        elif anchor == "end":
            x0, x1 = x - w, x
        else:
            x0, x1 = x - w / 2.0, x + w / 2.0
        # En SVG baseline y está cerca de la parte inferior del texto
        y0, y1 = y - h * 0.85, y + h * 0.22
        return x0, y0, x1, y1

    @staticmethod
    def _seg_intersects_box(x1: float, y1: float, x2: float, y2: float, box: Tuple[float, float, float, float]) -> bool:
        bx0, by0, bx1, by1 = box
        dx, dy = x2 - x1, y2 - y1
        t0, t1 = 0.0, 1.0
        for p, q in ((-dx, x1 - bx0), (dx, bx1 - x1), (-dy, y1 - by0), (dy, by1 - y1)):
            if p == 0:
                if q < 0:
                    return False
            else:
                r = q / p
                if p < 0:
                    if r > t1:
                        return False
                    t0 = max(t0, r)
                else:
                    if r < t0:
                        return False
                    t1 = min(t1, r)
        return t0 <= t1

    def _score_box(self, box: Tuple[float, float, float, float]) -> float:
        bx0, by0, bx1, by1 = box
        xmin, ymin, xmax, ymax = self.bounds
        score = 0.0
        # Penalización fuerte por salir de caja segura
        if bx0 < xmin:
            score += (xmin - bx0) * 150.0 + 500.0
        if bx1 > xmax:
            score += (bx1 - xmax) * 150.0 + 500.0
        if by0 < ymin:
            score += (ymin - by0) * 150.0 + 500.0
        if by1 > ymax:
            score += (by1 - ymax) * 150.0 + 500.0

        for ox0, oy0, ox1, oy1 in self.boxes:
            ow = min(bx1, ox1) - max(bx0, ox0)
            oh = min(by1, oy1) - max(by0, oy0)
            if ow > 0 and oh > 0:
                score += ow * oh * 12.0 + 180.0

        for sx1, sy1, sx2, sy2 in self.segments:
            if self._seg_intersects_box(sx1, sy1, sx2, sy2, box):
                score += 65.0
        return score

    def place(
        self,
        ax: float,
        ay: float,
        text: str,
        font_size: float = 9.5,
        anchor: str = "middle",
        preferred_dx: float = 0.0,
        preferred_dy: float = -12.0,
        extra_h: float = 0.0,
        register: bool = True,
    ) -> Tuple[float, float, str]:
        w = estimate_text_width(text, font_size)
        h = font_size * 1.28 + extra_h
        candidates: list[Tuple[float, float, str, float]] = [
            (preferred_dx, preferred_dy, anchor, 0.0),
            (0.0, -16.0, "middle", 1.0),
            (0.0, 20.0, "middle", 1.5),
            (16.0, 4.0, "start", 2.0),
            (-16.0, 4.0, "end", 2.0),
            (16.0, -14.0, "start", 3.0),
            (-16.0, -14.0, "end", 3.0),
            (16.0, 20.0, "start", 3.5),
            (-16.0, 20.0, "end", 3.5),
            (0.0, -28.0, "middle", 5.0),
            (0.0, 32.0, "middle", 5.5),
            (28.0, 4.0, "start", 6.5),
            (-28.0, 4.0, "end", 6.5),
        ]

        best_choice = (ax + preferred_dx, ay + preferred_dy, anchor)
        best_score = float("inf")

        for dx, dy, anc, dist_pen in candidates:
            cx, cy = ax + dx, ay + dy
            # Sujetar dentro de bounds antes de evaluar
            xmin, ymin, xmax, ymax = self.bounds
            if anc == "start":
                cx = max(xmin, min(xmax - w, cx))
            elif anc == "end":
                cx = max(xmin + w, min(xmax, cx))
            else:
                cx = max(xmin + w / 2.0, min(xmax - w / 2.0, cx))
            cy = max(ymin + h * 0.85, min(ymax - h * 0.22, cy))

            box = self._bbox_for_anchor(cx, cy, w, h, anc)
            sc = self._score_box(box) + dist_pen
            if sc < best_score:
                best_score = sc
                best_choice = (round(cx, 2), round(cy, 2), anc)
                if sc <= 1.5:
                    break

        if register:
            bx = self._bbox_for_anchor(best_choice[0], best_choice[1], w, h, best_choice[2])
            self.add_obstacle_box(*bx, pad=2.5)
        return best_choice


class SvgLayer:
    """Agrupador de elementos SVG con su propio LabelPlacer opcional o compartido."""

    def __init__(self, canvas: "SvgCanvas", group_id: Optional[str] = None, visible: bool = True) -> None:
        self.canvas = canvas
        self.group_id = group_id
        self.visible = visible
        self.items: list[str] = []
        self.placer = LabelPlacer(SAFE_BOUNDS)
        if canvas.formula_pill:
            # Reservar banda inferior de la píldora de fórmula
            self.placer.add_obstacle_box(10.0, 279.0, 430.0, 308.0, pad=2.0)

    def raw(self, svg_frag: str) -> None:
        self.items.append(svg_frag)

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        stroke: str = "var(--axis)",
        width: float = 1.6,
        dashed: bool = False,
        dash_array: str = "4,3",
        cls: str = "guide-line",
        opacity: Optional[float] = None,
        obstacle: bool = True,
    ) -> None:
        attrs = [
            f'x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}"',
            f'stroke="{stroke}" stroke-width="{width}"',
            f'class="{cls}"' if cls else "",
            f'stroke-dasharray="{dash_array}"' if dashed else "",
            f'opacity="{opacity}"' if opacity is not None else "",
        ]
        self.items.append(f'<line {" ".join(a for a in attrs if a)}/>')
        if obstacle:
            self.placer.add_obstacle_segment(x1, y1, x2, y2)

    def arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = "var(--c-curve-1)",
        width: float = 2.4,
        head: float = 8.0,
        dashed: bool = False,
        cls: str = "arrow-line",
    ) -> None:
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 1.0:
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        bx, by = x2 - ux * head, y2 - uy * head
        p1x, p1y = bx + nx * (head * 0.48), by + ny * (head * 0.48)
        p2x, p2y = bx - nx * (head * 0.48), by - ny * (head * 0.48)
        dash_attr = ' stroke-dasharray="4,3"' if dashed else ""
        self.items.append(
            f'<line class="{cls}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{bx:.2f}" y2="{by:.2f}" '
            f'stroke="{color}" stroke-width="{width}" fill="none"{dash_attr}/>'
        )
        self.items.append(
            f'<polygon points="{x2:.2f},{y2:.2f} {p1x:.2f},{p1y:.2f} {p2x:.2f},{p2y:.2f}" fill="{color}"/>'
        )
        self.placer.add_obstacle_segment(x1, y1, x2, y2)

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: str = "none",
        stroke: str = "var(--c-curve-3)",
        width: float = 1.6,
        dashed: bool = False,
        cls: str = "curve-line",
        opacity: Optional[float] = None,
    ) -> None:
        attrs = [
            f'cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}"',
            f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"',
            f'class="{cls}"' if cls else "",
            'stroke-dasharray="4,3"' if dashed else "",
            f'opacity="{opacity}"' if opacity is not None else "",
        ]
        self.items.append(f'<circle {" ".join(a for a in attrs if a)}/>')

    def curve(
        self,
        pts_px: Sequence[Tuple[float, float]],
        color: str = "var(--c-curve-3)",
        width: float = 2.4,
        dashed: bool = False,
        fill: str = "none",
        cls: str = "curve-line",
        mid_arrow: bool = False,
        arrow_at: float = 0.55,
        obstacle: bool = False,
    ) -> None:
        if len(pts_px) < 2:
            return
        d_parts = [f"M {pts_px[0][0]:.2f} {pts_px[0][1]:.2f}"]
        for x, y in pts_px[1:]:
            d_parts.append(f"L {x:.2f} {y:.2f}")
        dash_attr = ' stroke-dasharray="4,3"' if dashed else ""
        self.items.append(
            f'<path class="{cls}" d="{" ".join(d_parts)}" fill="{fill}" stroke="{color}" '
            f'stroke-width="{width}"{dash_attr}/>'
        )
        if obstacle:
            for k in range(len(pts_px) - 1):
                self.placer.add_obstacle_segment(
                    pts_px[k][0], pts_px[k][1], pts_px[k + 1][0], pts_px[k + 1][1]
                )
        if mid_arrow and len(pts_px) >= 4:
            idx = max(1, min(len(pts_px) - 2, int(len(pts_px) * arrow_at)))
            ax1, ay1 = pts_px[idx - 1]
            ax2, ay2 = pts_px[idx + 1]
            dx, dy = ax2 - ax1, ay2 - ay1
            L = math.hypot(dx, dy)
            if L > 1e-3:
                ux, uy = dx / L, dy / L
                nx, ny = -uy, ux
                mx, my = pts_px[idx]
                hd = 6.8
                tip = (mx + ux * hd * 0.55, my + uy * hd * 0.55)
                b1 = (mx - ux * hd * 0.45 + nx * hd * 0.44, my - uy * hd * 0.45 + ny * hd * 0.44)
                b2 = (mx - ux * hd * 0.45 - nx * hd * 0.44, my - uy * hd * 0.45 - ny * hd * 0.44)
                self.items.append(
                    f'<polygon points="{tip[0]:.2f},{tip[1]:.2f} {b1[0]:.2f},{b1[1]:.2f} {b2[0]:.2f},{b2[1]:.2f}" fill="{color}"/>'
                )

    def label(
        self,
        ax: float,
        ay: float,
        text: str,
        color: str = "var(--text-main)",
        font_size: float = 9.5,
        weight: str = "700",
        anchor: str = "middle",
        dx: float = 0.0,
        dy: float = 0.0,
        auto_place: bool = True,
        cls: str = "svg-lbl",
        vec_arrow: bool = False,
        font_style: str = "normal",
    ) -> Tuple[float, float]:
        if auto_place:
            tx, ty, anc = self.placer.place(
                ax, ay, text, font_size=font_size, anchor=anchor,
                preferred_dx=dx, preferred_dy=dy,
                extra_h=4.0 if vec_arrow else 0.0,
            )
        else:
            tx, ty, anc = ax + dx, ay + dy, anchor
            w = estimate_text_width(text, font_size)
            h = font_size * 1.25
            self.placer.add_obstacle_box(*self.placer._bbox_for_anchor(tx, ty, w, h, anc), pad=2.0)

        inner = svg_math_tspans(text, base_size=font_size)
        style_attr = f' font-style="{font_style}"' if font_style != "normal" else ""
        self.items.append(
            f'<text class="{cls}" x="{tx:.2f}" y="{ty:.2f}" text-anchor="{anc}" '
            f'fill="{color}" font-size="{font_size}" font-weight="{weight}"{style_attr}>{inner}</text>'
        )
        if vec_arrow:
            # Dibujar flecha vectorial vectorial SVG limpia encima del primer carácter
            w = estimate_text_width(text, font_size)
            if anc == "middle":
                vx0 = tx - min(w * 0.4, 5.5)
            elif anc == "start":
                vx0 = tx + 1.0
            else:
                vx0 = tx - w + 1.0
            vy = ty - font_size * 0.96
            vx1 = vx0 + 8.5
            self.items.append(
                f'<path class="arrow-line" d="M {vx0:.2f} {vy:.2f} L {vx1:.2f} {vy:.2f} '
                f'M {vx1-2.5:.2f} {vy-2.1:.2f} L {vx1:.2f} {vy:.2f} L {vx1-2.5:.2f} {vy+2.1:.2f}" '
                f'stroke="{color}" stroke-width="1.25" fill="none"/>'
            )
        return tx, ty

    def charge(
        self,
        cx: float,
        cy: float,
        sign: int,
        label: str = "",
        r: float = 13.0,
        color: Optional[str] = None,
        label_dx: float = 0.0,
        label_dy: float = -18.0,
        vec_label: bool = False,
    ) -> None:
        if color is None:
            color = "var(--c-curve-1)" if sign > 0 else ("var(--c-curve-3)" if sign < 0 else "var(--text-sub)")
        fill = "var(--fill-forbid)" if sign > 0 else ("var(--fill-info)" if sign < 0 else "var(--bg-pill)")
        self.items.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r + 4:.2f}" fill="{color}" opacity="0.12"/>'
        )
        self.items.append(
            f'<circle class="curve-line" cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" stroke="{color}" stroke-width="2.1"/>'
        )
        arm = r * 0.44
        if sign != 0:
            self.items.append(
                f'<line class="arrow-line" x1="{cx - arm:.2f}" y1="{cy:.2f}" x2="{cx + arm:.2f}" y2="{cy:.2f}" stroke="{color}" stroke-width="2.3"/>'
            )
            if sign > 0:
                self.items.append(
                    f'<line class="arrow-line" x1="{cx:.2f}" y1="{cy - arm:.2f}" x2="{cx:.2f}" y2="{cy + arm:.2f}" stroke="{color}" stroke-width="2.3"/>'
                )
        else:
            self.items.append(
                f'<text class="svg-lbl" x="{cx:.2f}" y="{cy + 3.5:.2f}" text-anchor="middle" fill="{color}" font-size="10.5" font-weight="800">0</text>'
            )
        self.placer.add_obstacle_circle(cx, cy, r, pad=4.0)
        if label:
            self.label(
                cx, cy, label, color=color, font_size=9.8, weight="800",
                dx=label_dx, dy=label_dy, vec_arrow=vec_label
            )

    def box_pill(
        self,
        cx: float,
        cy: float,
        text: str,
        bg: str = "var(--bg-header)",
        border: str = "var(--border)",
        text_color: str = "var(--text-main)",
        font_size: float = 9.0,
        min_width: float = 68.0,
        height: float = 22.0,
        text_id: Optional[str] = None,
    ) -> Tuple[float, float, float, float]:
        # Garantiza holgura >= 20px requerida por qa_lab_runtime.py
        tw = estimate_text_width(text, font_size)
        w = max(min_width, tw + 30.0)
        x = max(8.0, min(432.0 - w, cx - w / 2.0))
        y = max(12.0, min(302.0 - height, cy - height / 2.0))
        self.items.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{height:.2f}" rx="6" '
            f'fill="{bg}" stroke="{border}" stroke-width="1.2"/>'
        )
        id_attr = f' id="{_esc(text_id)}"' if text_id else ""
        tx = x + w / 2.0
        ty = y + height * 0.67
        inner = svg_math_tspans(text, base_size=font_size)
        self.items.append(
            f'<text{id_attr} class="lbl-badge" x="{tx:.2f}" y="{ty:.2f}" text-anchor="middle" '
            f'fill="{text_color}" font-size="{font_size}" font-weight="700">{inner}</text>'
        )
        self.placer.add_obstacle_box(x, y, x + w, y + height, pad=3.0)
        return x, y, x + w, y + height

    def right_angle(
        self,
        vx: float,
        vy: float,
        u1x: float,
        u1y: float,
        u2x: float,
        u2y: float,
        size: float = 9.0,
        color: str = "var(--c-proc)",
    ) -> None:
        l1 = math.hypot(u1x, u1y) or 1.0
        l2 = math.hypot(u2x, u2y) or 1.0
        u1x, u1y = u1x / l1, u1y / l1
        u2x, u2y = u2x / l2, u2y / l2
        p1x, p1y = vx + u1x * size, vy + u1y * size
        p2x, p2y = p1x + u2x * size, p1y + u2y * size
        p3x, p3y = vx + u2x * size, vy + u2y * size
        self.items.append(
            f'<polygon points="{vx:.2f},{vy:.2f} {p1x:.2f},{p1y:.2f} {p2x:.2f},{p2y:.2f} {p3x:.2f},{p3y:.2f}" '
            f'fill="var(--fill-warn)" stroke="none"/>'
        )
        self.items.append(
            f'<polyline class="cota-line" points="{p1x:.2f},{p1y:.2f} {p2x:.2f},{p2y:.2f} {p3x:.2f},{p3y:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="1.4"/>'
        )

    def angle_arc(
        self,
        vx: float,
        vy: float,
        p1x: float,
        p1y: float,
        p2x: float,
        p2y: float,
        radius: float = 22.0,
        label: str = "",
        color: str = "var(--c-proc)",
    ) -> None:
        a1 = math.atan2(p1y - vy, p1x - vx)
        a2 = math.atan2(p2y - vy, p2x - vx)
        u1x, u1y = math.cos(a1), math.sin(a1)
        u2x, u2y = math.cos(a2), math.sin(a2)
        s1x, s1y = vx + u1x * radius, vy + u1y * radius
        s2x, s2y = vx + u2x * radius, vy + u2y * radius
        cross = u1x * u2y - u1y * u2x
        # En SVG (+Y hacia abajo), cross > 0 gira en sentido horario (sweep=1)
        sweep = 1 if cross >= 0 else 0
        self.items.append(
            f'<path class="arc-line" d="M {s1x:.2f} {s1y:.2f} A {radius:.2f} {radius:.2f} 0 0 {sweep} {s2x:.2f} {s2y:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="1.6"/>'
        )
        if label:
            mx, my = u1x + u2x, u1y + u2y
            ml = math.hypot(mx, my) or 1.0
            lx, ly = vx + (mx / ml) * (radius + 11.0), vy + (my / ml) * (radius + 11.0)
            self.label(lx, ly, label, color=color, font_size=9.2, dx=0.0, dy=3.0)

    def cota(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        offset_px: float = -18.0,
        label: str = "",
        color: str = "var(--c-proc)",
    ) -> None:
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 2.0:
            return
        nx, ny = -dy / L, dx / L
        cx1, cy1 = x1 + nx * offset_px, y1 + ny * offset_px
        cx2, cy2 = x2 + nx * offset_px, y2 + ny * offset_px
        self.line(x1, y1, cx1, cy1, stroke="var(--guide)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
        self.line(x2, y2, cx2, cy2, stroke="var(--guide)", width=1.0, dashed=True, cls="guide-line", obstacle=False)
        self.line(cx1, cy1, cx2, cy2, stroke=color, width=1.4, dashed=True, cls="cota-line", obstacle=True)
        # Puntas de cota en ambos extremos
        ux, uy = dx / L, dy / L
        hd = 5.5
        for tip_x, tip_y, sgn in ((cx1, cy1, 1.0), (cx2, cy2, -1.0)):
            b1x, b1y = tip_x + sgn * ux * hd + nx * 2.5, tip_y + sgn * uy * hd + ny * 2.5
            b2x, b2y = tip_x + sgn * ux * hd - nx * 2.5, tip_y + sgn * uy * hd - ny * 2.5
            self.items.append(
                f'<polygon points="{tip_x:.2f},{tip_y:.2f} {b1x:.2f},{b1y:.2f} {b2x:.2f},{b2y:.2f}" fill="{color}"/>'
            )
        if label:
            mx, my = (cx1 + cx2) / 2.0, (cy1 + cy2) / 2.0
            ldy = -7.0 if offset_px < 0 else 13.0
            self.label(mx, my, label, color=color, font_size=9.2, dx=0.0, dy=ldy)

    def interactive_pt(
        self,
        cx: float,
        cy: float,
        title: str,
        color: str = "var(--c-proc)",
        label: str = "",
        allow_float: bool = False,
        label_dx: float = 0.0,
        label_dy: float = -12.0,
        pt_id: Optional[str] = None,
    ) -> None:
        fl_attr = ' data-allow-float="true"' if allow_float else ""
        id_attr = f' id="{_esc(pt_id)}"' if pt_id else ""
        self.items.append(
            f'<g{id_attr} class="pt" tabindex="0" data-title="{_esc(title)}"{fl_attr}>'
            f'<circle class="pt-hit" cx="{cx:.2f}" cy="{cy:.2f}" r="14"/>'
            f'<circle class="pt-ring" cx="{cx:.2f}" cy="{cy:.2f}" r="8.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<circle class="pt-dot" cx="{cx:.2f}" cy="{cy:.2f}" r="4.6" fill="{color}"/>'
            f'</g>'
        )
        self.placer.add_obstacle_circle(cx, cy, 8.0, pad=2.0)
        if label:
            self.label(cx, cy, label, color=color, font_size=9.3, dx=label_dx, dy=label_dy)

    def axes(
        self,
        wt: WorldTransform,
        x_label: str,
        y_label: str,
        x_ticks: Sequence[Tuple[float, str]] = (),
        y_ticks: Sequence[Tuple[float, str]] = (),
        show_grid: bool = True,
    ) -> None:
        x0, y0 = wt.px0, wt.py1
        x1, y1 = wt.px1, wt.py0
        if show_grid:
            for xv, _ in x_ticks:
                gx, _ = wt.to_px(xv, wt.ymin)
                self.line(gx, y1, gx, y0, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)
            for yv, _ in y_ticks:
                _, gy = wt.to_px(wt.xmin, yv)
                self.line(x0, gy, x1, gy, stroke="var(--grid)", width=1.0, dashed=True, cls="grid-line", obstacle=False)

        # Eje Y vertical con punta arriba y etiqueta horizontal arriba
        self.arrow(x0, y0, x0, y1 - 8.0, color="var(--axis)", width=1.7, head=7.0, cls="axis-line")
        # Eje X horizontal con punta derecha
        self.arrow(x0, y0, x1 + 10.0, y0, color="var(--axis)", width=1.7, head=7.0, cls="axis-line")

        self.label(x0, y1 - 14.0, y_label, color="var(--axis)", font_size=9.3, weight="700", anchor="start", auto_place=False)
        self.label(x1 + 12.0, y0 + 14.0, x_label, color="var(--axis)", font_size=9.3, weight="700", anchor="end", auto_place=False)

        for xv, txt in x_ticks:
            tx, _ = wt.to_px(xv, wt.ymin)
            self.line(tx, y0 - 3, tx, y0 + 3, stroke="var(--axis)", width=1.2, cls="axis-line", obstacle=False)
            self.label(tx, y0 + 13.0, txt, color="var(--text-sub)", font_size=8.4, weight="600", anchor="middle", auto_place=False)
        for yv, txt in y_ticks:
            _, ty = wt.to_px(wt.xmin, yv)
            self.line(x0 - 3, ty, x0 + 3, ty, stroke="var(--axis)", width=1.2, cls="axis-line", obstacle=False)
            self.label(x0 - 7.0, ty + 3.0, txt, color="var(--text-sub)", font_size=8.4, weight="600", anchor="end", auto_place=False)

    def render(self) -> str:
        inner = "\n  ".join(self.items)
        if self.group_id is None:
            return inner
        disp = "" if self.visible else ' style="display:none;"'
        return f'<g id="{_esc(self.group_id)}"{disp}>\n  {inner}\n</g>'


class SvgCanvas:
    def __init__(self, svg_id: str, aria_label: str = "", formula_pill: Optional[str] = None, formula_id: Optional[str] = None) -> None:
        self.svg_id = svg_id
        self.aria_label = aria_label
        self.formula_pill = formula_pill
        self.formula_id = formula_id
        self.layers: list[SvgLayer] = []
        self.base_layer = SvgLayer(self, group_id=None, visible=True)
        self.layers.append(self.base_layer)

    def add_layer(self, group_id: str, visible: bool = True) -> SvgLayer:
        ly = SvgLayer(self, group_id=group_id, visible=visible)
        self.layers.append(ly)
        return ly

    def render(self) -> str:
        if self.formula_pill:
            self.base_layer.box_pill(
                220.0, 294.0, self.formula_pill,
                bg="var(--bg-header)", border="var(--border)",
                text_color="var(--text-main)", font_size=8.9,
                min_width=404.0, height=22.0, text_id=self.formula_id,
            )
        body = "\n".join(ly.render() for ly in self.layers if ly.items)
        aria = f' aria-label="{_esc(self.aria_label)}"' if self.aria_label else ""
        return (
            f'<svg id="{_esc(self.svg_id)}" class="phase-svg" viewBox="0 0 440 315" '
            f'role="img"{aria} xmlns="http://www.w3.org/2000/svg">\n{body}\n</svg>'
        )


def integrate_field_line_2d(
    start_x: float,
    start_y: float,
    charges: Sequence[Tuple[float, float, float]],
    bounds: Tuple[float, float, float, float] = (14.0, 14.0, 426.0, 274.0),
    direction: float = 1.0,
    step_px: float = 3.2,
    max_steps: int = 160,
    stop_radius: float = 15.0,
) -> list[Tuple[float, float]]:
    """Integrador RK4 determinista en 2D para líneas de campo electrostático."""

    def e_dir(x: float, y: float) -> Tuple[float, float, bool]:
        ex, ey = 0.0, 0.0
        for qx, qy, q in charges:
            dx, dy = x - qx, y - qy
            r2 = dx * dx + dy * dy
            if r2 < stop_radius * stop_radius:
                return 0.0, 0.0, True
            r = math.sqrt(r2)
            r3 = r2 * r
            ex += q * dx / r3
            ey += q * dy / r3
        mag = math.hypot(ex, ey)
        if mag < 1e-12:
            return 0.0, 0.0, True
        return direction * ex / mag, direction * ey / mag, False

    pts: list[Tuple[float, float]] = [(round(start_x, 2), round(start_y, 2))]
    x, y = start_x, start_y
    xmin, ymin, xmax, ymax = bounds

    for _ in range(max_steps):
        k1x, k1y, stop1 = e_dir(x, y)
        if stop1:
            break
        k2x, k2y, stop2 = e_dir(x + 0.5 * step_px * k1x, y + 0.5 * step_px * k1y)
        if stop2:
            break
        k3x, k3y, stop3 = e_dir(x + 0.5 * step_px * k2x, y + 0.5 * step_px * k2y)
        if stop3:
            break
        k4x, k4y, stop4 = e_dir(x + step_px * k3x, y + step_px * k3y)
        if stop4:
            break

        nx = x + (step_px / 6.0) * (k1x + 2 * k2x + 2 * k3x + k4x)
        ny = y + (step_px / 6.0) * (k1y + 2 * k2y + 2 * k3y + k4y)

        if nx < xmin or nx > xmax or ny < ymin or ny > ymax:
            pts.append((round(max(xmin, min(xmax, nx)), 2), round(max(ymin, min(ymax, ny)), 2)))
            break

        # Detener si entra al radio de otra carga
        hit_charge = False
        for qx, qy, _ in charges:
            if math.hypot(nx - qx, ny - qy) <= stop_radius:
                hit_charge = True
                # Proyectar exactamente al borde de la esfera
                ang = math.atan2(ny - qy, nx - qx)
                pts.append((round(qx + math.cos(ang) * stop_radius, 2), round(qy + math.sin(ang) * stop_radius, 2)))
                break
        if hit_charge:
            break

        pts.append((round(nx, 2), round(ny, 2)))
        x, y = nx, ny

    return pts


SVG_PLOT_2D_JS = r"""
window.SvgPlot2D = (() => {
  'use strict';
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

  function worldTransform(xmin, xmax, ymin, ymax, px0 = 58, py0 = 28, px1 = 412, py1 = 256) {
    return {
      toPx(x, y) {
        const ux = xmax !== xmin ? (x - xmin) / (xmax - xmin) : 0.5;
        const uy = ymax !== ymin ? (y - ymin) / (ymax - ymin) : 0.5;
        return [px0 + ux * (px1 - px0), py1 - uy * (py1 - py0)];
      }
    };
  }

  function updateArrow(lineEl, polyEl, x1, y1, x2, y2, head = 8.0) {
    if (!lineEl || !polyEl) return;
    const dx = x2 - x1;
    const dy = y2 - y1;
    const L = Math.hypot(dx, dy);
    if (L < 2) {
      lineEl.setAttribute('visibility', 'hidden');
      polyEl.setAttribute('visibility', 'hidden');
      return;
    }
    lineEl.setAttribute('visibility', 'visible');
    polyEl.setAttribute('visibility', 'visible');
    const ux = dx / L;
    const uy = dy / L;
    const nx = -uy;
    const ny = ux;
    const bx = x2 - ux * head;
    const by = y2 - uy * head;
    const p1x = bx + nx * (head * 0.48);
    const p1y = by + ny * (head * 0.48);
    const p2x = bx - nx * (head * 0.48);
    const p2y = by - ny * (head * 0.48);
    lineEl.setAttribute('x1', x1.toFixed(2));
    lineEl.setAttribute('y1', y1.toFixed(2));
    lineEl.setAttribute('x2', bx.toFixed(2));
    lineEl.setAttribute('y2', by.toFixed(2));
    polyEl.setAttribute('points', `${x2.toFixed(2)},${y2.toFixed(2)} ${p1x.toFixed(2)},${p1y.toFixed(2)} ${p2x.toFixed(2)},${p2y.toFixed(2)}`);
  }

  function movePt(ptGroup, cx, cy) {
    if (!ptGroup) return;
    ptGroup.querySelectorAll('circle').forEach((c) => {
      c.setAttribute('cx', cx.toFixed(2));
      c.setAttribute('cy', cy.toFixed(2));
    });
  }

  function clampLabel(el, x, y, minX = 10, maxX = 430, minY = 16, maxY = 276) {
    if (!el) return;
    el.setAttribute('x', clamp(x, minX, maxX).toFixed(2));
    el.setAttribute('y', clamp(y, minY, maxY).toFixed(2));
  }

  return { worldTransform, updateArrow, movePt, clampLabel };
})();
"""
