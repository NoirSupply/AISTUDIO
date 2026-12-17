#!/usr/bin/env python3
"""
prepare_katex_vendor.py — Copia KaTeX desde node_modules/katex/dist hacia apuntes/labs/vendor/katex/
y genera katex-inline.css embebiendo únicamente fuentes .woff2 en base64 para uso 100 % offline.
"""
from __future__ import annotations

import base64
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIST = Path("/tmp/katex_pkg/node_modules/katex/dist")
DEST_DIR = ROOT / "apuntes" / "vendor" / "katex"


def build_katex_vendor(src_dist: Path = SRC_DIST, dest_dir: Path = DEST_DIR) -> None:
    if not src_dist.exists():
        raise FileNotFoundError(
            f"No existe {src_dist}. Instala katex en /tmp/katex_pkg primero."
        )

    fonts_src = src_dist / "fonts"
    fonts_dest = dest_dir / "fonts"
    dest_dir.mkdir(parents=True, exist_ok=True)
    fonts_dest.mkdir(parents=True, exist_ok=True)

    shutil.copy2(src_dist / "katex.min.js", dest_dir / "katex.min.js")
    shutil.copy2(src_dist / "katex.min.css", dest_dir / "katex.min.css")

    # Copiar únicamente .woff2 (compacto y compatible con navegadores modernos/móviles)
    woff2_map: dict[str, str] = {}
    for woff2 in sorted(fonts_src.glob("*.woff2")):
        shutil.copy2(woff2, fonts_dest / woff2.name)
        b64 = base64.b64encode(woff2.read_bytes()).decode("ascii")
        woff2_map[woff2.name] = b64

    css = (src_dist / "katex.min.css").read_text(encoding="utf-8")

    def replace_font_face(match: re.Match[str]) -> str:
        block = match.group(0)
        m_woff2 = re.search(
            r'url\(fonts/([A-Za-z0-9_.-]+\.woff2)\)\s*format\(["\']woff2["\']\)',
            block,
        )
        if not m_woff2:
            return block
        fname = m_woff2.group(1)
        b64 = woff2_map.get(fname)
        if not b64:
            raise KeyError(f"Falta fuente .woff2 referenciada: {fname}")
        new_src = f'src:url(data:font/woff2;base64,{b64}) format("woff2")'
        # Reemplazar toda la cláusula src:... hasta '}'
        return re.sub(r"src:[^}]+", new_src, block)

    inline_css = re.sub(r"@font-face\{[^}]+\}", replace_font_face, css)

    if "url(fonts/" in inline_css:
        raise RuntimeError("Quedaron referencias relativas url(fonts/ en katex-inline.css")
    if "http://" in inline_css or "https://" in inline_css:
        raise RuntimeError("Quedaron URLs externas en katex-inline.css")

    (dest_dir / "katex-inline.css").write_text(
        inline_css, encoding="utf-8", newline="\n"
    )
    print(
        f"OK KaTeX vendor preparado en {dest_dir}: "
        f"{len(woff2_map)} fuentes .woff2, "
        f"katex-inline.css = {(dest_dir / 'katex-inline.css').stat().st_size:,} bytes, "
        f"katex.min.js = {(dest_dir / 'katex.min.js').stat().st_size:,} bytes"
    )


if __name__ == "__main__":
    build_katex_vendor()
