<!-- Borrador. Lo que va entre estas marcas son notas para ti y no aparece en el Word ni en el PDF. -->

# 6. Validación

## 6.1. Método

El modelo se ajustó con PISA 2018, salvo las horas de deberes, que solo están disponibles a partir de 2022 y se tomaron de PISA 2025. Después se comparó con **PISA 2025**. La diferencia entre el modelo y el dato real se divide por su margen de error ($z$), y se acepta si no llega a 2.

**No es una prueba a ciegas.** Los datos de 2025 ya se conocían al diseñar los agentes. Además, coincidir con PISA no demostraría que el mecanismo sea correcto: modelos distintos pueden dar el mismo resultado.

## 6.2. Resultado

| | PISA 2025 | Modelo | $z$ | |
|---|---|---|---|---|
| Ha repetido, hogares con menos recursos | 13,6 % | 16,1 % | +2,6 | Falla |
| Ha repetido, segundo cuarto | 7,7 % | 6,1 % | −2,7 | Falla |
| Ha repetido, tercer cuarto | 3,5 % | 3,7 % | +0,2 | **Acierta** |
| Ha repetido, hogares con más recursos | 2,5 % | 1,2 % | −3,1 | Falla |
| Motivación de quien repite frente al resto, DT | −0,33 | −0,38 | −0,8 | **Acierta** |
| Deberes de quien repite frente al resto, horas al día | −0,29 | −0,35 | −0,9 | **Acierta** |
| Deberes de todo el alumnado, horas al día | 1,48 | 1,40 | −3,7 | Falla |
| Nota de quien repite frente al resto, DT | −0,94 | −1,58 | −5,1 | Falla |
| Nota de quien estudia menos de 0,5 h, DT | +0,03 | −0,41 | −6,2 | Falla |
| Nota de quien estudia más de 3 h, DT | −0,11 | +0,18 | +6,1 | Falla |

*Las dos últimas filas se comparan con quien estudia entre 0,5 y 3 horas al día. El porcentaje total de repetidores no aparece porque es un dato de entrada.*

El modelo **acierta tres de diez**. También acierta el orden: repite más quien tiene menos recursos en casa. Pero exagera esa diferencia.

## 6.3. Qué enseñan los fallos

**La nota de quien repite.** La repetición bajó a la mitad. Si repitieran solo los casos más graves, quienes siguen repitiendo deberían estar más lejos del resto que antes, y así ocurre en el modelo. En PISA, la distancia casi no ha cambiado (−0,97 DT en 2018 y −0,94 en 2025).
Esto sugiere que quién repite depende de algo que el modelo no recoge. Una posibilidad era que cada centro decidiera con criterios muy distintos, pero los datos no la apoyan: del centro depende solo el 6,6 % de la variación en 2018 y el 3,0 % en 2025.

**La relación entre deberes y nota.** En el modelo, estudiar más ayuda siempre. En PISA, quien dedica más de tres horas al día no saca mejor nota. Una explicación posible es que quien tiene dificultades necesite más tiempo para la misma tarea.

**El dato de Brasil.** Si en el modelo no repitiera nadie, el resto del alumnado bajaría 0,010 DT. En Brasil, la bajada fue de 0,067 DT. O los casos no son comparables, o a los agentes les falta una forma de relajarse que sí se da en la realidad.
Por eso se incluye también el resultado con ese efecto impuesto.
