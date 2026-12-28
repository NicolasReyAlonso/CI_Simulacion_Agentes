"""Quién repite en la ESO, según PISA: los datos con los que se compara prototipo/pasar_o_repetir.py.

Uso:  python analisis/repeticion_pisa.py CARPETA_MICRODATOS   (los mismos que objetivos_validacion.py)

Solo cuenta a quien no repitió en Primaria, para poder compararlo con alumnos que empiezan la ESO
a su edad. «DT» son desviaciones típicas del conjunto del alumnado de España en matemáticas.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import pyreadstat

from indicadores_vs_pisa import ANIOS
from objetivos_validacion import INTERNACIONALES, buscar, coeficiente, estimar, media

HORAS = np.array([np.nan, 0.25, 0.75, 1.5, 2.5, 3.5, 4.5])  # punto medio de cada respuesta sobre los deberes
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
    cols += [pre + "ST296Q04JA"] if anio >= 2022 else []  # en 2018 no se preguntó
    replicas = [f"{pre}{rep}{i}" for i in range(1, 81)]
    d, _ = pyreadstat.read_sav(fichero, usecols=[pre + "CNTSCHID"] + cols + pv + replicas, **tramo)
    w, escs, primaria, eso, mot = np.array(d[cols[:5]], float).T
    horas = np.array(d[cols[5]], float) if anio >= 2022 else np.zeros(len(d))
    horas = HORAS[np.where(np.isin(horas, range(1, 7)), horas, 0).astype(int)]
    nota = np.column_stack([(v - np.average(v, weights=w)) / np.sqrt(np.cov(v, aweights=w))
                            for v in np.array(d[pv], float).T])
    pesos = np.array(d[[cols[0]] + replicas], float)
    s = np.isin(primaria, (1, 2, 3)) & np.isin(eso, (1, 2, 3)) & (np.abs(escs) < 20) & (primaria == 1)
    w, pesos, escs, nota, mot, horas, repite = w[s], pesos[s], escs[s], nota[s], mot[s], horas[s], eso[s] > 1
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
    # Cuánto depende repetir del centro (parte de la varianza, descontando el azar de tener pocos alumnos)
    c = pd.DataFrame({"centro": np.array(d[pre + "CNTSCHID"])[s], "repite": repite}).groupby("centro").repite.agg(["mean", "size"])
    c = c[c["size"] >= 15]
    entre = c["mean"].var() - (c["mean"] * (1 - c["mean"]) / (c["size"] - 1)).mean()
    del_centro = 100 * entre / (c["mean"].mean() * (1 - c["mean"].mean()))
    # A igual nota de PISA: cuánto más repite el cuarto con menos recursos que el que tiene más
    n = nota.mean(1)
    X = np.column_stack([cuartil == 0, cuartil == 1, cuartil == 2, n, n**2, n**3]).astype(float)
    a_igual_nota = estimar(coeficiente(X), 100 * repite[:, None].astype(float), pesos, 0.05)
    texto = ""
    if anio >= 2022:
        hay_h = ~np.isnan(horas)
        medio = (horas > 0.5) & (horas < 3)

        def frente_al_medio(t):
            return con_error(estimar(lambda y, p: media(y[t], p[t]) - media(y[medio], p[medio]), nota, pesos, 0.05), 2)

        texto = (f"\n      deberes: {con_error(estimar(media, horas[hay_h, None], pesos[hay_h], 0.05), 2)} h al día; quien repite, "
                 f"{con_error(brecha(horas[:, None], hay_h), 2)} h; nota frente a quien hace de 0,5 a 3 h: "
                 f"quien hace menos, {frente_al_medio(horas < 0.5)}; quien hace más, {frente_al_medio(horas > 3)} DT")
    return (f"{anio}: ha repetido en la ESO {con_error(pct(todos))} %; por nivel del hogar, de menos a más: "
            + ", ".join(con_error(pct(cuartil == k)) for k in range(4))
            + f"\n      brecha de nota {con_error(brecha(nota, todos), 2)} DT; "
              f"perseverancia {con_error(brecha(mot[:, None], hay), 2)} DT ({s.sum()} alumnos)"
              f"\n      a igual nota, el cuarto con menos recursos repite {con_error(a_igual_nota)} puntos más que el de más"
              f"\n      depende del centro el {del_centro:.1f} % de la varianza" + texto)


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        for texto in ex.map(analizar, [(sys.argv[1], a) for a in PERSEVERANCIA]):
            print(texto)
