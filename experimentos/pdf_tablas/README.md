# ¿Sirve markitdown para pasar tablas en PDF a un modelo de 4B?

Experimento para el TFM/doctorado (sistema de administración basado en LLM). Es independiente
de la simulación de agentes que está en este mismo repositorio.

## Qué se ha hecho

- **12 casos** difíciles: 6 documentos reales (5 resoluciones del BOE y un artículo de arXiv) y
  5 PDF generados con datos inventados (sin bordes, cabecera solo en la primera página, celdas de
  varias líneas, dos columnas y un escaneado).
- **46 preguntas** con respuesta única, puntuadas automáticamente.
- **Modelo:** Gemma 4 E4B instruct (GGUF Q4_K_M, `ai/gemma4:e4b` en Docker Hub), con llama.cpp
  en CPU (4 núcleos), temperatura 0.
- **Métodos:**
  - `markitdown` 0.1.10 (`markitdown[pdf]`, sin plugins).
  - `pdftotext -layout` (línea base).
  - `pymupdf4llm` 2.3.
  - `pdfplumber` 0.11.11: tablas por sus líneas, escritas como tabla Markdown.
  - `registros`: código propio sobre pdfplumber (`convertir.py`). Repite el valor de las celdas
    combinadas y escribe una línea por fila con `columna: valor`.
  - `vision`: sin conversión; Gemma 4 recibe la imagen de cada página.

El modelo solo recibe las páginas que contienen la respuesta: se mide la **conversión**, no la
búsqueda (RAG).

## Resultados

Aciertos de Gemma 4 E4B:

| Método | BOE (24) | arXiv (4) | Sintéticos (18) | Total (46) | Tokens de entrada (media) |
|---|---|---|---|---|---|
| markitdown | 18 | 2 | 14 | 34 | 1744 |
| pdftotext -layout | 16 | 3 | 13 | 32 | 1444 |
| pymupdf4llm | 18 | 3 | 16 | **37** | 1482 |
| pdfplumber | 20 | 0 | 12 | 32 | 1496 |
| registros (propio) | **21** | 0 | 12 | 33 | 2114 |
| vision | pendiente | pendiente | pendiente | pendiente | |

Convertir cuesta menos de medio segundo por página en todos los casos, y cada pregunta unos
5 a 7 segundos en CPU.

Detalle de cada fallo y tiempos: [`resultados/resumen.md`](resultados/resumen.md).
Texto que produce cada método: [`resultados/convertidos/`](resultados/convertidos/).

## Dónde falla markitdown y por qué

markitdown no usa las líneas de las tablas. Mira en qué posición horizontal empieza cada palabra
para adivinar las columnas y, si la página no le parece tabular, extrae texto plano.

- **Celdas combinadas** (`boe_textil`): 0 de 5. La tabla se trocea en muchas tablas pequeñas, con
  la primera fila de cada trozo como "cabecera", mezcladas con líneas sueltas.
- **Celdas de varias líneas y dos columnas:** cae a texto plano y lee por bloques, así que las
  filas se deshacen (0 % de filas íntegras).
- **Escaneados:** devuelve una cadena vacía, sin ningún aviso. Conviene comprobarlo siempre.
- **Donde va muy bien:** tablas sencillas con o sin bordes. En la tabla sin bordes con celdas
  vacías acierta 6 de 6, mejor que los métodos basados en líneas.

## Recomendación para el sistema

Ningún método gana en todo. Con estos documentos, lo razonable es elegir por tipo de página:

1. **Sin capa de texto** (salida vacía o casi): OCR o visión.
2. **Tablas con líneas dibujadas** (lo habitual en el BOE): `pdfplumber` + registros.
3. **Tablas sin líneas:** `markitdown` o `pymupdf4llm`.

Este enrutado **no se ha medido como tal**: sale de mirar los resultados anteriores, y habría que
probarlo con documentos nuevos.

## Límites de este experimento

- Son 46 preguntas y 12 casos: una diferencia de 3 o 4 aciertos no distingue dos métodos.
- `registros` se ajustó después de ver su salida en estos mismos documentos (cabeceras de dos
  niveles y tablas que continúan en otra página), así que su nota es optimista.
- Los PDF sintéticos son más limpios que los documentos reales.
- No se ha probado Docling (sus modelos se descargan de Hugging Face, inaccesible desde el
  entorno usado), ni el plugin `markitdown-ocr`, ni Azure Document Intelligence (envía los
  documentos a la nube: revisar antes con datos personales).
- `pymupdf4llm` tiene licencia AGPL o comercial; markitdown y pdfplumber son MIT.

## Repetirlo

```bash
pip install -r requirements.txt          # pdftotext: paquete poppler-utils
python descargar_corpus.py
python generar_sinteticos.py
python convertir.py
rm -f resultados/respuestas.jsonl        # si no, reutiliza las respuestas guardadas
python preguntar.py gemma4-e4b.gguf --mmproj mmproj.gguf
python evaluar.py
```

Para probar tus propios documentos, copia el PDF en `corpus/` y añade un caso con sus preguntas
en `preguntas.json`.
