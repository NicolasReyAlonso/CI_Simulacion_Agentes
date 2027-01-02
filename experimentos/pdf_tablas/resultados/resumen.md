# Resultados

## Aciertos de Gemma 4 E4B por caso

| Caso | Dificultad | markitdown | pdftotext | pymupdf4llm | pdfplumber | registros |
|---|---|---|---|---|---|---|
| tierra | tabla en dos páginas | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| textil_a | celdas combinadas | 0/5 | 1/5 | 2/5 | 2/5 | 4/5 |
| textil_b | varias tablas en una página | 2/2 | 1/2 | 0/2 | 2/2 | 2/2 |
| ferralla | tablas casi idénticas | 4/4 | 3/4 | 4/4 | 4/4 | 4/4 |
| electrico | cabeceras de dos niveles y celdas vacías | 4/5 | 4/5 | 5/5 | 5/5 | 4/5 |
| logistica | celdas vacías que agrupan filas | 4/4 | 3/4 | 3/4 | 3/4 | 3/4 |
| arxiv | tabla científica casi vacía, sin rejilla | 2/4 | 3/4 | 3/4 | 0/4 | 0/4 |
| sin_bordes | sin bordes y con celdas vacías | 6/6 | 3/6 | 6/6 | 2/6 | 2/6 |
| multipagina | cabecera solo en la primera página | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| multilinea | celdas de varias líneas | 2/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| dos_columnas | maquetación a dos columnas | 2/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| escaneado | escaneado (sin capa de texto) | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 |
| **Total** |  | **34/46** | **32/46** | **37/46** | **32/46** | **33/46** |

## Coste

| Método | Conversión (ms/página) | Tokens de entrada (media) | Segundos por pregunta (media) |
|---|---|---|---|
| markitdown | 107 | 1744 | 6.9 |
| pdftotext | 13 | 1444 | 5.5 |
| pymupdf4llm | 442 | 1482 | 5.2 |
| pdfplumber | 88 | 1496 | 5.7 |
| registros | 101 | 2114 | 7.2 |

## Filas íntegras en los PDF sintéticos

Fracción de filas cuyos valores salen juntos y en orden en una sola línea.

| Documento | markitdown | pdftotext | pymupdf4llm | pdfplumber | registros |
|---|---|---|---|---|---|
| sin_bordes | 100% | 100% | 100% | 100% | 100% |
| multipagina | 100% | 100% | 100% | 100% | 100% |
| multilinea | 0% | 0% | 100% | 100% | 100% |
| dos_columnas | 0% | 100% | 100% | 100% | 100% |
| escaneado | 0% | 0% | 0% | 0% | 0% |

## Respuestas falladas

| Método | Caso | Pregunta | Esperado | Respondió |
|---|---|---|---|---|
| markitdown | textil_a | En Fibras de recuperación, ¿qué SB tiene la categoría 'Vigilante/Portero'? | 1.078,98 | 7,92 |
| markitdown | textil_a | ¿Qué cantidad figura en 'Suma 4+5' para la categoría 'Técnico Vtas.'? | 1.208,35 | 1.146,26 |
| markitdown | textil_a | ¿A qué grupo (GP) pertenece la categoría 'Conductor 1.ª'? Responde con la letra. | D | Manteni. y Ser. Genera. |
| markitdown | textil_a | ¿Cuál es el SB de 'Of. 2.ª Adminis.'? | 1.111,13 | 8,24 |
| markitdown | textil_a | ¿Cuál es el incremento en euros (Inc.Eur) de la categoría 'Encarg. Manten.'? | 9,25 | 9,31 |
| markitdown | electrico | En los pagos por capacidad, ¿qué valor tiene el segmento tarifario 1 en el Periodo 3? | NO CONSTA | 0,000127 |
| markitdown | arxiv | En la Table 3, ¿qué BLEU (dev) obtiene la fila del grupo (C) con N = 8? | 25.5 | 4.88 |
| markitdown | arxiv | En la Table 3, ¿qué BLEU (dev) se obtiene con h = 1 (grupo A)? | 24.9 | 25.5 |
| markitdown | multilinea | ¿Cuál es el plazo del procedimiento PR-04? Responde con el número de días. | 15 | 45 |
| markitdown | dos_columnas | ¿Cuál es el precio por crédito de 1.º Máster? | 26,00 | 6,036 |
| markitdown | escaneado | ¿Cuál es el total del Seguro escolar? | 645,70 | NO CONSTA |
| markitdown | escaneado | ¿Cuál es la base del Certificado? | 41,19 | Certificado de Nacimiento |
| pdftotext | textil_a | ¿Qué cantidad figura en 'Suma 4+5' para la categoría 'Técnico Vtas.'? | 1.208,35 | 1.146,26 |
| pdftotext | textil_a | ¿A qué grupo (GP) pertenece la categoría 'Conductor 1.ª'? Responde con la letra. | D | C |
| pdftotext | textil_a | ¿Cuál es el SB de 'Of. 2.ª Adminis.'? | 1.111,13 | 7,86 |
| pdftotext | textil_a | ¿Cuál es el incremento en euros (Inc.Eur) de la categoría 'Encarg. Manten.'? | 9,25 | 6,15 |
| pdftotext | textil_b | En la Industria de la confección, ¿cuál es la 'Suma 3+4' de las '1/ oficialías' (no las especializadas) del grupo C? | 1.196,39 | 1.250,62 |
| pdftotext | ferralla | ¿Cuál es el plus extra-salarial en la Tabla Salarial I? | 107,72 | 401,98 |
| pdftotext | electrico | ¿Cuál es el término de energía de los cargos (euros/kWh) del segmento tarifario 3 VE en el Periodo 4? | 0,011752 | 0,014592 |
| pdftotext | logistica | ¿Qué porcentaje de subida corresponde a un salario bruto de 40.000 euros? | 3,25 | 3,50 |
| pdftotext | arxiv | En la Table 3, ¿qué PPL (dev) se obtiene con ε_ls = 0.2 (grupo D)? | 5.47 | 4.95 |
| pdftotext | sin_bordes | ¿Cuánto tiene el departamento de Matemáticas en Personal? | NO CONSTA | 17.331,15 |
| pdftotext | sin_bordes | ¿Cuánto tiene el departamento de Matemáticas en Material? | 17.331,15 | 17.025,77 |
| pdftotext | sin_bordes | ¿Cuánto tiene Economía Aplicada en Equipos? | NO CONSTA | 127.426,73 |
| pdftotext | escaneado | ¿Cuál es el total del Seguro escolar? | 645,70 | NO CONSTA |
| pdftotext | escaneado | ¿Cuál es la base del Certificado? | 41,19 | Certificado de Registro de Vehículos |
| pymupdf4llm | textil_a | En Fibras de recuperación, ¿qué SB tiene la categoría 'Vigilante/Portero'? | 1.078,98 | NO CONSTA |
| pymupdf4llm | textil_a | ¿Cuál es el SB de 'Of. 2.ª Adminis.'? | 1.111,13 | 7,86 |
| pymupdf4llm | textil_a | ¿Cuál es el incremento en euros (Inc.Eur) de la categoría 'Encarg. Manten.'? | 9,25 | 21,54 |
| pymupdf4llm | textil_b | En la Industria de la confección, ¿cuál es la 'Suma 3+4' de las '1/ oficialías' (no las especializadas) del grupo C? | 1.196,39 | NO CONSTA |
| pymupdf4llm | textil_b | ¿Cuál es el SRGP del grupo E? | 1.861,37 | 2.175,79 |
| pymupdf4llm | logistica | ¿Qué porcentaje de subida corresponde a un salario bruto de 40.000 euros? | 3,25 | 3,50 |
| pymupdf4llm | arxiv | En la Table 3, ¿qué PPL (dev) se obtiene con ε_ls = 0.2 (grupo D)? | 5.47 | 4.95 |
| pymupdf4llm | escaneado | ¿Cuál es el total del Seguro escolar? | 645,70 | NO CONSTA |
| pymupdf4llm | escaneado | ¿Cuál es la base del Certificado? | 41,19 | Certificado de Nacimiento |
| pdfplumber | textil_a | En Fibras de recuperación, ¿qué SB tiene la categoría 'Vigilante/Portero'? | 1.078,98 | NO CONSTA |
| pdfplumber | textil_a | ¿Qué cantidad figura en 'Suma 4+5' para la categoría 'Técnico Vtas.'? | 1.208,35 | NO CONSTA |
| pdfplumber | textil_a | ¿Cuál es el incremento en euros (Inc.Eur) de la categoría 'Encarg. Manten.'? | 9,25 | NO CONSTA |
| pdfplumber | logistica | ¿Qué porcentaje de subida corresponde a un salario bruto de 40.000 euros? | 3,25 | 3,50 |
| pdfplumber | arxiv | En la Table 3, ¿qué BLEU (dev) obtiene la fila del grupo (C) con N = 8? | 25.5 | NO CONSTA |
| pdfplumber | arxiv | En la Table 3, ¿cuántos parámetros (params ×10^6) tiene el modelo del grupo (C) con d_ff = 4096? | 90 | NO CONSTA |
| pdfplumber | arxiv | En la Table 3, ¿qué BLEU (dev) se obtiene con h = 1 (grupo A)? | 24.9 | NO CONSTA |
| pdfplumber | arxiv | En la Table 3, ¿qué PPL (dev) se obtiene con ε_ls = 0.2 (grupo D)? | 5.47 | 0.2 |
| pdfplumber | sin_bordes | ¿Cuánto tiene el departamento de Matemáticas en Personal? | NO CONSTA | 17.331,15 |
| pdfplumber | sin_bordes | ¿Cuánto tiene el departamento de Matemáticas en Material? | 17.331,15 | 17.025,77 |
| pdfplumber | sin_bordes | ¿Cuánto tiene Ciencias Clínicas en Viajes? | 71.147,14 | 55.625,39 |
| pdfplumber | sin_bordes | ¿Cuánto tiene Economía Aplicada en Equipos? | NO CONSTA | 43.349,20 |
| pdfplumber | escaneado | ¿Cuál es el total del Seguro escolar? | 645,70 | NO CONSTA |
| pdfplumber | escaneado | ¿Cuál es la base del Certificado? | 41,19 | Certificado de Nacimiento |
| registros | textil_a | ¿Cuál es el SB de 'Of. 2.ª Adminis.'? | 1.111,13 | 1.122,20 |
| registros | electrico | ¿Cuál es el término de energía de los cargos (euros/kWh) del segmento tarifario 3 VE en el Periodo 4? | 0,011752 | 0,014592 |
| registros | logistica | ¿A qué grupo pertenece el puesto ENCARGADO DE CENTRO? | GRUPO III | (vacío) |
| registros | arxiv | En la Table 3, ¿qué BLEU (dev) obtiene la fila del grupo (C) con N = 8? | 25.5 | NO CONSTA |
| registros | arxiv | En la Table 3, ¿cuántos parámetros (params ×10^6) tiene el modelo del grupo (C) con d_ff = 4096? | 90 | NO CONSTA |
| registros | arxiv | En la Table 3, ¿qué BLEU (dev) se obtiene con h = 1 (grupo A)? | 24.9 | NO CONSTA |
| registros | arxiv | En la Table 3, ¿qué PPL (dev) se obtiene con ε_ls = 0.2 (grupo D)? | 5.47 | NO CONSTA |
| registros | sin_bordes | ¿Cuánto tiene el departamento de Matemáticas en Personal? | NO CONSTA | 17.331,15 |
| registros | sin_bordes | ¿Cuánto tiene el departamento de Matemáticas en Material? | 17.331,15 | 17.025,77 |
| registros | sin_bordes | ¿Cuánto tiene Ciencias Clínicas en Viajes? | 71.147,14 | 55.625,39 |
| registros | sin_bordes | ¿Cuánto tiene Economía Aplicada en Equipos? | NO CONSTA | 43.349,20 |
| registros | escaneado | ¿Cuál es el total del Seguro escolar? | 645,70 | NO CONSTA |
| registros | escaneado | ¿Cuál es la base del Certificado? | 41,19 | Certificado de Nacimiento |
