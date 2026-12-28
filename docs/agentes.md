# Los agentes: conceptos y temario

El apartado del trabajo está en **[4. Los agentes (borrador)](trabajo/4_agentes.md)**. Esta página es una guía rápida.

## En corto

- **Alumno:** en cada evaluación mira sus notas, imagina once planes de estudio, prevé el resultado y se compromete con uno. El
  cansancio y la frustración pueden recortarlo.
- **Docente:** decide a quién dar refuerzo, con cinco plazas por clase, y aprende si le funciona. A final de curso vota quién repite.
- **La ley** cambia cuántos repiten. Lo demás sale de lo que deciden unos y otros.

```bash
python prototipo/pasar_o_repetir.py              # resultados y comparación con PISA
python prototipo/pasar_o_repetir.py --diario     # qué piensan y deciden un alumno y un docente
python prototipo/pasar_o_repetir.py --refuerzo   # a quién atiende el docente según lo que le importa
```

## Qué partes del temario cubre

Según la [guía docente de 2022/23](https://www2.ulpgc.es/aplicaciones/proyectosdocentes/pdf.php?id_proyecto=66551&NUEVA=1), la última que
se encontró en abierto.

| Bloque | Tema | ¿Está en el modelo? |
|---|---|---|
| 2 | Agentes reactivos | Sí: cansancio y frustración |
| 2 | Redes neuronales | Sí: una por alumno |
| 2 | Agentes que deciden y planifican | Sí: alumnos y docentes |
| 2 | Agentes que se adaptan: aprendizaje | Sí: la materia, si estudiar cunde y si el refuerzo funciona |
| 2 | Agentes con estados | En parte: guardan creencias y motivación, pero no hay una máquina de estados |
| 3 | Conocimiento incierto | Sí: probabilidad de suspender y de repetir |
| 3 | Razonamiento práctico | Sí: creencias, objetivos y compromiso con un plan |
| 3 | Arquitecturas híbridas | Sí |
| 4 | Interacción y trabajo colaborativo | Sí, sencillo: ayuda entre compañeros |
| 4 | Comunicación | Sí, sencilla: pedir ayuda o refuerzo, y responder |
| 4 | Alcanzar acuerdos | Sí, sencillo: votación de la junta |
| 2 y 3 | Evolución, razonamiento deductivo | No |
