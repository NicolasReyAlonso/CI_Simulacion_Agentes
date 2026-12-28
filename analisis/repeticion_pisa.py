"""Quién repite en la ESO, según PISA: los datos con los que se compara prototipo/pasar_o_repetir.py.

Uso:  python analisis/repeticion_pisa.py CARPETA_MICRODATOS   (los mismos que objetivos_validacion.py)

Solo cuenta a quien no repitió en Primaria, para poder compararlo con alumnos que empiezan la ESO
a su edad. «DT» son desviaciones típicas del conjunto del alumnado de España en matemáticas.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pyreadstat

from indicadores_vs_pisa import ANIOS
from objetivos_validacion import INTERNACIONALES, buscar, coeficiente, estimar, media

PERSEVERANCIA = {2018: "WORKMAST", 2022: "PERSEVAGR", 2025: "PERSEV"}  # no es la misma escala en los tres


def analizar(args):
    carpeta, anio = args
    _, patron, pre, npv, rep, *_ = ANIOS[anio]
    fichero, tramo = buscar(carpeta, patron), {}
    if anio in INTERNACIONALES:
        es = np.flatnonzero(pyreadstat.read_sav(fichero, usecols=["CNT"])[0]["CNT"] == "ESP")
        tramo = dict(row_offset=int(es[0]), row_limit=len(es))
    pv = [f"{pre}PV{i}MATH" for i in range(1, npv + 1)]
    cols = [pre + c for c in ("W_FSTUWT", "ESCS", "ST127Q01TA", "ST127Q02TA", PERSEVERANCIA[anio])]
    replicas = [f"{pre}{rep}{i}" for i in range(1, 81)]
    d, _ = pyreadstat.read_sav(fichero, usecols=cols + pv + replicas, **tramo)
    w, escs, primaria, eso, mot = np.array(d[cols], float).T
    nota = np.column_stack([(v - np.average(v, weights=w)) / np.sqrt(np.cov(v, aweights=w))
                            for v in np.array(d[pv], float).T])
    pesos = np.array(d[[cols[0]] + replicas], float)
    s = np.isin(primaria, (1, 2, 3)) & np.isin(eso, (1, 2, 3)) & (np.abs(escs) < 20) & (primaria == 1)
    w, pesos, escs, nota, mot, repite = w[s], pesos[s], escs[s], nota[s], mot[s], eso[s] > 1
    orden = np.argsort(escs)
    cuartil = np.empty(len(w), int)
    cuartil[orden] = np.minimum((4 * np.cumsum(w[orden]) / w.sum()).astype(int), 3)
    hay = np.abs(mot) < 20
    mot = (mot - np.average(mot[hay], weights=w[hay])) / np.sqrt(np.cov(mot[hay], aweights=w[hay]))
    def brecha(x, t):
        r = repite[t]
        return estimar(lambda y, p: media(y[r], p[r]) - media(y[~r], p[~r]), x[t], pesos[t], 0.05)

    def con_error(v, dec=1):
        return f"{v[0]:.{dec}f} ({v[1]:.{dec}f})"

    def pct(t):
        return estimar(lambda y, p: 100 * media(y, p), repite[t, None].astype(float), pesos[t], 0.05)

    todos = np.ones(len(w), bool)
    # A igual nota de PISA: cuánto más repite el cuarto con menos recursos que el que tiene más
    n = nota.mean(1)
    X = np.column_stack([cuartil == 0, cuartil == 1, cuartil == 2, n, n**2, n**3]).astype(float)
    a_igual_nota = estimar(coeficiente(X), 100 * repite[:, None].astype(float), pesos, 0.05)
    return (f"{anio}: ha repetido en la ESO {con_error(pct(todos))} %; por nivel del hogar, de menos a más: "
            + ", ".join(con_error(pct(cuartil == k)) for k in range(4))
            + f"\n      brecha de nota {con_error(brecha(nota, todos), 2)} DT; "
              f"perseverancia {con_error(brecha(mot[:, None], hay), 2)} DT ({s.sum()} alumnos)"
              f"\n      a igual nota, el cuarto con menos recursos repite {con_error(a_igual_nota)} puntos más que el de más")


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        for texto in ex.map(analizar, [(sys.argv[1], a) for a in PERSEVERANCIA]):
            print(texto)
