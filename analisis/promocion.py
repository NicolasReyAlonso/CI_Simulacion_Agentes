"""¿Se pasa de curso en la ESO con más facilidad desde la LOMLOE? ¿En todas partes igual?

Uso:  python analisis/promocion.py                  (lee datos/promocion_eso.csv)
      python analisis/promocion.py --pisa DIR       (lo cruza con los microdatos de PISA)
      python analisis/promocion.py --extraer DIR    (rehace el CSV desde las series del Ministerio)

En --extraer, DIR contiene series_02_01.csv a series_02_08.csv, descargadas de la estadística de resultados
académicos (EDUCAbase): porcentaje de alumnado que promociona, por tipo de promoción.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

CSV = Path(__file__).parent.parent / "datos" / "promocion_eso.csv"
ANTES, DESPUES = ("2016-17", "2017-18", "2018-19"), ("2022-23", "2023-24", "2024-25")


def tipo(texto):
    t = texto.lower()
    return "total" if "total" in t else "con_suspensos" if "no superadas" in t else "todo_aprobado"


def extraer(carpeta):
    filas = []
    for i in range(1, 9):
        grado, por_centro = (i + 1) // 2, i % 2 == 0
        with open(Path(carpeta) / f"series_02_0{i}.csv", encoding="utf-8-sig") as f:
            for r in csv.reader(f, delimiter=";"):
                if len(r) != 5 or r[3] == "periodo" or r[4] in ("", "..", "-", "."):
                    continue
                territorio = "España" if r[2] == "TOTAL" else r[2].strip()
                if por_centro and (territorio != "España" or r[1].upper().startswith("TOD") or r[1].upper() == "TOTAL"):
                    continue
                if not por_centro and r[1] != "AMBOS SEXOS":
                    continue
                centro = r[1].strip() if por_centro else "todos"
                filas.append((r[3], grado, territorio, centro, tipo(r[0]), float(r[4].replace(",", "."))))
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["curso", "grado", "territorio", "centro", "tipo", "porcentaje"])
        w.writerows(sorted(filas))


def leer():
    """Media de los cuatro cursos de la ESO, solo donde están los cuatro."""
    d = defaultdict(list)
    with open(CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d[r["curso"], r["territorio"], r["centro"], r["tipo"]].append(float(r["porcentaje"]))
    return {k: np.mean(v) for k, v in d.items() if len(v) == 4}


def periodo(d, cursos, territorio, centro, t):
    v = [d[c, territorio, centro, t] for c in cursos if (c, territorio, centro, t) in d]
    return np.mean(v) if v else np.nan


def tendencia(d):
    """Lo que tocaría en 2022-25 si hubiera seguido la recta de 2011-12 a 2018-19."""
    previos = [c for c in sorted({k[0] for k in d}) if "2011-12" <= c <= "2018-19"]
    print("\nEspaña, 2022-25: esperado según la tendencia de 2011-19, y real (%)")
    for t in ("total", "todo_aprobado", "con_suspensos"):
        recta = np.polyfit([int(c[:4]) for c in previos], [d[c, "España", "todos", t] for c in previos], 1)
        print(f"{t:14s} {np.polyval(recta, 2023):5.1f}  {periodo(d, DESPUES, 'España', 'todos', t):5.1f}")
    for nombre, p in (("antes", ANTES), ("después", DESPUES)):
        suspende = 100 - periodo(d, p, "España", "todos", "todo_aprobado")
        pasa = 100 * periodo(d, p, "España", "todos", "con_suspensos") / suspende
        print(f"{nombre}: suspende algo el {suspende:.1f} %, y de ellos pasa el {pasa:.1f} %")


def medias_pisa(args):
    from indicadores_vs_pisa import cargar, m

    anio, d = cargar(args)
    return anio, {r: [m(d, mat, d["region"] == r)[0] for mat in ("MATH", "READ")] for r in np.unique(d["region"]) if r}


def cruce_pisa(d, carpeta):
    """¿Cambió distinto PISA donde más subió pasar de curso? Son 17 comunidades: muy poca precisión."""
    from concurrent.futures import ProcessPoolExecutor

    otros = {"Baleares": "Balears, Illes", "C. Valenciana": "Comunitat Valenciana", "La Rioja": "Rioja, La"}
    nombres = {k[1] for k in d}
    with ProcessPoolExecutor() as ex:
        pisa = dict(ex.map(medias_pisa, [(carpeta, a) for a in (2015, 2018, 2025)]))
    print("\nCorrelación entre el cambio en pasar de curso y el cambio en PISA hasta 2025")
    for base in (2015, 2018):
        for j, mat in enumerate(("matemáticas", "lectura")):
            pares = []
            for r in pisa[base]:
                terr = otros.get(r) or next(n for n in nombres if n == r or n.startswith(r + ","))
                pares.append((periodo(d, DESPUES, terr, "todos", "total") - periodo(d, ANTES, terr, "todos", "total"),
                              pisa[2025][r][j] - pisa[base][r][j]))
            c, margen = np.corrcoef(np.transpose(pares))[0, 1], 1.96 / np.sqrt(len(pares) - 3)
            print(f"desde {base}, {mat}: {c:+.2f}  [{np.tanh(np.arctanh(c) - margen):+.2f}, "
                  f"{np.tanh(np.arctanh(c) + margen):+.2f}]  ({len(pares)} comunidades)")


def main():
    d = leer()
    print("España, media de los cuatro cursos (%)\ncurso     pasa  todo aprobado  con suspensos  no pasa")
    for c in sorted({k[0] for k in d}):
        v = [d.get((c, "España", "todos", t), np.nan) for t in ("total", "todo_aprobado", "con_suspensos")]
        print(f"{c}  {v[0]:5.1f}  {v[1]:12.1f}  {v[2]:13.1f}  {100 - v[0]:7.1f}")
    for titulo, claves in (
        ("Comunidad", [(t, "todos") for t in sorted({k[1] for k in d if k[2] == "todos"})]),
        ("Tipo de centro", [("España", c) for c in sorted({k[2] for k in d if k[2] != "todos"})]),
    ):
        print(f"\n{titulo}: cambio de {ANTES[0]}/{ANTES[-1]} a {DESPUES[0]}/{DESPUES[-1]}, en puntos")
        print(f"{'':34s}  pasa  todo aprobado  con suspensos   no pasa")
        filas = []
        for terr, cen in claves:
            a, b = ([periodo(d, p, terr, cen, t) for t in ("total", "todo_aprobado", "con_suspensos")] for p in (ANTES, DESPUES))
            filas.append((b[0] - a[0], terr if cen == "todos" else cen, b[1] - a[1], b[2] - a[2], 100 - a[0], 100 - b[0]))
        for x in sorted(filas):
            print(f"{x[1]:34s} {x[0]:+5.1f}  {x[2]:+12.1f}  {x[3]:+13.1f}   {x[4]:4.1f} -> {x[5]:.1f}")


if __name__ == "__main__":
    if "--extraer" in sys.argv:
        extraer(sys.argv[-1])
    main()
    tendencia(leer())
    if "--pisa" in sys.argv:
        cruce_pisa(leer(), sys.argv[-1])
