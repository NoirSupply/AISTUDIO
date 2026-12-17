#!/usr/bin/env python3
"""
svg_to_light.py — Genera variantes de fondo transparente y tinta oscura para láminas SVG AMOLED
sin sobrescribir nunca los archivos originales en apuntes/img/.

Uso:
  python -B scripts/svg_to_light.py apuntes/img/fisica_s14_campo_equipotenciales.svg
  python -B scripts/svg_to_light.py --all
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC_DIR = REPO_ROOT / "apuntes" / "img"
DEFAULT_OUT_DIR = REPO_ROOT / "apuntes" / "img_light"

ROOT_BG_RE = re.compile(
    r'(<rect\b(?=[^>]*\bwidth=["\']100%["\'])(?=[^>]*\bheight=["\']100%["\'])[^>]*\bfill=["\'])#[0-9a-fA-F]{3,8}(["\'][^>]*>)',
    re.IGNORECASE,
)

HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b")


def build_palette(paper_hex: str) -> dict[str, str]:
    """Mapa de colores AMOLED (#000000) hacia paleta institucional sobria UNI sobre papel crema."""
    return {
        # Halos de texto, contornos de nodos y círculos calados
        "#000000": paper_hex,
        # Tinta principal carbón y grises grafito
        "#ffffff": "#18181b",
        "#ededef": "#18181b",
        "#e4e4e7": "#1f2937",
        "#d4d4d4": "#374151",
        "#a3a3a3": "#4b5563",
        "#9ca3af": "#4b5563",
        "#6b7280": "#57534e",
        "#666666": "#57534e",
        "#52525b": "#78716c",
        "#525252": "#78716c",
        "#404040": "#a8a29e",
        # Separadores y rejillas sobrias color piedra
        "#374151": "#cfc8b8",
        "#333333": "#cfc8b8",
        "#262626": "#d8d1c2",
        "#1f2228": "#d8d1c2",
        # Rellenos sobrios de tarjetas, conductores y placas
        "#171920": "#eae4d7",
        "#132238": "#e3ded2",
        "#0d1624": "#ebe6db",
        "#0d1016": "#f2ede2",
        # Acentos académicos sobrios (azul pizarra, verde pizarra y guinda UNI)
        "#5b9cf6": "#2b4560",
        "#60a5fa": "#2b4560",
        "#7dd3fc": "#2b4560",
        "#2ecc71": "#2d5242",
        "#34d399": "#2d5242",
        "#6ee7b7": "#2d5242",
        "#eab308": "#7a1c22",
        "#f59e0b": "#7a1c22",
        "#fda4af": "#7a1c22",
    }


def _boost_a5_legibility(svg_text: str, scale: float = 1.22, pad_x: int = 28, pad_y: int = 0) -> str:
    """Ajusta tipografía a serif académica y amplía ligeramente cuerpos de letra para el molde A5 UNI."""
    out = re.sub(
        r'\bfont-family=(["\'])(?:(?!\1).)*\1',
        "font-family=\"'Libertinus Serif', Georgia, serif\"",
        svg_text,
        count=1,
    )
    if pad_x or pad_y:
        def _pad_vb(m: re.Match) -> str:
            nums = [float(x) for x in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)", m.group(1))]
            if len(nums) == 4 and nums[2] >= 680:
                min_x, min_y, w, h = nums
                return f'viewBox="{min_x - pad_x:g} {min_y - pad_y:g} {w + 2 * pad_x:g} {h + 2 * pad_y:g}"'
            return m.group(0)
        out = re.sub(r'\bviewBox=["\']([^"\']+)["\']', _pad_vb, out, count=1)

    if abs(scale - 1.0) > 1e-3:
        out = re.sub(
            r"(font-size\s*:\s*)(\d+(?:\.\d+)?)(px)?",
            lambda m: f"{m.group(1)}{float(m.group(2)) * scale:.1f}{m.group(3) or ''}",
            out,
        )
        out = re.sub(
            r'(\bfont-size=["\'])(\d+(?:\.\d+)?)(px)?(["\'])',
            lambda m: f"{m.group(1)}{float(m.group(2)) * scale:.1f}{m.group(3) or ''}{m.group(4)}",
            out,
        )
    return out


def convert_svg_text(svg_text: str, paper_hex: str = "#faf8f2") -> str:
    """Convierte un SVG AMOLED a fondo transparente (fill='none'), paleta sobria UNI y tipografía A5."""
    palette = build_palette(paper_hex)
    # 1. Reemplazar el rectángulo raíz de fondo sólido por transparente antes de mapear #000000
    converted = ROOT_BG_RE.sub(r"\1none\2", svg_text, count=1)
    # 2. Mapear colores en una única pasada para evitar cascadas
    converted = HEX_RE.sub(lambda m: palette.get(m.group(0).lower(), m.group(0)), converted)
    # 3. Optimizar tipografía serif y escala de etiquetas para formato A5 móvil/impreso
    converted = _boost_a5_legibility(converted)
    return converted


def convert_file(
    src: Path,
    out_dir: Path,
    paper_hex: str = "#faf8f2",
    suffix: str = "",
) -> Path:
    """Genera la variante clara de src dentro de out_dir sin sobrescribir el original."""
    if not src.exists():
        raise FileNotFoundError(f"No existe el archivo SVG: {src}")
    out_dir.mkdir(parents=True, exist_ok=True)
    dst_name = f"{src.stem}{suffix}{src.suffix}" if suffix else src.name
    dst = out_dir / dst_name
    if dst.resolve() == src.resolve():
        raise ValueError(f"Operación bloqueada: se intentó sobrescribir el SVG original ({src}).")

    raw = src.read_text(encoding="utf-8")
    light_svg = convert_svg_text(raw, paper_hex=paper_hex)
    dst.write_text(light_svg, encoding="utf-8", newline="\n")
    return dst


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convierte SVGs AMOLED (#000000) a fondo transparente y tinta oscura sin tocar los originales."
    )
    parser.add_argument("inputs", nargs="*", help="Rutas de archivos .svg a convertir.")
    parser.add_argument("--all", action="store_true", help="Convierte todos los .svg de apuntes/img/.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Carpeta destino (por defecto: apuntes/img_light).")
    parser.add_argument("--paper", default="#faf8f2", help="Color del papel para halos/calados (por defecto: #faf8f2).")
    parser.add_argument("--suffix", default="", help="Sufijo opcional antes de .svg (ej. _light).")
    args = parser.parse_args(argv)

    if args.all or not args.inputs:
        targets = sorted(DEFAULT_SRC_DIR.glob("*.svg"))
    else:
        targets = [Path(p) for p in args.inputs]

    if not targets:
        print("No se encontraron archivos .svg para convertir.", file=sys.stderr)
        return 1

    for src in targets:
        dst = convert_file(src, args.out_dir, paper_hex=args.paper, suffix=args.suffix)
        print(f"[OK] {src.name} -> {dst.relative_to(REPO_ROOT) if dst.is_relative_to(REPO_ROOT) else dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
