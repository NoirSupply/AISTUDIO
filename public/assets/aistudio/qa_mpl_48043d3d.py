r"""
qa_mpl.py — Auditor Automático y Kit de Estilo para Láminas Estáticas UNI (Matplotlib)
Ubicación: .agents/skills/cepre-lab-builder/qa_mpl.py

Uso obligatorio antes de todo fig.savefig(...):
    import sys
    sys.path.insert(0, r".agents\skills\cepre-lab-builder")
    from qa_mpl import apply_uni_style, smooth_equilibrium, assert_clean_figure

    apply_uni_style()
    ...
    assert_clean_figure(fig)
    fig.savefig("apuntes/img/mi_lamina.png", dpi=200)
"""

from __future__ import annotations

import math
import re
from typing import Iterable, Optional

import matplotlib as mpl
from matplotlib.lines import Line2D
from matplotlib.text import Text
from matplotlib.transforms import Bbox

# =============================================================================
# 1. PALETA Y ESTILO OFICIAL UNI (SLATE OSCURO — IDÉNTICO A LABS HTML v2.5)
# =============================================================================
UNI_PALETTE = {
    "bg_page": "#000000",
    "bg_plot": "#000000",
    "border": "#26262b",
    "grid": "#1f2228",
    "axis": "#9ca3af",
    "text_main": "#ffffff",
    "text_sub": "#9ca3af",
    "c1": "#5b9cf6",   # Azul técnico
    "c2": "#eab308",   # Ámbar técnico
    "c3": "#2ecc71",   # Esmeralda técnico
    "c4": "#a78bfa",   # Violeta secundario (solo si hay 4.ª serie)
    "proc": "#ffffff", # Destacado limpio
}


def apply_uni_style() -> None:
    """Aplica la paleta minimalista AMOLED (fondo #000000, ejes abiertos sin grilla recargada) para láminas Matplotlib."""
    import matplotlib as mpl

    mpl.rcParams.update({
        "figure.facecolor": UNI_PALETTE["bg_page"],
        "axes.facecolor": UNI_PALETTE["bg_plot"],
        "savefig.facecolor": UNI_PALETTE["bg_page"],
        "axes.edgecolor": UNI_PALETTE["axis"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": UNI_PALETTE["text_sub"],
        "axes.titlecolor": UNI_PALETTE["text_main"],
        "axes.titleweight": "semibold",
        "axes.titlesize": 12.0,
        "axes.labelsize": 10.5,
        "axes.grid": False,
        "grid.color": UNI_PALETTE["grid"],
        "grid.alpha": 0.35,
        "grid.linestyle": "--",
        "xtick.color": UNI_PALETTE["text_sub"],
        "ytick.color": UNI_PALETTE["text_sub"],
        "xtick.labelsize": 9.8,
        "ytick.labelsize": 9.8,
        "text.color": UNI_PALETTE["text_main"],
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
        "lines.linewidth": 2.3,
        "legend.frameon": False,
        "legend.fontsize": 9.5,
        "mathtext.default": "regular",
    })

def smooth_equilibrium(t_values, y0: float, y_eq: float, t_eq: float, power: float = 2.4):
    """
    Curva C1-suave garantizada para procesos que alcanzan equilibrio en t = t_eq.
    Elimina para siempre el escalón vertical artificial de cortar una exponencial.
    """
    out = []
    for t in t_values:
        if t < t_eq:
            u = max(0.0, 1.0 - float(t) / float(t_eq))
            out.append(y_eq + (y0 - y_eq) * (u ** power))
        else:
            out.append(float(y_eq))
    return out


# =============================================================================
# 2. UTILIDADES INTERNAS DE GEOMETRÍA Y AUDITORÍA
# =============================================================================
_RAW_UNDERSCORE_RE = re.compile(r"[A-Za-z0-9\]\)]_[A-Za-z0-9]")


def _strip_mathtext(s: str) -> str:
    """Elimina segmentos $...$ para auditar solo texto plano visible."""
    return re.sub(r"\$[^$]*\$", "", s)


def _shrink_bbox(bb: Bbox, pad: float = 2.0) -> Bbox:
    """Recorta ligeramente la caja en px para evitar falsos positivos de padding."""
    if bb.width <= 2 * pad or bb.height <= 2 * pad:
        return bb
    return Bbox.from_extents(bb.x0 + pad, bb.y0 + pad, bb.x1 - pad, bb.y1 - pad)


def _seg_intersects_bbox(x0: float, y0: float, x1: float, y1: float, bb: Bbox) -> bool:
    """Test Liang-Barsky exacto de intersección segmento-rectángulo en píxeles."""
    dx = x1 - x0
    dy = y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in (
        (-dx, x0 - bb.x0),
        (dx, bb.x1 - x0),
        (-dy, y0 - bb.y0),
        (dy, bb.y1 - y0),
    ):
        if p == 0:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return False
                if r < t1:
                    t1 = r
    return t0 <= t1


def _collect_protected_texts(fig):
    """
    Devuelve:
      - all_visible: todos los Text efectivamente renderizados dentro del rango de ejes.
      - body_texts: textos dentro de ejes/anotaciones excluyendo ticks, títulos y labels de ejes.
    """
    renderer = fig.canvas.get_renderer()
    tick_ids = set()
    offrange_tick_ids = set()
    axis_title_ids = set()
    legend_text_ids = set()

    for ax in fig.axes:
        axis_title_ids.add(id(ax.title))
        axis_title_ids.add(id(ax._left_title))
        axis_title_ids.add(id(ax._right_title))
        axis_title_ids.add(id(ax.xaxis.label))
        axis_title_ids.add(id(ax.yaxis.label))

        xmin, xmax = sorted(ax.get_xlim())
        ymin, ymax = sorted(ax.get_ylim())
        xpad = 1e-6 * (xmax - xmin or 1.0)
        ypad = 1e-6 * (ymax - ymin or 1.0)

        for tick in ax.xaxis.get_major_ticks() + ax.xaxis.get_minor_ticks():
            loc = tick.get_loc()
            for t in (tick.label1, tick.label2):
                tick_ids.add(id(t))
                if not (xmin - xpad <= loc <= xmax + xpad):
                    offrange_tick_ids.add(id(t))

        for tick in ax.yaxis.get_major_ticks() + ax.yaxis.get_minor_ticks():
            loc = tick.get_loc()
            for t in (tick.label1, tick.label2):
                tick_ids.add(id(t))
                if not (ymin - ypad <= loc <= ymax + ypad):
                    offrange_tick_ids.add(id(t))

        leg = ax.get_legend()
        if leg is not None:
            for t in leg.get_texts():
                legend_text_ids.add(id(t))
            if leg.get_title() is not None:
                legend_text_ids.add(id(leg.get_title()))

    if getattr(fig, "_suptitle", None) is not None:
        axis_title_ids.add(id(fig._suptitle))

    all_visible = []
    body_texts = []

    for txt in fig.findobj(Text):
        if not txt.get_visible() or id(txt) in offrange_tick_ids:
            continue
        raw = txt.get_text()
        if not raw or not raw.strip():
            continue
        try:
            bb = txt.get_window_extent(renderer=renderer)
        except Exception:
            continue
        if bb.width <= 0.5 or bb.height <= 0.5:
            continue
        label = raw.replace("\n", " | ").strip()
        all_visible.append((label, txt, bb))
        if id(txt) not in tick_ids and id(txt) not in axis_title_ids and id(txt) not in legend_text_ids:
            body_texts.append((label, txt, bb))

    return all_visible, body_texts


def assert_clean_figure(
    fig,
    curves_to_protect: Optional[Iterable[Line2D]] = None,
    check_curve_overlap: bool = True,
    check_continuity: bool = True,
    continuity_jump_ratio: float = 0.08,
) -> None:
    """
    Ejecuta las 5 validaciones obligatorias de calidad sobre una figura Matplotlib.
    Lanza AssertionError con reporte detallado si existe cualquier defecto.
    """
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_bb = fig.bbox
    errors: list[str] = []

    all_visible, body_texts = _collect_protected_texts(fig)

    # -------------------------------------------------------------------------
    # CHECK 1: Tipografía científica — Cero guiones bajos crudos fuera de $...$
    # -------------------------------------------------------------------------
    for label, txt, _ in all_visible:
        plain = _strip_mathtext(txt.get_text())
        if _RAW_UNDERSCORE_RE.search(plain):
            errors.append(
                f"[Check 1 - Guion bajo crudo] '{label}' contiene '_' fuera de $...$. "
                "Usa mathtext (ej. r'$t_{\\mathrm{eq}}$', r'$H_P$', r'$v_d$')."
            )

    # -------------------------------------------------------------------------
    # CHECK 2: Cero recortes fuera del lienzo (fig.bbox)
    # -------------------------------------------------------------------------
    margin = 2.0
    for label, _, bb in all_visible:
        if (
            bb.x0 < fig_bb.x0 - margin
            or bb.y0 < fig_bb.y0 - margin
            or bb.x1 > fig_bb.x1 + margin
            or bb.y1 > fig_bb.y1 + margin
        ):
            errors.append(
                f"[Check 2 - Texto recortado] '{label}' sobresale del borde de la figura."
            )

    # -------------------------------------------------------------------------
    # CHECK 3: Cero colisiones texto-texto y texto-leyenda
    # -------------------------------------------------------------------------
    n = len(body_texts)
    for i in range(n):
        lbl_i, txt_i, bb_i = body_texts[i]
        s_i = _shrink_bbox(bb_i, pad=2.0)
        for j in range(i + 1, n):
            lbl_j, txt_j, bb_j = body_texts[j]
            if txt_i.axes is not txt_j.axes:
                continue
            s_j = _shrink_bbox(bb_j, pad=2.0)
            if s_i.overlaps(s_j):
                errors.append(
                    f"[Check 3 - Choque texto-texto] '{lbl_i}' se solapa con '{lbl_j}'."
                )

    for ax in fig.axes:
        leg = ax.get_legend()
        if leg is None or not leg.get_visible():
            continue
        leg_bb = _shrink_bbox(leg.get_window_extent(renderer=renderer), pad=2.0)
        for lbl, txt, bb in body_texts:
            if txt.axes is not ax:
                continue
            if _shrink_bbox(bb, pad=2.0).overlaps(leg_bb):
                errors.append(
                    f"[Check 3 - Choque texto-leyenda] '{lbl}' se solapa con la leyenda."
                )

    # -------------------------------------------------------------------------
    # CHECK 4: Cero colisiones texto/caja con curvas activas (Line2D sólidas)
    # -------------------------------------------------------------------------
    if check_curve_overlap:
        protected_set = set(curves_to_protect) if curves_to_protect is not None else None
        for ax in fig.axes:
            ax_texts = [(lbl, txt, bb) for (lbl, txt, bb) in body_texts if txt.axes is ax]
            if not ax_texts:
                continue
            lines = []
            for line in ax.get_lines():
                if not line.get_visible():
                    continue
                if protected_set is not None:
                    if line not in protected_set:
                        continue
                else:
                    xdata = line.get_xdata(orig=False)
                    if len(xdata) < 3:
                        continue
                    if line.get_linestyle() in (":", "None", " ", ""):
                        continue
                lines.append(line)

            for line in lines:
                xy = line.get_xydata()
                if len(xy) < 2:
                    continue
                pix = ax.transData.transform(xy)
                line_name = line.get_label() or "curva"
                for lbl, txt, bb in ax_texts:
                    if txt.get_gid() == "allow_overlap":
                        continue
                    patch = txt.get_bbox_patch()
                    target_bb = (
                        patch.get_window_extent(renderer=renderer)
                        if patch is not None and patch.get_visible()
                        else bb
                    )
                    s_bb = _shrink_bbox(target_bb, pad=2.5)
                    hit = False
                    for k in range(len(pix) - 1):
                        x0, y0 = float(pix[k, 0]), float(pix[k, 1])
                        x1, y1 = float(pix[k + 1, 0]), float(pix[k + 1, 1])
                        if math.isnan(x0) or math.isnan(y0) or math.isnan(x1) or math.isnan(y1):
                            continue
                        if _seg_intersects_bbox(x0, y0, x1, y1, s_bb):
                            hit = True
                            break
                    if hit:
                        errors.append(
                            f"[Check 4 - Choque texto-curva] '{lbl}' cruza la trayectoria de '{line_name}'."
                        )

    # -------------------------------------------------------------------------
    # CHECK 5: Continuidad C0 (detecta escalones verticales artificiales)
    # -------------------------------------------------------------------------
    if check_continuity:
        for ax in fig.axes:
            ymin, ymax = ax.get_ylim()
            xmin, xmax = ax.get_xlim()
            yrange = abs(ymax - ymin) or 1.0
            xrange = abs(xmax - xmin) or 1.0
            for line in ax.get_lines():
                if not line.get_visible() or line.get_gid() == "allow_jump":
                    continue
                xy = line.get_xydata()
                if len(xy) < 20:
                    continue
                dys, dxs = [], []
                for k in range(len(xy) - 1):
                    dx = abs(float(xy[k + 1, 0]) - float(xy[k, 0]))
                    dy = abs(float(xy[k + 1, 1]) - float(xy[k, 1]))
                    if not (math.isnan(dx) or math.isnan(dy)):
                        dxs.append(dx)
                        dys.append(dy)
                if len(dys) < 10:
                    continue
                med_dy = sorted(dys)[len(dys) // 2]
                for k, (dx, dy) in enumerate(zip(dxs, dys)):
                    if dx <= 0.03 * xrange and dy >= continuity_jump_ratio * yrange and dy > max(6.0 * med_dy, 0.04 * yrange):
                        line_name = line.get_label() or "curva"
                        errors.append(
                            f"[Check 5 - Discontinuidad/escalón] '{line_name}' tiene un salto vertical brusco "
                            f"(Δy={dy:.3g} en x={xy[k, 0]:.3g}). Usa smooth_equilibrium() para empalme C1."
                        )
                        break

    if errors:
        report = "\n".join(f"  - {e}" for e in errors)
        raise AssertionError(f"QA Matplotlib FALLÓ ({len(errors)} errores):\n{report}")
