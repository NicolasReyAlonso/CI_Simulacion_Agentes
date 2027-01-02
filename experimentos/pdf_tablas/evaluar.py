"""Puntúa las respuestas del modelo y mide cuánto conserva cada conversor.

Escribe resultados/resumen.md.
"""
import json
import re
from pathlib import Path

AQUI = Path(__file__).parent
RESULTADOS = AQUI / "resultados"
ORDEN = ["markitdown", "pdftotext", "pymupdf4llm", "pdfplumber", "registros", "vision"]


def numero(token, ingles):
    if ingles:
        token = token.replace(",", "")
    else:
        token = token.replace(".", "").replace(",", ".")
    return float(token)


def acierta(respuesta, esperado, ingles=False):
    r = respuesta.strip().strip(".*`\"' ").upper()
    if esperado == "NO CONSTA":
        return r == "NO CONSTA"
    if re.fullmatch(r"[\d.,]+", esperado):
        nums = re.findall(r"\d+(?:[.,]\d+)*", r)
        if not nums:
            return False
        try:
            return abs(numero(nums[-1], ingles) - numero(esperado, ingles)) < 1e-9
        except ValueError:
            return False
    if esperado == "D":
        return re.fullmatch(r"(GRUPO |GP )?D", r) is not None
    if esperado.startswith("GRUPO"):
        return re.search(r"\bIII\b", r) is not None
    return esperado.upper() in r


def filas_integras(texto, filas):
    """Fracción de filas cuyos valores salen todos en una misma línea y en orden."""
    lineas = [" ".join(l.replace("<br>", " ").split()) for l in texto.splitlines()]
    bien = 0
    for fila in filas:
        patron = ".*?".join(re.escape(" ".join(c.split())) for c in fila if c)
        bien += any(re.search(patron, l) for l in lineas)
    return bien / len(filas)


def tabla(cabecera, filas):
    return "\n".join(["| " + " | ".join(cabecera) + " |", "|" + "---|" * len(cabecera)]
                     + ["| " + " | ".join(str(c) for c in f) + " |" for f in filas])


def main():
    casos = json.loads((AQUI / "preguntas.json").read_text(encoding="utf-8"))
    ingles = {c["caso"]: c.get("ingles", False) for c in casos}
    respuestas = [json.loads(l) for l in
                  (RESULTADOS / "respuestas.jsonl").read_text(encoding="utf-8").splitlines()]
    for r in respuestas:
        r["ok"] = acierta(r["respuesta"], r["esperado"], ingles[r["caso"]])
    total = sum(len(c["preguntas"]) for c in casos)
    # Solo se comparan los métodos que han contestado todas las preguntas.
    condiciones = [c for c in ORDEN if sum(r["condicion"] == c for r in respuestas) == total]

    def nota(cond, filtro=lambda r: True):
        sel = [r for r in respuestas if r["condicion"] == cond and filtro(r)]
        return f"{sum(r['ok'] for r in sel)}/{len(sel)}"

    out = ["# Resultados", "", "## Aciertos de Gemma 4 E4B por caso", ""]
    out.append(tabla(["Caso", "Dificultad"] + condiciones,
                     [[c["caso"], c["dificultad"]] +
                      [nota(k, lambda r: r["caso"] == c["caso"]) for k in condiciones]
                      for c in casos] +
                     [["**Total**", ""] + [f"**{nota(k)}**" for k in condiciones]]))

    out += ["", "## Coste", ""]
    tiempos = json.loads((RESULTADOS / "tiempos.json").read_text(encoding="utf-8"))
    filas = []
    for k in condiciones:
        sel = [r for r in respuestas if r["condicion"] == k]
        media = lambda campo: sum(r[campo] for r in sel) / len(sel)
        conv = (f"{tiempos[k]['segundos'] / tiempos[k]['paginas'] * 1000:.0f}"
                if k in tiempos else "-")
        filas.append([k, conv, f"{media('tokens_entrada'):.0f}", f"{media('segundos'):.1f}"])
    out.append(tabla(["Método", "Conversión (ms/página)", "Tokens de entrada (media)",
                      "Segundos por pregunta (media)"], filas))

    out += ["", "## Filas íntegras en los PDF sintéticos", "",
            "Fracción de filas cuyos valores salen juntos y en orden en una sola línea.", ""]
    verdad = json.loads((AQUI / "corpus" / "sinteticos_verdad.json").read_text(encoding="utf-8"))
    textos = [k for k in condiciones if k != "vision"]
    filas = []
    for caso, v in verdad.items():
        filas.append([caso] + [
            f"{filas_integras((RESULTADOS / 'convertidos' / f'{caso}__{k}.md').read_text(encoding='utf-8'), v['filas']):.0%}"
            for k in textos])
    out.append(tabla(["Documento"] + textos, filas))

    out += ["", "## Respuestas falladas", ""]
    out.append(tabla(["Método", "Caso", "Pregunta", "Esperado", "Respondió"],
                     [[r["condicion"], r["caso"], r["pregunta"], r["esperado"],
                       " ".join(r["respuesta"].split())[:60].replace("|", "/")]
                      for r in respuestas if not r["ok"] and r["condicion"] in condiciones]))
    (RESULTADOS / "resumen.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
