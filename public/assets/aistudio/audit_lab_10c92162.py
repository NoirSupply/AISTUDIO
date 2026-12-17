#!/usr/bin/env python3
"""
audit_lab.py — Auditor integral v3.0 (con retrocompatibilidad v2.7) para fichas HTML, escenas 3D y láminas SVG UNI.
Integra validaciones estáticas (qa_validators.py) + ejecución headless Playwright/SwiftShader
con capturas reales en tmp/qa_shots/<stem>/ y compuerta --visual-ok tras inspección de PNGs.

Uso:
  python3 .agents/skills/cepre-lab-builder/audit_lab.py <ruta_html_o_svg> [--shots-dir DIR] [--skip-shots] [--skip-runtime] [--visual-ok]
"""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import argparse
import json
import re
import subprocess
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

from qa_validators import validate_lab_html  # noqa: E402


def _audit_svg_plate(svg_path: Path) -> int:
    raw_bytes = svg_path.read_bytes()
    has_bom = len(raw_bytes) >= 3 and raw_bytes[:3] == b"\xef\xbb\xbf"
    content = raw_bytes.decode("utf-8", errors="replace")

    errors = 0
    ok = 0

    def check(condition: bool, err_msg: str, ok_msg: str) -> None:
        nonlocal errors, ok
        if condition:
            print(f"  [X] {err_msg}")
            errors += 1
        else:
            print(f"  [OK] {ok_msg}")
            ok += 1

    print(f"\n=== Auditing (static-svg): {svg_path.name} ===")
    is_light_svg = svg_path.parent.name == "img_light" or svg_path.stem.endswith("_light")
    has_mojibake = bool(re.search(r"Ã[\x80-\xbf]|ð[\x80-\xff]|\uFFFD", content))
    check(has_bom or has_mojibake, "UTF-8 BOM or mojibake detected", "Clean UTF-8 without BOM or mojibake")
    if is_light_svg:
        has_bg_rect = bool(
            re.search(
                r'<rect\b[^>]*width=["\']100%["\'][^>]*height=["\']100%["\'][^>]*fill=["\'](?:none|transparent|#[0-9a-fA-F]{3,8})["\']',
                content,
                re.I,
            )
        )
        check(
            not has_bg_rect,
            "Missing explicit root <rect width='100%' height='100%' fill='none|#...'/>",
            "Light/transparent background <rect> present",
        )
    else:
        has_bg_rect = bool(re.search(r'<rect\b[^>]*width=["\']100%["\'][^>]*height=["\']100%["\'][^>]*fill=["\']#[0-9a-fA-F]{3,8}["\']', content, re.I))
        check(not has_bg_rect, "Missing explicit solid background <rect width='100%' height='100%' fill='#...'/>", "Explicit solid background <rect> present")
    check("bg-transparent" in content, "Uses bg-transparent (forbidden in static SVG plates)", "Zero bg-transparent")
    has_bare_var = bool(re.search(r"var\(--[a-zA-Z0-9_-]+\s*\)", content))
    check(has_bare_var, "Uses CSS var(--...) without hex fallback in static SVG", "Zero bare CSS variables without fallback")
    has_forbidden_words = bool(re.search(r"\b(cepre|preuniversitario|academia|admisi[oó]n)\b", content, re.I))
    check(has_forbidden_words, "Contains forbidden institutional words", "Zero forbidden institutional words")

    # 6. Verificar validación XML y márgenes de etiquetas <text> respecto al viewBox (sin abrir navegador)
    import xml.etree.ElementTree as ET

    def _parse_num(val: str | None, default: float = 0.0) -> float:
        if not val:
            return default
        m = re.search(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", str(val))
        return float(m.group(0)) if m else default

    css_classes: dict[str, dict[str, str]] = {}
    for st_body in re.findall(r"<style[^>]*>(.*?)</style>", content, flags=re.S | re.I):
        for cls_name, cls_body in re.findall(r"\.([a-zA-Z0-9_-]+)\s*\{([^}]*)\}", st_body):
            props: dict[str, str] = {}
            for prop in ("font-size", "text-anchor"):
                pm = re.search(rf"(?:^|;)\s*{prop}\s*:\s*([^;]+)", cls_body, re.I)
                if pm:
                    props[prop] = pm.group(1).strip()
            if props:
                css_classes[cls_name] = props

    def _style_prop(elem: ET.Element, prop: str) -> str | None:
        direct = elem.attrib.get(prop)
        if direct:
            return direct.strip()
        st = elem.attrib.get("style", "")
        m = re.search(rf"(?:^|;)\s*{re.escape(prop)}\s*:\s*([^;]+)", st, re.I)
        if m:
            return m.group(1).strip()
        for cls in elem.attrib.get("class", "").split():
            if cls in css_classes and prop in css_classes[cls]:
                return css_classes[cls][prop]
        return None

    def _translate_offset(elem: ET.Element) -> tuple[float, float]:
        tr = elem.attrib.get("transform", "")
        dx = dy = 0.0
        for m in re.finditer(r"translate\(\s*([-+]?\d*\.?\d+)(?:[\s,]+([-+]?\d*\.?\d+))?\s*\)", tr):
            dx += float(m.group(1))
            if m.group(2) is not None:
                dy += float(m.group(2))
        return dx, dy

    clipped_labels: list[str] = []
    vb_error: str | None = None
    try:
        root_svg = ET.fromstring(content)
        vb_raw = root_svg.attrib.get("viewBox", "")
        vb_nums = [float(x) for x in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)", vb_raw)]
        if len(vb_nums) != 4 or vb_nums[2] <= 0 or vb_nums[3] <= 0:
            vb_error = f"Missing or invalid 4-number viewBox ('{vb_raw}')"
        else:
            min_x, min_y, vb_w, vb_h = vb_nums
            max_x, max_y = min_x + vb_w, min_y + vb_h

            def _walk(node: ET.Element, ox: float, oy: float, inh_fs: float, inh_anchor: str) -> None:
                dx, dy = _translate_offset(node)
                cx, cy = ox + dx, oy + dy
                fs_s = _style_prop(node, "font-size")
                fs = _parse_num(fs_s, inh_fs) if fs_s else inh_fs
                anc = (_style_prop(node, "text-anchor") or inh_anchor).lower()
                tag = node.tag.split("}")[-1]

                if tag == "text":
                    base_x = cx + _parse_num(node.attrib.get("x"), 0.0)
                    base_y = cy + _parse_num(node.attrib.get("y"), 0.0)
                    segments: list[list] = [[base_x, base_y, fs, anc, [node.text or ""]]]
                    for child in node:
                        ctag = child.tag.split("}")[-1]
                        if ctag == "tspan":
                            cfs_s = _style_prop(child, "font-size")
                            cfs = _parse_num(cfs_s, fs) if cfs_s else fs
                            canc = (_style_prop(child, "text-anchor") or anc).lower()
                            ctxt = "".join(child.itertext())
                            if "x" in child.attrib:
                                sx = cx + _parse_num(child.attrib.get("x"), 0.0)
                                sy = (cy + _parse_num(child.attrib.get("y"), 0.0)) if "y" in child.attrib else segments[-1][1]
                                segments.append([sx, sy, cfs, canc, [ctxt]])
                            else:
                                if "y" in child.attrib:
                                    segments[-1][1] = cy + _parse_num(child.attrib.get("y"), 0.0)
                                segments[-1][4].append(ctxt)
                        if child.tail:
                            segments[-1][4].append(child.tail)

                    for sx, sy, sfs, sanc, parts in segments:
                        txt = re.sub(r"\s+", " ", "".join(parts)).strip()
                        if not txt:
                            continue
                        est_w = len(txt) * sfs * 0.56
                        if sanc == "middle":
                            x0, x1 = sx - est_w / 2.0, sx + est_w / 2.0
                        elif sanc == "end":
                            x0, x1 = sx - est_w, sx
                        else:
                            x0, x1 = sx, sx + est_w
                        y0, y1 = sy - 0.85 * sfs, sy + 0.25 * sfs
                        if x0 < min_x + 12.0 or x1 > max_x - 12.0 or y0 < min_y + 8.0 or y1 > max_y - 6.0:
                            clipped_labels.append(
                                f"'{txt[:28]}' x=[{x0:.0f}..{x1:.0f}] y=[{y0:.0f}..{y1:.0f}] vs safe [{min_x+12:.0f}..{max_x-12:.0f}]"
                            )
                else:
                    for ch in node:
                        _walk(ch, cx, cy, fs, anc)

            _walk(root_svg, 0.0, 0.0, 13.0, "start")
    except ET.ParseError as exc:
        vb_error = f"Malformed SVG XML: {exc}"

    check(vb_error is not None, vb_error or "", "Valid SVG XML and 4-number viewBox")
    check(
        len(clipped_labels) > 0,
        f"Text label(s) overflow or violate 12px viewBox margin: {'; '.join(clipped_labels[:3])}",
        "All <text> labels fit inside viewBox with >= 12px horizontal margin",
    )

    print(f"\n  Result: {ok} passed, {errors} failed")
    if errors > 0:
        print("  ===> NEEDS FIXES (Violates Section 6.1 Static SVG Spec)")
        return 1
    print("  ===> APPROVED (STATIC SVG PLATE)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Audita una ficha HTML o lámina SVG contra la especificación v3.0 / v2.7.")
    parser.add_argument("path", help="Ruta al archivo HTML o SVG a auditar")
    parser.add_argument("--shots-dir", help="Directorio de capturas (por defecto tmp/qa_shots/<stem>)")
    parser.add_argument("--skip-shots", action="store_true", help="No guardar PNGs de capturas")
    parser.add_argument("--skip-runtime", action="store_true", help="Omitir prueba headless multi-estado")
    parser.add_argument("--visual-ok", action="store_true", help="Confirmar que los PNGs fueron inspeccionados visualmente")
    args = parser.parse_args()

    html_path = Path(args.path).resolve()
    if not html_path.exists():
        print(f"File not found: {html_path}")
        return 1

    if html_path.suffix.lower() == ".svg":
        return _audit_svg_plate(html_path)

    raw_bytes = html_path.read_bytes()
    has_bom = len(raw_bytes) >= 3 and raw_bytes[:3] == b"\xef\xbb\xbf"
    content = raw_bytes.decode("utf-8", errors="replace")
    is_amoled = bool(re.search(r'data-arch=["\']lab-amoled["\']', content, re.I))
    is_v3 = bool(re.search(r'data-arch=["\']v3\.0["\']', content, re.I))
    is_standalone_3d = bool(re.search(r'id=["\']uni3dRoot["\']', content))

    errors = 0
    ok = 0

    def check(condition: bool, err_msg: str, ok_msg: str) -> None:
        nonlocal errors, ok
        if condition:
            print(f"  [X] {err_msg}")
            errors += 1
        else:
            print(f"  [OK] {ok_msg}")
            ok += 1

    arch_label = "lab-amoled" if is_amoled else ("v3.0" if is_v3 else ("standalone-3d" if is_standalone_3d else "v2.7"))
    print(f"\n=== Auditing ({arch_label}): {html_path.name} ===")

    # 1. Validación estructural unificada en qa_validators.py (solo para fichas completas, no standalone 3D)
    if not is_standalone_3d:
        v_res = validate_lab_html(content)
        if not v_res["ok"]:
            for e in v_res["errors"]:
                print(f"  [X] [qa_validators] {e}")
                errors += 1
        else:
            print(f"  [OK] qa_validators.py ({v_res['arch']}) aprobado (0 errores estáticos)")
            ok += 1

    # 2. Chequeos estáticos transversales sobre texto visible (fuera de <script>/<style>)
    clean_body = re.sub(r"<script.*?</script>", "", content, flags=re.S | re.I)
    clean_body = re.sub(r"<style.*?</style>", "", clean_body, flags=re.S | re.I)
    clean_body = re.sub(r"<!--.*?-->", "", clean_body, flags=re.S)
    clean_text = re.sub(r"<[^>]+>", " ", clean_body)

    has_forbidden_cdn = any(
        re.search(pat, content, re.I)
        for pat in (
            r"cdn\.tailwindcss\.com",
            r"tailwindcss\.min\.js",
            r"cdn\.jsdelivr\.net",
            r"cdnjs\.cloudflare\.com",
            r"unpkg\.com",
        )
    )
    check(
        has_forbidden_cdn,
        "Uses external CDN - MUST be 100% offline",
        "Zero external CDN dependencies",
    )

    has_mojibake = bool(re.search(r"Ã[\x80-\xbf]|ð[\x80-\xff]|\uFFFD", content))
    check(
        has_bom or has_mojibake,
        "UTF-8 BOM or mojibake detected",
        "Clean UTF-8 without BOM or mojibake",
    )

    check(
        bool(re.search(r"\$[a-zA-Z\\]", clean_text)),
        "Contains raw LaTeX dollar signs in visible UI",
        "Zero raw '$' in visible UI",
    )

    raw_underscores = re.findall(r"\b[A-Za-z]+_[A-Za-z0-9]+\b", clean_text)
    check(
        len(raw_underscores) > 0,
        f"Contains raw underscores in visible UI ({', '.join(raw_underscores[:3])})",
        "Zero raw underscores in visible UI",
    )

    has_design_jargon = bool(re.search(r"\b(420px|440px|escala m[oó]vil|v2\.\d+|v3\.\d+|alta legibilidad|\d+ DPI)\b", clean_text, re.I))
    check(
        has_design_jargon,
        "Contains design/engineering jargon in student-facing UI",
        "Zero design jargon in UI",
    )

    has_forbidden_words = bool(re.search(r"\b(cepre|preuniversitario|academia|admisi[oó]n)\b", clean_text, re.I))
    check(
        has_forbidden_words,
        "Contains forbidden institutional words in visible UI",
        "Zero forbidden institutional words in visible UI",
    )

    # 3. Runtime QA Multi-Estado + Capturas PNG
    repo_root = SKILL_DIR.parent.parent.parent
    shots_dir = Path(args.shots_dir).resolve() if args.shots_dir else (repo_root / "tmp" / "qa_shots" / html_path.stem)

    if not args.skip_runtime:
        qa_script = SKILL_DIR / "qa_lab_runtime.py"
        if qa_script.exists():
            cmd = [sys.executable, "-B", str(qa_script), str(html_path)]
            if not args.skip_shots:
                cmd.extend(["--shots-dir", str(shots_dir)])
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            for line in (proc.stdout + "\n" + proc.stderr).splitlines():
                if line.strip():
                    print(f"  {line}")
            if proc.returncode != 0:
                print(f"  [X] Multi-state Runtime QA failed (ExitCode: {proc.returncode})")
                errors += 1
            else:
                print("  [OK] Multi-state Runtime QA passed")
                ok += 1

    print(f"\n  Result: {ok} passed, {errors} failed")
    if errors > 0:
        print(f"  ===> NEEDS FIXES (Violates {arch_label} Spec)")
        return 1

    if is_v3 or is_standalone_3d or is_amoled:
        manifest_path = shots_dir / "qa_manifest.json"
        shot_files = []
        if manifest_path.exists():
            try:
                shot_files = json.loads(manifest_path.read_text(encoding="utf-8")).get("screenshots", [])
            except Exception:
                shot_files = []

        ok_tag = "LAB AMOLED + VISUAL QA" if is_amoled else "v3.0 APP-SHELL + VISUAL QA"
        if args.visual_ok:
            if not args.skip_shots and not shot_files:
                print(f"  [X] --visual-ok requiere capturas previas en {shots_dir}")
                return 1
            print(f"  ===> APPROVED ({ok_tag})")
            return 0

        print(f"  ===> AUTO-QA PASSED ({arch_label}) — PENDING VISUAL INSPECTION")
        if shot_files:
            print(f"  Inspecciona visualmente las {len(shot_files)} capturas en {shots_dir}/ antes de aprobar:")
            for sf in shot_files:
                print(f"    - {sf}")
        print(f'  Luego ejecuta: python3 .agents/skills/cepre-lab-builder/audit_lab.py "{args.path}" --visual-ok')
        return 0

    print("  ===> APPROVED (v2.7 APP-SHELL)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
