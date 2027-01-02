"""Convierte las páginas de cada caso con varios extractores y guarda el texto resultante.

Salidas: resultados/convertidos/<caso>__<conversor>.md y resultados/tiempos.json
"""
import json
import re
import subprocess
import tempfile
import time
from pathlib import Path

import pdfplumber
import pymupdf4llm
import pypdfium2 as pdfium
from markitdown import MarkItDown

AQUI = Path(__file__).parent
CORPUS = AQUI / "corpus"
SALIDA = AQUI / "resultados" / "convertidos"


# ---------------------------------------------------------------- conversores
def con_markitdown(ruta):
    return MarkItDown().convert(ruta).markdown


def con_pdftotext(ruta):
    return subprocess.run(["pdftotext", "-layout", str(ruta), "-"],
                          capture_output=True, text=True, check=True).stdout


def con_pymupdf4llm(ruta):
    return pymupdf4llm.to_markdown(str(ruta), show_progress=False)


def _limpio(t):
    return " ".join((t or "").split())


def _rejilla(tabla):
    """Matriz de la tabla repitiendo el valor de las celdas combinadas en cada hueco que cubren."""
    filas = tabla.rows
    cols = tabla.columns
    centros_x = []
    for c in cols:
        cajas = [x for x in c.cells if x]
        estrecha = min(cajas, key=lambda b: b[2] - b[0])
        centros_x.append((estrecha[0] + estrecha[2]) / 2)
    centros_y = []
    for f in filas:
        cajas = [x for x in f.cells if x]
        baja = min(cajas, key=lambda b: b[3] - b[1])
        centros_y.append((baja[1] + baja[3]) / 2)
    texto = {}
    for fila, valores in zip(filas, tabla.extract()):
        for caja, v in zip(fila.cells, valores):
            if caja:
                texto[caja] = _limpio(v)
    return [[next((texto[b] for b in texto
                   if b[0] <= x <= b[2] and b[1] <= y <= b[3]), "")
             for x in centros_x] for y in centros_y]


def _como_markdown(tabla):
    filas = [[_limpio(c) for c in f] for f in tabla.extract()]
    lineas = ["| " + " | ".join(f) + " |" for f in filas]
    lineas.insert(1, "|" + "---|" * len(filas[0]))
    return "\n".join(lineas)


def _como_registros(tabla, previa):
    """Una línea por fila, con el nombre de la columna pegado a cada valor.

    `previa` son los nombres de columna de la última tabla de la página anterior: si esta
    tabla empieza directamente con datos y tiene las mismas columnas, es su continuación.
    """
    rejilla = _rejilla(tabla)
    if previa and len(previa) == len(rejilla[0]) and any(
            re.search(r"\d{2}", c) for c in rejilla[0]):
        nombres, n = previa, 0
    else:
        # Filas de cabecera: la primera, y las siguientes mientras la anterior tenga celdas
        # que abarcan varias columnas, la primera celda venga combinada desde arriba o la
        # cabecera sea solo la numeración de columnas.
        n = 1
        if len(rejilla) > 2 and all(re.fullmatch(r"\d+(\.\d+)?", c) for c in rejilla[0] if c):
            n = 2
        while n < len(rejilla) - 1 and (None in tabla.rows[n - 1].cells
                                        or tabla.rows[n].cells[0] is None):
            n += 1
        nombres = []
        for j in range(len(rejilla[0])):
            partes = []
            for i in range(n):
                v = rejilla[i][j]
                if v and v not in partes:
                    partes.append(v)
            nombres.append(" / ".join(partes) or f"columna {j + 1}")
    lineas = ["- " + "; ".join(f"{k}: {v or '(vacío)'}" for k, v in zip(nombres, f))
              for f in rejilla[n:]]
    return "\n".join(lineas), nombres


def _con_pdfplumber(ruta, registros):
    trozos = []
    previa = None  # columnas de la última tabla de la página anterior
    with pdfplumber.open(ruta) as pdf:
        for pagina in pdf.pages:
            tablas = sorted(pagina.find_tables(), key=lambda t: t.bbox[1])
            arriba = 0
            ultima = None
            for i, t in enumerate(tablas):
                if t.bbox[1] > arriba:
                    banda = pagina.crop((0, arriba, pagina.width, t.bbox[1]))
                    trozos.append(banda.extract_text())
                if registros:
                    texto, ultima = _como_registros(t, previa if i == 0 else None)
                else:
                    texto = _como_markdown(t)
                trozos.append(texto)
                arriba = max(arriba, t.bbox[3])
            previa = ultima
            if arriba < pagina.height:
                trozos.append(pagina.crop((0, arriba, pagina.width, pagina.height)).extract_text())
    return "\n\n".join(t for t in trozos if t and t.strip())


def con_pdfplumber(ruta):
    return _con_pdfplumber(ruta, registros=False)


def con_registros(ruta):
    return _con_pdfplumber(ruta, registros=True)


CONVERSORES = {
    "markitdown": con_markitdown,
    "pdftotext": con_pdftotext,
    "pymupdf4llm": con_pymupdf4llm,
    "pdfplumber": con_pdfplumber,
    "registros": con_registros,
}


# ---------------------------------------------------------------- ejecución
def recortar(pdf, paginas, destino):
    origen = pdfium.PdfDocument(str(pdf))
    nuevo = pdfium.PdfDocument.new()
    nuevo.import_pages(origen, [p - 1 for p in paginas])
    nuevo.save(str(destino))
    nuevo.close()
    origen.close()


def main():
    casos = json.loads((AQUI / "preguntas.json").read_text(encoding="utf-8"))
    SALIDA.mkdir(parents=True, exist_ok=True)
    tiempos = {n: {"segundos": 0.0, "paginas": 0, "fallos": []} for n in CONVERSORES}
    with tempfile.TemporaryDirectory() as tmp:
        for caso in casos:
            trozo = Path(tmp) / f"{caso['caso']}.pdf"
            recortar(CORPUS / f"{caso['pdf']}.pdf", caso["paginas"], trozo)
            for nombre, funcion in CONVERSORES.items():
                t = time.time()
                try:
                    texto = funcion(trozo)
                except Exception as e:  # se anota y se sigue: es un resultado del experimento
                    texto = ""
                    tiempos[nombre]["fallos"].append(f"{caso['caso']}: {e!r}")
                tiempos[nombre]["segundos"] += time.time() - t
                tiempos[nombre]["paginas"] += len(caso["paginas"])
                (SALIDA / f"{caso['caso']}__{nombre}.md").write_text(texto, encoding="utf-8")
            print(caso["caso"], "convertido", flush=True)
    (AQUI / "resultados" / "tiempos.json").write_text(
        json.dumps(tiempos, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
