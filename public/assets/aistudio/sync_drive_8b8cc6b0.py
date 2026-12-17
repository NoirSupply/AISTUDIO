#!/usr/bin/env python3
"""
sync_drive.py — Sincroniza archivos livianos desde Google Drive hacia el repo GitHub CEPRE-UNI.
Excluye PDFs, fotos de pizarra, videos MP4, HEIC, renders de páginas, copilot, tmp, scratch y cachés.
"""

from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import argparse
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT_FOLDER_ID = "1CcW4d2n3mN1qub5PK0I8Wop1KaIFiRfB"
REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "scripts" / ".drive_sync_manifest.json"

SKIP_FOLDER_PATHS = {
    "references/diapositivas",
    "references/evaluaciones_ep2",
    "references/evaluaciones_final",
    "references/evaluaciones_pc5",
    "references/fotos_pizarra",
    "scratch",
    "tmp",
    "apuntes/video",
    "_proceso_6112",
    "copilot",
    ".copilot",
    ".obsidian",
    ".system_generated",
    ".agents/skills/cepre-lab-builder/archive",
    "__pycache__",
}
SKIP_EXTS = {
    ".pdf", ".mp4", ".avi", ".mov", ".mkv", ".wav", ".mp3", ".flac", ".ogg", ".m4a",
    ".zip", ".rar", ".7z", ".pyc", ".heic", ".blend", ".blend1",
}
SKIP_FILES = {"procesar_6112.py", "audit_lab.ps1"}
SKIP_FILE_PREFIXES = ("aplicar_", "reporte_qa_")
FORCE_ADD_FILES = ["banco_pc5_pasadas.txt"]


def gdrive_ls(folder_id: str) -> list[dict]:
    out = subprocess.check_output(
        ["gdrive", "readonly", "ls", folder_id, "--json"],
        text=True,
    )
    return json.loads(out)


def scan_drive(folder_id: str = ROOT_FOLDER_ID, prefix: str = "") -> dict[str, dict]:
    found: dict[str, dict] = {}
    for entry in gdrive_ls(folder_id):
        name = entry["name"]
        rel = f"{prefix}/{name}" if prefix else name
        if entry["mimeType"] == "application/vnd.google-apps.folder":
            if rel in SKIP_FOLDER_PATHS or name in {"__pycache__", ".system_generated"}:
                continue
            found.update(scan_drive(entry["id"], rel))
        else:
            if rel in SKIP_FILES or name in SKIP_FILES:
                continue
            if any(name.startswith(pref) for pref in SKIP_FILE_PREFIXES):
                continue
            ext = os.path.splitext(name)[1].lower()
            if ext in SKIP_EXTS:
                continue
            found[rel] = {
                "id": entry["id"],
                "modifiedTime": entry.get("modifiedTime", ""),
                "size": int(entry.get("size") or 0),
            }
    return found


def load_manifest() -> dict[str, dict]:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {}


def save_manifest(manifest: dict[str, dict]) -> None:
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def download_file(rel: str, file_id: str) -> str:
    dest = REPO_ROOT / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(
        ["gdrive", "readonly", "download", file_id, "--out", str(dest)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return rel


def git_push(commit_msg: str) -> bool:
    subprocess.check_call(["git", "-C", str(REPO_ROOT), "add", "-A"])
    for f in FORCE_ADD_FILES:
        if (REPO_ROOT / f).exists():
            subprocess.check_call(["git", "-C", str(REPO_ROOT), "add", "-f", f])
    status = subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "status", "--porcelain"],
        text=True,
    ).strip()
    if not status:
        print("Sin cambios nuevos para commitear en GitHub.")
        return False
    subprocess.check_call(["git", "-C", str(REPO_ROOT), "commit", "-m", commit_msg])
    subprocess.check_call(["git", "-C", str(REPO_ROOT), "push", "origin", "main"])
    print("Cambios subidos a GitHub (origin/main).")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Sincroniza Drive -> repo CEPRE-UNI")
    parser.add_argument("--check", action="store_true", help="Solo lista diferencias sin descargar")
    parser.add_argument("--sync", action="store_true", help="Descarga archivos nuevos/modificados desde Drive")
    parser.add_argument("--push", action="store_true", help="Hace commit y push a GitHub si hubo cambios")
    parser.add_argument("--init-manifest", action="store_true", help="Genera el manifiesto con el estado actual de Drive sin descargar")
    args = parser.parse_args()

    if not any([args.check, args.sync, args.push, args.init_manifest]):
        args.check = True

    drive_state = scan_drive()
    manifest = load_manifest()

    if args.init_manifest:
        save_manifest(drive_state)
        print(f"Manifiesto inicializado con {len(drive_state)} archivos.")
        return 0

    to_download: list[tuple[str, dict]] = []
    for rel, meta in sorted(drive_state.items()):
        local_path = REPO_ROOT / rel
        prev = manifest.get(rel)
        if not local_path.exists():
            to_download.append((rel, meta))
        elif prev is None or meta["modifiedTime"] > prev.get("modifiedTime", "") or meta["size"] != prev.get("size"):
            to_download.append((rel, meta))

    print(f"Archivos livianos en Drive: {len(drive_state)} | Pendientes por bajar: {len(to_download)}")
    for rel, meta in to_download[:30]:
        print(f"  - {rel} ({meta['modifiedTime']})")
    if len(to_download) > 30:
        print(f"  ... y {len(to_download) - 30} más.")

    if args.check:
        return 0

    if args.sync and to_download:
        errors = []
        with ThreadPoolExecutor(max_workers=10) as ex:
            futs = {ex.submit(download_file, rel, meta["id"]): (rel, meta) for rel, meta in to_download}
            for fut in as_completed(futs):
                rel, meta = futs[fut]
                try:
                    fut.result()
                    manifest[rel] = meta
                except Exception as exc:
                    errors.append((rel, str(exc)))
        save_manifest(manifest)
        print(f"Descargados: {len(to_download) - len(errors)} | Errores: {len(errors)}")
        for rel, err in errors:
            print(f"ERROR {rel}: {err}", file=sys.stderr)
        if errors:
            return 1
    elif args.sync:
        save_manifest(drive_state)

    if args.push:
        git_push("Sync automático desde Google Drive")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
