<!-- Borrador. Lo que va entre estas marcas son notas para ti y no aparece en el Word ni en el PDF. -->

# 2. Estado del arte

## 2.1. Agentes inteligentes

Wooldridge y Jennings (1995) proponen cuatro propiedades para hablar de agente en sentido amplio: **autonomía**, **capacidad social**, **reactividad** y **proactividad**. La última es la que distingue a un agente que
solo responde a su entorno de otro que toma la iniciativa para alcanzar sus objetivos. Los autores hablan también de un sentido más fuerte, en el que el
agente se describe con conceptos propios de las personas, como el conocimiento, las creencias o las intenciones. Los agentes del apartado 4 cumplen las cuatro propiedades y usan además creencias e intenciones.

Para decidir, los agentes pueden seguir arquitecturas muy distintas. Balke y Gilbert (2014) comparan catorce, desde reglas sencillas hasta modelos cognitivos. Entre ellas están las dos que se usan aquí como referencia: BDI, que
representa creencias, deseos e intenciones, y PECS, que añade el estado físico y el emocional.

## 2.2. Simulación con agentes en educación

**Modelos clásicos.** Salgado, Marchione y Gilbert (2014) simulan el rendimiento en Matemáticas de 558 alumnos de 22 colegios de Londres. Los alumnos forman grupos y el docente reparte su atención
según la nota media de cada grupo. Su modelo se equivoca más que el estadístico (3,04 puntos sobre 40, frente a 1,88), pero propone un mecanismo. Es el antecedente más cercano en la forma de
representar la atención limitada del docente.

**Agentes y reglas académicas.** Paz (2025) simula con agentes las normas de un plan de estudios de ingeniería, con datos de 1.343 estudiantes. Compara un sistema en el que se pueden acumular exámenes pendientes con otro que obliga a
superar cada asignatura en su momento. El segundo elimina las pendientes, pero aumenta el abandono, y un refuerzo con plazas limitadas reduce parte de ese efecto. Es lo más próximo a este trabajo: también estudia
qué pasa cuando se permite o no avanzar con materias pendientes. Se diferencia en que trata de la universidad y se centra en el abandono, no en el aprendizaje.

**Agentes con modelos de lenguaje.** AgentSchool (Ye et al., 2026) simula alumnos y docentes con grandes modelos de lenguaje (LLM) y deja el estudio de políticas educativas como extensión futura. Estos modelos tienen dos problemas para un trabajo como este:

- **Validación.** Larooij y Törnberg (2025) revisan 35 simulaciones sociales con LLM y encuentran que muchas se validan solo porque parecen creíbles.
- **Parecido con alumnos reales.** Srivatsa et al. (2025) prueban once LLM como alumnos simulados, y ninguno imita bien al alumno medio en todos los cursos y materias.

Además, un LLM puede haber visto ya los resultados de PISA. Por estos motivos, y por el coste de simular cientos de alumnos durante varios cursos, aquí se usan agentes sin LLM.

**Redes neuronales como modelo de aprendizaje.** Saxe et al. (2018) muestran que redes sencillas reproducen etapas del desarrollo del conocimiento humano. Esa idea justifica que cada alumno simulado tenga una red pequeña, aunque
una red de 24 neuronas no es un modelo del cerebro.

En la búsqueda realizada, que no es una revisión sistemática, no se ha encontrado ningún modelo de agentes que simule la norma de promoción de la ESO y se compare con PISA.

## 2.3. Qué se sabe de repetir curso

| Trabajo | Contexto | Resultado |
|---|---|---|
| Goos et al. (2021) | Revisión de 84 estudios | El efecto medio de repetir es nulo, con diferencias según el país y la forma de medir |
| Koppensteiner (2014) | Primaria, Brasil | Pasar de curso automáticamente baja Matemáticas en torno a 0,07 DT. Lo atribuye a un menor esfuerzo |
| Battistin y Schizzerotto (2019) | Secundaria superior, Italia | Endurecer el paso de curso apenas mejora la vía académica y perjudica a la técnica y la profesional |
| León y Martínez-Abad (2025) | España, PISA | Quien ha repetido rinde menos que alumnos parecidos que no lo han hecho |

*DT: desviación típica.*

Hay que distinguir dos efectos. Uno es el de **repetir**, sobre quien repite. El otro es el de **poder repetir**, sobre todos los demás, que quizá estudien más para evitarlo. El primero se ha estudiado mucho. Sobre el segundo,
los casos de Brasil e Italia apuntan en direcciones distintas. Un modelo de agentes permite representar los dos por separado.
