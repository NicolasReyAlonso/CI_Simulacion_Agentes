"""¿Qué cambia en lo que se aprende si la ley hace pasar de curso a más alumnos con suspensos?

Uso:  python prototipo/pasar_o_repetir.py     (alrededor de un minuto; solo requiere numpy)

Los mismos alumnos hacen la ESO dos veces: con la regla de la LOMCE y con la de la LOMLOE. Lo único
que cambia es quién pasa con 3 o más suspensos. Se les examina a los 16 años con problemas nuevos.

Etiquetas: [dato] medido; [ajuste] calibrado para cumplir un dato; [supuesto] elegido por nosotros.
"""
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np

ALUMNOS, SEMILLAS = 800, 12
CURSOS, MATERIAS, UNIDADES = 5, 10, 2         # curso 0 = Primaria; 1 a 4 = ESO
RASGOS, OCULTAS, EJERCICIOS, PASO = 64, 24, 8, 0.1
DIAS, VARIEDAD, CONTEXTO = 100, 6, 0.4        # [supuesto] problemas distintos por unidad, y cuánto despistan
PARECIDO = 0.6                                # [supuesto] cuánto se parece una unidad a la del curso anterior
DIFERENCIAS = 2.0                             # [supuesto] cuánto varían los alumnos en práctica útil
RUIDO_NOTAS = 1.5                             # [ajuste] lo que pesa en las notas y no es saber: brecha de repetidores
BRECHA_REAL = -1.12                           # [dato] PISA 2015-2025, matemáticas: repetidores frente al resto, en DT
SUSPENDE_ALGO = 0.365                         # [dato] Ministerio, media de la ESO 2016-19
PASA_CON_SUSPENSOS = {"LOMCE": 0.645, "LOMLOE": 0.744}  # [dato] 2016-19 y 2022-25
PUNTOS_PISA = 87                              # [dato] desviación típica de España en matemáticas


@dataclass(frozen=True)
class Mundo:
    lagunas: float = 0.0    # [supuesto] cuánto se deja de aprovechar una materia por no dominar la del curso anterior
    desanimo: float = 0.0   # [supuesto] atención perdida al repetir
    refuerzo: float = 0.0   # [supuesto] parte de la práctica que dedica a lo pendiente quien pasa con suspensos


MUNDOS = {
    "Las lagunas no frenan": Mundo(),
    "Las lagunas frenan": Mundo(lagunas=0.8),
    "Frenan, y repetir desanima": Mundo(lagunas=0.8, desanimo=0.3),
    "Frenan, y hay refuerzo real": Mundo(lagunas=0.8, refuerzo=0.25),
}


def simular(mundo, ley, semilla, listones=None):
    """Seis años de un grupo de alumnos. Con la misma semilla, los alumnos y su suerte son los mismos."""
    rng, n = np.random.default_rng(semilla), ALUMNOS
    forma = (CURSOS, MATERIAS, UNIDADES)
    # Cada unidad continúa la del curso anterior: se parecen y comparten respuesta
    u = np.empty((*forma, RASGOS))
    u[0] = rng.normal(size=(MATERIAS, UNIDADES, RASGOS))
    for c in range(1, CURSOS):
        u[c] = np.sqrt(PARECIDO) * u[c - 1] + np.sqrt(1 - PARECIDO) * rng.normal(size=u[0].shape)
    u = (u / np.linalg.norm(u, axis=-1, keepdims=True) * np.sqrt(RASGOS) / 2).astype(np.float32)
    correcta = np.broadcast_to(rng.permutation(MATERIAS * UNIDADES).reshape(MATERIAS, UNIDADES) % 2, forma).astype(np.float32)
    conocidos = u[..., None, :] + (CONTEXTO * rng.normal(size=(*forma, VARIEDAD, RASGOS))).astype(np.float32)
    nuevos = u[..., None, :] + (CONTEXTO * rng.normal(size=(*forma, 4, RASGOS))).astype(np.float32)
    W = rng.normal(0, 0.25, (n, RASGOS, OCULTAS)).astype(np.float32)
    v = rng.normal(0, 0.25, (n, OCULTAS)).astype(np.float32)
    # [supuesto] práctica útil: depende sobre todo del alumno y algo de la materia
    aprovecha = 1 / (1 + np.exp(-(DIFERENCIAS * rng.normal(size=(n, 1)) + 0.4 * rng.normal(size=(n, MATERIAS)))))
    filas = np.arange(n)[:, None]

    def acierto(problemas):
        x = problemas.reshape(-1, RASGOS)
        p = 1 / (1 + np.exp(-np.einsum("nah,nh->na", np.tanh(np.matmul(x, W)), v, optimize=True)))
        p = p.reshape(n, *problemas.shape[:-1])
        return np.where(correcta[..., None] > 0.5, p, 1 - p).mean((3, 4))  # alumno × curso × materia

    curso, repetido, repite_ahora = np.zeros(n, int), np.zeros((n, CURSOS), bool), np.zeros(n, bool)
    pendiente, dominio, guardados, cuentas = np.zeros((n, MATERIAS), bool), None, [], []
    for anio in range(CURSOS):  # Primaria y cuatro años de ESO
        for dia in range(DIAS):
            nada = (n, EJERCICIOS)
            mat, uni = rng.integers(MATERIAS, size=nada), rng.integers(0, dia * UNIDADES // DIAS + 1, size=nada)
            sorteo, atiende, problema = rng.random(nada), rng.random(nada), rng.integers(VARIEDAD, size=nada)
            cual = (rng.random((*nada, MATERIAS)) * (0.01 + pendiente[:, None])).argmax(2)
            atras = (sorteo < mundo.refuerzo) & pendiente.any(1)[:, None]
            mat = np.where(atras, cual, mat)
            c = np.broadcast_to(curso[:, None], nada) - atras
            p_util = aprovecha[filas, mat] * (1 - mundo.desanimo * repite_ahora[:, None])
            if anio > 0 and dia == DIAS // 2:
                dominio = acierto(conocidos[..., :3, :])
            if dominio is not None:
                previo = np.where(c > 0, dominio[filas, np.maximum(c - 1, 0), mat], 1.0)
                p_util = p_util * (1 - mundo.lagunas * 2 * np.clip(1 - previo, 0, 0.5))
            x = conocidos[c, mat, uni, problema]
            h = np.tanh(x @ W)
            p = 1 / (1 + np.exp(-(h @ v[:, :, None])[:, :, 0]))
            e = ((p - correcta[c, mat, uni]) * (atiende < p_util) * PASO).astype(np.float32)
            g = (e[:, :, None] * (1 - h**2)) * v[:, None, :]
            v -= (e[:, None, :] @ h)[:, 0]
            W -= x.transpose(0, 2, 1) @ g
        dominio = acierto(conocidos)
        if anio == 0:
            curso += 1
            continue
        if anio == CURSOS - 1:
            break  # el examen final llega antes de decidir quién pasa
        notas = dominio[np.arange(n), curso]
        notas = notas + RUIDO_NOTAS * notas.mean(1).std() * rng.normal(size=(n, 1))
        # [ajuste] El listón del aprobado se fija con la LOMCE y no se toca con la LOMLOE
        liston = np.quantile(notas.min(1), SUSPENDE_ALGO) if listones is None else listones[anio - 1]
        guardados.append(liston)
        suspensos = (notas < liston).sum(1)
        falla, muchos = suspensos > 0, suspensos >= 3
        # Con 3 o más suspensos repiten los de peor nota, tantos como dice el dato; nadie repite dos veces
        # el mismo curso ni más de dos en total
        puede = muchos & ~repetido[np.arange(n), curso] & (repetido.sum(1) < 2)
        cuantos = int(round((1 - PASA_CON_SUSPENSOS[ley]) * falla.sum()))
        orden = np.flatnonzero(puede)[np.argsort(notas[puede].mean(1), kind="stable")]
        repite_ahora = np.zeros(n, bool)
        repite_ahora[orden[:cuantos]] = True
        repetido[np.arange(n), curso] |= repite_ahora
        pendiente = (notas < liston) & ~repite_ahora[:, None]
        cuentas.append([falla.mean(), muchos.mean(), 1 - repite_ahora.mean()])
        curso = curso + ~repite_ahora
    return dict(final=acierto(nuevos), curso=curso, repetidor=repetido.any(1), listones=guardados,
                cuentas=np.mean(cuentas, 0), previo=aprovecha.mean(1))


def comparar(args):
    mundo, semilla = args
    a = simular(mundo, "LOMCE", semilla)
    b = simular(mundo, "LOMLOE", semilla, a["listones"])
    todo = lambda r: r["final"].mean((1, 2))
    dt, distinto = todo(a).std(), a["curso"] != b["curso"]
    dif = (todo(b) - todo(a)) / dt
    tramo = lambda r, i, j: r["final"][:, i:j].mean((1, 2))
    rep = a["repetidor"]
    return [dif.mean(), distinto.mean(), dif[distinto].mean(),
            ((tramo(b, 0, 3) - tramo(a, 0, 3)) / dt)[distinto].mean(),
            ((tramo(b, 3, 5) - tramo(a, 3, 5)) / dt)[distinto].mean(),
            (todo(a)[rep].mean() - todo(a)[~rep].mean()) / dt, rep.mean(), b["repetidor"].mean(),
            *a["cuentas"], *b["cuentas"], todo(a).mean(), dt]


COLUMNAS = {  # nombre: posición en lo que devuelve comparar()
    "todos": 0, "% afectado": 1, "afectados": 2, "- 1.º y 2.º*": 3, "- 3.º y 4.º": 4,
    "brecha rep.": 5, "pasa LOMCE": 10, "pasa LOMLOE": 13,
}


def main():
    with ProcessPoolExecutor() as ex:
        r = np.array(list(ex.map(comparar, [(m, s) for m in MUNDOS.values() for s in range(SEMILLAS)])))
    r = r.reshape(len(MUNDOS), SEMILLAS, -1)[:, :, list(COLUMNAS.values())]
    print("Efecto de pasar de la regla de la LOMCE a la de la LOMLOE, en desviaciones típicas (DT)")
    print("Problemas nuevos, a los 16 años. Entre paréntesis, error estándar\n")
    print(f"{'':30s}" + "".join(f"{c:>15s}" for c in COLUMNAS))
    for nombre, m, e in zip(MUNDOS, r.mean(1), r.std(1, ddof=1) / SEMILLAS**0.5):
        print(f"{nombre:30s}" + "".join(f"{f'{a:+.2f} ({b:.2f})':>15s}" for a, b in zip(m, e)))
    print(f"\n* Incluye lo aprendido en Primaria. En puntos PISA, todos: "
          f"{PUNTOS_PISA * r[:, :, 0].mean(1).min():+.1f} a {PUNTOS_PISA * r[:, :, 0].mean(1).max():+.1f}")
    print(f"Datos reales: brecha de repetidores {BRECHA_REAL}; pasa de curso 0,87 (2016-19) y 0,905 (2022-25)")


if __name__ == "__main__":
    main()
