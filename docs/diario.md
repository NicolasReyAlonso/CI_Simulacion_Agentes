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
| **Centrar el trabajo en una norma: pasar de curso con suspensos** | Hay una semana, y es la única con texto legal, datos y simulación |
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
9. **[Experimento: ¿pasar con lagunas o repetir?](pasar_o_repetir.md)** Primera regla legal simulada, con hogar,
   centro, cansancio y motivación, y comparada con PISA.
10. **[Índice del trabajo](trabajo.md).**
11. **[Los agentes](agentes.md).** Alumnos y docentes planifican, reaccionan, aprenden y se relacionan. La asignatura valora
    eso, no el código.
12. **[Borrador del apartado 4, «Los agentes»](trabajo/4_agentes.md).** Primer apartado escrito. Pendiente de revisión.
13. **[Borrador del apartado 3, «La norma»](trabajo/3_norma.md).** Con las tres versiones de la regla y una figura.
14. **Trabajo completo en borrador**, en [Word](trabajo/trabajo.docx) y [PDF](trabajo/trabajo.pdf), con la [lista de lo que hay que revisar](trabajo/REVISION.md).
15. **[Pronóstico de PIRLS 2026](trabajo/8_conclusiones.md):** 521 puntos, entre 501 y 541. Es estadístico; no sale de los agentes.

## Qué se ha aprendido

- **Los indicadores que decide el propio sistema no miden aprendizaje.** La repetición bajó del 33 % al
  22 % entre 2012 y 2025, mientras Matemáticas pasaba de 484 a 457 puntos en PISA.
- **Dos modelos que aciertan los mismos datos pueden recomendar lo contrario.** Pasó en el prototipo con el
  hambre: hacen falta también efectos medidos en experimentos.
- **España ya parte por detrás a los 9–10 años.** Después avanza a un ritmo parecido al de otros países.
- **Una reforma mueve poco:** los efectos encontrados son de 0,1 a 0,15 desviaciones típicas.
- **Cambiar quién repite mueve poco la media** en la simulación: de 1 a 4 puntos PISA. Los afectados dominan menos lo de
  cursos bajos y más lo de cursos altos.
- **Si los agentes deciden solos, que repetir sea más raro apenas cambia lo que estudian.** El modelo no reproduce el
  efecto que se midió en Brasil.
- **La iniciativa hace más creíbles las decisiones, pero no acerca el modelo a PISA en todo.**
- **El docente con iniciativa ayuda a quien peor empieza** (unos 3 puntos PISA) sin perjudicar de forma apreciable al resto.
- **Con la LOMLOE, lo que era la excepción pasa a ser la regla.** Las condiciones para pasar con tres suspensos ya existían.
- **La repetición bajó más o menos lo que marcaba la tendencia.** Lo que rompe la tendencia es pasar con suspensos.
- **Las dos leyes exigen refuerzo a quien pasa con suspensos.** Con la norma nueva hay más alumnos para las mismas plazas.
- **Los centros no deciden de forma muy distinta quién repite:** del centro depende un 6,6 % en 2018 y un 3,0 % en 2025.
- **A igual nota en PISA, repite más quien tiene menos recursos en casa:** 11 puntos más en 2018 y 6 en 2025.
- **La misma ley da resultados distintos** según la comunidad y el tipo de centro.

## Correcciones

Errores propios ya corregidos, para no repetirlos:

- El trayecto a clase y el peso del nivel socioeconómico se dieron primero con cifras equivocadas.
- Que quienes «nunca» están cansados rindan peor no es concluyente.
- El primer prototipo examina con ejercicios ya practicados. El experimento de pasar o repetir ya usa problemas nuevos.
- La norma de pasar de curso afecta como mucho al 7,5 % del alumnado, no al 10 % que se dijo primero.
- El modelo no acierta del todo quién repite según los recursos de su casa en 2025: en la última versión fallan tres
  de los cuatro grupos.
- PISA 2025 sí refleja una parte de la LOMLOE: sus reglas para pasar de curso, que se aplicaron desde 2021-22.

## Plan hasta la entrega

El trabajo se entrega **antes del 5 de enero de 2027**. El alcance está confirmado:

| Días | Qué |
|---|---|
| 28–29 de diciembre | Pregunta e índice: **hecho**. Falta revisar los requisitos de la asignatura |
| 30–31 de diciembre | Hogar, motivación, cansancio y comparación con PISA: **hecho**, y también el pronóstico de PIRLS 2026 |
| 1–2 de enero | Escribir: **todo en borrador**. Leer los originales de las cifras con asterisco que se vayan a citar |
| 3 de enero | Revisar con la [lista](trabajo/REVISION.md) y congelar el código |
| 4 de enero | Revisar y entregar |

**Entra en el trabajo:** la regla de pasar de curso como caso de estudio, su validación con datos ya publicados y
la predicción de PIRLS 2026 por escrito.

**Se deja para la ponencia:** el modelo de lectura completo, más reglas de la ley y la comprobación con PIRLS
2026, si ya se ha publicado.

## Qué falta

1. Conocer los requisitos: extensión, formato y plantilla. La guía de 2022/23 no los da. La IA se puede usar si se
   menciona.
2. Decidir cuánto tiempo después se mide lo que se conserva.
3. Diseñar la versión de **lectura**: qué practica cada agente y qué es un texto «nuevo».
4. Buscar datos sobre cuánto cambia de verdad la forma de dar clase cuando cambia la ley.

## Fechas

| Fecha | Qué |
|---|---|
| Antes del 5 de enero de 2027 | Entrega del trabajo |
| Más tarde, sin fecha | Ponencia |
| Diciembre de 2027 | Publicación prevista de [PIRLS 2026](https://www.educacionfpydeportes.gob.es/inee/evaluaciones-internacionales/pirls/pirls-2026.html) |
