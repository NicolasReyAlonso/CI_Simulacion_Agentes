"""Descarga los PDFs reales del experimento (documentos públicos del BOE y de arXiv)."""
import time
import urllib.request
from pathlib import Path

CORPUS = Path(__file__).parent / "corpus"

BOE = "https://www.boe.es/boe/dias/{}/pdfs/{}.pdf"
DOCUMENTOS = {
    # celdas combinadas (un valor vale para varias filas) y grupos verticales
    "boe_textil": BOE.format("2026/03/18", "BOE-A-2026-6383"),
    # varias tablas casi idénticas que solo se distinguen por el título
    "boe_ferralla": BOE.format("2026/06/03", "BOE-A-2026-11926"),
    # tabla larga que ocupa dos páginas
    "boe_tierra": BOE.format("2026/04/15", "BOE-A-2026-8351"),
    # cabeceras de dos niveles y celdas vacías
    "boe_electrico": BOE.format("2026/12/29", "BOE-A-2026-27419"),
    # celdas vacías que agrupan filas
    "boe_logistica": BOE.format("2026/07/02", "BOE-A-2026-14410"),
    # artículo científico: tabla con muchas celdas vacías y grupos
    "arxiv_transformer": "https://arxiv.org/pdf/1706.03762",
}


def main():
    CORPUS.mkdir(exist_ok=True)
    for nombre, url in DOCUMENTOS.items():
        destino = CORPUS / f"{nombre}.pdf"
        if destino.exists():
            continue
        peticion = urllib.request.Request(url, headers={"User-Agent": "experimento-pdf/1.0"})
        with urllib.request.urlopen(peticion, timeout=90) as r:
            datos = r.read()
        if not datos.startswith(b"%PDF"):
            raise SystemExit(f"{url} no devolvió un PDF")
        destino.write_bytes(datos)
        print(nombre, len(datos), "bytes")
        time.sleep(1)


if __name__ == "__main__":
    main()
