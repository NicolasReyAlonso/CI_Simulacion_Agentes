"""¿Aprender más rápido es aprender más? Prueba con las redes del prototipo.

Uso:  python prototipo/velocidad.py     (unos 15 segundos; solo requiere numpy)

El mismo alumnado cursa el mismo año con cuatro formas de practicar. Se le examina dos veces:
justo al acabar cada tema y al final de curso. Es un modelo de juguete, no una prueba sobre
alumnos reales.
"""
import os
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np

import aula

ALUMNOS, SEMILLAS = 400, 16
CONDICIONES = {  # nombre: (velocidad de la red, sesiones del tema actual, sesiones de repaso)
    "Normal: todo del tema actual": (0.025, 2, 0),
    "El doble de velocidad": (0.050, 2, 0),
    "El doble de práctica": (0.025, 4, 0),
    "Misma práctica, mitad de repaso": (0.025, 1, 1),
}


def curso(args):
    (velocidad, actual, repaso), semilla = args
    red = aula.Alumnado(ALUMNOS, np.random.default_rng(semilla))
    aula.PASO = 0.025  # los cursos anteriores son iguales para todos
    for _ in range(110):
        red.practicar(0, aula.TEMAS, np.full(ALUMNOS, 0.5))
    inicio, al_acabar = red.examen().mean(), []
    aula.PASO, atiende = velocidad, np.full(ALUMNOS, 0.7)
    for dia in range(aula.DIAS):
        tema = dia * aula.TEMAS // aula.DIAS
        for _ in range(actual):
            red.practicar(tema, tema + 1, atiende)
        for _ in range(repaso):
            red.practicar(0, tema + 1, atiende)
        if (dia + 1) * aula.TEMAS // aula.DIAS != tema:
            al_acabar.append(red.examen()[:, tema].mean())
    return inicio, np.mean(al_acabar), red.examen().mean()


def main():
    with ProcessPoolExecutor() as ex:
        r = list(ex.map(curso, [(c, s) for c in CONDICIONES.values() for s in range(SEMILLAS)]))
    r = 100 * np.array(r).reshape(len(CONDICIONES), SEMILLAS, 3)
    print(f"Acierto medio, %{'al empezar':>31s}{'al acabar el tema':>20s}{'a final de curso':>19s}")
    for nombre, x in zip(CONDICIONES, r):
        print(f"{nombre:33s}" + "".join(f"{m:13.1f} ({e:.1f})" for m, e in
                                        zip(x.mean(0), x.std(0, ddof=1) / SEMILLAS**0.5)))


if __name__ == "__main__":
    main()
