# Modelo causal y parámetros

Propuesta de partida para diseñar los agentes. Cada flecha dice «esto influye en aquello».

## Diagrama

| Color de la flecha | Qué respalda la relación |
|---|---|
| Verde | Evidencia causal: experimentos o cuasiexperimentos |
| Azul | Solo asociación: van juntas, pero no se ha demostrado la causa |
| Rojo | Hipótesis nuestra: hay que probarla o calibrarla |
| Gris | Por definición: es una regla del modelo |

```mermaid
flowchart LR
  subgraph PRE["Paso anterior"]
    direction TB
    P0["Nota anterior"]
  end
  subgraph POL["Ley o medida"]
    direction TB
    L1["Reglas de<br/>repetición"]
    L2["Hora de entrada"]
    L3["Desayuno o<br/>comedor"]
    L4["Tamaño de clase"]
    L5["Currículo:<br/>orden y repaso"]
  end
  subgraph HOG["Hogar y territorio"]
    direction TB
    H3["Estructura<br/>familiar"]
    H1["Renta familiar"]
    H2["Estudios de<br/>los padres"]
    H4["Estrés familiar"]
    H5["Ambiente en casa"]
    H6["Tiempo de<br/>trayecto"]
  end
  subgraph DOC["Profesor y aula"]
    direction TB
    D1["Experiencia"]
    D2["Desgaste"]
    D3["Ausencias"]
    D5["Expectativas<br/>del profesor"]
    D4["Calidad de<br/>enseñanza"]
    D6["Clima de aula"]
    D8["Calor"]
    D7["Acoso"]
  end
  subgraph EST["Estado diario del alumno"]
    direction TB
    E1["Hambre"]
    E2["Fatiga y sueño"]
    E3["Ánimo"]
    E5["Frustración"]
    E4["Motivación"]
    E6["Atención"]
  end
  subgraph NEU["Núcleo neuronal"]
    direction TB
    N1["Aprendizaje"]
    N2["Olvido"]
    N3["Conocimiento"]
  end
  subgraph RES["Lo que se mide"]
    direction TB
    R1["Notas y tests"]
    R2["Repetición"]
    R3["Abandono"]
  end
  H1 --> H4
  H1 --> H5
  H3 --> E3
  L3 --> E1
  L4 --> D4
  D1 --> D4
  D3 --> D4
  D8 --> N1
  D4 --> N1
  L1 --> R2
  N1 --> N3
  N2 --> N3
  N3 --> R1
  R1 --> R2
  L2 -.-> E2
  D5 -.-> D4
  H1 -.-> E1
  H3 -.-> H1
  H2 -.-> H5
  H6 -.-> E2
  D2 -.-> D3
  D2 -.-> D4
  D6 -.-> N1
  D7 -.-> E4
  E2 -.-> E6
  P0 -.-> D5
  H4 -.-> E3
  H5 -.-> E4
  L5 -.-> N1
  E1 -.-> E6
  E3 -.-> E4
  E4 -.-> E6
  E5 -.-> E4
  E6 -.-> N1
  P0 -.-> E5
  R2 -.-> R3
  linkStyle 0,1,2,3,4,5,6,7,8 stroke:#1b5e20,stroke-width:3px
  linkStyle 9,10,11,12,13 stroke:#444,stroke-width:2px
  linkStyle 14,15,16,17,18,19,20,21,22,23,24,25 stroke:#1f5fa8,stroke-width:2px
  linkStyle 26,27,28,29,30,31,32,33,34,35 stroke:#c62828,stroke-width:2px
  classDef cPRE fill:#f0f0f0,stroke:#8a8a8a,color:#111
  class P0 cPRE
  classDef cPOL fill:#fdeccf,stroke:#b7791f,color:#111
  class L1,L2,L3,L4,L5 cPOL
  classDef cHOG fill:#e3efe0,stroke:#4d7c4a,color:#111
  class H3,H1,H2,H4,H5,H6 cHOG
  classDef cDOC fill:#e2ebf7,stroke:#3f6ea8,color:#111
  class D1,D2,D3,D5,D4,D6,D8,D7 cDOC
  classDef cEST fill:#f9e1e1,stroke:#b0504f,color:#111
  class E1,E2,E3,E5,E4,E6 cEST
  classDef cNEU fill:#ebe3f5,stroke:#7450a0,color:#111
  class N1,N2,N3 cNEU
  classDef cRES fill:#dff1f1,stroke:#2f7f80,color:#111
  class R1,R2,R3 cRES
```

La misma imagen, para usar en documentos: [modelo_causal.png](modelo_causal.png).

**Cómo leerlo.** Los factores del hogar no suman puntos directamente: cambian el estado diario
del alumno, el estado cambia su atención y la atención cambia cuánto aprende. Así no se cuenta
dos veces lo mismo. La nota de un curso vuelve como «nota anterior» en el siguiente.

**Lo más débil del modelo** es el bloque de estado diario. Casi todas sus flechas son rojas:
hay datos de cuánto se asocia el hambre o la ansiedad con las notas, pero no de cómo se
transmiten de un día a otro.

## Tabla de parámetros

- **DT** = desviación típica. En PISA 2022 (matemáticas, España), 1 DT son 86 puntos.
- **Igual ESCS** = comparando alumnos del mismo nivel socioeconómico (índice ESCS de PISA).
- **\*** = cifra vista solo en el resumen de un buscador. Hay que leer el original antes de citarla.
- **Cálculo propio** = obtenido de los microdatos con
  [`objetivos_validacion.py`](../analisis/objetivos_validacion.py).

### Hogar y territorio

| Factor | Actúa sobre | Valor de partida | Evidencia | Fuente |
|---|---|---|---|---|
| Nivel socioeconómico (total) | Resultado, no es una flecha | 32,3 puntos por unidad de ESCS; explica el 14,2 % de la varianza | Asociación | Cálculo propio, PISA 2022 |
| Renta familiar | Estrés y ambiente en casa | +0,06 DT por cada 1.000 $ más al año, mayor en hogares pobres | Causal (EE. UU.) | [Dahl y Lochner](https://www.nber.org/papers/w14599); vías: [Cooper y Stewart](https://link.springer.com/article/10.1007/s12187-020-09782-0)\* |
| Estudios de los padres | Ambiente en casa | Sin valor causal fiable. No sumarlo a la renta | Asociación, en gran parte por selección | [IZA 3630](https://www.iza.org/publications/dp/3630)\* |
| Expectativas y lectura en casa | Motivación | Vigilar los deberes: r ≈ 0,02. Expectativas y lectura: las más asociadas, sin cifra aún | Asociación | [Castro et al., 2015](https://reunir.unir.net/handle/123456789/5640?show=full)\* |
| Estructura familiar | Ánimo | Efecto en lo socioemocional y en graduarse; débil en los tests | Causal | [McLanahan et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3904543/) |
| Número de hermanos | Ninguno | 0 si se controla el orden de nacimiento | Causal | [Black et al.](https://www.nber.org/papers/w10720) |
| Tiempo de trayecto | Fatiga | −0,045 DT por cada DT más de trayecto | Asociación (China) | [Frontiers, 2026](https://www.frontiersin.org/articles/10.3389/fpsyg.2026.1672841) |
| Ir andando o en bici | Ninguno | −0,02 (de −0,06 a 0,03): compatible con cero | Asociación | [Revisión sistemática](https://pmc.ncbi.nlm.nih.gov/articles/PMC6571885/) |
| Origen inmigrante | Vía ESCS | −32,5 puntos; −6,6 a igual ESCS | Asociación | Cálculo propio, PISA 2022 |

> **Sobre el trayecto:** el texto del artículo habla de «0,045 puntos por minuto», pero la nota de
> su tabla dice que los coeficientes están estandarizados. Aquí se sigue la tabla.

### Estado diario del alumno

| Factor | Actúa sobre | Valor de partida | Evidencia | Fuente |
|---|---|---|---|---|
| Hambre: frecuencia | — | Llega con hambre cada día el 20,2 %; casi cada día, el 15,4 % | Dato descriptivo | Cálculo propio, TIMSS 2023 (4.º de Primaria); PIRLS 2021 da casi lo mismo |
| Hambre: efecto | Atención | Entre 0 y 0,1 DT (experimentos). La diferencia observada es mayor: −0,28 DT en matemáticas y −0,44 DT en lectura entre «cada día» y «nunca», a iguales recursos en casa | Causal el rango; asociación la diferencia | [Desayuno en clase](https://www.nber.org/papers/w17720), [experimento USDA](https://www.nber.org/papers/w20308) y cálculo propio |
| Cansancio | Atención | Cada día: 21,6 %. Diferencia con «nunca»: −11,1 puntos | Asociación | Cálculo propio, TIMSS 2023 |
| Hora de entrada | Sueño y ánimo | Más tarde: más sueño y mejor ánimo | Asociación | [Metaanálisis](https://pmc.ncbi.nlm.nih.gov/articles/PMC9665092/) |
| Motivación: evolución | Atención | −0,108 DT en 1,65 años, unas −0,065 al año | Longitudinal | [Scherrer y Preckel, 2019](https://doi.org/10.3102/0034654318819127)\* |
| Frustración | Motivación | **Sin cifra.** La medida más cercana es la ansiedad matemática: −19,5 puntos por DT a igual ESCS | Hipótesis | Cálculo propio, PISA 2022 |
| Perseverancia | Motivación | +10,6 puntos por DT a igual ESCS | Asociación | Cálculo propio, PISA 2022 |
| Autoeficacia | Motivación | +31,6 puntos por DT a igual ESCS. También es consecuencia de la nota | Asociación | Cálculo propio, PISA 2022 |
| Acoso | Motivación | −10,9 puntos por DT a igual ESCS; bajo rendimiento, OR 0,62 (0,49–0,79) | Asociación | Cálculo propio y [metaanálisis](https://pmc.ncbi.nlm.nih.gov/articles/PMC7967665/) |

### Profesor y aula

| Factor | Actúa sobre | Valor de partida | Evidencia | Fuente |
|---|---|---|---|---|
| Calidad de enseñanza | Aprendizaje | Al menos el 7,5 % de la varianza. Falta contrastarlo con la versión publicada (2005) | Causal (EE. UU.) | [Rivkin et al., 1998](https://www.nber.org/papers/w6691) |
| Experiencia | Calidad | Los primeros años de docencia rinden menos | Causal (EE. UU.) | [Rivkin et al., 1998](https://www.nber.org/papers/w6691) |
| Ausencias | Calidad ese día | El sustituto equivale a un profesor del percentil 10–20 | Causal (EE. UU.) | [Herrmann y Rockoff](https://www.nber.org/papers/w16524) |
| Tamaño de clase | Calidad | De 22–25 a 13–17 alumnos: +4 percentiles el primer año (unas 0,1 DT) y +1 por año después | Causal (EE. UU.) | [Krueger, STAR](https://www.nber.org/papers/w6051) |
| Desgaste | Ausencias y calidad | Peor rendimiento y motivación del alumnado; sin cifra única | Asociación | [Revisión de 14 estudios](https://eprints.whiterose.ac.uk/168176/)\* |
| Expectativas del profesor | Calidad | r ≈ 0,1–0,2 | Asociación | [Jussim](https://sites.rutgers.edu/lee-jussim/?p=635)\* |
| Clima de aula | Aprendizaje | +11,7 puntos por DT a igual ESCS | Asociación | Cálculo propio, PISA 2022 |
| Calor sin aire acondicionado | Aprendizaje | −1 % del aprendizaje anual por °F (−1,8 % por °C) | Causal (EE. UU.) | [Goodman et al.](https://www.nber.org/papers/w24639) |

### Núcleo neuronal

| Parámetro | Valor de partida | Evidencia | Fuente |
|---|---|---|---|
| Acierto inicial en una destreza | 65 % | Mediana de 27 conjuntos de datos | Koedinger et al., 2023, según [Lee et al., 2026](https://arxiv.org/abs/2605.01690) |
| Ganancia por práctica | 0,09 log-odds: unas 7 prácticas para pasar del 65 % al 80 % | Igual | Igual |
| Diferencias entre alumnos al empezar | Grandes: rango intercuartílico de 0,83 log-odds | Igual | Igual |
| Diferencias en velocidad de aprendizaje | Pequeñas (0,018), pero **discutidas**: con otra especificación suben un 118 % | Igual | Igual |
| Olvido (ahorro al reaprender) | 0,32–0,34 tras 1 día; 0,17–0,25 tras 6 días; 0,04–0,21 tras 31 días | Dos personas y sílabas sin sentido: sirve para la forma, no para la escala | [Murre y Dros, 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4492928/) |

### Repetición

| Parámetro | Valor de partida | Evidencia | Fuente |
|---|---|---|---|
| Alumnado de 15 años que ha repetido | 32,9 % (2012), 31,7 % (2015), 28,7 % (2018), 21,7 % (2022), 22,0 % (2025) | Dato descriptivo | Cálculo propio, PISA |
| Diferencia con el resto | −98,6 puntos; −81,5 a igual ESCS | Asociación: repiten quienes ya iban peor | Cálculo propio, PISA 2022 |
| Efecto de repetir | **Discutido:** de casi nulo a muy negativo según el estudio. Probar ambos extremos | Causal, sin consenso | Metaanálisis de Goos et al., 2021\* |

## Qué fijar y qué calibrar

1. **Fijar** las flechas verdes con el valor de la tabla.
2. **Calibrar** pocas: las rojas del estado diario y la escala que convierte conocimiento en puntos.
3. **No usar como entrada** las cifras de «Cálculo propio» marcadas como asociación. Son lo que
   el modelo debe *reproducir*: si se introducen a mano, el acierto no demuestra nada.

El hambre lo ilustra bien. Los experimentos dan entre 0 y 0,1 DT, y los datos españoles muestran
entre 0,28 y 0,44. Un buen modelo recibe un efecto pequeño y genera solo la diferencia grande, porque el
hambre se acumula en hogares con otros problemas.

La mayoría de los efectos causales son de EE. UU., así que trasladarlos a España es un supuesto.
