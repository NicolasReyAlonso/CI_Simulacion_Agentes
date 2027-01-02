# Qué hay que revisar antes de entregar

El trabajo está en [Word](trabajo.docx) y en [PDF](trabajo.pdf). Lo resaltado en amarillo está sin rellenar.

## 1. Imprescindible

- [ ] **Nombre y apellidos** en la portada.
- [ ] **Requisitos en el Campus Virtual:** extensión, formato, plantilla y forma de entrega. Ahora son 23 páginas.
- [ ] **Anexo A, uso de IA:** que cuente lo que ha pasado de verdad. La frase de que lo has revisado, solo si es cierta.
- [ ] **Leerlo entero una vez** y marcar lo que no sabrías explicar en clase.

## 2. Lo que más cuenta para la nota: el apartado 4

- [ ] **4.3, alumno:** saber explicar los cinco pasos, de percibir las notas a comprometerse con un plan.
- [ ] **4.4, docente:** saber explicar los tres objetivos que pesa al decidir a quién da refuerzo.
- [ ] **4.7, propiedades:** saber dar un ejemplo de autonomía, reactividad, proactividad y capacidad social.
- [ ] **4.2, tipos de entorno:** añadir la cita de Russell y Norvig, con el capítulo de tu edición.
- [ ] **Estilo:** que suene a ti. No se ha cambiado nada de este apartado desde que dijiste que lo revisarías.

## 3. Decisiones que son tuyas

- [ ] **Título.** «¿Pasar de curso con suspensos cambia lo que se aprende?»
- [ ] **Apartado 6:** se dice sin rodeos que el modelo acierta 3 de 10 comprobaciones. Conviene mantenerlo.
- [ ] **Apartado 7.1:** la frase «la norma, por sí sola, difícilmente explica la caída en PISA». Comprueba que la defenderías.
- [ ] **Apartado 8.1:** el pronóstico de PIRLS 2026 (521 puntos, entre 501 y 541). No sale de los agentes, y el texto lo dice.

## 4. Fuentes que hay que abrir

Solo se han visto en resúmenes de un buscador. Si no puedes leer una, quita la cita y la frase que se apoya en ella.

| Fuente | Dónde se cita | Qué comprobar |
|---|---|---|
| [Wooldridge y Jennings (1995)](https://www.cs.ox.ac.uk/people/michael.wooldridge/pubs/ker95/ker95-html.html) | 2.1 | Las cuatro propiedades |
| [Koppensteiner (2014)](https://www.le.ac.uk/economics/research/RePEc/lec/leecon/dp11-52a.pdf) | 2.3, 4.10, 5.2, 6.3 | El efecto de 0,067 DT en Matemáticas. **Es el más importante** |
| [León y Martínez-Abad (2025)](https://accedacris.ulpgc.es/handle/10553/136834) | 2.3 | Que quien repite rinde menos que alumnos parecidos. Está en el repositorio de la ULPGC |
| [Paz (2025)](https://arxiv.org/abs/2511.17182) | 2.2 | Que la promoción directa aumenta el abandono |
| [Goos et al. (2021)](https://repositorio.ispa.pt/entities/publication/31d22d9c-bbb4-4f28-b784-b372eab12179) | 2.3 | El efecto medio nulo en 84 estudios |
| [Battistin y Schizzerotto (2019)](https://qmro.qmul.ac.uk/xmlui/handle/123456789/40944) | 2.3 | El resultado distinto por vías |
| [Neal y Schanzenbach (2010)](https://www.nber.org/papers/w13293) | 4.9 | Que mejoran quienes están cerca del corte |

Del resto se ha consultado el original, aunque no siempre entero.

## 5. Últimos pasos

- [ ] Abrir el Word y comprobar el índice, las tablas y las fórmulas.
- [ ] Decidir si el código pasa a la rama principal. El enlace del anexo B lleva a la rama de trabajo.
- [ ] Exportar a PDF desde Word si cambias algo allí.

## Si cambias el texto

Lo más sencillo es editar el Word. Si cambias los archivos `.md`, hay que volver a montarlo con
`python docs/trabajo/montar.py`, que **sobrescribe el Word y el PDF**. Elige una de las dos formas.
