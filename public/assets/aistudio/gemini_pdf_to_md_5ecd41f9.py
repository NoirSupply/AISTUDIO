r"""
Extractor multimodal de diapositivas PDF y fotos de pizarra hacia borrador Markdown
usando tu API key de Google AI Studio (GEMINI_API_KEY) y el SDK oficial google-genai.

Uso recomendado (ahorra cuota de Antigravity en OCR de ecuaciones en imagen):
  python scripts/gemini_pdf_to_md.py "references/diapositivas/Fisica/Semana_09/Semana 9 Péndulo Simple y Energía del MAS.pdf"
  python scripts/gemini_pdf_to_md.py "ruta/foto_pizarra.jpg" --out "%TEMP%\uni_ocr\pizarra.md"
  python scripts/gemini_pdf_to_md.py "ruta/slides.pdf" --pages 1-6 --model gemini-3.5-flash-lite
"""
import argparse
import base64
import os
import sys
import tempfile
import time
from pathlib import Path

from google import genai


SYSTEM_PROMPT = (
    "Eres un asistente académico riguroso de la UNI (Universidad Nacional de Ingeniería). "
    "Transcribe y estructura en Markdown limpio el contenido teórico, definiciones, teoremas, "
    "dominios/restricciones, unidades SI y ecuaciones matemáticas (en LaTeX $...$ y $$...$$) "
    "de las diapositivas o imágenes adjuntas.\n"
    "Reglas estrictas:\n"
    "1. Fidelidad absoluta al material: NO inventes fórmulas ni ejemplos externos.\n"
    "2. Define cada símbolo antes de usarlo y coloca cada propiedad en su propia viñeta.\n"
    "3. Usa exclusivamente contexto UNI: NUNCA escribas las palabras 'CEPRE', "
    "'preuniversitario', 'academia' ni 'admisión'.\n"
    "4. Al final incluye una sección '**Trampas de V/F y Notas Clave**' si el material "
    "contiene condiciones límite (p. ej. ángulos pequeños < 15°, restricciones de dominio).\n"
    "5. Si una ecuación en imagen es poco legible, indícalo explícitamente como [ILEGIBLE] en lugar de adivinar."
)

MIME_BY_EXT = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


def parse_pages(spec: str | None):
    if not spec:
        return None
    parts = spec.split("-", 1)
    if len(parts) == 1:
        p = int(parts[0])
        return (p, p)
    return (int(parts[0]), int(parts[1]))


def wait_file_active(client: genai.Client, file_obj):
    name = file_obj.name
    for _ in range(30):
        state = getattr(getattr(file_obj, "state", None), "name", None) or str(getattr(file_obj, "state", ""))
        if "ACTIVE" in state.upper() or state == "":
            return file_obj
        if "FAILED" in state.upper():
            raise RuntimeError(f"Error al procesar archivo en Gemini Files API: {name}")
        time.sleep(1.5)
        file_obj = client.files.get(name=name)
    return file_obj


def extract_to_markdown(
    input_path: Path,
    model: str,
    pages: tuple[int, int] | None,
    resolution: str,
    extra_prompt: str | None,
) -> tuple[str, object]:
    if not os.environ.get("GEMINI_API_KEY"):
        raise EnvironmentError(
            "Falta la variable de entorno GEMINI_API_KEY. Configúrala con tu clave de Google AI Studio."
        )

    ext = input_path.suffix.lower()
    mime_type = MIME_BY_EXT.get(ext)
    if not mime_type:
        raise ValueError(f"Extensión no soportada ({ext}). Usa: {', '.join(sorted(MIME_BY_EXT))}")

    client = genai.Client()
    uploaded = None
    try:
        prompt_text = (
            "Transcribe íntegramente las definiciones, ecuaciones, diagramas descritos y "
            "condiciones del archivo adjunto en un borrador Markdown ordenado deductivamente."
        )
        if extra_prompt:
            prompt_text += f"\nInstrucción adicional: {extra_prompt}"

        if ext == ".pdf":
            uploaded = client.files.upload(file=str(input_path), config={"mime_type": mime_type})
            uploaded = wait_file_active(client, uploaded)
            doc_block = {
                "type": "document",
                "uri": uploaded.uri,
                "mime_type": mime_type,
                "resolution": resolution,
            }
            if pages is not None:
                doc_block["processing"] = {
                    "type": "static",
                    "page_options": {
                        "start_page": pages[0],
                        "end_page": pages[1],
                        "content_layers": ["page_image"],
                    },
                }
            content = [doc_block, {"type": "text", "text": prompt_text}]
        else:
            b64 = base64.b64encode(input_path.read_bytes()).decode("ascii")
            content = [
                {"type": "image", "data": b64, "mime_type": mime_type, "resolution": resolution},
                {"type": "text", "text": prompt_text},
            ]

        interaction = client.interactions.create(
            model=model,
            system_instruction=SYSTEM_PROMPT,
            input=content,
            store=False,
        )
        return interaction.output_text or "", getattr(interaction, "usage", None)
    finally:
        if uploaded is not None:
            try:
                client.files.delete(name=uploaded.name)
            except Exception:
                pass


def main():
    parser = argparse.ArgumentParser(
        description="Transcribe PDFs de diapositivas o fotos a borrador Markdown usando GEMINI_API_KEY."
    )
    parser.add_argument("input", help="Ruta al PDF o imagen (.pdf, .png, .jpg, .webp)")
    parser.add_argument(
        "--model",
        default="gemini-4-hydrogen",
        help="Modelo Gemini (ej. gemini-4-hydrogen, gemini-3.5-flash-lite, gemini-4-argon)",
    )
    parser.add_argument("--pages", default=None, help="Rango de páginas para PDF, ej. 1-9")
    parser.add_argument(
        "--resolution",
        default="high",
        choices=["low", "medium", "high"],
        help="Resolución multimodal para fórmulas en imagen (default: high)",
    )
    parser.add_argument("--prompt", default=None, help="Instrucción adicional opcional")
    parser.add_argument(
        "--out",
        default=None,
        help="Ruta de salida .md (por defecto %%TEMP%%\\uni_ocr_drafts\\<nombre>.md)",
    )
    args = parser.parse_args()

    in_path = Path(args.input).resolve()
    if not in_path.exists():
        print(f"Error: no existe el archivo {in_path}", file=sys.stderr)
        sys.exit(1)

    if "LIBRO" in in_path.name.upper() or "MATERIAL" in in_path.name.upper():
        print(
            "Aviso: este script está pensado para diapositivas (references/diapositivas/) y fotos de pizarra.",
            file=sys.stderr,
        )

    pages = parse_pages(args.pages)
    if args.out:
        out_path = Path(args.out)
    else:
        out_dir = Path(tempfile.gettempdir()) / "uni_ocr_drafts"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{in_path.stem}_borrador.md"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    md_text, usage = extract_to_markdown(in_path, args.model, pages, args.resolution, args.prompt)
    out_path.write_text(md_text.rstrip() + "\n", encoding="utf-8", newline="\n")
    print(f"[OK] Guardado: {out_path} ({len(md_text)} chars)")
    if usage:
        print(f"[USAGE] {usage}")


if __name__ == "__main__":
    main()
