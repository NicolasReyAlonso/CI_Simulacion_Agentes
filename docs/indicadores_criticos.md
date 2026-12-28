# ¿Mejoran los indicadores sin que mejore el aprendizaje?

Los indicadores educativos de España mejoran y PISA empeora. Aquí se comprueba con microdatos si
ambas cosas pueden ser ciertas a la vez. **Lo son: miden cosas distintas.**

Cálculos: [`indicadores_vs_pisa.py`](../analisis/indicadores_vs_pisa.py). Cifras de matemáticas
salvo que se indique.

## 1. Menos repetidores no significa más aprendizaje

| | 2012 | 2015 | 2018 | 2022 | 2025 | Cambio |
|---|---|---|---|---|---|---|
| Alumnado que ha repetido | 32,9 % | 31,7 % | 28,7 % | 21,7 % | 22,0 % | −10,9 |
| Media de todos | 484 | 486 | 481 | 473 | 457 | **−27** |
| Media de quienes no han repetido | 519 | 517 | 511 | 496 | 481 | **−37** |
| Media de quienes han repetido | 417 | 421 | 410 | 397 | 385 | **−32** |

Si la distancia entre repetidores y no repetidores se debiera a repetir, bajar la repetición
debería haber **subido** la media unos 11 puntos. Bajó 27.

Los dos grupos caen más que el total. No es un error: parte del alumnado con más dificultades, que
antes repetía, ahora cuenta como «no repetidor», y las medias de ambos grupos bajan.

## 2. Tampoco se puede culpar a repetir menos

Si facilitar el paso de curso hubiera hundido PISA, deberían caer más las comunidades que más
redujeron la repetición. **En matemáticas ocurre lo contrario** (17 comunidades, 2015–2025):

| Comunidad | Cambio en repetidores | Cambio en matemáticas |
|---|---|---|
| Baleares | −15,6 | −28 |
| Cantabria | −15,0 | −25 |
| Canarias | −11,4 | −10 |
| Aragón | −3,3 | −38 |
| Navarra | −1,2 | −57 |

La correlación es de −0,72. Se mantiene sin Cataluña ni Murcia, que excluyeron a mucho alumnado,
y descontando la nota inicial (−0,61). En lectura es débil y no concluyente.

**No demuestra que repetir menos mejore las notas.** Son solo 17 casos, y tener menos repetidores
en la muestra sube la media por sí mismo. Solo indica que los datos no apoyan la acusación.

## 3. La caída es internacional, pero la última es mayor en España

| | Matemáticas: OCDE | Matemáticas: España | Lectura: OCDE | Lectura: España |
|---|---|---|---|---|
| 2018 → 2022 | −15 | −8 | −10 | −2 |
| 2022 → 2025 | −9 | **−16** | −14 | **−23** |
| 2018 → 2025 | −24 | −24 | −25 | −25 |

**Según el año del que se parta, se puede defender una cosa o la contraria.** Desde 2018, España
cae igual que la OCDE. Desde 2022 cae más: es la 8.ª mayor caída de 37 países en matemáticas y la
6.ª en lectura. Además, la lectura española de 2018 tuvo respuestas anómalas, así que ese punto de
partida es poco fiable.

- Una ley española no explica una caída que comparten 36 de 37 países desde 2018.
- La caída extra desde 2022 sí pide una explicación propia de España. Coincide con la llegada de la
  LOMLOE, pero **coincidir no es causar**: el alumnado de 2025 pasó 8 cursos con la LOMCE y 2 con
  la LOMLOE, y a la vez cambiaron las exclusiones, el esfuerzo declarado y las faltas a clase.

## 4. Qué puede faltar

| Factor | Qué se sabe |
|---|---|
| Esfuerzo en el examen | El declarado baja de 7,55 (2018) a 7,03 (2025) sobre 10. Explicaría unos 3 puntos de 24 en matemáticas y 4 de 25 en lectura |
| Faltas a clase | En las dos semanas previas faltó a alguna clase o día el 43 % (2015) y el 49 % (2025) |
| Alumnado de origen inmigrante | Explicaría unos 4 puntos de 27 desde 2015, y alrededor de 1 si se tienen en cuenta también la repetición y el nivel socioeconómico. [EsadeEcPol](https://esade.edu/ecpol/es/pisa-2025-espana-cae-mas-que-su-entorno-la-caida-es-global-y-apunta-al-deterioro-de-la-atencion-del-alumnado/)\* llega a lo mismo en lectura |
| Atención, IA y móviles | Hipótesis de EsadeEcPol\*. PISA 2025 pregunta por el uso de IA y las distracciones: se puede comprobar |
| Exigencia de las notas | La media de Selectividad subió de 8,75 a 10,34 sobre 14 entre 2016 y 2022, según [EsadeEcPol](https://www.esade.edu/ecpol/es/publicaciones/la-subida-de-las-notas-de-selectividad-inflacion-o-competicion/)\*. Discuten si es inflación o competencia |
| Pandemia y exclusiones | Sin separar. En 2025 quedó fuera el 7,9 % del alumnado |

\* Visto solo en el resumen de un buscador.

## 5. Cómo elegir valores con espíritu crítico

Cinco preguntas para cada dato:

1. **¿Quién lo decide?** Repetir o titular lo decide el propio sistema. PISA lo mide alguien de fuera.
2. **¿Puede mejorar sin que nadie aprenda más?** Si basta con cambiar una norma, sí.
3. **¿Quién falta?** Excluidos, absentistas, quien no contesta.
4. **¿Es causa o coincide?**
5. **¿Cambió la definición o la norma entre un año y otro?**

| Dato | Lo decide el sistema | Uso en el modelo |
|---|---|---|
| Repetición, idoneidad, titulación | Sí | Comprobar las *reglas* de la ley, nunca el aprendizaje |
| Notas del colegio | Sí | Igual, y comparadas siempre con una prueba externa |
| Abandono temprano (12,8 % en 2025) | En parte: mide títulos y matrícula | Objetivo propio: seguir estudiando importa aunque no mida lo aprendido |
| PISA, TIMSS, PIRLS | No | Medir aprendizaje, vigilando esfuerzo y exclusiones |
| Hambre, cansancio, ansiedad | No, los declara el alumno | Patrones a reproducir, no causas |

## 6. Preguntas para gente del aula

Las respuestas de una o dos personas dan **ideas que comprobar**, no datos. Mejor impresiones
generales, sin nombres ni casos de alumnos reconocibles.

**Profesora de ESO**

1. ¿Cómo se decide en la práctica que alguien pase de curso? ¿Ha cambiado el listón?
2. Un 7 de hoy, ¿equivale a un 7 de hace diez años?
3. ¿Se esfuerzan en una prueba externa que no cuenta para nota?
4. ¿Qué notas más en clase: hambre, sueño, móvil, desinterés u otra cosa?
5. De la [tabla de factores](modelo_causal.md), ¿cuál sobra y cuál falta?

**Estudiante del máster de profesorado**

1. ¿Qué enseñan hoy sobre repetición y evaluación, y con qué estudios lo apoyan?
2. ¿Qué diferencia ves entre la ley escrita y las prácticas en el centro?
3. ¿Puedes conseguir desde tu biblioteca los artículos marcados con asterisco?
