# Prototipo de prueba: hambre, cansancio y aprendizaje

Primera versión mínima, para probar el método. **No sirve todavía para evaluar leyes.**

```bash
pip install numpy
python prototipo/aula.py     # 1-2 minutos
```

## Qué simula

- 24.000 alumnos en 960 aulas de 25, durante 175 días de clase.
- Cada alumno es una red neuronal propia (32 entradas, 16 neuronas). Aprende 40 destrezas de 10
  temas, una detrás de otra, y repasa con deberes.
- Cada día puede llegar con hambre o cansado, con la frecuencia que declaran los alumnos en TIMSS.
- El olvido no está programado: aparece porque lo nuevo interfiere con lo anterior.

Se comparan tres explicaciones del mismo dato:

| Mundo | El hambre | Por qué rinden peor los que tienen hambre |
|---|---|---|
| A | Quita atención | Es la causa |
| B | No hace nada | Solo coincide con menos recursos en casa |
| C | No hace nada | Un factor oculto (rutinas del hogar) causa hambre, cansancio y menos práctica |

## Resultado

En desviaciones típicas (DT); entre paréntesis, el error estándar.

| | Real | A. Daña | B. No daña | C. Factor oculto |
|---|---|---|---|---|
| Brecha por hambre, a iguales recursos | −0,28 (0,05) | −0,17 (0,04) | +0,04 (0,02) | −0,24 (0,03)\* |
| Dar desayuno a todos | Entre 0 y +0,1 | +0,09 (0,01)\* | 0 | 0 |
| Cansancio cada día | −0,20 (0,04) | −0,06 | −0,03 | −0,17 (0,02) |
| Cansancio casi cada día | **+0,13** (0,04) | −0,04 | −0,03 | −0,08 |
| Cansancio nunca | **−0,01** (0,04) | +0,10 | +0,06 | +0,23 |

\* Ajustado para acercarse a ese dato: no cuenta como acierto.

1. **B queda descartado.** Los recursos del hogar no explican la brecha.
2. **A y C son compatibles con la brecha y recomiendan lo contrario.** Según A, dar desayunos sube
   las notas. Según C, no sirve de nada. Acertar los datos no basta para saber qué ley funciona.
3. **Los tres fallan en el cansancio.** Predicen «cuanto más cansado, peor», y no es así. Falta
   algo: quizá quien más se esfuerza también se cansa más. Es una hipótesis sin probar.

## Aprendizaje y olvido

| Momento | Acierto medio |
|---|---|
| Al empezar el curso | 63 % |
| Al acabar un tema | 92 % |
| 7 días de clase después | 88 % |
| 30 días después | 85 % |
| 70 días después | 84 % |

La forma es razonable: cae rápido y luego se estabiliza. No está calibrada con alumnos reales.

## Supuestos que conviene discutir

- Cuántos días reales significa «casi cada día» (70 %) o «a veces» (30 %).
- El hambre resta atención solo ese día y solo este curso, no en años anteriores.
- El factor oculto pesa lo mismo en el hambre que en el cansancio.
- Las notas se comparan en DT, no en puntos TIMSS.
- El examen usa los mismos ejercicios que se practican. No mide si se aplican a problemas nuevos,
  que es lo que el [estudio](objetivo.md) quiere evaluar.
- No hay frustración ni motivación: no tienen una cifra fiable y añadirlas ahora permitiría
  ajustar cualquier resultado.
