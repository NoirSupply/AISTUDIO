#!/usr/bin/env python3
"""
schema_validator.py — Validador Fase 1 para esquemas JSON v3.0 (orden deductivo PDF,
grafo de dependencias cero-referencias-adelantadas, integridad KaTeX/tablas y limpieza UNI).

Uso:
    python3 -m scripts.ficha_v3.schema_validator apuntes/schemas/<nombre>.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

FORBIDDEN_WORDS_RE = re.compile(
    r"\b(cepre|preuniversitario|academia|admisi[oó]n)\b", re.IGNORECASE
)
LEGACY_HACKS_RE = re.compile(
    r'class\s*=\s*["\'](?:frac|rad|rad-body|overline|vec)["\']'
    r"|[\u0300-\u036f\u20d0-\u20ff\u27c2\u2090-\u209c\u1d40\u1d4f\u1d50\u1d62\u2c7c\U0001d540]"
    r"|&#(?:772|8407|10178|833[6-9]|834[0-8]|7488|7503|7504|7522|11388|120128);",
    re.IGNORECASE,
)

VALID_BLOCK_TYPES = {
    "definition",
    "theorem",
    "formula",
    "concept",
    "example",
    "proof",
    "table",
    "warning",
    "scope_note",
    "svg_embed",
}


def _check_balanced_dollars(text: str) -> bool:
    """Verifica que los delimitadores $ y $$ estén balanceados (ignorando \\$)."""
    s = text.replace(r"\$", "")
    # Remover bloques $$ ... $$ primero
    idx = 0
    in_display = False
    in_inline = False
    n = len(s)
    while idx < n:
        if s[idx] == "$":
            if idx + 1 < n and s[idx + 1] == "$":
                if in_inline:
                    return False
                in_display = not in_display
                idx += 2
                continue
            else:
                if in_display:
                    return False
                in_inline = not in_inline
        idx += 1
    return not in_display and not in_inline


def _check_balanced_braces(tex: str) -> bool:
    """Verifica que las llaves { } en TeX estén balanceadas (ignorando \\{ y \\})."""
    cleaned = tex.replace(r"\{", "").replace(r"\}", "")
    depth = 0
    for ch in cleaned:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def _iter_strings(obj: Any, path: str = ""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from _iter_strings(item, f"{path}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if path == "meta" and k == "sources":
                # meta.sources[].pdf no se renderiza en la UI
                for i, src in enumerate(v if isinstance(v, list) else []):
                    if isinstance(src, dict):
                        for sk, sv in src.items():
                            if sk != "pdf":
                                yield from _iter_strings(sv, f"meta.sources[{i}].{sk}")
                continue
            yield from _iter_strings(v, f"{path}.{k}" if path else k)


def validate_schema(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return {"ok": False, "errors": ["La raíz del esquema debe ser un objeto JSON."], "warnings": []}

    if data.get("schema_version") != "3.0":
        errors.append(f"schema_version debe ser '3.0' (recibido: {data.get('schema_version')!r}).")

    # 1. Validar meta
    meta = data.get("meta")
    if not isinstance(meta, dict):
        errors.append("Falta objeto 'meta'.")
        meta = {}
    for req_k in ("course", "course_slug", "week", "title", "subtitle", "output_html", "sources", "legend"):
        if req_k not in meta or meta[req_k] in ("", None, []):
            errors.append(f"meta.{req_k} es obligatorio.")

    sources = meta.get("sources") or []
    num_sources = len(sources) if isinstance(sources, list) else 0
    if isinstance(sources, list):
        prev_order = 0
        for idx, src in enumerate(sources, 1):
            if not isinstance(src, dict) or not src.get("pdf"):
                errors.append(f"meta.sources[{idx-1}] requiere 'pdf'.")
            order = src.get("order", idx) if isinstance(src, dict) else idx
            if not isinstance(order, int) or order < prev_order:
                errors.append(f"meta.sources[{idx-1}].order no es monótono.")
            prev_order = order if isinstance(order, int) else prev_order

    # 2. Cero palabras prohibidas y cero hacks legacy en todo texto visible
    for p, val in _iter_strings(data):
        bad = FORBIDDEN_WORDS_RE.findall(val)
        if bad:
            errors.append(f"Palabra institucional prohibida en {p}: {sorted(set(bad))}")
        if LEGACY_HACKS_RE.search(val):
            errors.append(f"Hack HTML/glifo prohibido en {p}: {val[:80]!r}")
        if p.endswith("_md") or p.endswith("_md]") or ".rows[" in p or ".headers[" in p or ".items_md[" in p or ".steps_md[" in p:
            if not _check_balanced_dollars(val):
                errors.append(f"Delimitadores $ o $$ desbalanceados en {p}: {val[:90]!r}")
        if p.endswith("tex") or p.endswith("_tex"):
            if not _check_balanced_braces(val):
                errors.append(f"Llaves {{}} desbalanceadas en TeX ({p}): {val[:90]!r}")

    # 3. Secciones: orden monótono por PDF/diapositiva y grafo de dependencias
    sections = data.get("sections")
    if not isinstance(sections, list) or not sections:
        errors.append("Debe existir al menos una sección en 'sections'.")
        sections = []

    section_ids: set[str] = set()
    introduced_so_far: set[str] = set()
    prev_sec_start = (0, 0)

    for s_idx, sec in enumerate(sections):
        sp = f"sections[{s_idx}]"
        if not isinstance(sec, dict):
            errors.append(f"{sp} debe ser un objeto.")
            continue

        sid = sec.get("id", "")
        if not sid or not re.match(r"^[a-zA-Z0-9_-]+$", str(sid)):
            errors.append(f"{sp}.id inválido: {sid!r}")
        elif sid in section_ids:
            errors.append(f"ID de sección duplicado: {sid!r}")
        section_ids.add(str(sid))

        for req_sk in ("nav_label", "title", "tag"):
            if not sec.get(req_sk):
                errors.append(f"{sp}.{req_sk} es obligatorio.")

        src_i = sec.get("source_index")
        src_end_i = sec.get("source_end_index", src_i)
        sl_start = sec.get("slide_start")
        sl_end = sec.get("slide_end")

        if not isinstance(src_i, int) or src_i < 1 or (num_sources and src_i > num_sources):
            errors.append(f"{sp}.source_index inválido: {src_i!r}")
            src_i = 1
        if not isinstance(src_end_i, int) or src_end_i < src_i or (num_sources and src_end_i > num_sources):
            errors.append(f"{sp}.source_end_index inválido: {src_end_i!r}")
            src_end_i = src_i
        if not isinstance(sl_start, int) or sl_start < 1:
            errors.append(f"{sp}.slide_start inválido: {sl_start!r}")
            sl_start = 1
        if not isinstance(sl_end, int) or sl_end < 1:
            errors.append(f"{sp}.slide_end inválido: {sl_end!r}")
            sl_end = sl_start
        if (src_end_i, sl_end) < (src_i, sl_start):
            errors.append(
                f"{sp}: rango de diapositivas invertido ({src_i}:{sl_start} > {src_end_i}:{sl_end})."
            )

        if (src_i, sl_start) < prev_sec_start:
            errors.append(
                f"{sp} ({sid}): rompe el orden deductivo del PDF "
                f"({src_i}:P{sl_start} < {prev_sec_start[0]}:P{prev_sec_start[1]})."
            )
        prev_sec_start = (src_i, sl_start)

        # Dependencias a nivel de sección (antes de iniciar sus bloques)
        for req_sym in sec.get("requires", []):
            if req_sym not in introduced_so_far:
                errors.append(
                    f"{sp} ({sid}): referencia adelantada — requiere '{req_sym}' antes de ser introducido."
                )

        # Validar bloques dentro de la sección (permitido vacío en Modo Mini-Labs si hay interactive_cards)
        blocks = sec.get("blocks", [])
        icards = sec.get("interactive_cards", [])
        if not isinstance(blocks, list):
            errors.append(f"{sp} ({sid}): 'blocks' debe ser una lista.")
            blocks = []
        if not blocks and not (isinstance(icards, list) and icards):
            errors.append(f"{sp} ({sid}): debe contener 'interactive_cards' o 'blocks'.")

        prev_blk_pos = (src_i, sl_start)
        for b_idx, blk in enumerate(blocks):
            bp = f"{sp}.blocks[{b_idx}]"
            if not isinstance(blk, dict):
                errors.append(f"{bp} debe ser objeto.")
                continue
            btype = blk.get("type")
            if btype not in VALID_BLOCK_TYPES:
                errors.append(f"{bp}.type inválido: {btype!r}")
                continue

            # Chequear slide del bloque dentro del rango [src_i:sl_start .. src_end_i:sl_end]
            b_src = blk.get("source_index", src_i)
            b_sl = blk.get("slide")
            if b_sl is not None:
                if not isinstance(b_sl, int) or not isinstance(b_src, int):
                    errors.append(f"{bp}: source_index/slide debe ser entero.")
                else:
                    pos = (b_src, b_sl)
                    if pos < (src_i, sl_start) or pos > (src_end_i, sl_end):
                        errors.append(
                            f"{bp}: slide {b_src}:P{b_sl} fuera del rango de la sección "
                            f"[{src_i}:P{sl_start}..{src_end_i}:P{sl_end}]."
                        )
                    if pos < prev_blk_pos:
                        errors.append(
                            f"{bp}: bloque retrocede en el PDF ({pos} < {prev_blk_pos})."
                        )
                    prev_blk_pos = pos

            for req_sym in blk.get("requires", []):
                if req_sym not in introduced_so_far:
                    errors.append(
                        f"{bp}: referencia adelantada — requiere '{req_sym}' antes de ser introducido."
                    )

            # Validación por tipo de bloque
            if btype == "definition":
                if not blk.get("title") or not (blk.get("body_md") or blk.get("items_md")):
                    errors.append(f"{bp} (definition): requiere 'title' y 'body_md'/'items_md'.")
            elif btype == "theorem":
                if not blk.get("title") or not blk.get("body_md"):
                    errors.append(f"{bp} (theorem): requiere 'title' y 'body_md'.")
            elif btype == "formula":
                if not blk.get("title") or not blk.get("tex"):
                    errors.append(f"{bp} (formula): requiere 'title' y 'tex'.")
            elif btype == "concept":
                if not blk.get("title") or not (blk.get("body_md") or blk.get("items_md")):
                    errors.append(f"{bp} (concept): requiere 'title' y 'body_md' o 'items_md'.")
            elif btype == "example":
                if not blk.get("title") or not (blk.get("body_md") or blk.get("steps_md")):
                    errors.append(f"{bp} (example): requiere 'title' y 'body_md'/'steps_md'.")
            elif btype == "proof":
                if not blk.get("title") or not (blk.get("steps_md") or blk.get("body_md")):
                    errors.append(f"{bp} (proof): requiere 'title' y 'steps_md'/'body_md'.")
            elif btype == "table":
                headers = blk.get("headers")
                rows = blk.get("rows")
                if not blk.get("title") or not isinstance(headers, list) or not headers:
                    errors.append(f"{bp} (table): requiere 'title' y 'headers' no vacío.")
                elif not isinstance(rows, list) or not rows:
                    errors.append(f"{bp} (table): requiere 'rows' no vacío.")
                else:
                    ncol = len(headers)
                    for r_i, row in enumerate(rows):
                        if not isinstance(row, list) or len(row) != ncol:
                            errors.append(
                                f"{bp}.rows[{r_i}]: número de columnas ({len(row) if isinstance(row, list) else '?'}) != headers ({ncol})."
                            )
            elif btype in ("warning", "scope_note"):
                if not blk.get("title") or not (blk.get("body_md") or blk.get("items_md")):
                    errors.append(f"{bp} ({btype}): requiere 'title' y 'body_md'/'items_md'.")
            elif btype == "svg_embed":
                if not blk.get("figure_id") or not blk.get("caption_md"):
                    errors.append(f"{bp} (svg_embed): requiere 'figure_id' y 'caption_md'.")

            for sym in blk.get("introduces", []):
                introduced_so_far.add(sym)

        # Símbolos introducidos por la sección quedan disponibles para sus tarjetas y secciones posteriores
        for sym in sec.get("introduces", []):
            introduced_so_far.add(sym)

        # Validar tarjetas interactivas asociadas (colocadas tras la sección)
        for c_idx, card in enumerate(sec.get("interactive_cards", [])):
            cp = f"{sp}.interactive_cards[{c_idx}]"
            if not isinstance(card, dict):
                errors.append(f"{cp} debe ser objeto.")
                continue
            ckind = card.get("kind")
            if ckind not in ("svg2d", "three3d"):
                errors.append(f"{cp}.kind inválido: {ckind!r} (esperado 'svg2d' o 'three3d').")
            for rk in ("id", "nav_label", "title", "subtitle", "spec"):
                if not card.get(rk):
                    errors.append(f"{cp}.{rk} es obligatorio.")
            for req_sym in card.get("requires", []):
                if req_sym not in introduced_so_far:
                    errors.append(
                        f"{cp} ({card.get('id')}): referencia adelantada — requiere '{req_sym}' antes de introducirse."
                    )
            spec = card.get("spec") if isinstance(card.get("spec"), dict) else {}
            for ch_idx, ch in enumerate(spec.get("chips", [])):
                if isinstance(ch, dict):
                    for req_sym in ch.get("requires", []):
                        if req_sym not in introduced_so_far:
                            errors.append(
                                f"{cp}.spec.chips[{ch_idx}]: referencia adelantada '{req_sym}'."
                            )
            for sym in card.get("introduces", []):
                introduced_so_far.add(sym)

    # 4. Validar vf_quiz
    vf_quiz = data.get("vf_quiz")
    if not isinstance(vf_quiz, list) or not vf_quiz:
        errors.append("Falta lista 'vf_quiz' no vacía para Modo Repaso Activo.")
    else:
        seen_vf = set()
        for q_idx, q in enumerate(vf_quiz):
            qp = f"vf_quiz[{q_idx}]"
            if not isinstance(q, dict):
                errors.append(f"{qp} debe ser objeto.")
                continue
            qid = q.get("id")
            if not qid or qid in seen_vf:
                errors.append(f"{qp}.id faltante o duplicado: {qid!r}")
            seen_vf.add(qid)
            if not isinstance(q.get("answer"), bool):
                errors.append(f"{qp}.answer debe ser booleano (true/false).")
            for rk in ("statement_md", "explanation_md", "trap_tag", "section_ref"):
                if not q.get(rk):
                    errors.append(f"{qp}.{rk} es obligatorio.")
            sref = q.get("section_ref")
            if sref and sref not in section_ids:
                errors.append(f"{qp}.section_ref '{sref}' no existe en sections[].id.")

    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "sections": len(sections),
            "symbols_introduced": len(introduced_so_far),
            "vf_questions": len(vf_quiz) if isinstance(vf_quiz, list) else 0,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida un esquema JSON v3.0 de ficha UNI.")
    parser.add_argument("schema_json", help="Ruta al archivo JSON de esquema v3.0")
    args = parser.parse_args()

    path = Path(args.schema_json)
    if not path.exists():
        print(f"[X] No existe el archivo: {path}")
        return 1

    data = json.loads(path.read_text(encoding="utf-8"))
    res = validate_schema(data)
    st = res.get("stats", {})
    print(
        f"=== Schema Validator v3.0: {path.name} ===\n"
        f"  Secciones: {st.get('sections', 0)} | Símbolos: {st.get('symbols_introduced', 0)} | Quiz V/F: {st.get('vf_questions', 0)}"
    )
    if res["warnings"]:
        for w in res["warnings"]:
            print(f"  [!] {w}")
    if res["errors"]:
        for err in res["errors"]:
            print(f"  [X] {err}")
        print(f"===> FAILED ({len(res['errors'])} errores)")
        return 1
    print("===> SCHEMA VALID (Fase 1 aprobada)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
