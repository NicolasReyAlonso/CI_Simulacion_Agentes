# Validación: qué comparar y cómo medir el error

Una simulación puede acertar la media de PISA por casualidad. Por eso se compara en cuatro frentes:

| Frente | Pregunta | Datos |
|---|---|---|
| **Niveles** | ¿Salen las notas, brechas y diferencias reales? | [`objetivos_validacion.csv`](../datos/objetivos_validacion.csv) |
| **Evolución** | ¿Cambian con los años y los cursos como en la realidad? | [`series_publicadas.csv`](../datos/series_publicadas.csv), [`idoneidad_ccaa.csv`](../datos/idoneidad_ccaa.csv), ECLS-K |
| **Efectos** | Si aplico una medida, ¿el cambio es el que se midió? | Tabla de experimentos, más abajo |
| **Red neuronal** | ¿Predice bien la siguiente respuesta de un alumno real? | ASSISTments, NIPS34 y similares |

## 1. Niveles: datos de España ya calculados

350 objetivos con su error estándar, calculados desde los microdatos oficiales. En matemáticas:

| Objetivo | PISA 2012 | 2015 | 2018 | 2022 | 2025 | TIMSS 2023 (4.º Primaria) |
|---|---|---|---|---|---|---|
| Media | 484,3 | 486,0 | 481,4 | 473,1 | 457,4 | 498,3 |
| Desviación típica | 87,7 | 84,6 | 88,4 | 86,4 | 86,9 | 75,1 |
| Varianza entre centros | 19,0 % | 13,8 % | 13,3 % | 16,9 % | 14,8 % | 18,9 % |
| Varianza explicada por el hogar | 15,8 % | 14,3 % | 12,3 % | 14,2 % | 10,8 % | 16,7 % |
| Brecha socioeconómica (cuartiles) | 89,9 | 83,0 | 80,6 | 86,3 | 72,6 | — |
| Brecha de repetidores a igual ESCS | −86,6 | −81,3 | −88,5 | −81,5 | −81,9 | — |
| Alumnado repetidor | 32,9 % | 31,7 % | 28,7 % | 21,7 % | 22,0 % | — |

El fichero incluye también lectura y ciencias, percentiles y brechas por sexo y origen.
PISA y TIMSS usan escalas distintas: sus puntos no se pueden restar entre sí. «El hogar» es el
índice ESCS en PISA y el de recursos para aprender en TIMSS.

**Estados del agente.** TIMSS 2023 (matemáticas) y PIRLS 2021 (lectura) preguntan a cada alumno
de 4.º de Primaria con qué frecuencia llega al colegio con hambre y cansado. Nota media según la
respuesta:

| Frecuencia | Hambre: TIMSS | Hambre: PIRLS | Cansancio: TIMSS | Cansancio: PIRLS |
|---|---|---|---|---|
| Cada día | 483,7 | 500,9 | 483,1 | 507,4 |
| Casi cada día | 495,8 | 516,8 | 508,2 | 528,0 |
| A veces | 501,7 | 528,7 | 503,5 | 526,6 |
| Nunca | 511,4 | 535,8 | 497,5 | 518,3 |

El hambre sigue una escalera en los dos estudios. Con el cansancio, lo sólido es que quienes lo
sienten **cada día** rinden peor (unos 15 puntos menos que «a veces», a iguales recursos). Que
«nunca» rinda algo peor que «a veces» no es concluyente: la diferencia es de 1,6 y 1,9 errores
estándar en cada estudio por separado. En ambos, el 20 % llega con hambre cada día.

**Ojo con lo que mide la pregunta de hambre.** No es pobreza: llega con hambre cada día el 22 %
del tercio con menos recursos en casa y el 17 % del tercio con más.

## 2. Evolución

**a) Entre generaciones (España)**

| Serie | Valores |
|---|---|
| PIRLS lectura, 4.º Primaria | 513 (2006) → 513 (2011) → 528 (2016) → 521 (2021) |
| TIMSS matemáticas, 4.º Primaria | 482 (2011) → 505 (2015) → 502 (2019) → 498 (2023) |
| PISA matemáticas, 15 años | 484 (2012) → 486 (2015) → 481 (2018) → 473 (2022) → 457 (2025) |
| En su curso a los 15 años | 62,5 % (2012-13) → 75,7 % (2023-24) |

La tasa de idoneidad (alumnado en el curso que le toca) está además por edad, sexo y comunidad.
Es la prueba más directa de las reglas de repetición.

**b) La misma generación a dos edades.** No son los mismos alumnos, sino muestras de los nacidos
el mismo año. Solo se compara la posición relativa, por ejemplo la distancia a la media de la OCDE.

| Nacidos en | A los 9–10 años | A los 15 |
|---|---|---|
| 1996 | PIRLS 2006 | PISA 2012 |
| 2006 | PIRLS 2016 | PISA 2022 |
| 2009 | TIMSS 2019 | PISA 2025 |

**c) Los mismos alumnos durante años.** No he encontrado un panel español público con notas de
los mismos alumnos. La mejor alternativa abierta es
[ECLS-K:2011](https://nces.ed.gov/ecls/dataproducts.asp) (EE. UU.): 18.174 niños medidos en nueve
rondas, de infantil a 5.º\*. Sirve para comprobar la *forma* de la curva, no el nivel español.

\* Dato visto solo en el resumen de un buscador.

## 3. Efectos: experimentos que la simulación debería repetir

| Experimento virtual | Resultado real | Se supera si |
|---|---|---|
| Dar desayuno en clase | [+0,1 DT](https://www.nber.org/papers/w17720), más en vulnerables; [casi nada](https://www.nber.org/papers/w20308) si ya desayunaban | Sale entre 0 y 0,1 DT y es mayor en hogares pobres |
| Bajar la clase de 22–25 a 13–17 | [+4 percentiles el primer año](https://www.nber.org/papers/w6051) | Sale cerca de +4 |
| Un curso 1 °F más caluroso, sin aire | [−1 % del aprendizaje anual](https://www.nber.org/papers/w24639) | Sale cerca de −1 % |
| Prueba externa en Primaria (Madrid, 2005) | [+14 a 17 puntos en lectura](https://link.springer.com/article/10.1186/s40174-014-0029-3)\* | Sale en ese rango |

\* Cifra vista solo en el resumen de un buscador.

**Regla:** un efecto usado para fijar un parámetro ya no sirve como prueba. Hay que decidir antes
cuáles se reservan. Propongo reservar tamaño de clase y Madrid.

## 4. La red neuronal que aprende

Antes de meter la red en los agentes, se entrena y evalúa con respuestas reales, alumno a alumno.
La métrica habitual es el **AUC**: 0,5 es azar y 1 es perfecto. Referencias de
[pyKT](https://arxiv.org/abs/2206.11460), una librería de Python:

| Datos | Respuestas | DKT (red recurrente) | AKT (atención) |
|---|---|---|---|
| ASSISTments 2009 | 346.860 | 0,754 | 0,785 |
| NIPS34 | 1.382.727 | 0,769 | 0,803 |
| Algebra 2005 | 809.694 | 0,815 | 0,831 |

Separar entrenamiento y prueba **por alumnos**, no por respuestas. Si no, la red ve parte del
examen. Estos datos no son españoles.

## 5. Cómo medir el error

| Qué se compara | Métrica |
|---|---|
| Un valor (media, brecha, porcentaje) | z = (simulado − real) / √(EE simulado² + EE real²). Aceptable si \|z\| < 2 |
| Conjunto de valores | Error absoluto medio (MAE), en puntos o en DT |
| Forma del reparto de notas | Percentiles 10, 25, 50, 75 y 90, o distancia de Wasserstein |
| Una serie en el tiempo | MAE de los *cambios* entre años y acierto del signo |
| Respuestas de la red | AUC y error cuadrático medio (RMSE) |
| Utilidad del modelo | 1 − MAE del modelo / MAE del modelo simple. Debe ser mayor que 0 |

EE = error estándar. Las comparaciones entre ediciones de PISA llevan además un error de enlace,
que publica la OCDE y que el CSV **no** incluye.

**El modelo simple a batir es «todo sigue igual».** Para PISA 2025, repetir los datos de 2022
falla por 16 puntos en matemáticas, 23 en lectura y 7 en ciencias. Si la simulación no mejora
eso, su complejidad no aporta. Entre 2022 y 2025 bajó la nota, se redujo la brecha socioeconómica
y la repetición dejó de caer: el examen final exige acertar las tres cosas a la vez.

**Fijar la escala una sola vez.** La red produce «conocimiento», no puntos PISA. Se convierte con
una recta ajustada en los años de calibración y ya no se toca. Reajustarla cada año borraría la
evolución que se quiere medir.

## 6. Protocolo

| Fase | Datos | Se puede ajustar el modelo |
|---|---|---|
| Calibrar | PISA 2012, 2015 y 2018 | Sí |
| Validar | PISA 2022, TIMSS 2023 y PIRLS 2021 | Solo para elegir entre versiones |
| Examen final | PISA 2025 | No: una sola vez, con el modelo congelado |

Como el resultado de 2025 ya se conoce, conviene dejar en el repositorio la versión congelada y
las predicciones **antes** de comparar. Cada simulación debe repetirse con varias semillas.

## 7. Límites

- **PISA 2022 llega tras la pandemia.** Sin cierres de centros en el modelo, ese descenso podría
  atribuirse por error a la ley.
- **PISA 2025 excluyó al 7,9 % del alumnado.** La nota oficial avisa de un probable sesgo al alza.
- **PISA 2025 aún no evalúa la LOMLOE completa.** Un alumno que no ha repetido cursó 8 años con la
  LOMCE y solo 2 con la LOMLOE.
- **La lectura española de 2018** se publicó más tarde que el resto por respuestas anómalas.
  Conviene darle menos peso.
- **España no pasó** la pregunta de PISA 2022 sobre no comer por falta de dinero. El hambre solo
  se conoce en Primaria.
- **La brecha socioeconómica de 2025** puede no ser comparable con la de 2022: EsadeEcPol avisa de
  que el índice ESCS está en revisión\*.
- **El sexo en 2025** se codifica como «chico» y «chica u otro».
- **PISA 2015** usa la muestra ampliada por comunidades. Las medias difieren hasta 1 punto de las
  publicadas.
- **La varianza entre centros** se calcula con un método sencillo y puede diferir algo de la OCDE.

## Repetir los cálculos

1. Descargar los ficheros SPSS:

| Fuente | Ficheros |
|---|---|
| [INEE, PISA](https://www.educacionfpydeportes.gob.es/inee/bases-datos/evaluaciones-internacionales/pisa.html) | PISA 2022 y el conjunto 2000–2015 |
| [INEE, TIMSS](https://www.educacionfpydeportes.gob.es/inee/bases-datos/evaluaciones-internacionales/timss.html) | TIMSS 2023 |
| [OCDE](https://webfs.oecd.org/pisa2022/index.html) | `CY09_MS_STU_PUF.zip` (2025, 1 GB) y `SPSS_STU_QQQ.zip` de la carpeta `pisa2018` (0,5 GB). Para comparar con la OCDE, también `STU_QQQ_SPSS.zip` de `pisa2022` (0,7 GB) |
| [IEA, PIRLS 2021](https://pirls2021.org/data/) | `P21_Data_SPSS.zip` (0,3 GB) |

2. Descomprimirlos en `microdatos/` (Git la ignora).
3. Ejecutar:

```bash
pip install numpy pandas pyreadstat
python analisis/objetivos_validacion.py microdatos
```

Tarda unos 30 segundos. Comprobado contra cifras oficiales: medias de PISA 2022 (473, 474 y 485)
y 2025 (457, 451 y 477), brecha socioeconómica (86 en 2022 y 71 en ciencias en 2025), repetidores
de 2022 (21,7 %), TIMSS 2023 (498 y 504) y PIRLS 2021 (521).

La tasa de idoneidad sale de las tablas C2.1 del Ministerio
([2022-23](https://www.educacionfpydeportes.gob.es/dam/jcr:7bf2fab6-bf95-4327-aa71-d1ed4dfddb24/c2.pdf) y
[2023-24](https://www.educacionfpydeportes.gob.es/dam/jcr:e434cc95-becb-416a-a7c1-3a9866f29efb/c2.pdf)).
