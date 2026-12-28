# Experimento: ¿pasar con lagunas o repetir?

**Primera simulación de una regla legal concreta.** Los mismos alumnos hacen la ESO dos veces: con la regla de
la LOMCE y con la de la LOMLOE. Solo cambia quién pasa con 3 o más suspensos.

```bash
pip install numpy
python prototipo/pasar_o_repetir.py     # alrededor de un minuto
```

## Resultado

Efecto de cambiar la regla de la LOMCE por la de la LOMLOE, en desviaciones típicas (DT). Se examina a los 16
años con **problemas nuevos**. Entre paréntesis, el error estándar.

| Supuesto | Todo el alumnado | Solo los afectados (10 %) | · en lo de 1.º y 2.º | · en lo de 3.º y 4.º |
|---|---|---|---|---|
| Las lagunas no frenan | −0,02 | −0,17 (0,04) | −0,81 (0,10) | +0,80 (0,07) |
| Las lagunas frenan | −0,01 | −0,13 (0,03) | −0,59 (0,08) | +0,54 (0,05) |
| Frenan, y repetir desanima | −0,01 | −0,09 (0,03) | −0,53 (0,08) | +0,57 (0,05) |
| Frenan, y hay refuerzo real | −0,01 | −0,11 (0,03) | −0,53 (0,07) | +0,52 (0,05) |

1. **La media apenas se mueve:** el equivalente a 1 o 2 puntos PISA.
2. **Los afectados cambian una cosa por otra.** Al pasar, dominan menos lo básico y más lo avanzado.
3. **El veredicto depende del examen.** Con preguntas de cursos bajos, la regla parece dañina; con las de cursos
   altos, beneficiosa.

El efecto medio se queda entre −0,03 y +0,01 DT en ocho variantes de los supuestos, y el intercambio entre lo
básico y lo avanzado aparece en todas.

## Lo que se puede decir sin simular

La regla cambia el recorrido de uno de cada diez alumnos. PISA Matemáticas bajó 24 puntos (0,28 DT) entre 2018
y 2025. Para que fuera solo por esto, cada afectado tendría que haber perdido unas 2,8 DT, más del doble de la
distancia que separa a los repetidores del resto. **No es creíble como única causa.**

Queda fuera un efecto posible: que *todos* se esfuercen menos si repetir es más raro. Aquí no se simula.

## De dónde sale cada número

| Pieza | Valor | Origen |
|---|---|---|
| Suspende alguna materia | 36,5 % | Dato del Ministerio, 2016-19 |
| De ellos, pasa | 64,5 % con la LOMCE, 74,4 % con la LOMLOE | Dato del Ministerio, 2016-19 y 2022-25 |
| Tope de repeticiones | Una por curso y dos en total | Simplificación de la ley |
| Brecha de los repetidores | −0,7 a −0,9 DT (real: −1,1) | Ajuste aproximado |
| Cuánto frenan las lagunas, el desánimo y el refuerzo | Varios valores | Supuesto: por eso hay cuatro versiones |

## Límites

- **Es un modelo de juguete.** Cada alumno es una red de 24 neuronas que aprende 20 unidades por curso.
- El intercambio entre lo básico y lo avanzado es en parte obvio: quien pasa ve materia que el repetidor no ve.
  Lo que aporta la simulación es que casi se compensan.
- Los puntos PISA son una conversión orientativa.
- No están la familia, el centro, el hambre, el cansancio ni la motivación del [primer prototipo](prototipo.md).
- No se simula lo que ocurre después de los 16 años, como abandonar los estudios o titular.
