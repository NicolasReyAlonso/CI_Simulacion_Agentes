# Experimento: ¿pasar con lagunas o repetir?

> ¿Cuánto cambia lo que aprende el alumnado de la ESO si la ley permite pasar de curso con más suspensos?

Los mismos alumnos simulados hacen la ESO dos veces: repitiendo tanto como antes de la LOMLOE y tanto como
después. Al final se les examina con **problemas nuevos**.

```bash
pip install numpy
python prototipo/pasar_o_repetir.py     # alrededor de un minuto
```

Alumnos y docentes son [agentes que planifican, reaccionan, aprenden y se relacionan](trabajo/4_agentes.md).

## Resultado

En desviaciones típicas (DT). Entre paréntesis, el error estándar entre 10 repeticiones.

| Agentes | Todo el alumnado | Puntos PISA | Solo los afectados (8 %) | · hasta 2.º | · 3.º y 4.º |
|---|---|---|---|---|---|
| Solo reactivos | −0,013 (0,003) | −1 | −0,17 (0,04) | −0,62 (0,09) | +0,50 (0,05) |
| Alumnado con iniciativa | −0,017 (0,003) | −1 | −0,18 (0,05) | −0,62 (0,10) | +0,49 (0,06) |
| **Alumnado y profesorado con iniciativa** | **−0,016 (0,004)** | **−1** | −0,15 (0,05) | −0,63 (0,11) | +0,56 (0,06) |
| · si repetir les importa poco | −0,013 (0,004) | −1 | −0,14 (0,05) | −0,61 (0,10) | +0,57 (0,06) |
| · si repetir les importa mucho | −0,017 (0,004) | −1 | −0,16 (0,05) | −0,62 (0,10) | +0,55 (0,05) |
| · si se impone el efecto de Brasil | −0,043 (0,005) | −4 | −0,19 (0,06) | −0,68 (0,11) | +0,55 (0,05) |

1. **El efecto es pequeño:** de 1 a 4 puntos PISA, frente a los 24 que bajó España en Matemáticas entre 2018 y 2025.
2. **Los afectados cambian una cosa por otra.** Dominan menos lo de cursos bajos y más lo de cursos altos.
3. **Los demás apenas estudian menos.** Cuando los agentes deciden solos, que repetir sea más raro casi no cambia su
   esfuerzo: suspender ya les parece motivo suficiente para estudiar.

**Es un máximo.** Se atribuye a la ley toda la bajada de la repetición entre PISA 2018 y 2025, aunque
[la bajada entra en lo que cabía esperar de la tendencia](trabajo/3_norma.md#34-qué-parte-se-debe-a-la-norma). Además, quienes hicieron PISA 2018
pasaron 1.º y 2.º con la regla de la LOE, muy parecida a la de la LOMCE: «antes» significa las dos.

### El choque con Brasil

En Brasil, quitar la repetición bajó Matemáticas 0,067 DT. Si en el modelo no repitiera nadie, quienes nunca iban a
repetir bajarían solo 0,010. **El modelo no reproduce ese dato.** O el caso no es comparable (era Primaria), o falta algo,
como que el profesorado también afloje. Por eso se mantiene la fila que impone el efecto: es el techo.

## ¿Se parece a la realidad?

El modelo se ajustó con PISA 2018, salvo las horas de deberes, que son de 2025. **PISA 2025 es la prueba.** Se acepta si
la diferencia no llega a 2 veces su margen de error (z).

| | PISA 2018 | Modelo | PISA 2025 | Modelo | z en 2025 |
|---|---|---|---|---|---|
| Ha repetido en la ESO | 14,3 % | 14,1 % | 6,8 % | 6,7 % | Dato de entrada |
| · hogares con menos recursos | 26,1 % | 27,6 % | 13,6 % | 16,1 % | **+2,6 · falla** |
| · segundo cuarto | 17,3 % | 14,7 % | 7,7 % | 6,1 % | **−2,7 · falla** |
| · tercer cuarto | 9,7 % | 9,7 % | 3,5 % | 3,7 % | +0,2 · pasa |
| · hogares con más recursos | 3,9 % | 4,6 % | 2,5 % | 1,2 % | **−3,1 · falla** |
| Motivación de quien repite frente al resto | −0,25 DT | −0,30 DT | −0,33 DT | −0,38 DT | −0,8 · pasa |
| Deberes de quien repite frente al resto | — | −0,39 h | −0,29 h | −0,35 h | −0,9 · pasa |
| **Nota de quien repite frente al resto** | −0,97 DT | −0,93 DT | −0,94 DT | −1,58 DT | **−5,1 · falla** |

El orden es el correcto: repite más quien menos recursos tiene. Pero en 2025 el modelo exagera la diferencia entre los
hogares con más y con menos recursos. Tampoco acierta la relación entre [deberes y nota](trabajo/4_agentes.md#49-qué-aporta-la-iniciativa).

**No es una prueba a ciegas.** Los datos de 2025 ya se conocían al diseñar los agentes.

### Por qué el hogar cuenta en las notas

Si repitieran solo los que menos saben, el modelo no acertaría quién repite en 2018. PISA da la pista: **a igual nota, el
cuarto con menos recursos repetía 11 puntos más que el cuarto con más** (error, 0,7), y 6 más en 2025. La nota de PISA se
mide después de repetir y tiene su propio error, así que esa cifra puede estar algo inflada.

### Lo que sigue sin explicar

La repetición bajó a la mitad y quienes siguen repitiendo **no están más lejos del resto que antes**. El modelo dice que
deberían estarlo, porque solo quedarían los casos más graves.

Una explicación posible era que cada centro decidiera con criterios muy distintos. **Los datos no la apoyan:** la parte de
la repetición que depende del centro es pequeña y baja, del 6,6 % en 2018 al 3,0 % en 2025.

## Qué dicen los estudios

| Estudio | Resultado |
|---|---|
| [Goos y otros (2021)](https://repositorio.ispa.pt/handle/10400.12/8339)\*, 84 estudios | Repetir tiene un efecto medio nulo. Sale peor si se compara a la misma edad, como aquí |
| [Koppensteiner (2014)](https://www.sciencedirect.com/science/article/abs/pii/S030438781300179X)\*, Brasil | Quitar la repetición bajó Matemáticas 0,067 DT, y lo atribuye a un menor esfuerzo |
| [Battistin y Schizzerotto (2019)](https://link.springer.com/article/10.1007/s00181-018-1443-6)\*, Italia | Endurecer el paso de curso apenas ayudó en la vía académica y perjudicó en la técnica y profesional |
| [Emparejamiento con PISA (2025)](https://link.springer.com/article/10.1186/s40536-025-00243-0)\*, España | Los repetidores sacan 83 puntos menos que alumnos parecidos. No conoce su nivel previo: no prueba causa |

Brasil e Italia apuntan en direcciones distintas: el efecto de la amenaza de repetir **no está claro**.
El dato de Brasil, el más desfavorable para la norma actual, se usa solo como techo.

\* Visto solo en el resumen de un buscador: hay que leer el original antes de citarlo.

## De dónde sale cada número

| Pieza | Origen |
|---|---|
| Quién ha repetido, hogar, centro y motivación | [PISA 2018 y 2025](../analisis/repeticion_pisa.py). La motivación es la perseverancia que declara el alumno |
| Suspende alguna materia (36,5 %) | Ministerio, 2016-19 |
| Cansancio | TIMSS 2023, alumnado de 4.º de Primaria: se supone igual en la ESO |
| Efecto de la amenaza de repetir | Koppensteiner (2014): Primaria y Brasil |
| Cuánto pesan en las notas el hogar y lo que no es saber | Ajustado para acertar quién repite en PISA 2018 |
| Horas de deberes | PISA 2025 (1,5 al día) |
| Cuánto sube la nota por trabajar, cuánto importa repetir y cuánto ayuda un compañero | **Supuesto** |
| Cuánto frenan las lagunas y cuánto resta el cansancio | **Supuesto** |

## Límites

- **Es un modelo de juguete.** Cada alumno es una red de 24 neuronas que aprende 20 unidades por curso.
- El intercambio entre lo básico y lo avanzado es en parte obvio: quien pasa ve materia que el repetidor no ve.
- Los puntos PISA son una conversión orientativa.
- Solo representa a quien llega a la ESO sin haber repetido. No incluye la FP Básica ni el abandono.
- No simula otros cambios de la ley, como el currículo o los itinerarios.
- El hambre no está: solo hay datos en Primaria.

## Cambios entre versiones

| Versión | Qué cambió | Efecto en la media |
|---|---|---|
| 1 | Solo lagunas y repetición. Contaba como repetidor a quien se va a FP Básica o deja la ESO: afectaba al 10 % | De −1 a −2 puntos |
| 2 | Hogar, centro, motivación y cansancio. Con lo que declara el alumnado en PISA, afecta al 7,5 % como mucho | De −1 a −4 |
| 3 | Alumnos con iniciativa y cooperación. El trabajo cuenta en la nota | De −1 a −4 |
| 4 | Docentes con iniciativa: deciden a quién dar refuerzo | De −1 a −4 |

En la versión 3, un primer intento daba agentes que creían que estudiar no servía de nada, porque en el modelo la nota no
dependía del esfuerzo. Se corrigió antes de sacar conclusiones.
