"""¿Cuánto cambia lo que se aprende en la ESO si la ley permite pasar de curso con más suspensos?

Uso:  python prototipo/pasar_o_repetir.py            (entre uno y dos minutos; solo requiere numpy)
      python prototipo/pasar_o_repetir.py --diario   (qué piensan y deciden un alumno y un docente)
      python prototipo/pasar_o_repetir.py --refuerzo (a quién atiende el profesorado según lo que le importa)

Los mismos alumnos hacen la ESO dos veces: repitiendo tanto como antes de la LOMLOE y tanto como
después. A los 15-16 años se les examina con problemas nuevos. Son alumnos que llegan a 1.º de ESO
sin haber repetido, para poder compararlos con PISA.

Cada alumno es un agente híbrido:
- Aprende: una red neuronal propia, que se entrena con cada ejercicio.
- Reacciona: el cansancio del día y la frustración recortan lo que tenía previsto.
- Tiene iniciativa: en cada evaluación actualiza lo que cree, imagina varios planes de estudio,
  elige el que más le compensa según sus objetivos y se compromete con él hasta la siguiente.
- Se relaciona: pide ayuda a compañeros y refuerzo a su profesor.

Cada docente (uno por materia y centro) es otro agente. Ve las notas y quién le pide refuerzo, prevé qué
pasaría si se lo diera a unos o a otros, elige y aprende si le funciona. Su atención es limitada: lo que
dedica a cinco alumnos se lo quita al resto. A final de curso, vota en junta quién repite.

Etiquetas: [dato] medido; [ajuste] calibrado para cumplir un dato; [supuesto] elegido por nosotros.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from math import sqrt

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np

CENTROS, POR_CENTRO, SEMILLAS = 32, 25, 10
CURSOS, MATERIAS, UNIDADES = 5, 10, 2         # curso 0 = Primaria; 1 a 4 = ESO
RASGOS, OCULTAS, PASO = 64, 24, 0.1
CLASE, CASA, HORAS = 8, 6, 0.75               # ejercicios al día en clase y, como mucho, en casa; horas de cada uno
DIAS, EVALUACION, VARIEDAD = 100, 25, 6       # [supuesto] seis problemas distintos por unidad
CONTEXTO, PARECIDO = 0.4, 0.6                 # [supuesto] cuánto despista el contexto; parecido con el curso anterior

HAN_REPETIDO = {"antes": 0.143, "después": 0.068, "nunca": 0.0}  # [dato] PISA 2018 y 2025: repitió en la ESO
SUSPENDE_ALGO = 0.365                         # [dato] Ministerio, media de la ESO 2016-19
FRECUENCIA_CANSANCIO = (0.95, 0.70, 0.30, 0.03)      # [supuesto] días reales según la respuesta
REPARTO_CANSANCIO = (0.216, 0.198, 0.457, 0.129)     # [dato] TIMSS 2023, 4.º de Primaria
DANO_CANSANCIO = 0.15                         # [supuesto]
REPARTO_DEBERES = (0.176, 0.251, 0.306, 0.173, 0.064, 0.030)  # [dato] PISA 2025, de menos de 0,5 a más de 4 h/día
HORAS_DEBERES = (0.25, 0.75, 1.5, 2.5, 3.5, 4.5)
PUNTOS_PISA = 87                              # [dato] desviación típica de España en matemáticas

DIFERENCIAS = 2.0                             # [supuesto] cuánto varían los alumnos en práctica útil
HOGAR, CENTRO = 0.48, 0.48                    # [ajuste] relación nota-hogar (0,35) y peso del centro (13 %)
RUIDO_NOTAS = 2.6                             # [ajuste] brecha de quienes repiten en 2018 (-0,97 DT)
HOGAR_EN_NOTAS = 0.6                          # [ajuste] quién repite en 2018 según los recursos de su hogar
TRABAJO_EN_NOTAS = 0.25                       # [supuesto] lo que sube la nota, en DT, por cada ejercicio diario en casa
PESO_MOTIVACION = 0.10                        # [ajuste] relación nota-perseverancia
FRUSTRACION = 0.01                            # [supuesto] cuánto baja la motivación al fallar más que los demás
DESANIMO = 0.18                               # [ajuste] perseverancia de los repetidores (-0,25 DT)
LAGUNAS = 0.8                                 # [supuesto] cuánto se deja de aprovechar sin dominar el curso anterior

# Deliberación
INTENSIDADES = (0, 1, 2, 3, 4, 6)             # ejercicios diarios en casa entre los que elige
COSTE = 0.035                                 # [ajuste] horas de deberes en PISA 2025 (1,5 al día)
GUSTO = 0.05                                  # [supuesto] cuánto compensa estudiar por la motivación propia
DUDA = 0.5                                    # [supuesto] inseguridad sobre la nota que se va a sacar, en DT
PLAZAS, REFUERZO = 5, 1.3                     # [supuesto] alumnos con refuerzo por clase, y cuánto más aprovechan
CUIDADO = 0.15                                # [supuesto] cuánto importa a cada docente, de media, quien va peor
DEBER = 0.2                                   # [supuesto] peso de la obligación legal con quien pasó suspenso
AYUDA = 1.3                                   # [supuesto] cuánto más se aprovecha la práctica con un compañero


@dataclass(frozen=True)
class Mente:
    alumnado: bool = True    # si no, hace deberes por costumbre, repartidos por igual, y no pide ayuda
    profesorado: bool = True  # si no, atiende a todos por igual
    repetir: float = 10      # [supuesto] cuánto pesa repetir, en materias suspensas; un curso tiene diez
    cuidado: float = CUIDADO
    deber: float = DEBER
    amenaza: float = 0       # esfuerzo en clase que se impone a todos por el riesgo de repetir


MENTES = {
    "Solo reactivos": Mente(alumnado=False, profesorado=False),
    "Alumnado con iniciativa": Mente(profesorado=False),
    "Alumnado y profesorado": Mente(),
    "- si repetir importa poco": Mente(repetir=3),
    "- si repetir importa mucho": Mente(repetir=30),
    "- con el efecto de Brasil": Mente(amenaza=0.21),  # [ajuste] sin repetición, -0,067 DT (Koppensteiner, 2014)
}
COMPLETA = "Alumnado y profesorado"
CRITERIOS = ("nadie", "quien está a punto de aprobar", "quien va peor", "quien lo pide", "quien arrastra la materia")


def normal(x):
    """Función de distribución normal (aproximación logística)."""
    return 1 / (1 + np.exp(-1.702 * x))


def tres_o_mas(p):
    """Probabilidad de suspender tres o más materias si cada una se suspende con probabilidad p (último eje)."""
    cero, una, dos = np.ones(p.shape[:-1]), np.zeros(p.shape[:-1]), np.zeros(p.shape[:-1])
    for m in range(p.shape[-1]):
        q = p[..., m]
        cero, una, dos = cero * (1 - q), una * (1 - q) + cero * q, dos * (1 - q) + una * q
    return 1 - cero - una - dos


def deliberar(margen, rinde, riesgo, motivacion, mente, azar):
    """Imagina varios planes, prevé qué pasaría con cada uno y elige. Devuelve ejercicios diarios por materia."""
    cerca = np.argsort(np.argsort(np.abs(margen), 1), 1) < 3          # las tres materias más dudosas
    planes = np.stack([i * foco for i in INTENSIDADES for foco in (np.full(margen.shape, 0.1), cerca / 3)], 1)
    suspende = normal(-(margen[:, None] + rinde[:, None, None] * planes) / DUDA)
    total = planes.sum(2)
    valor = (-suspende.sum(2) - mente.repetir * riesgo * tres_o_mas(suspende)
             + GUSTO * np.exp(motivacion / 2)[:, None] * total - COSTE * total**2 + 0.1 * azar)
    return planes[np.arange(len(margen)), valor.argmax(1)]


def pedir_ayuda(plan, margen, centro, suerte):
    """Quien va mal en una materia que quiere sacar lo anuncia; en su centro responde quien va sobrado."""
    pide, ofrece = (plan > 0.5) & (margen < 0), margen > 1
    piden = np.array([np.bincount(centro, pide[:, m], CENTROS) for m in range(MATERIAS)]).T
    ofrecen = np.array([np.bincount(centro, ofrece[:, m], CENTROS) for m in range(MATERIAS)]).T
    return pide & (suerte < (ofrecen / np.maximum(piden, 1))[centro])


def repartir_refuerzo(margen, piden, pendiente, cunde, cuidado, deber, azar):
    """Cada docente imagina a quién dar refuerzo, prevé el resultado y elige. Devuelve quién lo recibe y el criterio."""
    por_clase = lambda x: x.reshape(CENTROS, POR_CENTRO, MATERIAS)
    margen, piden, pendiente = map(por_clase, (margen, piden, pendiente))
    necesita = (margen < 0) | pendiente
    prioridad = np.stack([margen, -margen, 9 * piden - margen, 9 * pendiente - margen])
    prioridad = np.where(necesita, prioridad, -np.inf)
    prioridad[0][margen >= 0] = -np.inf
    puesto = np.argsort(np.argsort(-prioridad, 2, kind="stable"), 2)
    recibe = np.concatenate([np.zeros((1, *margen.shape), bool), (puesto < PLAZAS) & (prioridad > -np.inf)])
    pierde = recibe.mean(2, keepdims=True)             # la atención que se da a unos se quita a todos
    aprueban = normal((margen + cunde[:, None] * (recibe - pierde)) / DUDA).sum(2)
    valor = (aprueban + cuidado * (recibe * np.clip(-margen, 0, 2)).sum(2)
             + deber * (recibe & pendiente).sum(2) + 0.1 * azar)
    criterio = valor.argmax(0)
    elegido = np.take_along_axis(recibe, criterio[None, :, None, :], 0)[0]
    return elegido.reshape(-1, MATERIAS), criterio


def simular(mente, ley, semilla, listones=None):
    """Primaria y cuatro años de ESO. Con la misma semilla, los alumnos y su suerte son los mismos."""
    rng, n = np.random.default_rng(semilla), CENTROS * POR_CENTRO
    todos, filas = np.arange(n), np.arange(n)[:, None]
    forma = (CURSOS, MATERIAS, UNIDADES)

    # Temario: cada unidad continúa la del curso anterior, así que se parecen y comparten respuesta
    u = np.empty((*forma, RASGOS))
    u[0] = rng.normal(size=(MATERIAS, UNIDADES, RASGOS))
    for c in range(1, CURSOS):
        u[c] = sqrt(PARECIDO) * u[c - 1] + sqrt(1 - PARECIDO) * rng.normal(size=u[0].shape)
    u = (u / np.linalg.norm(u, axis=-1, keepdims=True) * sqrt(RASGOS) / 2).astype(np.float32)
    correcta = np.broadcast_to(rng.permutation(MATERIAS * UNIDADES).reshape(MATERIAS, UNIDADES) % 2,
                               forma).astype(np.float32)
    conocidos = u[..., None, :] + (CONTEXTO * rng.normal(size=(*forma, VARIEDAD, RASGOS))).astype(np.float32)
    nuevos = u[..., None, :] + (CONTEXTO * rng.normal(size=(*forma, 4, RASGOS))).astype(np.float32)

    # Alumnado: hogar, centro, cansancio y motivación
    centro = np.repeat(np.arange(CENTROS), POR_CENTRO)
    hogar = sqrt(0.2) * rng.normal(size=CENTROS)[centro] + sqrt(0.8) * rng.normal(size=n)
    propio = sqrt(1 - HOGAR**2 - CENTRO**2)
    habito = HOGAR * hogar + CENTRO * rng.normal(size=CENTROS)[centro] + propio * rng.normal(size=n)
    aprovecha = 1 / (1 + np.exp(-(DIFERENCIAS * habito[:, None] + 0.4 * rng.normal(size=(n, MATERIAS)))))
    cansado = np.array(FRECUENCIA_CANSANCIO)[rng.choice(4, size=n, p=REPARTO_CANSANCIO)]
    motivacion_propia = 0.1 * hogar + sqrt(0.99) * rng.normal(size=n)  # [dato] apenas depende del hogar
    motivacion = motivacion_propia.copy()
    cuidado = mente.cuidado * rng.exponential(size=(CENTROS, MATERIAS))  # cada docente tiene su forma de ser
    costumbre = np.array(HORAS_DEBERES)[rng.choice(6, size=n, p=REPARTO_DEBERES)] / HORAS / (1 - 0.5 * cansado.mean())

    # Una red por alumno
    W = rng.normal(0, 0.25, (n, RASGOS, OCULTAS)).astype(np.float32)
    v = rng.normal(0, 0.25, (n, OCULTAS)).astype(np.float32)

    def acierto(x, bien):
        p = 1 / (1 + np.exp(-(np.tanh(np.matmul(x, W)) @ v[:, :, None])[:, :, 0]))
        return np.where(bien > 0.5, p, 1 - p)

    def dominio_de_todo(problemas):
        bien = np.broadcast_to(correcta[..., None], problemas.shape[:-1])
        return acierto(problemas.reshape(-1, RASGOS), bien.reshape(-1)).reshape(n, *bien.shape).mean((3, 4))

    def examen(unidades):
        """Dominio de lo dado hasta ahora en cada materia del curso que hace cada alumno."""
        x, bien = conocidos[curso][:, :, :unidades, :3], correcta[curso][:, :, :unidades, None]
        bien = np.broadcast_to(bien, x.shape[:-1])
        return acierto(x.reshape(n, -1, RASGOS), bien.reshape(n, -1)).reshape(bien.shape).mean((2, 3))

    por_decision = 1 - (1 - HAN_REPETIDO[ley]) ** (1 / (CURSOS - 2))
    alerta = 1 + mente.amenaza * HAN_REPETIDO[ley] / HAN_REPETIDO["antes"]
    riesgo = por_decision / 0.25              # lo que se cree al empezar: repite uno de cada N que suspenden tres
    fijados = iter(listones) if listones else None
    curso, repetido, dominio, guardados = np.zeros(n, int), np.zeros((n, CURSOS), bool), None, []
    rinde, plan, ayudado = np.full(n, 0.5), np.repeat(costumbre[:, None] / MATERIAS, MATERIAS, 1), np.zeros((n, MATERIAS), bool)
    margen, suspenden, historia = None, [], []
    cunde, refuerzo, atencion = np.full((CENTROS, MATERIAS), 0.5), np.zeros((n, MATERIAS), bool), np.ones((n, MATERIAS))
    pendiente = np.zeros((n, MATERIAS), bool)
    for anio in range(CURSOS):
        aciertos, deberes, trabajo = np.zeros(n), np.zeros(n), np.zeros((n, MATERIAS))
        # Las notas no dependen solo de lo que se sabe: también del hogar y de otras cosas (conducta, faltas...)
        ajeno = HOGAR_EN_NOTAS * hogar + RUIDO_NOTAS * rng.normal(size=n)
        for dia in range(DIAS):
            # Capa reactiva: un día de cansancio se atiende peor y se deja a medias lo previsto en casa
            agotado = rng.random(n) < cansado
            en_casa = plan.sum(1) * (1 - 0.5 * agotado)
            deberes += np.minimum(en_casa, CASA) / DIAS
            trabajo += plan * (1 - 0.5 * agotado)[:, None] / EVALUACION
            hueco = rng.random((n, CASA)) + np.arange(CASA) < en_casa[:, None]
            reparto = np.cumsum(plan + 1e-9, 1) / (plan + 1e-9).sum(1, keepdims=True)
            elegidas = (rng.random((n, CASA))[:, :, None] > reparto[:, None, :]).sum(2).clip(0, MATERIAS - 1)

            mat = np.hstack([rng.integers(MATERIAS, size=(n, CLASE)), elegidas])
            nada = mat.shape
            uni = rng.integers(0, dia * UNIDADES // DIAS + 1, size=nada)
            atiende, problema = rng.random(nada), rng.integers(VARIEDAD, size=nada)
            p_util = aprovecha[filas, mat] * (np.exp(PESO_MOTIVACION * motivacion) * (1 - DANO_CANSANCIO * agotado))[:, None]
            p_util[:, :CLASE] *= (alerta if anio else 1) * atencion[filas, mat[:, :CLASE]]
            p_util[:, CLASE:] *= hueco * np.where(ayudado[filas, elegidas], AYUDA, 1)
            c = curso[:, None]
            if dominio is not None:
                previo = dominio[filas, np.maximum(c - 1, 0), mat]
                p_util = p_util * (1 - LAGUNAS * 2 * np.clip(1 - previo, 0, 0.5))

            # Aprender: un paso de entrenamiento de la red de cada alumno
            x = conocidos[c, mat, uni, problema]
            h = np.tanh(x @ W)
            p = 1 / (1 + np.exp(-(h @ v[:, :, None])[:, :, 0]))
            bien = correcta[c, mat, uni]
            aciertos += np.where(bien > 0.5, p, 1 - p)[:, :CLASE].mean(1)
            e = ((p - bien) * (atiende < p_util) * PASO).astype(np.float32)
            g = (e[:, :, None] * (1 - h**2)) * v[:, None, :]
            v -= (e[:, None, :] @ h)[:, 0]
            W -= x.transpose(0, 2, 1) @ g

            if (dia + 1) % EVALUACION:
                continue
            # Evaluación. Frustración: fallar más que los compañeros desanima, y se va pasando
            z = np.clip((aciertos - aciertos.mean()) / aciertos.std(), -2, 2)
            motivacion += FRUSTRACION * z - 0.1 * (motivacion - motivacion_propia)
            aciertos[:] = 0
            azar, suerte = rng.gumbel(size=(n, 2 * len(INTENSIDADES))), rng.random((n, MATERIAS))
            azar_docente = rng.gumbel(size=(len(CRITERIOS), CENTROS, MATERIAS))
            hecho, trabajo = trabajo, np.zeros((n, MATERIAS))
            if anio == 0:
                continue
            notas = examen((dia + 1) * UNIDADES // DIAS if dia + 1 > DIAS // UNIDADES else 1)
            notas = notas + notas.mean(1).std() * ajeno[:, None]
            notas = notas + TRABAJO_EN_NOTAS * notas.std() * hecho
            # El listón del aprobado se fija una vez y no cambia con la ley
            liston = next(fijados) if fijados else np.quantile(notas.min(1), SUSPENDE_ALGO)
            guardados.append(liston)
            antes, margen = margen, (notas - liston) / notas.std()
            if mente.alumnado:
                if antes is not None:  # aprende de su experiencia: ¿mejora más en lo que más ha trabajado?
                    mas, mejora = hecho - hecho.mean(1, keepdims=True), margen - antes
                    visto = (mas * mejora).sum(1) / np.maximum((mas**2).sum(1), 0.1)
                    rinde = np.maximum(rinde + 0.3 * (np.clip(visto, -1, 2) - rinde) * (mas.max(1) > 0.1), 0)
                plan = deliberar(margen, rinde, riesgo, motivacion, mente, azar)
                ayudado = pedir_ayuda(plan, margen, centro, suerte)
            criterio = np.zeros((CENTROS, MATERIAS), int)
            if mente.profesorado:
                if antes is not None:  # aprende si su refuerzo funciona: ¿mejora más quien lo recibió?
                    clase, mejora = refuerzo.reshape(CENTROS, -1, MATERIAS), (margen - antes).reshape(CENTROS, -1, MATERIAS)
                    con, sin = clase.sum(1), (~clase).sum(1)
                    visto = (mejora * clase).sum(1) / np.maximum(con, 1) - (mejora * ~clase).sum(1) / np.maximum(sin, 1)
                    cunde = np.maximum(cunde + 0.3 * (np.clip(visto, -1, 2) - cunde) * (con > 0), 0)
                piden = (plan > 0.5) & (margen < 0) if mente.alumnado else np.zeros((n, MATERIAS), bool)
                refuerzo, criterio = repartir_refuerzo(margen, piden, pendiente, cunde, cuidado, mente.deber, azar_docente)
                quita = refuerzo.reshape(CENTROS, -1, MATERIAS).mean(1)[centro]
                atencion = np.where(refuerzo, REFUERZO, (1 - quita * REFUERZO) / (1 - quita))
            historia.append(dict(margen=margen, plan=plan, ayudado=ayudado, rinde=rinde.copy(), riesgo=riesgo,
                                 curso=curso.copy(), anio=anio, prueba=(dia + 1) // EVALUACION, refuerzo=refuerzo,
                                 criterio=criterio, cunde=cunde.copy(), pendiente=pendiente))
        margen = None
        dominio = dominio_de_todo(conocidos)
        votos_azar = rng.normal(size=(n, MATERIAS))
        if anio == 0:
            al_empezar = dominio[:, 0].mean(1)
            curso += 1
            continue
        suspensos = (notas < liston).sum(1)
        suspenden.append((suspensos > 0).mean())
        if anio == CURSOS - 1:
            break  # el examen final llega antes de decidir quién pasa
        # Junta de evaluación: cada docente vota según su materia y su criterio; repiten los más votados
        puede = (suspensos >= 3) & ~repetido[todos, curso] & (repetido.sum(1) < 2)
        votos = (notas + 0.5 * notas.std() * votos_azar < liston).sum(1)
        orden = np.flatnonzero(puede)[np.lexsort((notas[puede].mean(1), -votos[puede]))]
        repite = np.zeros(n, bool)
        repite[orden[:int(round(por_decision * n))]] = True  # tantos como dice el dato
        riesgo = repite.sum() / max(puede.sum(), 1)          # lo que se ve en el instituto cambia lo que se cree
        repetido[todos, curso] |= repite
        motivacion -= DESANIMO * repite
        curso = curso + ~repite
        pendiente = (notas < liston) & ~repite[:, None]      # pasa con la materia suspensa: la ley pide refuerzo
    return dict(final=dominio_de_todo(nuevos), curso=curso, repetidor=repetido.any(1), listones=guardados,
                hogar=hogar, centro=centro, motivacion=motivacion, horas=deberes * HORAS,
                suspenden=np.mean(suspenden), suspensos=suspensos, historia=historia,
                al_empezar=al_empezar,
                criterios=np.bincount(np.ravel([h["criterio"] for h in historia]), minlength=5) / len(historia) / criterio.size,
                pendientes=np.mean([h["pendiente"].any(1).mean() for h in historia]))


def perfil(r):
    """Lo mismo que se mide en PISA y en la estadística del Ministerio, para comparar."""
    y = r["final"].mean((1, 2))
    z, rep, horas = (y - y.mean()) / y.std(), r["repetidor"], r["horas"]
    cuartil = np.argsort(np.argsort(r["hogar"])) * 4 // len(z)
    medias = np.bincount(r["centro"], z) / POR_CENTRO
    dentro = ((z - medias[r["centro"]]) ** 2).sum() / (len(z) - CENTROS)
    mot = (r["motivacion"] - r["motivacion"].mean()) / r["motivacion"].std()
    poco, mucho = horas <= 0.5, horas > 3
    media = lambda t: z[t].mean() if t.any() else np.nan
    return [100 * rep.mean(), *(100 * rep[cuartil == k].mean() for k in range(4)), media(rep) - media(~rep),
            np.corrcoef(z, r["hogar"])[0, 1], 100 * (1 - dentro), np.corrcoef(z, mot)[0, 1],
            mot[rep].mean() - mot[~rep].mean() if rep.any() else np.nan,
            horas.mean(), horas[rep].mean() - horas[~rep].mean() if rep.any() else np.nan,
            media(poco) - media(~poco & ~mucho), media(mucho) - media(~poco & ~mucho), 100 * r["suspenden"],
            *(horas[(r["suspensos"] >= a) & (r["suspensos"] <= b)].mean() for a, b in ((0, 0), (1, 3), (4, 7), (8, 10))),
            100 * r["pendientes"], *(100 * r["criterios"])]


def comparar(args):
    mente, semilla, ley = args
    a = simular(mente, "antes", semilla)
    b = simular(mente, ley, semilla, a["listones"])
    dt, distinto = a["final"].mean((1, 2)).std(), a["curso"] != b["curso"]
    dif = (b["final"] - a["final"]) / dt
    return [dif.mean(), 100 * distinto.mean(), dif[distinto].mean(), dif[distinto][:, :3].mean(),
            dif[distinto][:, 3:].mean(), dif[~distinto].mean(), *perfil(a), *perfil(b)], (a["final"].mean((1, 2)), a["al_empezar"])


EFECTOS = ("todos", "% afectado", "afectados", "- hasta 2.º", "- 3.º y 4.º", "el resto")
nd = (np.nan, np.nan)
PERFIL = {  # nombre: (dato antes, error), (dato después, error)  (analisis/repeticion_pisa.py)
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
    "deberes, horas al día": (nd, (1.48, 0.01)),
    "- quien repite frente al resto": (nd, (-0.29, 0.05)),
    "nota si estudia < 0,5 h, DT": (nd, (0.03, 0.04)),
    "- si estudia > 3 h": (nd, (-0.11, 0.04)),
    "suspende algo, %": ((36.5, np.nan), (37.0, np.nan)),
    "deberes si aprueba todo, h": (nd, nd),
    "- si suspende de 1 a 3": (nd, nd),
    "- si suspende de 4 a 7": (nd, nd),
    "- si suspende 8 o más": (nd, nd),
    "arrastra materias, %": (nd, nd),
    **{f"refuerzo a {c}, %": (nd, nd) for c in CRITERIOS},
}


def main():
    tareas = [(m, s, "después") for m in MENTES.values() for s in range(SEMILLAS)]
    tareas += [(MENTES[COMPLETA], s, "nunca") for s in range(SEMILLAS)]
    with ProcessPoolExecutor() as ex:
        cifras, finales = zip(*ex.map(comparar, tareas))
    r = np.array(cifras).reshape(len(MENTES) + 1, SEMILLAS, -1)
    media, error = np.nanmean(r, 1), np.nanstd(r, 1, ddof=1) / SEMILLAS**0.5
    print("EFECTO de repetir tan poco como después de la LOMLOE, en desviaciones típicas (error estándar)\n")
    print(f"{'':32s}" + "".join(f"{c:>15s}" for c in EFECTOS) + f"{'puntos PISA':>14s}")
    for nombre, m, e in zip([*MENTES, "PRUEBA: si no repitiera nadie"], media, error):
        print(f"{nombre:32s}" + "".join(f"{f'{a:+.3f} ({b:.3f})':>15s}" for a, b in zip(m, e[:len(EFECTOS)]))
              + f"{PUNTOS_PISA * m[0]:+14.1f}")
    # Mismos alumnos y misma norma (la anterior): ¿qué cambia si el profesorado tiene iniciativa?
    (sin, base), (con, _) = (np.array(finales[i * SEMILLAS:(i + 1) * SEMILLAS]).swapaxes(0, 1) for i in (1, 2))
    gana, cuarto = (con - sin) / sin.std(1, keepdims=True), np.argsort(np.argsort(base, 1), 1) * 4 // base.shape[1]
    print("\nQUÉ APORTA EL PROFESORADO CON INICIATIVA, en DT, con la norma anterior: " + "; ".join(
        f"{que} {x.mean():+.3f} ({x.std(ddof=1) / SEMILLAS**0.5:.3f})" for que, x in [("todos", gana.mean(1))] + [
            (f"cuarto {q + 1} al acabar Primaria", np.array([g[c == q].mean() for g, c in zip(gana, cuarto)])) for q in range(4)]))
    k, n = len(EFECTOS), len(PERFIL)
    for nombre in ("Solo reactivos", COMPLETA):
        fila = list(MENTES).index(nombre)
        print(f"\nCOMPARACIÓN CON DATOS REALES: {nombre}. z: diferencia entre su margen de error; es aceptable por debajo de 2")
        print(f"{'':42s}" + "".join(f"{a:>16s}{'modelo':>16s}{'z':>7s}" for a in ("Antes: real", "Después: real")))
        for i, (que, reales) in enumerate(PERFIL.items()):
            texto = f"{que:42s}"
            for (real, ee), col in zip(reales, (k + i, k + n + i)):
                m, e = media[fila, col], error[fila, col]
                z = "" if np.isnan(ee) else f"{(m - real) / np.hypot(e, ee):+.1f}"
                dato = "" if np.isnan(real) else f"{real:.2f}" + ("" if np.isnan(ee) else f" ({ee:.2f})")
                texto += f"{dato:>16s}{f'{m:.2f} ({e:.2f})':>16s}{z:>7s}"
            print(texto)


def contar_diario(semilla=0):
    """Sigue al mismo alumno con las dos normas, y a un docente: qué creen, qué se proponen y qué hacen."""
    antes = simular(MENTES[COMPLETA], "antes", semilla)
    despues = simular(MENTES[COMPLETA], "después", semilla, antes["listones"])
    # El que más cambia de planes, entre quienes repiten solo con la norma anterior y tienen una motivación corriente
    planes = np.array([h["plan"] for h in antes["historia"]])
    cambia = np.abs(np.diff(planes, axis=0)).sum((0, 2)) * (antes["curso"] != despues["curso"])
    quien = int(np.argmax(cambia * (np.abs(antes["motivacion"]) < 0.7)))
    for nombre, r in (("ANTES", antes), ("DESPUÉS", despues)):
        print(f"\nAlumno {quien}, con la norma de {nombre}")
        for h in r["historia"]:
            m, plan = h["margen"][quien], h["plan"][quien]
            foco = np.flatnonzero(plan > plan.min() + 1e-6)
            hace = ("no estudiar en casa" if plan.sum() == 0 else f"{plan.sum() * HORAS:.1f} h/día, "
                    + (f"centrado en las materias {', '.join(map(str, foco))}" if len(foco) else "repartidas por igual"))
            print(f"  {h['curso'][quien]}.º, evaluación {h['prueba']}: suspende {(m < 0).sum()}, cree que el estudio le cunde "
                  f"{h['rinde'][quien]:.2f} y que el riesgo de repetir es del {100 * h['riesgo']:.0f} % -> {hace}"
                  + (", con ayuda" if h["ayudado"][quien].any() else "")
                  + (f", con refuerzo en {', '.join(map(str, np.flatnonzero(h['refuerzo'][quien])))}" if h["refuerzo"][quien].any() else ""))
        print(f"  Acierto final en problemas nuevos: {100 * r['final'][quien].mean():.0f} %")
    # El docente que más cambia de criterio
    criterios = np.array([h["criterio"] for h in antes["historia"]])
    c, m = np.unravel_index((np.diff(criterios, axis=0) != 0).sum(0).argmax(), criterios.shape[1:])
    print(f"\nDocente de la materia {m} en el centro {c}, con la norma de ANTES")
    for h in antes["historia"]:
        clase = slice(c * POR_CENTRO, (c + 1) * POR_CENTRO)
        mio = h["margen"][clase, m]
        print(f"  Año {h['anio']}, evaluación {h['prueba']}: suspenden {(mio < 0).sum()} de {POR_CENTRO}, arrastran la materia "
              f"{h['pendiente'][clase, m].sum()}, cree que el refuerzo funciona {h['cunde'][c, m]:.2f} -> refuerzo a "
              f"{CRITERIOS[h['criterio'][c, m]]} ({h['refuerzo'][clase, m].sum()} alumnos)")


def atendidos(args):
    """Porcentaje que recibe refuerzo: muy lejos, lejos y cerca del aprobado; con y sin la materia pendiente."""
    mente, ley, semilla = args
    historia = simular(mente, ley, semilla)["historia"]
    m, g, p = (np.concatenate([h[k].ravel() for h in historia]) for k in ("margen", "refuerzo", "pendiente"))
    return [100 * g[x].mean() for x in (m < -1.5, (m >= -1.5) & (m < -0.5), (m >= -0.5) & (m < 0), p, (m < 0) & ~p)]


def contar_refuerzo():
    casos = {"Modelo completo, antes": (Mente(), "antes"), "Modelo completo, después": (Mente(), "después"),
             "Sin obligación legal ni cuidado: solo aprobados": (Mente(cuidado=0, deber=0), "antes")}
    with ProcessPoolExecutor() as ex:
        r = np.array(list(ex.map(atendidos, [(*c, s) for c in casos.values() for s in range(SEMILLAS)])))
    print("% DE SUSPENSOS QUE RECIBE REFUERZO, según la distancia al aprobado en DT (error estándar)\n")
    print(f"{'':50s}" + "".join(f"{c:>15s}" for c in ("más de 1,5", "de 0,5 a 1,5", "menos de 0,5", "pendiente", "no pendiente")))
    for nombre, x in zip(casos, r.reshape(len(casos), SEMILLAS, -1)):
        print(f"{nombre:50s}" + "".join(f"{f'{a:.1f} ({b:.1f})':>15s}" for a, b in zip(x.mean(0), x.std(0, ddof=1) / SEMILLAS**0.5)))


if __name__ == "__main__":
    {"--diario": contar_diario, "--refuerzo": contar_refuerzo}.get(sys.argv[-1], main)()
