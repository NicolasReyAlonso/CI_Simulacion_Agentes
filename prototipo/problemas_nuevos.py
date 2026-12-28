"""¿Aprender a resolver los ejercicios de clase es aprender a aplicarlos a problemas nuevos?

Uso:  python prototipo/problemas_nuevos.py     (unos segundos; solo requiere numpy)

Cada problema mezcla una destreza (lo que importa para acertar) con un contexto (lo que cambia
de un problema a otro). El alumnado practica la misma cantidad de cuatro maneras y se le examina
con problemas ya practicados y con problemas que nunca ha visto. Es un modelo de juguete.
"""
import os
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np

import aula

ALUMNOS, SEMILLAS, EXAMEN = 300, 24, 8
DESTREZAS = aula.TEMAS * aula.DESTREZAS
CONDICIONES = {  # nombre: (problemas distintos por destreza, sesiones del tema actual, de repaso)
    "Pocos problemas, sin repaso": (2, 2, 0),
    "Problemas variados, sin repaso": (60, 2, 0),
    "Pocos problemas, con repaso": (2, 1, 1),
    "Problemas variados, con repaso": (60, 1, 1),
}


class Alumnado(aula.Alumnado):
    """Las redes del prototipo, pero cada problema tiene su propio contexto."""

    def __init__(self, n, rng, contexto, variedad):
        super().__init__(n, rng)
        forma = (DESTREZAS, variedad, aula.RASGOS)
        self.contextos = (contexto * rng.normal(size=forma)).astype(np.float32)

    def practicar(self, desde, hasta, p_atender):
        forma = (self.n, aula.EJERCICIOS)
        k = self.rng.integers(desde * aula.DESTREZAS, hasta * aula.DESTREZAS, size=forma)
        x = self.u[k] + self.contextos[k, self.rng.integers(self.contextos.shape[1], size=forma)]
        h, p = self.responder(x)
        e = (p - self.correcta[k]) * (self.rng.random(forma) < p_atender[:, None]) * aula.PASO
        e = e.astype(np.float32)
        g = (e[:, :, None] * (1 - h**2)) * self.v[:, None, :]
        self.v -= (e[:, None, :] @ h)[:, 0]
        self.W -= x.transpose(0, 2, 1) @ g

    def acierto(self, contextos):
        x = (self.u[:, None] + contextos).reshape(-1, aula.RASGOS)
        p = self.responder(np.broadcast_to(x, (self.n, *x.shape)))[1]
        return ((p > 0.5) == (np.repeat(self.correcta, contextos.shape[1]) > 0.5)).mean()


def curso(args):
    contexto, (variedad, actual, repaso), semilla = args
    alumnado = Alumnado(ALUMNOS, np.random.default_rng(semilla), contexto, variedad)
    nuevos = np.random.default_rng(900 + semilla).normal(size=(DESTREZAS, EXAMEN, aula.RASGOS))
    atiende = np.full(ALUMNOS, 0.7)
    for dia in range(aula.DIAS):
        tema = dia * aula.TEMAS // aula.DIAS
        for _ in range(actual):
            alumnado.practicar(tema, tema + 1, atiende)
        for _ in range(repaso):
            alumnado.practicar(0, tema + 1, atiende)
    return (alumnado.acierto(alumnado.contextos[:, :EXAMEN]),
            alumnado.acierto((contexto * nuevos).astype(np.float32)))


def main():
    with ProcessPoolExecutor() as ex:
        for contexto in (0.5, 0.8):  # cuánto despista el contexto (la destreza pesa 0,5)
            r = ex.map(curso, [(contexto, c, s) for c in CONDICIONES.values() for s in range(SEMILLAS)])
            r = 100 * np.array(list(r)).reshape(len(CONDICIONES), SEMILLAS, 2)
            print(f"\nContexto {contexto}. Acierto, %{'practicados':>25s}{'nuevos':>16s}")
            for nombre, x in zip(CONDICIONES, r):
                print(f"{nombre:33s}" + "".join(f"{m:10.1f} ({e:.1f})" for m, e in
                                                zip(x.mean(0), x.std(0, ddof=1) / SEMILLAS**0.5)))
            d = r[3] - r[2]
            print("Variados - pocos, con repaso:    " + "".join(
                f"{m:+10.1f} ({e:.1f})" for m, e in zip(d.mean(0), d.std(0, ddof=1) / SEMILLAS**0.5)))


if __name__ == "__main__":
    main()
