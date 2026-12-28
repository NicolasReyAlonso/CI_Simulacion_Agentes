# Experimento: ¿pasar con lagunas o repetir?

> ¿Cuánto cambia lo que aprende el alumnado de la ESO si la ley permite pasar de curso con más suspensos?

Los mismos alumnos simulados hacen la ESO dos veces: repitiendo tanto como antes de la LOMLOE y tanto como
después. Al final se les examina con **problemas nuevos**.

```bash
pip install numpy
python prototipo/pasar_o_repetir.py     # alrededor de un minuto
```

## Resultado

En desviaciones típicas (DT). Entre paréntesis, el error estándar entre 12 repeticiones.

| Supuesto | Todo el alumnado | Puntos PISA | Solo los afectados (7,8 %) | · hasta 2.º | · 3.º y 4.º |
|---|---|---|---|---|---|
| Las lagunas frenan | −0,013 (0,003) | −1 | −0,16 (0,03) | −0,55 (0,07) | +0,42 (0,04) |
| Y repetir desanima | −0,012 (0,002) | −1 | −0,16 (0,03) | −0,54 (0,07) | +0,43 (0,04) |
| Y el riesgo de repetir motiva a todos | −0,045 (0,004) | −4 | −0,21 (0,03) | −0,62 (0,07) | +0,40 (0,04) |
| Todo a la vez | −0,045 (0,004) | −4 | −0,21 (0,03) | −0,62 (0,07) | +0,41 (0,04) |

1. **El efecto es pequeño:** de 1 a 4 puntos PISA, frente a los 24 que bajó España en Matemáticas entre 2018 y 2025.
2. **Los afectados cambian una cosa por otra.** Dominan menos lo de cursos bajos y más lo de cursos altos.
3. **Podría pesar más el resto que quienes dejan de repetir.** Si el riesgo de repetir hace estudiar más a todos,
   reducirlo explica unos dos tercios del efecto.

**Es un máximo.** Se atribuye a la ley toda la bajada de la repetición entre PISA 2018 y 2025, aunque
[ya bajaba antes](ley.md#7-se-pasa-de-curso-con-más-facilidad).

## ¿Se parece a la realidad?

El modelo se ajustó con PISA 2018. **PISA 2025 es la prueba.** Se acepta si la diferencia no llega a 2 veces su
margen de error (z).

| | PISA 2018 | Modelo | PISA 2025 | Modelo | z en 2025 |
|---|---|---|---|---|---|
| Ha repetido en la ESO | 14,3 % | 14,3 % | 6,8 % | 6,9 % | Dato de entrada |
| · hogares con menos recursos | 26,1 % | 27,6 % | 13,6 % | 15,2 % | +1,8 · pasa |
| · segundo cuarto | 17,3 % | 14,7 % | 7,7 % | 6,6 % | −2,0 · pasa por poco |
| · tercer cuarto | 9,7 % | 9,5 % | 3,5 % | 4,0 % | +1,0 · pasa |
| · hogares con más recursos | 3,9 % | 5,4 % | 2,5 % | 1,8 % | −1,4 · pasa |
| Motivación de quien repite frente al resto | −0,25 DT | −0,28 DT | −0,33 DT | −0,30 DT | +0,4 · pasa |
| **Nota de quien repite frente al resto** | −0,97 DT | −0,91 DT | −0,94 DT | −1,32 DT | **−4,4 · falla** |

La relación entre nota y hogar (0,33 a 0,35) y las diferencias entre centros (13 % a 15 %) también se parecen, pero
apenas cambian entre los dos años: no prueban mucho.

**No es una prueba a ciegas.** Los datos de 2025 ya se conocían, y la influencia del hogar en las notas se añadió al ver
que la versión anterior fallaba.

### Lo que enseñó el fallo de la versión anterior

Al principio repetían los que menos sabían, y el modelo no acertaba quién repite en 2018. PISA da la pista: **a igual
nota, el cuarto con menos recursos repetía 11 puntos más que el cuarto con más** (error, 0,7), y 6 más en 2025. La nota de
PISA se mide después de repetir y tiene su propio error, así que esa cifra puede estar algo inflada.

### Lo que sigue sin explicar

La repetición bajó a la mitad y quienes siguen repitiendo **no están más lejos del resto que antes**. El modelo dice que
deberían estarlo, porque solo quedarían los casos más graves. Quizá cada centro decide con criterios propios. Es una
hipótesis, y se puede preguntar a docentes.

## Qué dicen los estudios

| Estudio | Resultado |
|---|---|
| [Goos y otros (2021)](https://repositorio.ispa.pt/handle/10400.12/8339)\*, 84 estudios | Repetir tiene un efecto medio nulo. Sale peor si se compara a la misma edad, como aquí |
| [Koppensteiner (2014)](https://www.sciencedirect.com/science/article/abs/pii/S030438781300179X)\*, Brasil | Quitar la repetición bajó Matemáticas 0,067 DT, y lo atribuye a un menor esfuerzo |
| [Battistin y Schizzerotto (2019)](https://link.springer.com/article/10.1007/s00181-018-1443-6)\*, Italia | Endurecer el paso de curso apenas ayudó en la vía académica y perjudicó en la técnica y profesional |
| [Emparejamiento con PISA (2025)](https://link.springer.com/article/10.1186/s40536-025-00243-0)\*, España | Los repetidores sacan 83 puntos menos que alumnos parecidos. No conoce su nivel previo: no prueba causa |

Brasil e Italia apuntan en direcciones distintas: el efecto de la amenaza de repetir **no está claro**.
El modelo usa el dato de Brasil, que es el más desfavorable para la norma actual.

\* Visto solo en el resumen de un buscador: hay que leer el original antes de citarlo.

## De dónde sale cada número

| Pieza | Origen |
|---|---|
| Quién ha repetido, hogar, centro y motivación | [PISA 2018 y 2025](../analisis/repeticion_pisa.py). La motivación es la perseverancia que declara el alumno |
| Suspende alguna materia (36,5 %) | Ministerio, 2016-19 |
| Cansancio | TIMSS 2023, alumnado de 4.º de Primaria: se supone igual en la ESO |
| Efecto de la amenaza de repetir | Koppensteiner (2014): Primaria y Brasil |
| Cuánto pesan en las notas el hogar y lo que no es saber | Ajustado para acertar quién repite en PISA 2018 |
| Cuánto frenan las lagunas y cuánto resta el cansancio | **Supuesto** |

## Límites

- **Es un modelo de juguete.** Cada alumno es una red de 24 neuronas que aprende 20 unidades por curso.
- El intercambio entre lo básico y lo avanzado es en parte obvio: quien pasa ve materia que el repetidor no ve.
- Los puntos PISA son una conversión orientativa.
- Solo representa a quien llega a la ESO sin haber repetido. No incluye la FP Básica ni el abandono.
- No simula otros cambios de la ley, como el currículo o los itinerarios.
- El hambre no está: solo hay datos en Primaria.

## Cambios respecto a la primera versión

La primera decía que la ley afectaba al 10 % del alumnado. Contaba como repetidor a todo el que no pasa de curso,
y una parte se va a FP Básica o deja la ESO. Con lo que declara el alumnado en PISA, es el 7,5 % como mucho.
