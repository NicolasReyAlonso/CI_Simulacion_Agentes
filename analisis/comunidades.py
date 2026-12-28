"""¿Cuánto varían los resultados entre comunidades que comparten la misma ley estatal?

Uso:  python analisis/comunidades.py CARPETA      (los mismos microdatos que objetivos_validacion.py)
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from indicadores_vs_pisa import ANIOS, cargar, m


def varianza_entre(y, w, grupo):
    """% de la varianza de las notas que está entre grupos."""
    _, i = np.unique(grupo, return_inverse=True)
    peso, partes = np.bincount(i, w), []
    for v in y.T:
        total = np.average(v, weights=w)
        medias = np.bincount(i, w * v) / peso
        partes.append((peso * (medias - total) ** 2).sum() / (w * (v - total) ** 2).sum())
    return 100 * np.mean(partes)


def analizar(args):
    anio, d = cargar(args)
    region, w, escs, lineas = d["region"], d["w"][:, 0], d["escs"], []
    for mat in ("MATH", "READ"):
        y, s = d[mat], (region != "") & ~np.isnan(escs)
        medias = {r: m(d, mat, region == r) for r in np.unique(region[region != ""])}
        resto = y[s] - np.column_stack([np.polyval(np.polyfit(escs[s], v, 1, w=np.sqrt(w[s])), escs[s]) for v in y[s].T])
        igual = {r: np.average(resto[region[s] == r].mean(1), weights=w[s][region[s] == r]) for r in medias}
        alta, baja = max(medias, key=lambda r: medias[r][0]), min(medias, key=lambda r: medias[r][0])
        lineas.append(
            f"{anio} {mat}: {alta} {medias[alta][0]:.0f} ({medias[alta][1]:.0f}), {baja} {medias[baja][0]:.0f} "
            f"({medias[baja][1]:.0f}); distancia {medias[alta][0] - medias[baja][0]:.0f}; a igual nivel "
            f"socioeconómico {max(igual.values()) - min(igual.values()):.0f}; varianza entre comunidades "
            f"{varianza_entre(y[region != ''], w[region != ''], region[region != '']):.1f} %")
    return "\n".join(lineas)


if __name__ == "__main__":
    with ProcessPoolExecutor() as ex:
        for texto in ex.map(analizar, [(sys.argv[1], a) for a in ANIOS if a >= 2015]):
            print(texto)
