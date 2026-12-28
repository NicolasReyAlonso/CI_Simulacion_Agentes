"""¿Mejoran los indicadores educativos sin que mejore el aprendizaje?

Uso:  python analisis/indicadores_vs_pisa.py CARPETA_MICRODATOS
Usa los mismos ficheros que objetivos_validacion.py. Imprime las tablas de
docs/indicadores_criticos.md (matemáticas y lectura, España, PISA 2012-2025).
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import pyreadstat

from objetivos_validacion import INTERNACIONALES, PISA, buscar, coeficiente, estimar, media

ANIOS = {c[0]: c for c in PISA}
FICHEROS_OCDE = {a: ANIOS[a][1] for a in INTERNACIONALES} | {2022: "CY08MSP_STU_QQQ.SAV"}
REGIONES = {  # fragmento de la etiqueta de PISA -> nombre
    "Andalu": "Andalucía", "Arag": "Aragón", "Asturias": "Asturias", "Balear": "Baleares",
    "Canar": "Canarias", "Cantabria": "Cantabria", "Leon": "Castilla y León", "León": "Castilla y León",
    "Mancha": "Castilla-La Mancha", "Catal": "Cataluña", "Valencia": "C. Valenciana",
    "Extremadura": "Extremadura", "Galicia": "Galicia", "Madrid": "Madrid", "Murcia": "Murcia",
    "Navar": "Navarra", "Basque": "País Vasco", "Rioja": "La Rioja",
}


def cargar(args):
    carpeta, anio = args
    _, patron, pre, npv, rep, _, _ = ANIOS[anio]
    fichero = buscar(carpeta, patron)
    _, meta = pyreadstat.read_sav(fichero, metadataonly=True)
    hay = set(meta.column_names)
    region = next((pre + c for c in ("REGION", "STRATUM") if pre + c in hay), None)
    if anio == 2015:
        region = "P15_SUBNATIO"
    pv = {m: [f"{pre}PV{i}{m}" for i in range(1, npv + 1)] for m in ("MATH", "READ")}
    pesos = [pre + "W_FSTUWT"] + [f"{pre}{rep}{i}" for i in range(1, 81)]
    extra = [pre + c for c in ("ESCS", "REPEAT", "IMMIG", "EFFORT1", "ST062Q01TA", "ST062Q02TA") if pre + c in hay]
    cols = pesos + pv["MATH"] + pv["READ"] + extra + [region]
    tramo = {}
    if anio in INTERNACIONALES:
        pais, _ = pyreadstat.read_sav(fichero, usecols=["CNT"])
        es = np.flatnonzero(pais["CNT"] == "ESP")
        tramo = dict(row_offset=int(es[0]), row_limit=len(es))
    d, _ = pyreadstat.read_sav(fichero, usecols=cols, **tramo)
    d = d[d[pesos[0]] > 0]
    etiquetas = meta.variable_value_labels.get(region, {})
    nombre = d[region].map(etiquetas).fillna("")

    def var(c, validos):
        if pre + c not in hay:
            return np.full(len(d), np.nan)
        x = d[pre + c].to_numpy(float)
        return np.where(np.isin(x, validos), x, np.nan)

    falta = np.column_stack([var("ST062Q01TA", (1, 2, 3, 4)), var("ST062Q02TA", (1, 2, 3, 4))])
    escs = d[pre + "ESCS"].to_numpy(float)
    return anio, dict(
        w=d[pesos].to_numpy(float), MATH=d[pv["MATH"]].to_numpy(float), READ=d[pv["READ"]].to_numpy(float),
        repite=var("REPEAT", (0, 1)), inmig=np.where(np.isnan(i := var("IMMIG", (1, 2, 3))), np.nan, i > 1),
        escs=np.where(np.abs(escs) < 20, escs, np.nan), esfuerzo=var("EFFORT1", range(1, 11)),
        falta=np.where(np.isnan(falta).all(1), np.nan, np.nanmax(np.nan_to_num(falta, nan=0), 1) > 1),
        region=np.array([next((v for k, v in REGIONES.items() if k in t), "") for t in nombre]))


def m(d, mat, s=None):
    s = np.ones(len(d["w"]), bool) if s is None else s
    return estimar(media, d[mat][s], d["w"][s], 0.05)


def pct(d, x, s=None):
    s = ~np.isnan(x) if s is None else s & ~np.isnan(x)
    return estimar(lambda y, w: 100 * media(y, w), x[s, None].astype(float), d["w"][s], 0.05)


def composicion(a, b, mat, claves):
    """Cambio que se esperaría en b solo por cambiar la mezcla de alumnos (coeficientes de a)."""
    def X(d):
        return np.column_stack([d[c] for c in claves])
    xa, xb = X(a), X(b)
    sa, sb = ~np.isnan(xa).any(1), ~np.isnan(xb).any(1)
    beta = [coeficiente(xa[sa], j)(a[mat][sa], a["w"][sa, :1]).mean() for j in range(len(claves))]
    da = np.average(xa[sa], axis=0, weights=a["w"][sa, 0])
    db = np.average(xb[sb], axis=0, weights=b["w"][sb, 0])
    total = m(b, mat, sb)[0] - m(a, mat, sa)[0]
    return total, dict(zip(claves, np.array(beta) * (db - da)))


def ocde(args):
    """Media de las medias nacionales de los países de la OCDE."""
    carpeta, anio = args
    pv = [f"PV{i}{m}" for m in ("MATH", "READ") for i in range(1, 11)]
    d, _ = pyreadstat.read_sav(buscar(carpeta, FICHEROS_OCDE[anio]), usecols=["CNT", "OECD", "W_FSTUWT"] + pv)
    d = d[d["OECD"] == 1]
    return anio, {p: (g[pv].mul(g["W_FSTUWT"], axis=0).sum() / g["W_FSTUWT"].sum()).to_numpy().reshape(2, 10).mean(1)
                  for p, g in d.groupby("CNT")}


def correlacion(x, y, z=None):
    """Correlación (parcial si se da z) y valor p por permutación."""
    if z is not None:
        x, y = (v - np.polyval(np.polyfit(z, v, 1), z) for v in (x, y))
    r = np.corrcoef(x, y)[0, 1]
    rng = np.random.default_rng(0)
    azar = [np.corrcoef(x, rng.permutation(y))[0, 1] for _ in range(5000)]
    return f"r = {r:+.2f} (p = {np.mean(np.abs(azar) >= abs(r)):.2f})"


def main():
    with ProcessPoolExecutor() as ex:
        medias = ex.map(ocde, [(sys.argv[1], a) for a in FICHEROS_OCDE])
        D = dict(ex.map(cargar, [(sys.argv[1], a) for a in ANIOS]))
        medias = dict(medias)

    print("\n1. Media en matemáticas y lectura según repetición (error estándar)")
    for a, d in D.items():
        print(a, f"repiten {pct(d, d['repite'])[0]:.1f} %", *(
            f"| {mat} todos {m(d, mat)[0]:.1f}, no repite {m(d, mat, d['repite'] == 0)[0]:.1f} "
            f"({m(d, mat, d['repite'] == 0)[1]:.1f}), repite {m(d, mat, d['repite'] == 1)[0]:.1f} "
            f"({m(d, mat, d['repite'] == 1)[1]:.1f})" for mat in ("MATH", "READ")))

    print("\n2. Cambio observado y cambio esperable solo por la mezcla de alumnos")
    for a, b in ((2012, 2025), (2015, 2025), (2022, 2025)):
        for claves in (["repite"], ["inmig"], ["repite", "inmig", "escs"]):
            for mat in ("MATH", "READ"):
                t, c = composicion(D[a], D[b], mat, claves)
                print(f"{a}->{b} {mat} observado {t:+.1f}; esperado", {k: round(float(v), 1) for k, v in c.items()})

    print("\n3. Esfuerzo declarado (1-10) y faltas a clase en dos semanas")
    for a, d in D.items():
        s = ~np.isnan(d["esfuerzo"])
        if s.any():
            e = estimar(media, d["esfuerzo"][s, None], d["w"][s], 0.05)
            print(a, f"esfuerzo {e[0]:.2f} ({e[1]:.2f}); responde {100 * s.mean():.0f} %; esfuerzo 1-5: "
                     f"{pct(d, np.where(s, d['esfuerzo'] <= 5, np.nan))[0]:.1f} %; pendiente MATH "
                     f"{estimar(coeficiente(d['esfuerzo'][s, None]), d['MATH'][s], d['w'][s], .05)[0]:.1f}")
        if not np.isnan(d["falta"]).all():
            print(a, "faltó a clases o días: %.1f %% (%.1f)" % pct(d, d["falta"]))
    for a in (2018, 2022):
        for mat in ("MATH", "READ"):
            t, c = composicion(D[a], D[2025], mat, ["esfuerzo"])
            print(f"{a}->2025 {mat} observado {t:+.1f}; esperado por esfuerzo {c['esfuerzo']:+.1f}")

    print("\n4. Comunidades: cambio 2015-2025 en repetidores (p. p.) y en notas (puntos)")
    filas = []
    for r in sorted(set(REGIONES.values())):
        f = {"comunidad": r}
        for a in (2015, 2018, 2022, 2025):
            s = D[a]["region"] == r
            f[f"rep{a}"] = pct(D[a], D[a]["repite"], s)[0]
            for mat in ("MATH", "READ"):
                f[f"{mat}{a}"], f[f"ee_{mat}{a}"] = m(D[a], mat, s)
        filas.append(f)
    t = pd.DataFrame(filas).set_index("comunidad")
    v = pd.DataFrame({"rep2015": t["rep2015"], "rep2025": t["rep2025"], "d_rep": t["rep2025"] - t["rep2015"]})
    for mat in ("MATH", "READ"):
        v["d_" + mat] = t[mat + "2025"] - t[mat + "2015"]
        v["ee_" + mat] = np.hypot(t[f"ee_{mat}2015"], t[f"ee_{mat}2025"])
    print(v.sort_values("d_rep").round(1).to_string())

    print("\n5. ¿Las comunidades que más bajaron la repetición cambiaron distinto en PISA?")
    sin = ~t.index.isin(["Cataluña", "Murcia"])  # exclusiones muy altas en 2025
    for a, b in ((2015, 2025), (2018, 2025), (2015, 2022), (2022, 2025)):
        for mat in ("MATH", "READ"):
            x, y = ((t[c + str(b)] - t[c + str(a)]).to_numpy() for c in ("rep", mat))
            base = t[mat + str(a)].to_numpy()
            print(f"{a}->{b} {mat}: simple {correlacion(x, y)} | sin Cataluña ni Murcia {correlacion(x[sin], y[sin])}"
                  f" | descontando la nota inicial {correlacion(x, y, base)}"
                  f" | ambas {correlacion(x[sin], y[sin], base[sin])}")

    print("\n6. España frente a la OCDE (en cada periodo, los países con datos en ambos años)")
    for a, b in ((2018, 2022), (2022, 2025), (2018, 2025)):
        for j, mat in enumerate(("MATH", "READ")):
            cambio = {p: medias[b][p][j] - medias[a][p][j] for p in medias[a] if p in medias[b]}
            cambio = {p: c for p, c in cambio.items() if not np.isnan(c)}
            orden = sorted(cambio, key=cambio.get)
            print(f"{a}->{b} {mat}: OCDE {np.mean(list(cambio.values())):+.1f}, España {cambio['ESP']:+.1f}; "
                  f"{orden.index('ESP') + 1}.ª mayor caída de {len(cambio)}; bajan {sum(c < 0 for c in cambio.values())}")


if __name__ == "__main__":
    main()
