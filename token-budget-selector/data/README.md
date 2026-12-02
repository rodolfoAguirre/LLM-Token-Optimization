# Conjunto fijo CFR 2025

Fuente primaria: [GovInfo, XML oficial de 36 CFR, volumen 1, edición 2025](https://www.govinfo.gov/bulkdata/CFR/2025/title-36/CFR-2025-title36-vol1.xml), revisada al 1 de julio de 2025. Es texto regulatorio federal de dominio público. La copia XML se conserva en `sources/`; su SHA-256 se registra en `workloads.json`. No se reproducen sellos ni imágenes. Se evalúa comprensión de esa edición histórica.

`experiments/prepare_data.py` extrae los párrafos de Part 2. Conserva texto, títulos y numeración, normaliza espacios, divide por oraciones completas y copia encabezados normativos de los incisos padre a sus hijos. No añade relleno ni genera reglas. Los IDs incluyen sección, inciso, posición original del párrafo y oración para distinguir numeraciones anidadas. Las notas de enmienda y los elementos que no son párrafos no forman parte del contexto. El baseline completo usa **todos** los fragmentos renderizados de cada carga, con los mismos encabezados e IDs que los comparadores.

| Carga | Secciones de Part 2 | Fragmentos |
|---|---:|---:|
| small | 2.10, 2.13, 2.15 | 41 |
| medium | 12, incluyendo las tres anteriores | 167 |
| large | las 35 secciones de Part 2 | 522 |

Las cargas están anidadas; no son tres documentos independientes. Aumentan el texto distractor manteniendo las mismas nueve preguntas: tres directas, tres de excepciones y tres que unen incisos. Bytes, caracteres, costo estimado, tokens reales y tiempo de indexación se registran en `workload_sizes.jsonl` en cada ejecución. Los tokens de las simulaciones se identifican como estimaciones.

`python experiments/source_sizes.py` genera `results/document_sizes.csv` y `.json`, distinguiendo el tamaño de los párrafos originales del texto renderizado con IDs y encabezados heredados. El ahorro experimental compara los contextos renderizados con el mismo formato en todos los métodos; no se presenta el overhead de encabezados como contenido original nuevo.

Dependencias declaradas: todas las oraciones de un mismo párrafo viajan juntas. Además, se unen 2.13(a)(1) con 2.13(c), y 2.15(a)(1) con 2.15(f), para conservar permiso/cierre y regla/exención. Son anotaciones manuales reproducibles del equipo, implementadas explícitamente en el script, no relaciones detectadas automáticamente. Union-find aplica cierre transitivo. La garantía sólo cubre estas aristas; no prueba que estén anotadas todas las dependencias semánticas.

`questions.json` fija pregunta, respuesta esperada, hechos obligatorios, incisos de respaldo, grupos de variantes léxicas y contradicciones. Cada grupo `all_of` acepta cualquiera de sus expresiones; todos los grupos son necesarios para reconocer el hecho. La normalización usa Unicode NFKC, minúsculas y espacios. Una contradicción prevalece sobre la coincidencia positiva. Los hechos tienen estado +1 (reconocido), 0 (omitido/no reconocido) o −1 (contradicho).

La exactitud es la fracción de respuestas con todos los hechos correctos, sin contradicción ni abstención. La completitud es el promedio de la fracción de hechos correctos de cada respuesta. Se agregan por pregunta con el mismo peso, y se comparan por separado con el baseline. La consistencia es el acuerdo ternario promedio entre cada par de repeticiones: una omisión repetida puede ser consistente y mala. Las referencias nunca se envían a Gemini; sólo el proveedor `mock` usa hechos de referencia para generar sus fixtures.

La rúbrica acepta las paráfrasis enumeradas, pero no es un juez semántico general: puede perder paráfrasis nuevas o negaciones complejas, y no enumera todas las posibles afirmaciones inventadas. No se modifican patrones después de ver el experimento. Las correcciones mediante revisión quedan separadas y conservan el resultado automático.

Para revisar una respuesta, cotejar cada afirmación con los incisos del XML y los hechos obligatorios, marcar omisiones, contradicciones y afirmaciones sin respaldo, y añadir un registro a `manual_reviews.jsonl`:

```json
{"run_id":"SHA256 de la corrida", "reviewer":"nombre o identificador explícito de agente", "timestamp":"ISO-8601", "reason":"incisos consultados y justificación", "fact_states":[1,0], "unsupported_claim":false}
```

La cantidad de estados debe coincidir con la pregunta. `report.py` aplica la última revisión por corrida, conserva el puntaje automático en memoria y registra hash y cantidad de revisiones aplicadas en `aggregate.json`. El JSONL crudo no se modifica. Se debe indicar si quien revisó fue un agente o una persona; una auditoría de agente no se presenta como evaluación humana independiente. La generalización a otros documentos, idiomas y tipos de pregunta requiere otro conjunto de evaluación.

Reproducción local sin red: `python experiments/prepare_data.py`. Para descargar de nuevo: añadir `--download`; comprobar el hash, porque una modificación de la fuente exige una nueva versión del experimento.
