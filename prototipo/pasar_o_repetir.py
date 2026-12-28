"""¿Cuánto cambia lo que se aprende en la ESO si la ley permite pasar de curso con más suspensos?

Uso:  python prototipo/pasar_o_repetir.py     (alrededor de un minuto; solo requiere numpy)

Los mismos alumnos hacen la ESO dos veces: repitiendo tanto como antes de la LOMLOE y tanto como
después. A los 15-16 años se les examina con problemas nuevos. Son alumnos que llegan a 1.º de ESO
sin haber repetido, para poder compararlos con PISA.

Etiquetas: [dato] medido; [ajuste] calibrado para cumplir un dato; [supuesto] elegido por nosotros.
"""
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np

CENTROS, POR_CENTRO, SEMILLAS = 32, 25, 12
CURSOS, MATERIAS, UNIDADES = 5, 10, 2         # curso 0 = Primaria; 1 a 4 = ESO
RASGOS, OCULTAS, EJERCICIOS, PASO = 64, 24, 8, 0.1
DIAS, TRIMESTRE, VARIEDAD = 100, 25, 6        # [supuesto] seis problemas distintos por unidad
CONTEXTO, PARECIDO = 0.4, 0.6                 # [supuesto] cuánto despista el contexto; parecido con el curso anterior

HAN_REPETIDO = {"antes": 0.143, "después": 0.068}  # [dato] PISA 2018 y 2025: repitió en la ESO antes de los 15
SUSPENDE_ALGO = 0.365                         # [dato] Ministerio, media de la ESO 2016-19
FRECUENCIA_CANSANCIO = (0.95, 0.70, 0.30, 0.03)      # [supuesto] días reales según la respuesta
REPARTO_CANSANCIO = (0.216, 0.198, 0.457, 0.129)     # [dato] TIMSS 2023, 4.º de Primaria
DANO_CANSANCIO = 0.15                         # [supuesto]
PUNTOS_PISA = 87                              # [dato] desviación típica de España en matemáticas

DIFERENCIAS = 2.0                             # [supuesto] cuánto varían los alumnos en práctica útil
HOGAR, CENTRO = 0.48, 0.48                    # [ajuste] relación nota-hogar (0,35) y peso del centro (13 %)
RUIDO_NOTAS = 3.4                             # [ajuste] brecha de quienes repiten en 2018 (-0,97 DT)
HOGAR_EN_NOTAS = 0.7                          # [ajuste] quién repite en 2018 según los recursos de su hogar
PESO_MOTIVACION = 0.10                        # [ajuste] relación nota-perseverancia (0,10 en 2018; el modelo da 0,16)
FRUSTRACION = 0.01                            # [supuesto] cuánto baja la motivación al fallar más que los demás


@dataclass(frozen=True)
class Mundo:
    lagunas: float = 0.8    # [supuesto] cuánto se deja de aprovechar una materia sin dominar la del curso anterior
    desanimo: float = 0.0   # motivación que se pierde al repetir, en DT
    amenaza: float = 0.0    # esfuerzo extra de todos por el riesgo de repetir


MUNDOS = {
    "Solo lagunas": Mundo(),
    "Y repetir desanima": Mundo(desanimo=0.22),           # [ajuste] perseverancia de los repetidores (-0,25 DT)
    "Y el riesgo de repetir motiva": Mundo(amenaza=0.21),  # [ajuste] Brasil: sin repetición, -0,067 DT
    "Todo a la vez": Mundo(desanimo=0.22, amenaza=0.21),
}


def simular(mundo, ley, semilla, listones=None, riesgo=None):
    """Primaria y cuatro años de ESO. Con la misma semilla, los alumnos y su suerte son los mismos."""
    rng, n = np.random.default_rng(semilla), CENTROS * POR_CENTRO
    todos, filas = np.arange(n), np.arange(n)[:, None]
    forma = (CURSOS, MATERIAS, UNIDADES)

    # Temario: cada unidad continúa la del curso anterior, así que se parecen y comparten respuesta
    u = np.empty((*forma, RASGOS))
    u[0] = rng.normal(size=(MATERIAS, UNIDADES, RASGOS))
    for c in range(1, CURSOS):
        u[c] = np.sqrt(PARECIDO) * u[c - 1] + np.sqrt(1 - PARECIDO) * rng.normal(size=u[0].shape)
    u = (u / np.linalg.norm(u, axis=-1, keepdims=True) * np.sqrt(RASGOS) / 2).astype(np.float32)
    correcta = np.broadcast_to(rng.permutation(MATERIAS * UNIDADES).reshape(MATERIAS, UNIDADES) % 2,
                               forma).astype(np.float32)
    conocidos = u[..., None, :] + (CONTEXTO * rng.normal(size=(*forma, VARIEDAD, RASGOS))).astype(np.float32)
    nuevos = u[..., None, :] + (CONTEXTO * rng.normal(size=(*forma, 4, RASGOS))).astype(np.float32)

    # Alumnado: hogar, centro, cansancio y motivación
    centro = np.repeat(np.arange(CENTROS), POR_CENTRO)
    hogar = np.sqrt(0.2) * rng.normal(size=CENTROS)[centro] + np.sqrt(0.8) * rng.normal(size=n)
    propio = np.sqrt(1 - HOGAR**2 - CENTRO**2)
    habito = HOGAR * hogar + CENTRO * rng.normal(size=CENTROS)[centro] + propio * rng.normal(size=n)
    aprovecha = 1 / (1 + np.exp(-(DIFERENCIAS * habito[:, None] + 0.4 * rng.normal(size=(n, MATERIAS)))))
    cansado = np.array(FRECUENCIA_CANSANCIO)[rng.choice(4, size=n, p=REPARTO_CANSANCIO)]
    motivacion_propia = 0.1 * hogar + np.sqrt(0.99) * rng.normal(size=n)  # [dato] apenas depende del hogar
    motivacion = motivacion_propia.copy()

    # Una red por alumno
    W = rng.normal(0, 0.25, (n, RASGOS, OCULTAS)).astype(np.float32)
    v = rng.normal(0, 0.25, (n, OCULTAS)).astype(np.float32)

    def acierto(problemas):
        x = problemas.reshape(-1, RASGOS)
        p = 1 / (1 + np.exp(-np.einsum("nah,nh->na", np.tanh(np.matmul(x, W)), v, optimize=True)))
        p = p.reshape(n, *problemas.shape[:-1])
        return np.where(correcta[..., None] > 0.5, p, 1 - p).mean((3, 4))  # alumno × curso × materia

    por_decision = 1 - (1 - HAN_REPETIDO[ley]) ** (1 / (CURSOS - 2))
    riesgo = (HAN_REPETIDO[ley] if riesgo is None else riesgo) / HAN_REPETIDO["antes"]
    curso, repetido, dominio, guardados = np.zeros(n, int), np.zeros((n, CURSOS), bool), None, []
    for anio in range(CURSOS):
        aciertos = np.zeros(n)
        for dia in range(DIAS):
            nada = (n, EJERCICIOS)
            mat, uni = rng.integers(MATERIAS, size=nada), rng.integers(0, dia * UNIDADES // DIAS + 1, size=nada)
            atiende, problema = rng.random(nada), rng.integers(VARIEDAD, size=nada)
            hoy = 1 - DANO_CANSANCIO * (rng.random(n) < cansado)
            esfuerzo = np.exp(PESO_MOTIVACION * motivacion) * (1 + mundo.amenaza * riesgo * (anio > 0))
            p_util = aprovecha[filas, mat] * (hoy * esfuerzo)[:, None]
            c = curso[:, None]
            if dominio is not None:
                previo = dominio[filas, np.maximum(c - 1, 0), mat]
                p_util = p_util * (1 - mundo.lagunas * 2 * np.clip(1 - previo, 0, 0.5))
            x = conocidos[c, mat, uni, problema]
            h = np.tanh(x @ W)
            p = 1 / (1 + np.exp(-(h @ v[:, :, None])[:, :, 0]))
            bien = correcta[c, mat, uni]
            aciertos += np.where(bien > 0.5, p, 1 - p).mean(1)
            e = ((p - bien) * (atiende < p_util) * PASO).astype(np.float32)
            g = (e[:, :, None] * (1 - h**2)) * v[:, None, :]
            v -= (e[:, None, :] @ h)[:, 0]
            W -= x.transpose(0, 2, 1) @ g
            if (dia + 1) % TRIMESTRE == 0:  # frustración: fallar más que los compañeros desanima, y se va pasando
                z = np.clip((aciertos - aciertos.mean()) / aciertos.std(), -2, 2)
                motivacion += FRUSTRACION * z - 0.1 * (motivacion - motivacion_propia)
                aciertos[:] = 0
        dominio = acierto(conocidos)
        if anio == 0:
            curso += 1
            continue
        if anio == CURSOS - 1:
            break  # el examen final llega antes de decidir quién pasa
        notas = dominio[todos, curso]
        # Las notas no dependen solo de lo que se sabe: también del hogar y de otras cosas (conducta, faltas...)
        ajeno = HOGAR_EN_NOTAS * hogar[:, None] + RUIDO_NOTAS * rng.normal(size=(n, 1))
        notas = notas + notas.mean(1).std() * ajeno
        # El listón del aprobado se fija una vez y no cambia con la ley
        liston = np.quantile(notas.min(1), SUSPENDE_ALGO) if listones is None else listones[anio - 1]
        guardados.append(liston)
        puede = ((notas < liston).sum(1) >= 3) & ~repetido[todos, curso] & (repetido.sum(1) < 2)
        orden = np.flatnonzero(puede)[np.argsort(notas[puede].mean(1), kind="stable")]
        repite = np.zeros(n, bool)
        repite[orden[:int(round(por_decision * n))]] = True  # repiten los de peor nota, tantos como dice el dato
        repetido[todos, curso] |= repite
        motivacion -= mundo.desanimo * repite
        curso = curso + ~repite
    return dict(final=acierto(nuevos), curso=curso, repetidor=repetido.any(1), listones=guardados,
                hogar=hogar, centro=centro, motivacion=motivacion)


def perfil(r):
    """Lo mismo que se mide en PISA, para comparar."""
    y = r["final"].mean((1, 2))
    z, rep = (y - y.mean()) / y.std(), r["repetidor"]
    cuartil = np.argsort(np.argsort(r["hogar"])) * 4 // len(z)
    medias = np.bincount(r["centro"], z) / POR_CENTRO
    dentro = ((z - medias[r["centro"]]) ** 2).sum() / (len(z) - CENTROS)
    mot = (r["motivacion"] - r["motivacion"].mean()) / r["motivacion"].std()
    return [100 * rep.mean(), *(100 * rep[cuartil == k].mean() for k in range(4)), z[rep].mean() - z[~rep].mean(),
            np.corrcoef(z, r["hogar"])[0, 1], 100 * (1 - dentro), np.corrcoef(z, mot)[0, 1],
            mot[rep].mean() - mot[~rep].mean()]


def comparar(args):
    mundo, semilla = args
    a = simular(mundo, "antes", semilla)
    b = simular(mundo, "después", semilla, a["listones"])
    dt, distinto = a["final"].mean((1, 2)).std(), a["curso"] != b["curso"]
    dif = (b["final"] - a["final"]) / dt
    return [dif.mean(), 100 * distinto.mean(), dif[distinto].mean(), dif[distinto][:, :3].mean(),
            dif[distinto][:, 3:].mean(), dif[~distinto].mean(), *perfil(a), *perfil(b)]


EFECTOS = ("todos", "% afectado", "afectados", "- hasta 2.º", "- 3.º y 4.º", "el resto")
PERFIL = {  # nombre: (PISA 2018, error), (PISA 2025, error) (analisis/repeticion_pisa.py)
    "ha repetido en la ESO, %": ((14.3, 0.4), (6.8, 0.3)),
    "- cuarto más pobre, %": ((26.1, 0.8), (13.6, 0.7)),
    "- segundo cuarto, %": ((17.3, 0.8), (7.7, 0.4)),
    "- tercer cuarto, %": ((9.7, 0.6), (3.5, 0.4)),
    "- cuarto más rico, %": ((3.9, 0.4), (2.5, 0.4)),
    "brecha de quien repite, DT": ((-0.97, 0.04), (-0.94, 0.04)),
    "relación nota-hogar": ((0.35, np.nan), (0.33, np.nan)),
    "varianza entre centros, %": ((13.3, np.nan), (14.8, np.nan)),
    "relación nota-motivación": ((0.10, np.nan), (0.12, np.nan)),
    "motivación de quien repite": ((-0.25, 0.03), (-0.33, 0.04)),
}


def main():
    with ProcessPoolExecutor() as ex:
        r = np.array(list(ex.map(comparar, [(m, s) for m in MUNDOS.values() for s in range(SEMILLAS)])))
    r = r.reshape(len(MUNDOS), SEMILLAS, -1)
    media, error = np.nanmean(r, 1), np.nanstd(r, 1, ddof=1) / SEMILLAS**0.5
    print("EFECTO de repetir tan poco como después de la LOMLOE, en desviaciones típicas (error estándar)\n")
    print(f"{'':30s}" + "".join(f"{c:>15s}" for c in EFECTOS) + f"{'puntos PISA':>14s}")
    for nombre, m, e in zip(MUNDOS, media, error):
        print(f"{nombre:30s}" + "".join(f"{f'{a:+.3f} ({b:.3f})':>15s}" for a, b in zip(m, e[:len(EFECTOS)]))
              + f"{PUNTOS_PISA * m[0]:+14.1f}")
    k, n = len(EFECTOS), len(PERFIL)
    print("\nCOMPARACIÓN CON PISA («Todo a la vez»). z: diferencia entre su margen de error; es aceptable por debajo de 2")
    print(f"{'':30s}" + "".join(f"{a:>16s}{'modelo':>16s}{'z':>7s}" for a in ("PISA 2018", "PISA 2025")))
    for i, (nombre, (r18, r25)) in enumerate(PERFIL.items()):
        texto = f"{nombre:30s}"
        for (real, ee), col in ((r18, k + i), (r25, k + n + i)):
            m, e = media[-1, col], error[-1, col]
            z = "" if np.isnan(ee) else f"{(m - real) / np.hypot(e, ee):+.1f}"
            texto += f"{f'{real:.2f} ({ee:.2f})':>16s}{f'{m:.2f} ({e:.2f})':>16s}{z:>7s}"
        print(texto)
    print("2018 sirvió para ajustar. 2025 es la prueba, salvo la primera fila, que es un dato de entrada")


if __name__ == "__main__":
    main()
