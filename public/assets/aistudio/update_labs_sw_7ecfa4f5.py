"""Actualiza CACHE_VERSION y PRECACHE_URLS en apuntes/labs/sw.js escaneando apuntes/labs/."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys


REPO_ROOT = Path(__file__).resolve().parent.parent
LABS_DIR = REPO_ROOT / "apuntes" / "labs"
SW_PATH = LABS_DIR / "sw.js"

CORE_FILES = [
    "index.html",
    "lab-core.css",
    "lab-core.js",
    "manifest.webmanifest",
]

ICON_FILES = [
    "icon.svg",
    "icon-192.png",
    "icon-512.png",
    "apple-touch-icon.png",
]


def collect_precache_paths(labs_dir: Path) -> list[str]:
    """Devuelve rutas relativas ./<archivo> ordenadas y verificadas en disco."""
    items: list[str] = []
    seen: set[str] = set()

    def add_rel(rel: str) -> None:
        norm = "./" + rel.replace("\\", "/").lstrip("./")
        if norm not in seen and (labs_dir / rel).is_file():
            seen.add(norm)
            items.append(norm)

    for rel in CORE_FILES:
        add_rel(rel)

    for rel in ICON_FILES:
        add_rel(rel)

    for p in sorted(labs_dir.glob("*.png")) + sorted(labs_dir.glob("*.svg")):
        add_rel(p.name)

    for p in sorted(labs_dir.glob("*.html")):
        if p.name != "index.html":
            add_rel(p.name)

    vendor_dir = labs_dir / "vendor"
    if vendor_dir.is_dir():
        for ext in ("*.css", "*.js"):
            for p in sorted(vendor_dir.rglob(ext)):
                add_rel(p.relative_to(labs_dir).as_posix())
        for p in sorted(vendor_dir.rglob("*.woff2")):
            add_rel(p.relative_to(labs_dir).as_posix())

    return items


def compute_content_hash(labs_dir: Path, rel_paths: list[str], sw_logic_tail: str) -> str:
    """Hash SHA-256 determinista sobre todos los activos precacheados y la lógica del SW."""
    h = hashlib.sha256()
    for rel in rel_paths:
        clean = rel[2:] if rel.startswith("./") else rel
        fpath = labs_dir / clean
        h.update(clean.encode("utf-8"))
        h.update(b"\0")
        h.update(fpath.read_bytes())
        h.update(b"\0")
    h.update(sw_logic_tail.encode("utf-8"))
    return h.hexdigest()


def main() -> int:
    if not LABS_DIR.is_dir():
        print(f"ERROR: No existe el directorio {LABS_DIR}", file=sys.stderr)
        return 1
    if not SW_PATH.is_file():
        print(f"ERROR: No existe {SW_PATH}", file=sys.stderr)
        return 1

    sw_text = SW_PATH.read_text(encoding="utf-8")
    end_marker = "// END_PRECACHE_URLS"
    if "// BEGIN_PRECACHE_URLS" not in sw_text or end_marker not in sw_text:
        print("ERROR: Faltan marcadores BEGIN_PRECACHE_URLS / END_PRECACHE_URLS en sw.js", file=sys.stderr)
        return 1

    rel_paths = collect_precache_paths(LABS_DIR)
    sw_tail = sw_text.split(end_marker, 1)[1]
    digest = compute_content_hash(LABS_DIR, rel_paths, sw_tail)
    today = dt.datetime.now().strftime("%Y%m%d")
    new_version = f"uni-labs-v{today}-{digest[:8]}"

    formatted_list = json.dumps(rel_paths, indent=2, ensure_ascii=False)
    replacement_block = (
        "// BEGIN_PRECACHE_URLS\n"
        f"const PRECACHE_URLS = {formatted_list};\n"
        "// END_PRECACHE_URLS"
    )

    updated = re.sub(
        r'const CACHE_VERSION = "[^"]*";',
        f'const CACHE_VERSION = "{new_version}";',
        sw_text,
        count=1,
    )
    updated = re.sub(
        r"// BEGIN_PRECACHE_URLS.*?// END_PRECACHE_URLS",
        replacement_block,
        updated,
        count=1,
        flags=re.S,
    )

    SW_PATH.write_text(updated, encoding="utf-8", newline="\n")

    html_labs = [p for p in rel_paths if p.endswith("_lab.html")]
    woff2_fonts = [p for p in rel_paths if p.endswith(".woff2")]
    print(
        f"sw.js actualizado: CACHE_VERSION={new_version} | "
        f"total={len(rel_paths)} archivos ({len(html_labs)} labs, {len(woff2_fonts)} fuentes KaTeX)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
