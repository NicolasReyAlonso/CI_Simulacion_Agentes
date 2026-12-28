"""Prototipo de prueba: aulas de 4.º de Primaria donde cada alumno es una red neuronal pequeña.

Uso:  python prototipo/aula.py            (1-2 minutos; solo requiere numpy)

Pregunta: ¿qué explicación reproduce la relación entre hambre, cansancio y notas que mide
TIMSS 2023 en España? Se comparan tres versiones del mismo mundo:

  A. El hambre daña: dar desayuno a todos subiría la nota 0,1 DT (máximo de los experimentos).
  B. El hambre no daña: solo coincide con hogares con menos recursos (mínimo: 0 DT).
  C. Factor oculto: el hambre no daña, pero las rutinas del hogar causan hambre, cansancio
     y menos práctica en casa.

Etiquetas: [dato] medido; [ajuste] calibrado para cumplir un dato; [supuesto] elegido por nosotros.
"""
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace

os.environ.setdefault("OMP_NUM_THREADS", "1")  # ya se reparte una simulación por núcleo

import numpy as np

# --- Datos reales de TIMSS 2023 (España), en desviaciones típicas (DT) ---------------------
CATEGORIAS = ("cada día", "casi cada día", "a veces", "nunca")
REPARTO_HAMBRE = (0.202, 0.154, 0.356, 0.288)      # [dato]
REPARTO_CANSANCIO = (0.216, 0.198, 0.457, 0.129)   # [dato]
MEDIA, DT = 498.32, 75.10
REAL_HAMBRE = (np.array([483.72, 495.84, 501.67, 511.43]) - MEDIA) / DT
REAL_CANSANCIO = (np.array([483.12, 508.19, 503.49, 497.53]) - MEDIA) / DT
EE_HAMBRE = np.array([3.55, 3.53, 2.37, 2.58]) / DT
EE_CANSANCIO = np.array([3.30, 2.83, 2.31, 3.35]) / DT

# --- Tamaño del experimento ----------------------------------------------------------------
ALUMNOS_AULA, DIAS, TEMAS, DESTREZAS = 25, 175, 10, 4  # 4 destrezas por tema
RASGOS, OCULTAS, EJERCICIOS, PASO = 32, 16, 6, 0.025    # tamaño y ritmo de cada red
FRECUENCIA = np.array([0.95, 0.70, 0.30, 0.03])  # [supuesto] días reales según la respuesta


@dataclass(frozen=True)
class Mundo:
    dano_hambre: float = 0.0       # atención perdida un día con hambre
    dano_cansancio: float = 0.0    # atención perdida un día con cansancio
    rutinas_practica: float = 0.0  # cuánto influyen las rutinas en practicar en casa
    rutinas_estado: float = 0.60   # cuánto influyen en hambre y cansancio [ajuste: tabla cruzada]
    recursos_hambre: float = -0.07   # [ajuste] recursos medios de quien tiene hambre
    recursos_cansancio: float = -0.08  # [ajuste]
    recursos_previo: float = 0.82  # [ajuste] recursos -> lo aprendido antes (R² = 16,7 %)
    aula_previo: float = 0.81      # [ajuste] diferencias entre aulas (18,9 % de la varianza)


def en_categorias(x, reparto):
    """Convierte una tendencia continua en las cuatro respuestas, con el reparto real."""
    cortes = np.quantile(x, 1 - np.cumsum(reparto)[:3])
    return (x[:, None] < cortes).sum(1)  # 0 = cada día ... 3 = nunca


class Alumnado:
    """N redes independientes de 32 entradas -> 16 neuronas -> respuesta sí/no.

    Cada destreza es un vector de rasgos con una respuesta correcta. Las del mismo tema se
    parecen, así que aprender una ayuda o estorba a las demás: de ahí salen, sin programarlos,
    la transferencia y el olvido.
    """

    def __init__(self, n, rng):
        self.n, self.rng, k = n, rng, TEMAS * DESTREZAS
        tema = np.repeat(np.arange(TEMAS), DESTREZAS)
        u = np.sqrt(0.3) * rng.normal(size=(TEMAS, RASGOS))[tema] + np.sqrt(0.7) * rng.normal(size=(k, RASGOS))
        self.u = (u / np.linalg.norm(u, axis=1, keepdims=True) * np.sqrt(RASGOS) / 2).astype(np.float32)
        self.correcta = (rng.permutation(k) % 2).astype(np.float32)
        self.W = rng.normal(0, 0.25, (n, RASGOS, OCULTAS)).astype(np.float32)
        self.v = rng.normal(0, 0.25, (n, OCULTAS)).astype(np.float32)

    def responder(self, x):
        h = np.tanh(x @ self.W)
        return h, 1 / (1 + np.exp(-(h @ self.v[:, :, None])[:, :, 0]))

    def practicar(self, desde, hasta, p_atender):
        """Ejercicios al azar de los temas [desde, hasta). Solo enseñan los que se atienden."""
        forma = (self.n, EJERCICIOS)
        k = self.rng.integers(desde * DESTREZAS, hasta * DESTREZAS, size=forma)
        x = self.u[k] + self.rng.normal(0, 0.15, (*forma, RASGOS)).astype(np.float32)
        h, p = self.responder(x)
        e = (p - self.correcta[k]) * (self.rng.random(forma) < p_atender[:, None]) * PASO
        e = e.astype(np.float32)
        g = (e[:, :, None] * (1 - h**2)) * self.v[:, None, :]
        self.v -= (e[:, None, :] @ h)[:, 0]
        self.W -= x.transpose(0, 2, 1) @ g

    def examen(self):
        """Probabilidad de acertar cada tema (alumno × tema)."""
        p = self.responder(np.broadcast_to(self.u, (self.n, *self.u.shape)))[1]
        p = np.where(self.correcta > 0, p, 1 - p)
        return p.reshape(self.n, TEMAS, DESTREZAS).mean(2)


def curso(mundo, semilla, aulas=160, desayuno=False, seguimiento=False):
    rng = np.random.default_rng(semilla)
    n = aulas * ALUMNOS_AULA
    aula = np.repeat(np.arange(aulas), ALUMNOS_AULA)
    recursos = np.sqrt(0.15) * rng.normal(size=aulas)[aula] + np.sqrt(0.85) * rng.normal(size=n)
    rutinas = rng.normal(size=n)  # factor oculto: horarios, sueño, ayuda. TIMSS no lo mide

    def tendencia(peso_recursos):
        r = mundo.rutinas_estado
        return peso_recursos * recursos - r * rutinas + np.sqrt(1 - r**2) * rng.normal(size=n)

    hambre = en_categorias(tendencia(mundo.recursos_hambre), REPARTO_HAMBRE)
    cansancio = en_categorias(tendencia(mundo.recursos_cansancio), REPARTO_CANSANCIO)
    previo = (mundo.recursos_previo * recursos + mundo.aula_previo * rng.normal(size=aulas)[aula]
              + rng.normal(size=n))
    red = Alumnado(n, rng)

    # Cursos anteriores: todos ven los temas, pero no los aprovechan igual
    p_previo = 1 / (1 + np.exp(-previo))
    for _ in range(110):
        red.practicar(0, TEMAS, p_previo)
    inicio = red.examen()

    p_casa = 1 / (1 + np.exp(-(mundo.rutinas_practica * rutinas - 0.4)))
    curva = []
    for dia in range(DIAS):
        tema = dia * TEMAS // DIAS  # un tema detrás de otro, como un libro de texto
        con_hambre = rng.random(n) < FRECUENCIA[hambre]
        con_sueno = rng.random(n) < FRECUENCIA[cansancio]
        if desayuno:
            con_hambre[:] = False
        red.practicar(tema, tema + 1, 0.7 * (1 - mundo.dano_hambre * con_hambre)
                      * (1 - mundo.dano_cansancio * con_sueno))
        red.practicar(0, tema + 1, 0.7 * (rng.random(n) < p_casa))  # deberes: repasan lo visto
        if seguimiento:
            curva.append(red.examen().mean(0))
    return dict(nota=red.examen().mean(1), inicio=inicio.mean(1), hambre=hambre, cansancio=cansancio,
                recursos=recursos, aula=aula, curva=np.array(curva))


# --- Medidas, iguales a las que se aplican a TIMSS -------------------------------------------

def resumen(r):
    z = (r["nota"] - r["nota"].mean()) / r["nota"].std()
    medias = np.bincount(r["aula"], z) / ALUMNOS_AULA
    dentro = ((z - medias[r["aula"]]) ** 2).sum() / (len(z) - len(medias))
    s = np.isin(r["hambre"], (0, 3))
    X = np.column_stack([r["hambre"] == 0, r["recursos"], np.ones(len(z))])[s].astype(float)
    a_diario = lambda c: r[c] == 0
    return np.concatenate([
        [z[r["hambre"] == k].mean() for k in range(4)],
        [z[r["cansancio"] == k].mean() for k in range(4)],
        [np.linalg.lstsq(X, z[s], rcond=None)[0][0],
         np.corrcoef(z, r["recursos"])[0, 1] ** 2, 1 - dentro,
         a_diario("hambre")[a_diario("cansancio")].mean(),
         r["recursos"][a_diario("hambre")].mean(), r["recursos"][a_diario("cansancio")].mean()]])


def tarea(args):
    mundo, semilla, experimento = args
    r = curso(mundo, semilla)
    fila = resumen(r)
    if not experimento:
        return np.append(fila, np.nan)
    con = curso(mundo, semilla, desayuno=True)  # mismas aulas, ahora con desayuno para todos
    return np.append(fila, (con["nota"].mean() - r["nota"].mean()) / r["nota"].std())


def simular(ex, mundos, semillas, experimento=True):
    """Devuelve media y error estándar entre semillas para cada mundo."""
    filas = list(ex.map(tarea, [(m, s, experimento) for m in mundos for s in semillas]))
    x = np.array(filas).reshape(len(mundos), len(semillas), -1)
    return x.mean(1), x.std(1, ddof=1) / np.sqrt(len(semillas))


MUNDOS = {
    "A. El hambre daña": Mundo(dano_hambre=0.21),       # [ajuste] desayuno = +0,1 DT
    "B. El hambre no daña": Mundo(),
    "C. Factor oculto": Mundo(rutinas_practica=0.24),   # [ajuste] brecha por hambre de TIMSS
}


def fila(nombre, valores, errores=None, dec=2):
    celdas = [f"{v:+.{dec}f}" + ("" if errores is None else f" ({e:.{dec}f})")
              for v, e in zip(valores, valores if errores is None else errores)]
    print(f"{nombre:24s}" + "".join(f"{c:>15s}" for c in celdas))


def main(semillas=6):
    with ProcessPoolExecutor() as ex:
        medias, errores = simular(ex, list(MUNDOS.values()), range(100, 100 + semillas))
    print("Notas en desviaciones típicas (DT) respecto a la media; entre paréntesis, error estándar")
    for titulo, i, real, ee in (("HAMBRE", 0, REAL_HAMBRE, EE_HAMBRE),
                                ("CANSANCIO (no se ajustó nada)", 4, REAL_CANSANCIO, EE_CANSANCIO)):
        print(f"\n{titulo:24s}" + "".join(f"{c:>15s}" for c in CATEGORIAS) + f"{'error medio':>15s}")
        fila("Real (TIMSS 2023)", real, ee)
        for nombre, m, e in zip(MUNDOS, medias, errores):
            m, e = m[i:i + 4], e[i:i + 4]
            fila(nombre, [*m, np.abs(m - real).mean()], [*e, 0])
    print(f"\n{'OTRAS COMPROBACIONES':24s}" + "".join(f"{c:>15s}" for c in (
        "brecha hambre", "R2 recursos", "entre aulas", "ambos a diario", "DESAYUNO")))
    fila("Real", [-0.28, 0.167, 0.189, 0.35], [0.05, 0.014, 0.017, 0.01])
    for nombre, m, e in zip(MUNDOS, medias, errores):
        fila(nombre, m[[8, 9, 10, 11, 14]], e[[8, 9, 10, 11, 14]])
    print("Desayuno: efecto de dárselo a todos. Experimentos reales: entre 0 y 0,1 DT")

    r = curso(MUNDOS["B. El hambre no daña"], 1, aulas=20, seguimiento=True)
    fin = [int(np.ceil((t + 1) * DIAS / TEMAS)) - 1 for t in range(TEMAS)]
    print(f"\nAPRENDIZAJE Y OLVIDO\nAcierto medio al empezar {r['inicio'].mean():.2f}, al acabar {r['nota'].mean():.2f}")
    for espera in (0, 7, 30, 70):
        v = [r["curva"][f + espera, t] for t, f in enumerate(fin) if f + espera < DIAS]
        print(f"  {espera:3d} días de clase después de acabar un tema: {np.mean(v):.2f}")


if __name__ == "__main__":
    main()
