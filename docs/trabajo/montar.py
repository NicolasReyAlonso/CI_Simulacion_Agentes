"""Une los apartados del trabajo en un Word y un PDF.

Uso:  python docs/trabajo/montar.py     (necesita python-docx, pandoc, LibreOffice y pdftotext)

Las notas entre <!-- y --> no salen. Lo que va como [PENDIENTE: ...] sale resaltado en amarillo.
"""
import re
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

AQUI = Path(__file__).parent
PARTES = ("0_resumen", "1_introduccion", "2_estado_del_arte", "3_norma", "4_agentes", "5_resultados", "6_validacion",
          "7_discusion", "8_conclusiones", "9_referencias", "10_anexos")
TITULO = "¿Pasar de curso con suspensos cambia lo que se aprende?"
SUBTITULO = "Una simulación con agentes de la norma de promoción en la ESO"
PORTADA = ("[PENDIENTE: nombre y apellidos]", "Computación Inteligente", "Máster en Sistemas Inteligentes y Aplicaciones Numéricas en Ingeniería",
           "Instituto Universitario SIANI · Universidad de Las Palmas de Gran Canaria", "Enero de 2027")
ANCHO = Cm(16)
EN_PAGINA_NUEVA = ("Resumen", "1.", "4.", "Referencias", "Anexo A")
CICLO = "![Ciclo de decisión del alumno](figuras/ciclo_alumno.png)\n\n*Figura 2. Ciclo de decisión del alumno.*"


def texto():
    partes = []
    for n in PARTES:
        t = re.sub(r"<!--.*?-->", "", (AQUI / f"{n}.md").read_text(encoding="utf8"), flags=re.S)
        t = re.split(r"^## Referencias de este apartado", t, flags=re.M)[0]
        t = t.replace(r"\bar{g}", r"\overline{g}")  # LibreOffice dibuja mal \bar
        partes.append(re.sub(r"```mermaid.*?```", lambda _: CICLO, t, flags=re.S).strip())
    return "\n\n".join(partes)


def campo(p, instruccion, contenido=None):
    """Campo de Word (número de página o índice); si hay contenido, lo deja abierto para rellenarlo."""
    for tipo in ("begin", None, "separate"):
        r = p.add_run()._r
        e = OxmlElement("w:fldChar" if tipo else "w:instrText")
        if tipo:
            e.set(qn("w:fldCharType"), tipo)
        else:
            e.text = instruccion
            e.set(qn("xml:space"), "preserve")
        r.append(e)
    if contenido is not None:
        p.add_run(contenido)
        cerrar(p)


def cerrar(p):
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    p.add_run()._r.append(e)


def borde(celda, lado, color, grosor):
    pr = celda._tc.get_or_add_tcPr()
    b = pr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        pr.append(b)
    e = OxmlElement(f"w:{lado}")
    for k, v in (("val", "single"), ("sz", str(grosor)), ("color", color)):
        e.set(qn(f"w:{k}"), v)
    b.append(e)


def estilo(d, nombre):
    """Pandoc escribe los nombres de estilo de varias formas («Heading 1» o «heading 1»)."""
    return next(s for s in d.styles if s.name.lower() == nombre.lower())


def dar_formato(d):
    for s in d.sections:
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.5)
        s.header_distance, s.footer_distance, s.gutter = Cm(1.25), Cm(1.25), Cm(0)
        s.different_first_page_header_footer = True
        p = s.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        campo(p, "PAGE", "1")
    for nombre, tam, antes, despues in (("Normal", 11, 0, 8), ("Body Text", 11, 0, 8), ("First Paragraph", 11, 0, 8), ("Compact", 11, 0, 3),
                                        ("Block Text", 11, 4, 10), ("Heading 1", 18, 26, 10), ("Heading 2", 13.5, 14, 6), ("Heading 3", 11.5, 10, 4)):
        e = estilo(d, nombre)
        e.font.name, e.font.size = "Calibri", Pt(tam)
        fuentes = e.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fuentes.attrib.pop(qn(f"w:{a}"), None)
        fuentes.set(qn("w:cs"), "Calibri")
        e.paragraph_format.space_before, e.paragraph_format.space_after = Pt(antes), Pt(despues)
        e.paragraph_format.line_spacing = 1.12
        if nombre.startswith("Heading"):
            e.font.bold, e.font.italic, e.font.color.rgb, e.paragraph_format.keep_with_next = True, False, RGBColor(0x1F, 0x3A, 0x5F), True
    for p in d.paragraphs:
        if p.style.name.lower() == "heading 1" and p.text.startswith(EN_PAGINA_NUEVA):
            p.paragraph_format.page_break_before = True
        if p._p.findall(".//" + qn("w:drawing")):
            p.paragraph_format.keep_with_next = True
        for r in p.runs:
            if p.text.startswith("[PENDIENTE"):
                r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    for im in d.inline_shapes:
        escala = min(ANCHO / im.width, Cm(13) / im.height)
        im.height, im.width = int(im.height * escala), int(im.width * escala)
    for t in d.tables:
        t.alignment, t.autofit = WD_TABLE_ALIGNMENT.CENTER, False
        n = len(t.columns)
        largo = [max(5, *(max((len(x) for x in c.text.split()), default=0) * 1.25 for c in col.cells),
                     min(40, max(len(c.text) for c in col.cells)) ** 0.8 * 1.3) for col in t.columns]
        anchos = [int(ANCHO * x / sum(largo)) for x in largo]
        for i, fila in enumerate(t.rows):
            pr = fila._tr.get_or_add_trPr()
            pr.append(OxmlElement("w:cantSplit"))
            for j in range(n):
                c = fila.cells[j]
                c.width = anchos[j]
                borde(c, "bottom", "1F3A5F" if i in (0, len(t.rows) - 1) else "D0D0D0", 8 if i in (0, len(t.rows) - 1) else 4)
                for p in c.paragraphs:
                    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(3), Pt(3)
                    p.paragraph_format.keep_with_next = i < len(t.rows) - 1
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    for r in p.runs:
                        r.font.size = Pt(9.5)
                        r.font.bold = True if i == 0 else r.font.bold
        for j, col in enumerate(t.columns):
            col.width = anchos[j]
        sig = t._tbl.getnext()
        if sig is not None and sig.tag == qn("w:p"):
            Paragraph(sig, d).paragraph_format.space_before = Pt(8)


def portada_e_indice(d, paginas):
    primero = d.paragraphs[0]
    def antes(txt, tam=11, negrita=False, espacio=6, centro=True):
        p = primero.insert_paragraph_before()
        r = p.add_run(txt)
        r.font.size, r.font.bold = Pt(tam), negrita
        if txt.startswith("[PENDIENTE"):
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        p.paragraph_format.space_after = Pt(espacio)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else WD_ALIGN_PARAGRAPH.LEFT
        return p
    antes(TITULO, 24, True, 10).paragraph_format.space_before = Pt(170)
    antes(SUBTITULO, 15, False, 120)
    for x in PORTADA:
        antes(x, 12)
    p = antes("Índice", 18, True, 10, False)
    p.paragraph_format.page_break_before = True
    titulos = [(q.text, int(q.style.name[-1])) for q in d.paragraphs if q.style.name.lower() in ("heading 1", "heading 2")]
    for i, (t, nivel) in enumerate(titulos):
        q = primero.insert_paragraph_before()
        q.paragraph_format.tab_stops.add_tab_stop(ANCHO, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        q.paragraph_format.left_indent = Cm(0.7 * (nivel - 1))
        q.paragraph_format.space_after, q.paragraph_format.space_before = Pt(1), Pt(4 if nivel == 1 else 0)
        q.paragraph_format.line_spacing = 1.0
        if i == 0:
            campo(q, 'TOC \\o "1-2" \\h \\z \\u')
        q.add_run(f"{t}\t{paginas.get(t, 0)}").font.bold = nivel == 1
        if i == len(titulos) - 1:
            cerrar(q)
    return [t for t, _ in titulos]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "t.md").write_text(texto(), encoding="utf8")
        subprocess.run(["pandoc", "t.md", "-f", "markdown-implicit_figures", "-o", "base.docx", "--resource-path", str(AQUI), "-M", "lang=es"], cwd=tmp, check=True)
        paginas = {}
        for _ in range(2):  # la primera vuelta sirve para saber en qué página cae cada título
            d = Document(tmp / "base.docx")
            dar_formato(d)
            titulos = portada_e_indice(d, paginas)
            d.core_properties.title, d.core_properties.author = TITULO, ""
            d.save(tmp / "trabajo.docx")
            subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "trabajo.docx"], cwd=tmp, check=True, capture_output=True)
            hojas = subprocess.run(["pdftotext", "-layout", "trabajo.pdf", "-"], cwd=tmp, check=True, capture_output=True, text=True).stdout.split("\f")
            limpio = lambda x: re.sub(r"\s+", " ", x).strip()
            for t in titulos:
                for i, h in enumerate(hojas, 1):
                    if any(limpio(l) == limpio(t) for l in h.splitlines()):
                        paginas[t] = i
                        break
        print("páginas:", len(hojas) - 1, "| sin página:", [t for t in titulos if t not in paginas])
        for x in ("trabajo.docx", "trabajo.pdf"):
            (AQUI / x).write_bytes((tmp / x).read_bytes())


if __name__ == "__main__":
    main()
