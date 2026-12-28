"""Calcula, con microdatos oficiales de España, los valores que la simulación debe reproducir.

Uso:  python analisis/objetivos_validacion.py CARPETA_MICRODATOS
Salida: datos/objetivos_validacion.csv (valor y error estándar de cada objetivo)

La carpeta debe contener, descomprimidos, los ficheros SPSS oficiales (enlaces en
docs/validacion.md): INEE para PISA 2012-2015, PISA 2022 y TIMSS 2023; OCDE para PISA 2018
y 2025; IEA para PIRLS 2021.

Método: cada estadístico se calcula con todos los valores plausibles y con los pesos
replicados (PISA: BRR con Fay 0,5; TIMSS y PIRLS: jackknife, dos
réplicas por zona). El error estándar
combina el error de muestreo y el de imputación.
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")  # ya se paraleliza por estudio

import numpy as np
import pyreadstat

SALIDA = Path(__file__).resolve().parent.parent / "datos" / "objetivos_validacion.csv"
MATERIAS = {"matematicas": "MATH", "lectura": "READ", "ciencias": "SCIE"}
NIVEL2 = {"matematicas": 420.07, "lectura": 407.47, "ciencias": 409.54}

# (año, patrón de fichero, prefijo, nº de valores plausibles, peso replicado, centro, sexo)
# En 2025 España solo publica MALE: 0 = chica u otro, 1 = chico. Antes: 1 = chica, 2 = chico.
PISA = [
    (2012, "ESP_PISA00*.sav", "P12_", 5, "W_FSTR", "SCHOOLID_PISA", "ST04Q01"),
    (2015, "ESP_PISA00*.sav", "P15_", 10, "W_FSTURWT", "CNTSCHID", "ST004D01T"),
    (2018, "CY07_MSU_STU_QQQ.sav", "", 10, "W_FSTURWT", "CNTSCHID", "ST004D01T"),
    (2022, "PISA2022_Estudiantes*.sav", "", 10, "W_FSTURWT", "CNTSCHID", "ST004D01T"),
    (2025, "CY09_MS_STU_PUF.sav", "", 10, "W_FSTURWT", "CNTSCHID", "MALE"),
]
INTERNACIONALES = (2018, 2025)  # traen todos los países: hay que quedarse con España
# Estudios de la IEA en 4.º de Primaria
IEA = {
    "TIMSS 2023": dict(
        patron="ESP_Al_Fa_Es_TIMSS2023.sav", hambre="ASBG09B", cansancio="ASBG09A",
        pv={"matematicas": "ASMMAT", "ciencias": "ASSSCI"},
        indices={"confianza_en_la_materia": "ASBGSCM", "gusto_por_la_materia": "ASBGSLM",
                 "ausencia_de_acoso": "ASBGSB", "orden_en_clase": "ASBGDML"}),
    "PIRLS 2021": dict(
        patron="ASGESPR5.sav", hambre="ASBG07B", cansancio="ASBG07A",
        pv={"lectura": "ASRREA"},
        indices={"confianza_en_la_materia": "ASBGSCR", "gusto_por_la_materia": "ASBGSLR",
                 "ausencia_de_acoso": "ASBGSB", "orden_en_clase": "ASBGDRL"}),
}
# Estados del alumno en PISA 2022: índices continuos (se estandarizan).
# España no pasó la pregunta de hambre por falta de dinero (ST258), así que no está aquí.
INDICES_2022 = {
    "ansiedad_matematica": "ANXMAT", "autoeficacia_matematica": "MATHEFF",
    "perseverancia": "PERSEVAGR", "resistencia_al_estres": "STRESAGR",
    "pertenencia_al_centro": "BELONG", "acoso_sufrido": "BULLIED",
    "clima_disciplinario": "DISCLIM", "apoyo_del_profesor": "TEACHSUP",
    "relacion_con_profesores": "RELATST", "apoyo_familiar": "FAMSUP",
}


# --- Estadísticos: reciben y (n×V) y w (n×R) y devuelven una matriz V×R -------------------

def media(y, w):
    return (y.T @ w) / w.sum(0)


def desviacion(y, w):
    return np.sqrt(media(y**2, w) - media(y, w) ** 2)


def percentil(q):
    def f(y, w):
        out = np.empty((y.shape[1], w.shape[1]))
        for v in range(y.shape[1]):
            orden = np.argsort(y[:, v])
            acum = np.cumsum(w[orden], axis=0)
            pos = (acum < q / 100 * acum[-1]).sum(0)
            out[v] = y[orden, v][np.minimum(pos, len(y) - 1)]
        return out
    return f


def supera(corte):
    return lambda y, w: 100 * media((y >= corte).astype(float), w)


def brecha(grupo):
    """Diferencia de medias entre grupo==1 y grupo==0."""
    return lambda y, w: media(y[grupo == 1], w[grupo == 1]) - media(y[grupo == 0], w[grupo == 0])


def coeficiente(X, j=0):
    """Coeficiente j de una regresión lineal ponderada (la constante se añade sola)."""
    X = np.column_stack([X, np.ones(len(X))])

    def f(y, w):
        out = np.empty((y.shape[1], w.shape[1]))
        for r in range(w.shape[1]):
            Xw = X * w[:, r:r + 1]
            out[:, r] = np.linalg.solve(Xw.T @ X, Xw.T @ y)[j]
        return out
    return f


def r2(x):
    def f(y, w):
        mx, my = (x @ w) / w.sum(0), media(y, w)
        cov = ((x[:, None] * y).T @ w) / w.sum(0) - mx * my
        vx = ((x**2) @ w) / w.sum(0) - mx**2
        return 100 * cov**2 / (vx * desviacion(y, w) ** 2)
    return f


def varianza_entre_centros(centro):
    """% de la varianza situada entre centros, corrigiendo por tamaño de muestra."""
    _, idx = np.unique(centro, return_inverse=True)
    n = np.bincount(idx)

    def f(y, w):
        out = np.empty((y.shape[1], w.shape[1]))
        for r in range(w.shape[1]):
            W = np.bincount(idx, w[:, r])
            ok = (n > 1) & (W > 0)
            Ws = np.where(W > 0, W, 1)
            for v in range(y.shape[1]):
                m = np.bincount(idx, w[:, r] * y[:, v]) / Ws
                ss = np.bincount(idx, w[:, r] * (y[:, v] - m[idx]) ** 2)
                dentro = ss[ok].sum() / (W[ok] * (n[ok] - 1) / n[ok]).sum()
                total = np.average((y[:, v] - np.average(y[:, v], weights=w[:, r])) ** 2, weights=w[:, r])
                out[v, r] = 100 * (1 - dentro / total)
        return out
    return f


def estimar(f, y, w, factor):
    """Punto y error estándar. La columna 0 de w es el peso final; el resto, réplicas."""
    t = f(y, w)
    muestreo = (factor * ((t[:, 1:] - t[:, :1]) ** 2).sum(1)).mean()
    imputacion = (1 + 1 / len(t)) * t[:, 0].var(ddof=1) if len(t) > 1 else 0
    return t[:, 0].mean(), np.sqrt(muestreo + imputacion)


def buscar(carpeta, patron):
    encontrados = sorted(Path(carpeta).rglob(patron))
    if not encontrados:
        sys.exit(f"Falta el fichero {patron} en {carpeta}")
    return encontrados[0]


def estandarizar(x, w):
    m = np.average(x, weights=w)
    return (x - m) / np.sqrt(np.average((x - m) ** 2, weights=w))


# --- PISA ------------------------------------------------------------------------------

def pisa(args):
    carpeta, (anio, patron, pre, npv, rep, centro, sexo) = args
    fichero = buscar(carpeta, patron)
    pv = {m: [f"{pre}PV{i}{s}" for i in range(1, npv + 1)] for m, s in MATERIAS.items()}
    cols = [pre + c for c in ("W_FSTUWT", "ESCS", "REPEAT", "IMMIG", centro, sexo)]
    cols += [f"{pre}{rep}{i}" for i in range(1, 81)] + sum(pv.values(), [])
    if anio == 2022:
        cols += list(INDICES_2022.values()) + ["ST294Q01JA", "SKIPPING", "TARDYSD"]
    tramo = {}
    if anio in INTERNACIONALES:
        pais, _ = pyreadstat.read_sav(fichero, usecols=["CNT"])
        filas_es = np.flatnonzero(pais["CNT"] == "ESP")
        tramo = dict(row_offset=int(filas_es[0]), row_limit=int(np.ptp(filas_es)) + 1)
        cols.append("CNT")
    d, _ = pyreadstat.read_sav(fichero, usecols=cols, **tramo)
    if anio in INTERNACIONALES:
        d = d[d["CNT"] == "ESP"]
    d = d[d[pre + "W_FSTUWT"] > 0]
    w = d[[pre + "W_FSTUWT"] + [f"{pre}{rep}{i}" for i in range(1, 81)]].to_numpy(float)
    filas = []

    def anota(nombre, materia, unidad, f, y, mascara=None):
        s = np.ones(len(y), bool) if mascara is None else mascara
        valor, ee = estimar(f, y[s], w[s], 0.05)
        filas.append((f"PISA {anio}", "15 años", materia, nombre, unidad, valor, ee, int(s.sum())))

    escs = d[pre + "ESCS"].to_numpy(float)
    escs = np.where(np.abs(escs) < 20, escs, np.nan)
    repite = d[pre + "REPEAT"].to_numpy(float)
    repite = np.where(np.isin(repite, (0, 1)), repite, np.nan)
    es_chica, es_chico = (0, 1) if sexo == "MALE" else (1, 2)
    chica = np.where(np.isin(d[pre + sexo], (es_chica, es_chico)), d[pre + sexo] == es_chica, np.nan)
    inmig = d[pre + "IMMIG"].to_numpy(float)
    inmig = np.where(np.isin(inmig, (1, 2, 3)), inmig > 1, np.nan)
    ce, cr, ci = ~np.isnan(escs), ~np.isnan(repite), ~np.isnan(inmig)
    q1, q3 = (percentil(q)(escs[ce, None], w[ce, :1]).item() for q in (25, 75))
    cuartil = np.where(escs >= q3, 1, np.where(escs <= q1, 0, np.nan))

    anota("alumnado_repetidor", "-", "%", lambda y, p: 100 * media(y, p), repite[:, None], cr)
    for materia, columnas in pv.items():
        y = d[columnas].to_numpy(float)
        anota("media", materia, "puntos", media, y)
        anota("desviacion_tipica", materia, "puntos", desviacion, y)
        for q in (10, 25, 50, 75, 90):
            anota(f"percentil_{q}", materia, "puntos", percentil(q), y)
        anota("nivel_2_o_mas", materia, "%", supera(NIVEL2[materia]), y)
        anota("varianza_entre_centros", materia, "%", varianza_entre_centros(d[pre + centro]), y)
        anota("varianza_explicada_por_ESCS", materia, "%", r2(escs[ce]), y, ce)
        anota("pendiente_ESCS", materia, "puntos por unidad", coeficiente(escs[ce][:, None]), y, ce)
        s = ~np.isnan(cuartil)
        anota("brecha_cuartiles_ESCS", materia, "puntos", brecha(cuartil[s]), y, s)
        anota("brecha_repetidores", materia, "puntos", brecha(repite[cr]), y, cr)
        s = ce & cr
        anota("brecha_repetidores_a_igual_ESCS", materia, "puntos",
              coeficiente(np.column_stack([repite, escs])[s]), y, s)
        anota("brecha_chicas_menos_chicos", materia, "puntos", brecha(chica), y)
        anota("brecha_origen_inmigrante", materia, "puntos", brecha(inmig[ci]), y, ci)
        s = ce & ci
        anota("brecha_origen_inmigrante_a_igual_ESCS", materia, "puntos",
              coeficiente(np.column_stack([inmig, escs])[s]), y, s)

    if anio == 2022:
        y = d[pv["matematicas"]].to_numpy(float)
        for nombre, col in INDICES_2022.items():
            x = d[col].to_numpy(float)
            s = (np.abs(x) < 20) & ce
            z = np.full(len(x), np.nan)
            z[s] = estandarizar(x[s], w[s, 0])
            anota(f"{nombre}_por_1_DT_a_igual_ESCS", "matematicas", "puntos",
                  coeficiente(np.column_stack([z, escs])[s]), y, s)
        desayuno = d["ST294Q01JA"].to_numpy(float)
        falta, tarde = d["SKIPPING"].to_numpy(float), d["TARDYSD"].to_numpy(float)
        # (respuestas, códigos válidos, código del grupo, código de referencia)
        contrastes = {
            "nunca_desayuna_vs_5_dias": (desayuno, range(1, 7), 1, 6),
            "falto_a_clase_en_2_semanas_vs_no": (falta, (0, 1), 1, 0),
            "llega_tarde_3_o_mas_veces_vs_nunca": (tarde, (0, 1, 2), 2, 0),
        }
        for nombre, (x, validos, grupo, ref) in contrastes.items():
            s = np.isin(x, validos)
            anota(f"prevalencia_{nombre.split('_vs_')[0]}", "-", "%",
                  lambda v, p: 100 * media(v, p), (x == grupo).astype(float)[:, None], s)
            s = np.isin(x, (grupo, ref)) & ce
            anota(f"brecha_{nombre}_a_igual_ESCS", "matematicas", "puntos",
                  coeficiente(np.column_stack([x == grupo, escs])[s].astype(float)), y, s)
    return filas


# --- TIMSS y PIRLS (4.º de Primaria) -------------------------------------------------------

def iea(args):
    carpeta, estudio = args
    cfg = IEA[estudio]
    pv = {m: [f"{raiz}0{i}" for i in range(1, 6)] for m, raiz in cfg["pv"].items()}
    cols = ["TOTWGT", "JKZONE", "JKREP", "IDSCHOOL", "ITSEX", "ASBGHRL", cfg["hambre"], cfg["cansancio"]]
    cols += list(cfg["indices"].values()) + sum(pv.values(), [])
    d, _ = pyreadstat.read_sav(buscar(carpeta, cfg["patron"]), usecols=cols)
    base, zona, jrep = (d[c].to_numpy(float) for c in ("TOTWGT", "JKZONE", "JKREP"))
    w = [base]
    for z in np.unique(zona):
        for r in (0, 1):
            w.append(np.where(zona == z, base * 2 * (jrep == r), base))
    w = np.column_stack(w)
    filas = []

    def anota(nombre, materia, unidad, f, y, mascara=None):
        s = np.ones(len(y), bool) if mascara is None else mascara
        valor, ee = estimar(f, y[s], w[s], 0.5)
        filas.append((estudio, "4.º Primaria", materia, nombre, unidad, valor, ee, int(s.sum())))

    def limpia(col, maximo=100):
        x = d[col].to_numpy(float)
        return np.where(x < maximo, x, np.nan)

    chica = (d["ITSEX"] == 1).to_numpy(float)
    hogar = limpia("ASBGHRL")
    ch = ~np.isnan(hogar)
    for materia, columnas in pv.items():
        y = d[columnas].to_numpy(float)
        anota("media", materia, "puntos", media, y)
        anota("desviacion_tipica", materia, "puntos", desviacion, y)
        for q in (10, 25, 50, 75, 90):
            anota(f"percentil_{q}", materia, "puntos", percentil(q), y)
        anota("varianza_entre_centros", materia, "%", varianza_entre_centros(d["IDSCHOOL"]), y)
        anota("varianza_explicada_por_recursos_del_hogar", materia, "%", r2(hogar[ch]), y, ch)
        anota("brecha_chicas_menos_chicos", materia, "puntos", brecha(chica), y)

    principal = next(iter(pv))
    y = d[pv[principal]].to_numpy(float)
    for estado in ("hambre", "cansancio"):
        x = limpia(cfg[estado], 5)
        for codigo, etiqueta in ((1, "cada_dia"), (2, "casi_cada_dia"), (3, "a_veces"), (4, "nunca")):
            s = ~np.isnan(x)
            g = (x == codigo).astype(float)
            anota(f"prevalencia_{estado}_{etiqueta}", "-", "%", lambda v, p: 100 * media(v, p), g[:, None], s)
            anota(f"media_{estado}_{etiqueta}", principal, "puntos", media, y, g == 1)
        s = np.isin(x, (1, 4)) & ch
        anota(f"brecha_{estado}_cada_dia_vs_nunca_a_igual_hogar", principal, "puntos",
              coeficiente(np.column_stack([x == 1, hogar])[s].astype(float)), y, s)
    for nombre, col in cfg["indices"].items():
        x = limpia(col)
        s = ~np.isnan(x) & ch
        z = np.full(len(x), np.nan)
        z[s] = estandarizar(x[s], base[s])
        anota(f"{nombre}_por_1_DT_a_igual_hogar", principal, "puntos",
              coeficiente(np.column_stack([z, hogar])[s]), y, s)
    return filas


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    carpeta = sys.argv[1]
    with ProcessPoolExecutor() as ex:
        primaria = ex.map(iea, [(carpeta, e) for e in IEA])
        secundaria = ex.map(pisa, [(carpeta, c) for c in PISA])
        filas = [f for bloque in (*secundaria, *primaria) for f in bloque]
    with open(SALIDA, "w", newline="", encoding="utf-8") as fh:
        esc = csv.writer(fh)
        esc.writerow(["estudio", "poblacion", "materia", "objetivo", "unidad", "valor", "error_estandar", "n"])
        esc.writerows([(*f[:5], f"{f[5]:.2f}", f"{f[6]:.2f}", f[7]) for f in filas])
    print(f"{len(filas)} objetivos guardados en {SALIDA}")


if __name__ == "__main__":
    main()
