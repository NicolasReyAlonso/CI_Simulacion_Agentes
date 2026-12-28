"""¿Cuánto avanza una misma generación entre 4.º de Primaria y los 15 años, frente a otros países?

Uso:  python analisis/progreso_generaciones.py     (requiere numpy)

Compara países de la OCDE con muestras de los nacidos el mismo año (no son los mismos alumnos):
  2006: lectura en PIRLS 2016 y en PISA 2022 · 2009: matemáticas en TIMSS 2019 y en PISA 2025
Las escalas son distintas, así que no se restan puntos: se mira si cada país acaba por encima o
por debajo de lo esperable según su punto de partida (recta de regresión entre países).

datos/generaciones.csv: «primaria» son medias publicadas por la IEA (informe TIMSS 2019, tabla 1.2,
y tabla 2.1 de PIRLS 2021); «quince» se ha calculado con los microdatos de PISA de la OCDE.
"""
import csv
from pathlib import Path

import numpy as np

DATOS = Path(__file__).parent.parent / "datos" / "generaciones.csv"


def avance(x, y):
    """Diferencia entre la nota a los 15 años y la esperable según la nota de Primaria."""
    return y - np.polyval(np.polyfit(x, y, 1), x)


def main():
    filas = list(csv.DictReader(open(DATOS, encoding="utf8")))
    for nacidos in ("2006", "2009"):
        g = [f for f in filas if f["nacidos"] == nacidos]
        x, y = (np.array([float(f[c]) for f in g]) for c in ("primaria", "quince"))
        es = [f["pais"] for f in g].index("ESP")
        a = avance(x, y)
        sin_uno = []
        for k in range(len(g)):  # ¿depende el resultado de un solo país?
            if k != es:
                s = np.arange(len(g)) != k
                sin_uno.append(avance(x[s], y[s])[es - (k < es)])
        print(f"\nNacidos en {nacidos}, {g[0]['materia']}, {len(g)} países (correlación {np.corrcoef(x, y)[0, 1]:.2f})")
        for nombre, v in (("4.º de Primaria", x), ("15 años", y)):
            print(f"  {nombre:16s} España {v[es]:.0f}, media {v.mean():.0f}, puesto {(v > v[es]).sum() + 1}")
        print(f"  Avance respecto a lo esperable: {a[es]:+.1f} puntos, puesto {(a > a[es]).sum() + 1} "
              f"(quitando un país cada vez: de {min(sin_uno):+.1f} a {max(sin_uno):+.1f}); "
              f"diferencia típica entre países: {a.std(ddof=2):.0f}")


if __name__ == "__main__":
    main()
