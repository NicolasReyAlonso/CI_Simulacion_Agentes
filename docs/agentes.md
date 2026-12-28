# Los agentes: qué conceptos se aplican y dónde

El trabajo es para Computación Inteligente, y lo que se valora es **aplicar los conceptos de agente**. Esta página dice
dónde está cada uno en el modelo y si sirve de algo.

## Las cuatro propiedades

Son las de [Wooldridge y Jennings (1995)](https://doi.org/10.1017/S0269888900008122)\*.

| Propiedad | Qué significa | Cómo aparece en el alumno simulado |
|---|---|---|
| **Autonomía** | Decide sin que nadie le dirija | Nadie le dice cuánto estudiar. Dos alumnos con las mismas notas pueden elegir distinto |
| **Reactividad** | Responde a lo que pasa a su alrededor | Un día de cansancio atiende peor y deja a medias lo previsto. Fallar más que los demás le desanima |
| **Proactividad** | Tiene objetivos y toma la iniciativa | Imagina varios planes de estudio, prevé el resultado de cada uno y elige |
| **Capacidad social** | Se relaciona con otros agentes | Pide ayuda a un compañero de su centro. El profesorado vota en junta quién repite |

Además, **aprende** de dos maneras: su red neuronal aprende la materia, y él aprende de su experiencia si estudiar le cunde.

## Cómo decide: creencias, objetivos y compromiso

En cada evaluación, cuatro veces por curso, el alumno repite este ciclo. Es una versión sencilla de la arquitectura BDI (creencias,
deseos e intenciones).

1. **Percibe** sus notas. No ve lo que sabe de verdad, que es distinto.
2. **Actualiza lo que cree:** a qué distancia está del aprobado, cuánto le cunde estudiar y cuánto riesgo hay de repetir
   si suspende tres. Esto último lo saca de lo que ve en el instituto: **por aquí entra la ley**.
3. **Imagina 12 planes:** de 0 a 4,5 horas al día, repartidas por igual o centradas en las tres materias más dudosas.
4. **Elige** el que más le compensa: quiere aprobar, no repetir, aprender y también descansar.
5. **Se compromete** con el plan hasta la siguiente evaluación.

Es una **arquitectura híbrida**: la capa que planifica propone, y la reactiva puede recortar el plan cada día.

## Entorno

| Rasgo | Tipo | Por qué |
|---|---|---|
| Lo que se ve | Parcialmente observable | El alumno ve notas, no lo que sabe |
| Resultado de actuar | Incierto | Estudiar ayuda, pero no garantiza el aprobado |
| En el tiempo | Secuencial | Una laguna de 1.º frena en 2.º |
| Agentes | Varios | Compañeros que ayudan y docentes que votan |

## Un ejemplo: el alumno 186

Con la norma anterior (`python prototipo/pasar_o_repetir.py --alumno`):

| Momento | Ve | Cree que estudiar le cunde | Decide |
|---|---|---|---|
| 1.º, final | 0 suspensos | 0,38 | 0,8 h al día: va sobrado |
| 2.º, primera evaluación | 9 suspensos | 0,38 | 2,2 h centradas en tres materias, con ayuda |
| 2.º, segunda | 8 suspensos | 0,39 | Sube a 3 h |
| 2.º, final | 8 suspensos | 0,11 | Deja de apostar por tres materias y reparte. Repite |
| 2.º otra vez, primera | 1 suspenso | 0,11 | 3 h centradas en tres materias, con ayuda |

Nadie programó esa historia: sale de sus notas, sus creencias y sus objetivos. Está elegida por ser ilustrativa: no es un
alumno medio.

## ¿Sirve de algo la iniciativa?

Se comparan los mismos alumnos con y sin iniciativa. Sin ella hacen deberes por costumbre.

| | Solo reactivos | Con iniciativa y cooperación | Dato real |
|---|---|---|---|
| Deberes de quien aprueba todo | 1,5 h | 1,2 h | — |
| Deberes de quien suspende de 1 a 3 | 1,4 h | 1,7 h | — |
| Deberes de quien repite frente al resto | −0,25 h | −0,38 h | −0,29 h (0,05) |
| Nota de quien estudia más de 3 h frente a la zona media | +0,14 DT | +0,21 DT | **−0,11 DT (0,04)** |
| Nota de quien estudia menos de 0,5 h | −0,10 DT | −0,34 DT | **+0,03 DT (0,04)** |
| Efecto de la norma en la media | −0,014 DT | −0,015 DT | — |

Datos de PISA 2025; las cifras del modelo son con la norma posterior. La fila de suspensos es la última evaluación.

- **A favor:** las decisiones tienen sentido. Quien va justo estudia más que quien va sobrado, y nadie se lo ha impuesto.
- **En contra:** no se parece más a PISA que el modelo sin iniciativa. En PISA, quien más horas dedica no saca mejor nota;
  en el modelo sí. Puede que en la realidad quien va mal tarde más en hacer lo mismo, y el modelo no lo recoge.
- **Lo importante:** la conclusión sobre la norma no depende de la iniciativa.

## Qué partes del temario cubre

Según la [guía docente de 2022/23](https://www2.ulpgc.es/aplicaciones/proyectosdocentes/pdf.php?id_proyecto=66551&NUEVA=1), la última que se encontró en abierto.

| Bloque | Tema | ¿Está en el modelo? |
|---|---|---|
| 2 | Agentes reactivos | Sí: cansancio y frustración |
| 2 | Redes neuronales | Sí: una por alumno |
| 2 | Agentes que deciden y planifican | Sí: 12 planes en cada evaluación |
| 2 | Agentes que se adaptan: aprendizaje | Sí: la materia, y si estudiar cunde |
| 2 | Agentes con estados | En parte: guardan creencias y motivación, pero no hay una máquina de estados |
| 3 | Conocimiento incierto | Sí: probabilidad de suspender y de repetir |
| 3 | Razonamiento práctico | Sí: creencias, objetivos y compromiso con un plan |
| 3 | Arquitecturas híbridas | Sí |
| 4 | Interacción y trabajo colaborativo | Sí, sencillo: ayuda entre compañeros |
| 4 | Comunicación | En parte: solo pedir ayuda y responder |
| 4 | Alcanzar acuerdos | Sí, sencillo: votación de la junta |
| 2 y 3 | Evolución, razonamiento deductivo | No |

## Qué no hace

- El profesorado solo vota. No adapta sus clases ni planifica refuerzos.
- La familia influye, pero no decide: no es un agente.
- La ayuda entre compañeros no tiene coste para quien ayuda.

\* Visto solo en el resumen de un buscador. Para agentes BDI en simulación social, la referencia es
[Adam y Gaudou (2016)](https://doi.org/10.1017/S0269888916000096)\*, que también avisa de que son complejos y no siempre
están justificados.
