# Qué evalúa este estudio

**Borrador a debate.** El objetivo está decidido; la forma exacta de medirlo, todavía no.

## Decidido

El estudio trata del **aprendizaje**. No busca qué sistema es mejor o peor, sino con cuál se aprende
a mayor ritmo. Otros fines de la educación quedan fuera de la medida, no de la importancia.

Aprender significa **saber aplicar lo aprendido a problemas nuevos**, no solo dominar los contenidos
del curso.

Se miden problemas **cercanos** (del mismo tipo, con otro contexto) e **intermedios** (combinan varios
temas). Los lejanos quedan fuera: sería difícil atribuirlos a una ley.

La primera materia es la **lectura**, para poder predecir [PIRLS 2026](ley.md) antes de que se publique.

## Propuesta de medida

> **Aprendizaje aplicado y retenido por curso:** cuánto mejora un alumno en un curso al resolver
> problemas que no ha visto, medido meses después y comparado con alumnos que partían del mismo nivel.

Tres cifras, sin mezclarlas:

| Idea | Cifra |
|---|---|
| Aprender **más** | Ganancia media por curso, en desviaciones típicas (DT) |
| Aprender **más rápido** | Ganancia por hora de clase |
| Aprender **más gente** | Porcentaje que alcanza el nivel mínimo, y ganancia según el nivel de partida |

**Quien abandona o queda excluido también cuenta.** Si no, un sistema mejoraría su media expulsando
a quienes van peor.

La pregunta científica queda así: *¿cuánto cambia el aprendizaje aplicado y retenido por curso con la ley X
frente a la ley Y, para quién y con qué margen de error?* «No se distingue» es una respuesta válida.

## Qué implica medir la aplicación

**1. El examen tiene que llevar problemas nuevos.** En las redes ocurre lo mismo que en IA: acertar
los ejemplos de entrenamiento es memorizar; acertar ejemplos nuevos es generalizar. Con la misma
cantidad de práctica ([`problemas_nuevos.py`](../prototipo/problemas_nuevos.py), modelo de juguete,
error estándar de 1 o menos):

| Forma de practicar | Aciertos en problemas ya practicados | Aciertos en problemas nuevos |
|---|---|---|
| Pocos problemas, con repaso | **89 %** | 68 % |
| Problemas variados, con repaso | 72 % | **72 %** |

Quien examine con los ejercicios de clase elegirá el método que peor enseña a aplicar. El
[primer prototipo](prototipo.md) examinaba así: hay que cambiarlo.

**2. Los contenidos no desaparecen: pasan a ser un paso intermedio.** En TIMSS 2019, la nota en
«conocer» y en «razonar» van casi a la par entre 62 países (correlación de 0,98). No prueba que lo
uno cause lo otro, y en parte van juntas porque salen del mismo examen, pero ningún país razona muy
bien sabiendo poco.

**3. En España no hay un problema especial de aplicación en Primaria.** TIMSS 2023, Matemáticas:
conocer 500, aplicar 497, razonar 500 (error estándar de 2 a 3). La diferencia no es concluyente.

**4. Variar no siempre ayuda.** [Un estudio de 2019 con personas adultas](https://link.springer.com/article/10.1007/s10648-019-09462-8)\*
encontró que la variedad favorece a quien ya sabe y perjudica a quien empieza. Los agentes deberían
poder reproducirlo.

**Instrumentos:** PISA a los 15 años y, en 4.º de Primaria, la parte de razonamiento de TIMSS, que
incluye situaciones poco familiares. Los contenidos (parte de «conocer») se miden aparte, como control.

**¿Favorece a la LOMLOE?** Menos de lo que parece: la LOMCE ya definía las competencias como «aplicar de
forma integrada los contenidos» para resolver «problemas complejos» ([artículo 6](ley.md)). Aun así,
conviene fijar la medida antes de ver resultados.

## Por qué medir lo que se conserva

Con las redes del [prototipo](prototipo.md), el mismo alumnado practica de cuatro maneras
([`velocidad.py`](../prototipo/velocidad.py)). Acierto medio; el error estándar no pasa de 1,4:

| Forma de practicar | Al acabar el tema | A final de curso |
|---|---|---|
| Todo del tema actual | 96 % | 79 % |
| El doble de velocidad | **98 %** | 78 % |
| El doble de práctica | **98 %** | 79 % |
| La misma práctica, mitad de repaso | 93 % | **86 %** |

El orden se invierte según cuándo se examine. Es un modelo de juguete, pero un experimento real va en
la misma dirección: en 54 clases de Matemáticas, mezclar los problemas en vez de agruparlos por
temas dio un [61 % frente a un 38 %](https://ies.ed.gov/use-work/awards/efficacy-study-interleaved-mathematics-practice)\*
de aciertos al menos un mes después.

## Por qué no basta con PISA

PISA es una foto a los 15 años: suma todo lo aprendido desde que se nace. El ritmo exige dos
medidas. Lo más parecido con datos públicos es seguir a una generación
([`progreso_generaciones.py`](../analisis/progreso_generaciones.py)):

| Generación | Puesto en 4.º de Primaria | Puesto a los 15 | Avance de España frente a lo esperable |
|---|---|---|---|
| 2006, lectura | 20 de 23 | 16 de 23 | −2 puntos |
| 2009, matemáticas | 23 de 26 | 24 de 26 | 0 puntos |

«Lo esperable» es lo que avanzan de media los países que parten del mismo nivel. Entre países, la
diferencia típica es de 14 puntos, así que **España avanza a un ritmo normal, pero ya parte por
detrás a los 9–10 años**.

Si en la segunda generación se usa solo la parte de razonamiento de TIMSS, España parte del puesto
24 de 26 y avanza 4 puntos más de lo esperable: la conclusión no cambia.

Límites: son muestras distintas de la misma generación, con pruebas distintas; TIMSS y PIRLS eligen
por curso y PISA por edad; y la migración y las exclusiones cambian entre una y otra.

## ¿La velocidad es del alumno o de las condiciones?

- [Koedinger et al. (2023)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10068755/): en 27 conjuntos de
  datos, el alumnado parte de niveles muy distintos (55 % frente a 75 % de aciertos), pero mejora casi
  al mismo ritmo, unos 2,5 puntos por práctica.
- [Lee et al. (2026)](https://arxiv.org/abs/2605.01690) repiten el análisis y avisan de que esa
  igualdad depende de qué prácticas se incluyan. Las diferencias de partida sí se mantienen.

**Propuesta para los agentes:** velocidad parecida para todos, y diferencias en el punto de partida
y en las oportunidades de practicar. Después, probar qué cambia si la velocidad también varía.

## Por decidir

- ¿Cuánto tiempo después se mide lo que se conserva?

\* Visto solo en el resumen de un buscador.
