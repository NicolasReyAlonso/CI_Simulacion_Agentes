# Diario del proyecto

Qué se ha hecho, qué se ha decidido y qué falta. Se actualiza en cada avance.

**Última actualización:** 28 de diciembre de 2026.

## En una frase

Simular con agentes cuánto cambia el aprendizaje con distintas leyes educativas (LOMCE, LOMLOE…) y
comprobarlo con datos reales. Trabajo universitario, en Python, sin fines comerciales.

## Decisiones tomadas

| Decisión | Por qué |
|---|---|
| Se estudia el **aprendizaje**, sin hablar de sistemas mejores o peores | Es una pregunta que se puede medir |
| Aprender es **aplicar lo aprendido a problemas nuevos**, cercanos e intermedios | Repetir ejercicios conocidos no demuestra que se haya aprendido |
| No basta con acertar PISA | Modelos con causas opuestas aciertan el mismo dato |
| Enfoque híbrido: agentes que aprenden con una red neuronal pequeña | Trasladar ideas de la IA: practicar, olvidar, generalizar |
| **Empezar por la lectura** y predecir PIRLS 2026 antes de que se publique | Es la primera prueba con alumnado que solo conoce el currículo de la LOMLOE |

## Qué se ha hecho

1. **Estado del arte.** No se encontró ningún trabajo que simule leyes educativas con agentes y lo
   valide con PISA. Fue una primera búsqueda, no una revisión sistemática.
2. **[Factores que influyen en el aprendizaje](modelo_causal.md).** Diagrama causal y tabla con el
   tamaño de cada efecto y su fuente.
3. **[Datos para validar](validacion.md).** 350 valores de España con su margen de error, calculados
   desde los microdatos de PISA, TIMSS y PIRLS.
4. **[Primer prototipo](prototipo.md).** 24.000 alumnos con hambre, cansancio y una red cada uno. Es de prueba.
5. **[Análisis crítico de los indicadores](indicadores_criticos.md).** Por qué pueden mejorar mientras PISA baja.
6. **[Definición del objetivo](objetivo.md).** Qué es aprender y cómo medirlo.
7. **[Qué influye la ley](ley.md).** Comparación de la LOMCE y la LOMLOE con el texto del BOE.
8. **[Pasar de curso, antes y después](ley.md#7-se-pasa-de-curso-con-más-facilidad).** Contraste de lo que
   cuentan varios docentes con los datos oficiales.
9. **[Experimento: ¿pasar con lagunas o repetir?](pasar_o_repetir.md)** Primera regla legal simulada, ya con
   problemas nuevos en el examen.

## Qué se ha aprendido

- **Los indicadores que decide el propio sistema no miden aprendizaje.** La repetición bajó del 33 % al
  22 % entre 2012 y 2025, mientras Matemáticas pasaba de 484 a 457 puntos en PISA.
- **Dos modelos que aciertan los mismos datos pueden recomendar lo contrario.** Pasó en el prototipo con el
  hambre: hacen falta también efectos medidos en experimentos.
- **España ya parte por detrás a los 9–10 años.** Después avanza a un ritmo parecido al de otros países.
- **Una reforma mueve poco:** los efectos encontrados son de 0,1 a 0,15 desviaciones típicas.
- **Cambiar quién repite mueve muy poco la media** en la simulación: 1 o 2 puntos PISA. Los afectados saben menos
  de lo básico y más de lo avanzado.
- **La misma ley da resultados distintos** según la comunidad y el tipo de centro.

## Correcciones

Errores propios ya corregidos, para no repetirlos:

- El trayecto a clase y el peso del nivel socioeconómico se dieron primero con cifras equivocadas.
- Que quienes «nunca» están cansados rindan peor no es concluyente.
- El primer prototipo examina con ejercicios ya practicados. El experimento de pasar o repetir ya usa problemas nuevos.
- PISA 2025 sí refleja una parte de la LOMLOE: sus reglas para pasar de curso, que se aplicaron desde 2021-22.

## Plan hasta la entrega

El trabajo se entrega **antes del 5 de enero de 2027**. Propuesta, pendiente de confirmar:

| Días | Qué |
|---|---|
| 28–29 de diciembre | Cerrar la pregunta y el índice. Revisar los requisitos de la asignatura |
| 30–31 de diciembre | Añadir al experimento el hogar, la motivación y el cansancio, y compararlo con PISA |
| 1–2 de enero | Escribir. Leer los originales de las cifras con asterisco que se vayan a citar |
| 3 de enero | Congelar el código y la predicción de PIRLS 2026 |
| 4 de enero | Revisar y entregar |

**Entra en el trabajo:** la regla de pasar de curso como caso de estudio, su validación con datos ya publicados y
la predicción de PIRLS 2026 por escrito.

**Se deja para la ponencia:** el modelo de lectura completo, más reglas de la ley y la comprobación con PIRLS
2026, si ya se ha publicado.

## Qué falta

1. Confirmar el alcance y los requisitos: extensión, formato y normas sobre el uso de IA.
2. Decidir cuánto tiempo después se mide lo que se conserva.
3. Diseñar la versión de **lectura**: qué practica cada agente y qué es un texto «nuevo».
4. Buscar datos sobre cuánto cambia de verdad la forma de dar clase cuando cambia la ley.

## Fechas

| Fecha | Qué |
|---|---|
| Antes del 5 de enero de 2027 | Entrega del trabajo |
| Más tarde, sin fecha | Ponencia |
| Diciembre de 2027 | Publicación prevista de [PIRLS 2026](https://www.educacionfpydeportes.gob.es/inee/evaluaciones-internacionales/pirls/pirls-2026.html) |
