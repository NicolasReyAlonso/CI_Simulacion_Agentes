"""Genera PDFs "difíciles" cuyo contenido conocemos exactamente (datos inventados).

Al saber qué hay en cada celda podemos medir sin ambigüedad cuánto conserva cada conversor.
Además de los PDFs, escribe corpus/sinteticos_verdad.json con las tablas originales.
"""
import json
import random
from pathlib import Path

import pypdfium2 as pdfium
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

CORPUS = Path(__file__).parent / "corpus"
ESTILOS = getSampleStyleSheet()
REJILLA = TableStyle([
    ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
])


def eur(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def parrafo(texto, estilo="BodyText"):
    return Paragraph(texto, ESTILOS[estilo])


def sin_bordes(rng):
    cabecera = ["Departamento", "Personal", "Material", "Viajes", "Equipos", "Total"]
    nombres = ["Informática y Sistemas", "Matemáticas", "Física", "Ingeniería Civil",
               "Filología Moderna", "Ciencias Clínicas", "Economía Aplicada", "Química",
               "Derecho Público", "Educación Física", "Biología", "Enfermería"]
    filas = []
    for n in nombres:
        v = [round(rng.uniform(1000, 90000), 2) for _ in range(4)]
        celdas = [eur(x) for x in v]
        if rng.random() < 0.35:  # alguna partida sin dotación: celda vacía
            i = rng.randrange(4)
            celdas[i], v[i] = "", 0
        filas.append([n] + celdas + [eur(sum(v))])
    t = Table([cabecera] + filas, hAlign="LEFT")
    t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 8),
                           ("ALIGN", (1, 0), (-1, -1), "RIGHT")]))
    doc = SimpleDocTemplate(str(CORPUS / "sin_bordes.pdf"), pagesize=A4)
    doc.build([parrafo("Presupuesto por departamento (euros)", "Heading2"), t,
               Spacer(1, 12), parrafo("Las celdas en blanco indican partidas sin dotación.")])
    return cabecera, filas


def multipagina(rng):
    cabecera = ["Expediente", "Solicitante", "Fecha", "Importe", "Tasa", "Estado"]
    apellidos = ["García", "Pérez", "Santana", "Rodríguez", "Medina", "Hernández", "Suárez"]
    filas = [[f"EXP-{2000 + i}", f"{rng.choice(apellidos)} {rng.choice(apellidos)}",
              f"{rng.randint(1, 28):02d}/{rng.randint(1, 12):02d}/2026",
              eur(rng.uniform(100, 9000)), eur(rng.uniform(5, 90)),
              rng.choice(["Resuelto", "Pendiente", "Subsanación", "Denegado"])]
             for i in range(110)]
    # Sin repetir la cabecera: caso habitual en documentos administrativos mal maquetados.
    t = Table([cabecera] + filas, repeatRows=0)
    t.setStyle(REJILLA)
    SimpleDocTemplate(str(CORPUS / "multipagina.pdf"), pagesize=A4).build(
        [parrafo("Relación de expedientes", "Heading2"), t])
    return cabecera, filas


def multilinea(rng):
    cabecera = ["Código", "Procedimiento", "Documentación requerida", "Plazo", "Órgano"]
    datos = [
        ("PR-01", "Reconocimiento de créditos cursados en otra universidad",
         "Certificación académica oficial, guías docentes selladas y justificante del pago de la tasa",
         "20 días", "Comisión de Reconocimiento"),
        ("PR-02", "Anulación de matrícula por causa sobrevenida",
         "Solicitud motivada e informe médico o contrato de trabajo", "10 días", "Decanato"),
        ("PR-03", "Devolución de precios públicos",
         "Resguardo bancario, resolución que origina el derecho y número de cuenta", "45 días", "Gerencia"),
        ("PR-04", "Simultaneidad de estudios oficiales",
         "Expediente académico y justificación de compatibilidad horaria", "15 días", "Vicerrectorado de Estudiantes"),
        ("PR-05", "Evaluación por tribunal extraordinario",
         "Escrito razonado dirigido a la dirección del centro", "5 días", "Dirección del Centro"),
        ("PR-06", "Título de doctorado con mención internacional",
         "Certificado de estancia de tres meses e informes de dos expertos externos",
         "30 días", "Escuela de Doctorado"),
    ]
    filas = [list(d) for d in datos]
    celdas = [[parrafo(c) for c in f] for f in [cabecera] + filas]
    t = Table(celdas, colWidths=[45, 130, 190, 45, 85])
    t.setStyle(REJILLA)
    SimpleDocTemplate(str(CORPUS / "multilinea.pdf"), pagesize=A4, leftMargin=40,
                      rightMargin=40).build([parrafo("Catálogo de procedimientos", "Heading2"), t])
    return cabecera, filas


def dos_columnas(rng):
    cabecera = ["Curso", "Plazas", "Nota de corte", "Precio crédito"]
    filas = [[f"{c}.º {g}", str(rng.randint(20, 120)), f"{rng.uniform(5, 12):.3f}".replace(".", ","),
              eur(rng.uniform(9, 40))] for c in (1, 2, 3) for g in ("Grado", "Máster")]
    ancho, alto = A4
    doc = BaseDocTemplate(str(CORPUS / "dos_columnas.pdf"), pagesize=A4)
    col = (ancho - 90) / 2
    doc.addPageTemplates([PageTemplate(frames=[Frame(30, 40, col, alto - 80),
                                               Frame(60 + col, 40, col, alto - 80)])])
    relleno = ("La presente instrucción regula el acceso a las enseñanzas oficiales y fija los "
               "criterios de ordenación de las solicitudes presentadas en plazo. Las personas "
               "interesadas podrán formular reclamación ante la comisión correspondiente. ")
    t = Table([cabecera] + filas, colWidths=[70, 45, 65, 65])
    t.setStyle(REJILLA)
    historia = [parrafo("Instrucción de admisión", "Heading2")]
    historia += [parrafo(relleno * 2) for _ in range(5)]
    historia += [parrafo("Oferta de plazas", "Heading3"), t]
    historia += [parrafo(relleno * 2) for _ in range(6)]
    doc.build(historia)
    return cabecera, filas


def escaneado(rng):
    """Una tabla rasterizada: el PDF no tiene capa de texto, como un papel escaneado."""
    cabecera = ["Concepto", "Base", "IGIC", "Total"]
    filas = []
    for c in ["Matrícula", "Seguro escolar", "Expedición de título", "Certificado", "Carné"]:
        b = round(rng.uniform(5, 900), 2)
        filas.append([c, eur(b), eur(b * 0.07), eur(b * 1.07)])
    tmp = CORPUS / "_tmp.pdf"
    t = Table([cabecera] + filas)
    t.setStyle(REJILLA)
    SimpleDocTemplate(str(tmp), pagesize=landscape(A4)).build(
        [parrafo("Liquidación de precios (copia escaneada)", "Heading2"), t])
    doc = pdfium.PdfDocument(str(tmp))
    imagen = doc[0].render(scale=2).to_pil().convert("RGB")
    doc.close()
    imagen.save(CORPUS / "escaneado.pdf", resolution=144)
    tmp.unlink()
    return cabecera, filas


if __name__ == "__main__":
    CORPUS.mkdir(exist_ok=True)
    rng = random.Random(2027)
    verdad = {}
    for f in (sin_bordes, multipagina, multilinea, dos_columnas, escaneado):
        cab, filas = f(rng)
        verdad[f.__name__] = {"cabecera": cab, "filas": filas}
    (CORPUS / "sinteticos_verdad.json").write_text(
        json.dumps(verdad, ensure_ascii=False, indent=1), encoding="utf-8")
    print("OK", list(verdad))
