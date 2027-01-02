# Resumen

La LOMLOE permite pasar de curso en la ESO con más materias suspensas que las leyes anteriores. Este trabajo estudia cuánto cambia esa regla lo que
aprende el alumnado, mediante un **sistema multiagente** escrito en Python. Cada alumno tiene una red neuronal que aprende y olvida, estados internos
(motivación, frustración y cansancio) y creencias con las que planifica su estudio. Cada docente decide a quién dar refuerzo y vota quién repite. Los
mismos alumnos simulados cursan la ESO con la norma anterior y con la nueva, y al final se les examina con problemas que no han visto.

En el modelo, la norma baja la media entre 0,013 y 0,043 desviaciones típicas, de 1 a 4 puntos en la escala de PISA. Quien deja de repetir domina peor los contenidos de los
primeros cursos y mejor los de los últimos. Dar iniciativa a los agentes apenas cambia el efecto de la norma, pero sí quién recibe ayuda. Al comparar el modelo con los microdatos de PISA 2025 en España,
acierta en tres de las diez comprobaciones. Por eso los resultados deben leerse como una exploración de mecanismos, no como una evaluación de la ley.

**Palabras clave:** sistemas multiagente, agentes BDI, proactividad, simulación social, redes neuronales, repetición de curso, LOMLOE, PISA.
