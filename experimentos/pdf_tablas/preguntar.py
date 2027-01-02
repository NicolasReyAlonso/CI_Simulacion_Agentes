"""Hace las preguntas a Gemma 4 E4B (en local, con llama.cpp) sobre cada conversión.

Uso:  python preguntar.py MODELO.gguf [--mmproj MMPROJ.gguf]
Con --mmproj se añade la condición "vision": el modelo recibe la imagen de cada página.
Guarda resultados/respuestas.jsonl y continúa donde se quedó si se interrumpe.
"""
import argparse
import base64
import io
import json
import os
import time
from pathlib import Path

import pypdfium2 as pdfium
from llama_cpp import Llama

AQUI = Path(__file__).parent
RESULTADOS = AQUI / "resultados"
TEXTO = ["markitdown", "pdftotext", "pymupdf4llm", "pdfplumber", "registros"]
INSTRUCCION = ("Lee el documento y responde a la pregunta. Responde SOLO con el dato pedido, "
               "sin explicaciones. Si la celda está vacía o el dato no aparece en el documento, "
               "responde NO CONSTA.")


def imagenes(caso):
    doc = pdfium.PdfDocument(str(AQUI / "corpus" / f"{caso['pdf']}.pdf"))
    partes = []
    for p in caso["paginas"]:
        buf = io.BytesIO()
        doc[p - 1].render(scale=2).to_pil().save(buf, "PNG")
        uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
        partes.append({"type": "image_url", "image_url": {"url": uri}})
    doc.close()
    return partes


def cargar(modelo, mmproj):
    extra = {}
    if mmproj:
        from llama_cpp import mtmd_cpp
        from llama_cpp.llama_chat_format import Gemma4ChatHandler

        # Presupuesto máximo de tokens por imagen: con el valor por defecto las tablas
        # densas se ven demasiado pequeñas.
        original = mtmd_cpp.mtmd_context_params_default

        def parametros():
            p = original()
            p.image_min_tokens = p.image_max_tokens = 1120
            return p

        mtmd_cpp.mtmd_context_params_default = parametros
        extra = {"chat_handler": Gemma4ChatHandler(clip_model_path=mmproj, verbose=False),
                 "n_ubatch": 2048}
    n = os.cpu_count()
    return Llama(model_path=modelo, n_ctx=8192, n_batch=2048 if mmproj else 512,
                 n_threads=n, n_threads_batch=n, verbose=False, **extra)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modelo")
    ap.add_argument("--mmproj")
    args = ap.parse_args()
    casos = json.loads((AQUI / "preguntas.json").read_text(encoding="utf-8"))
    salida = RESULTADOS / "respuestas.jsonl"
    hechas = set()
    if salida.exists():
        for linea in salida.read_text(encoding="utf-8").splitlines():
            r = json.loads(linea)
            hechas.add((r["condicion"], r["caso"], r["n"]))

    # Primero todo el texto (sin proyector de imagen) y después la visión.
    tandas = [(None, TEXTO)] + ([(args.mmproj, ["vision"])] if args.mmproj else [])
    for mmproj, condiciones in tandas:
        llm = cargar(args.modelo, mmproj)
        for condicion in condiciones:
            # La visión es lenta en CPU: primero los casos de una sola página.
            orden = sorted(casos, key=lambda c: len(c["paginas"])) if condicion == "vision" else casos
            for caso in orden:
                for n, (pregunta, esperado) in enumerate(caso["preguntas"]):
                    if (condicion, caso["caso"], n) in hechas:
                        continue
                    if condicion == "vision":
                        contenido = imagenes(caso) + [
                            {"type": "text", "text": f"{INSTRUCCION}\n\nPREGUNTA: {pregunta}"}]
                    else:
                        doc = (RESULTADOS / "convertidos" /
                               f"{caso['caso']}__{condicion}.md").read_text(encoding="utf-8")
                        contenido = f"{INSTRUCCION}\n\nDOCUMENTO:\n{doc}\n\nPREGUNTA: {pregunta}"
                    t = time.time()
                    r = llm.create_chat_completion(
                        messages=[{"role": "user", "content": contenido}],
                        max_tokens=40, temperature=0.0, top_k=1)
                    fila = {"condicion": condicion, "caso": caso["caso"], "n": n,
                            "pregunta": pregunta, "esperado": esperado,
                            "respuesta": r["choices"][0]["message"]["content"].strip(),
                            "tokens_entrada": r["usage"]["prompt_tokens"],
                            "segundos": round(time.time() - t, 1)}
                    with salida.open("a", encoding="utf-8") as f:
                        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
                    print(condicion, caso["caso"], n, repr(fila["respuesta"]), esperado,
                          fila["segundos"], flush=True)
        llm.close()


if __name__ == "__main__":
    main()
