<!-- Borrador. Lo que va entre estas marcas son notas para ti y hay que borrarlas antes de entregar. -->

# 4. Los agentes

## 4.1. Por qué un modelo basado en agentes

Una ley educativa no enseña. Cambia las reglas con las que otros deciden: cuánto estudia un alumno, a quién ayuda un docente o
quién repite curso. Su efecto sobre el aprendizaje depende, por tanto, de cómo respondan personas distintas entre sí, que además se
influyen unas a otras. Un modelo que trabaje solo con medias no puede representar esa cadena. Un sistema multiagente sí: la norma se
introduce como una regla del entorno y su efecto se observa como resultado de las decisiones de los agentes.

Balke y Gilbert (2014) revisan catorce arquitecturas de decisión para simulación social y advierten de que un agente debe tener
las propiedades relevantes para el problema, *ni más ni menos*. De esa revisión se toman dos referencias:

- **BDI** (creencias, deseos e intenciones), para la parte que delibera. Una intención es el compromiso con un curso de acción para
  alcanzar un objetivo.
- **PECS** (estado físico, emocional, cognitivo y social), que se propuso porque BDI se centra demasiado en agentes racionales. En este
  trabajo, el estado físico es el cansancio; el emocional, la motivación y la frustración; el cognitivo, lo que se sabe y lo que se cree;
  y el social, la relación con compañeros y docentes.

El resultado es una **arquitectura híbrida**, en la que una capa deliberativa propone y una capa reactiva puede modificar lo
propuesto. La descripción sigue, de forma resumida, los elementos del protocolo ODD para modelos basados en agentes (Grimm et al., 2020).

## 4.2. Entidades y entorno

| Entidad | Cantidad | Qué la define |
|---|---|---|
| Alumno | 800 | Red neuronal propia, hogar, motivación, cansancio, creencias y plan de estudio |
| Docente | 320 (uno por materia y centro) | Preocupación por quien va peor, creencia sobre su refuerzo, criterio elegido |
| Centro | 32, con 25 alumnos cada uno | Agrupa a alumnos y docentes |
| Norma | 1 | Cuántos alumnos repiten |

Las cantidades son por simulación, y cada caso se repite 10 veces con alumnos distintos. Cada curso tiene 100 días lectivos simulados y cuatro evaluaciones. Se simula Primaria, como punto de partida común, y cuatro años de ESO. El
estudio termina con un examen de **problemas nuevos**, que el alumno no ha visto antes.

Según la clasificación habitual de entornos, este es:

| Rasgo | Clase | Motivo |
|---|---|---|
| Observabilidad | Parcial | El alumno y el docente ven notas, no conocimiento |
| Resultado de las acciones | Estocástico | Estudiar ayuda, pero no garantiza el aprobado |
| Relación temporal | Secuencial | Una laguna de 1.º dificulta aprender en 2.º |
| Número de agentes | Multiagente | La atención del docente es limitada: lo que recibe un alumno lo pierden otros |

<!-- «Clasificación habitual»: es la de Russell y Norvig, que está en la bibliografía de la asignatura. Búscala en tu edición, compruébala
y añade la cita con el capítulo. -->

## 4.3. El alumno

```mermaid
flowchart LR
  N[Notas y lo que ve<br/>en el instituto] --> C[Creencias:<br/>margen, si estudiar cunde,<br/>riesgo de repetir]
  C --> D[Deliberación:<br/>imagina planes y prevé<br/>el resultado]
  O[Objetivos:<br/>aprobar, no repetir,<br/>aprender, descansar] --> D
  D --> I[Intención:<br/>plan hasta la<br/>próxima evaluación]
  I --> R[Capa reactiva:<br/>cansancio y frustración]
  R --> A[Práctica en clase<br/>y en casa]
  A --> W[Red neuronal:<br/>aprende y olvida]
  W --> N
```

### Aprender: una red neuronal por alumno

Cada alumno tiene una red con 64 entradas, una capa oculta de 24 neuronas y una salida. Un ejercicio es un vector $x$, y la probabilidad
de resolverlo bien se obtiene de

$$p = \sigma\left(v \cdot \tanh(W x)\right)$$

Cada ejercicio aprovechado es un paso de descenso por gradiente. El olvido no se programa: aparece porque lo nuevo modifica los
mismos pesos que lo anterior. La diferencia entre **memorizar y generalizar** se mide como en aprendizaje automático, examinando con
ejemplos que no se han usado para entrenar.

No todo ejercicio se aprovecha. La probabilidad depende del alumno y de la materia, de la motivación, del cansancio de ese día, de la
atención del docente y de las lagunas: sin dominar la unidad correspondiente del curso anterior, se aprovecha hasta un 80 % menos.

### Reaccionar: cansancio y frustración

La capa reactiva responde sin deliberar. Un día de cansancio, el alumno atiende un 15 % peor y hace la mitad de lo previsto en casa.
Si falla más que sus compañeros, su motivación baja un poco, y esa caída se va pasando con el tiempo.

### Tomar la iniciativa: creencias, objetivos y compromiso

En cada evaluación, el alumno:

1. **Percibe** sus notas, que no dependen solo de lo que sabe: también cuentan el trabajo hecho, el hogar y otros factores.
2. **Actualiza sus creencias:** su margen $m_j$ sobre el aprobado en cada materia, cuánto le cunde estudiar ($\kappa$) y el riesgo de repetir si
   suspende tres o más ($\rho$).
3. **Imagina once planes:** no estudiar en casa, o elegir entre cinco intensidades (de 45 minutos a 4,5 horas al día), con el tiempo repartido
   por igual o centrado en las tres materias más dudosas.
4. **Prevé** la probabilidad de suspender cada materia con cada plan $x$ y elige el de mayor valor:

$$P_j(x) = \Phi\left(-\frac{m_j + \kappa x_j}{0{,}5}\right)$$

$$V(x) = -\sum_j P_j(x) \;-\; R\,\rho\,P(\text{tres o más suspensos}) \;+\; 0{,}05\,e^{\mu/2}\,T \;-\; 0{,}035\,T^2 + \varepsilon$$

donde $x_j$ son los ejercicios diarios dedicados a la materia $j$; $T$, su suma; $\mu$, la motivación; $R$, cuánto pesa repetir en comparación
con suspender una materia, y $\varepsilon$, un pequeño azar que evita suponer una racionalidad perfecta.

5. **Se compromete** con ese plan hasta la siguiente evaluación.

La creencia $\kappa$ se aprende de la experiencia: el alumno compara cuánto ha mejorado en las materias que más ha trabajado con
cuánto ha mejorado en las demás. Puede equivocarse, y puede acabar pensando que estudiar no le sirve.

## 4.4. El docente

El docente también tiene objetivos, creencias e iniciativa. En cada evaluación decide **a quién dar refuerzo**, con cinco plazas por
clase. Considera cinco opciones: a nadie, a quien está a punto de aprobar, a quien va peor, a quien lo pide o a quien arrastra la materia
del curso anterior. Para cada una prevé el resultado y elige la de mayor valor:

$$V(g) = \sum_i \Phi\left(\frac{m_i + \kappa_d (g_i - \bar{g})}{0{,}5}\right) \;+\; c \sum_i g_i \min(\max(-m_i, 0), 2) \;+\; 0{,}2 \sum_i g_i\,a_i + \varepsilon$$

- El primer término son los **aprobados que espera**. $g_i$ vale 1 si el alumno $i$ recibe refuerzo, y $\bar{g}$ es la parte de la clase
  que lo recibe.
- El segundo es su **preocupación por quien va peor**. El peso $c$ es distinto en cada docente.
- El tercero es la **obligación legal**: $a_i$ vale 1 si el alumno arrastra la materia. Tanto la LOMCE como la LOMLOE exigen un plan
  de refuerzo para quien pasa de curso con suspensos.

La atención es limitada. Quien recibe refuerzo aprovecha un 30 % más la clase, y el resto de esa clase, hasta un 7,5 % menos. El docente aprende
si su refuerzo funciona ($\kappa_d$) comparando a quienes lo recibieron con quienes no.

## 4.5. Cómo se relacionan

| Interacción | Quién la inicia | Quién responde | Tipo |
|---|---|---|---|
| Ayuda entre compañeros | El alumno que va mal en una materia de su plan | Un compañero del centro que va sobrado en ella, si queda alguno libre | Colaboración |
| Petición de refuerzo | El mismo alumno | El docente, que puede atenderla o no | Comunicación |
| Junta de evaluación | El centro, a final de curso | Cada docente vota según su materia y su criterio | Acuerdo por votación |

En la junta, repiten los más votados entre quienes suspenden tres materias o más. **Cuántos** repiten no lo decide el modelo: es el dato de
PISA para cada norma. El modelo decide **quiénes**.

## 4.6. Por dónde entra la ley

La norma cambia un solo dato de entrada: el porcentaje que repite en la ESO antes de los 15 años, del 14,3 % (PISA 2018) al 6,8 % (PISA 2025).
A partir de ahí influye por tres vías:

1. **Directa.** Quien habría repetido pasa de curso, con sus lagunas.
2. **Por las creencias del alumno.** Ve que repetir es más raro, y eso puede cambiar cuánto estudia.
3. **Por el trabajo del docente.** Hay más alumnos que arrastran materias y las mismas plazas de refuerzo.

Las dos últimas solo existen porque los agentes tienen iniciativa. Es un máximo: se atribuye a la norma toda la bajada de la
repetición, aunque ya había empezado antes.

## 4.7. Las propiedades de los agentes

| Propiedad | Alumno | Docente |
|---|---|---|
| **Autonomía** | Decide cuánto y qué estudia | Decide a quién refuerza y cómo vota |
| **Reactividad** | El cansancio y la frustración recortan el plan | Cambia de criterio cuando cambian las notas de la clase |
| **Proactividad** | Prevé el resultado de once planes y elige según sus objetivos | Prevé el resultado de cinco opciones y elige según los suyos |
| **Capacidad social** | Pide ayuda y refuerzo | Atiende peticiones y decide con otros docentes |
| **Aprendizaje** | La materia, y si estudiar le cunde | Si su refuerzo funciona |

<!-- Las cuatro primeras son las de Wooldridge y Jennings (1995). Solo las he visto en un resumen: lee el original y añade la cita aquí. -->

## 4.8. Un caso: el alumno 526

Esta historia no está programada: sale de sus notas, creencias y objetivos. Se ha elegido por ser ilustrativa, no por ser típica.
Corresponde a la norma anterior.

| Momento | Suspende | Cree que estudiar le cunde | Decide |
|---|---|---|---|
| 2.º, última evaluación | 1 | 0,33 | 2,2 horas al día, centradas en tres materias |
| 3.º, primera | 10 | 0,33 | Sigue con 2,2 horas y pide ayuda |
| 3.º, segunda | 10 | 0,29 | **Se rinde:** no estudia en casa |
| 3.º, tercera | 10 | 0,29 | Vuelve a intentarlo: 3 horas, con ayuda y refuerzo en seis materias |
| 3.º, última | 10 | 0,50 | Nota que le cunde y mantiene las 3 horas. Repite |
| 3.º otra vez, primera | 1 | 0,50 | 4,5 horas, repartidas entre todas las materias |

## 4.9. Qué aporta la iniciativa

Para saberlo se comparan los mismos alumnos, con el mismo azar, en tres versiones del modelo. Las cifras están en desviaciones típicas
(DT), con el error estándar de 10 repeticiones entre paréntesis.

| Agentes | Efecto de la norma en la media | En puntos PISA |
|---|---|---|
| Solo reactivos | −0,013 (0,003) | −1,1 |
| Alumnado con iniciativa | −0,017 (0,003) | −1,5 |
| Alumnado y profesorado con iniciativa | −0,016 (0,004) | −1,4 |

**La conclusión no depende de la iniciativa.** La diferencia entre las tres versiones es menor que su margen de error. Que los agentes decidan
por su cuenta apenas añade efecto: quienes no cambian de curso con la norma pierden 0,005 DT (0,001).

**La iniciativa del docente ayuda a quien peor empieza.** Con la misma norma, el cuarto del alumnado que acabó peor Primaria mejora
0,036 DT (0,005), unos 3 puntos PISA. Los otros tres cuartos no cambian de forma apreciable, aunque la atención se les quite a ellos.

**A quién atiende el docente depende de lo que le importa.** La tabla recoge qué parte de los suspensos recibe refuerzo:

| | Muy lejos del aprobado | Lejos | Cerca |
|---|---|---|---|
| Modelo completo | 71 % | 63 % | 53 % |
| Si solo le importaran los aprobados | 38 % | 57 % | 79 % |

Cuando solo cuentan los aprobados, el docente simulado se vuelca en quien está cerca del corte y deja de lado a quien va peor. Es el patrón que
Neal y Schanzenbach (2010) describen en Chicago cuando a los centros se les juzga por el porcentaje de aptos. En parte es
lo esperable, porque es lo que ese objetivo premia, pero indica que el docente simulado responde a los incentivos en la dirección correcta.

**Con la norma nueva, el refuerzo se reparte entre más.** Entre quienes arrastran una materia, lo recibe el 71 %, frente al 74 % de antes.

**Pero la iniciativa no acerca el modelo a los datos en todo.** Se compara con las respuestas de PISA 2025 en España:

| | Solo reactivos | Con iniciativa | PISA 2025 |
|---|---|---|---|
| Deberes de quien repite frente al resto, horas al día | −0,12 (0,07) | −0,35 (0,04) | −0,29 (0,05) |
| Nota de quien estudia menos de 0,5 h frente a la zona media, DT | −0,11 (0,01) | −0,41 (0,06) | +0,03 (0,04) |
| Nota de quien estudia más de 3 h frente a la zona media, DT | +0,13 (0,04) | +0,18 (0,03) | −0,11 (0,04) |

Los agentes con iniciativa se aproximan más en los deberes de quien repite, y se alejan en la relación entre deberes y nota. Una explicación posible es que,
en la realidad, quien va mal necesite más tiempo para hacer lo mismo, algo que el modelo no recoge.

## 4.10. Limitaciones

- **Hay supuestos sin dato detrás:** cuánto pesa repetir ($R$), las plazas y la eficacia del refuerzo, cuánto cuenta el trabajo en la nota y cuánto ayuda un compañero.
  Con $R$ entre 3 y 30, el efecto de la norma va de −0,013 a −0,017 DT.
- **El refuerzo no se ha calibrado con un dato español.** La referencia sería el programa PROA. García-Pérez e Hidalgo-Hidalgo (2014) encuentran un
  efecto «positivo y significativo», aunque «no muy alto», pero con signos distintos según la modalidad y el plazo.
- **El modelo no reproduce el dato de Brasil.** Allí, quitar la repetición bajó Matemáticas 0,067 DT (Koppensteiner, 2014). En el modelo, si no repitiera nadie, quienes
  no iban a repetir bajarían 0,010 DT. Si se impone ese efecto, el de la norma sube a −0,043 DT, unos 4 puntos PISA.
- **Las familias no son agentes.** Influyen, pero no deciden.
- **El docente no cambia su forma de enseñar.** Solo decide a quién dedica más atención, y su refuerzo no recupera contenidos del curso
  anterior.
- **Las clases están simplificadas:** cada centro es un grupo de 25, en el que conviven quienes han repetido y quienes no.
- **Quien ayuda a un compañero no pierde ni gana nada.**

## Referencias de este apartado

- Balke, T. y Gilbert, N. (2014). How Do Agents Make Decisions? A Survey. *Journal of Artificial Societies and Social Simulation*, 17(4), 13.
  <https://www.jasss.org/17/4/13.html>
- García-Pérez, J. I. e Hidalgo-Hidalgo, M. (2014). *Evaluación de PROA: su efecto sobre el rendimiento de los estudiantes*.
  [PDF](https://www.educacionfpydeportes.gob.es/inee/dam/jcr:b66794db-053b-4c5b-92f2-a5d19e235813/pctproajigpmhupo.pdf)
- Grimm, V. et al. (2020). The ODD Protocol for Describing Agent-Based and Other Simulation Models: A Second Update to Improve Clarity,
  Replication, and Structural Realism. *Journal of Artificial Societies and Social Simulation*, 23(2), 7. <https://www.jasss.org/23/2/7.html>
- Koppensteiner, M. F. (2014). *Journal of Development Economics*, 107, 277-290. **[Leer el original]**
- Neal, D. y Schanzenbach, D. W. (2010). Left Behind by Design: Proficiency Counts and Test-Based Accountability. *Review of Economics and
  Statistics*, 92(2), 263-283. <https://www.nber.org/papers/w13293> **[Leer el original]**

<!-- De Balke y Gilbert, Grimm y García-Pérez he consultado el texto original, aunque no entero. Los marcados «Leer el original» solo los he
visto en resúmenes de un buscador. -->
