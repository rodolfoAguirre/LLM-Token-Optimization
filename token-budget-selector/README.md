# Selector de contexto y Gemini · TC2038

El sistema responde preguntas sobre documentos largos con `gemini-3.5-flash-lite`. Su aporte combina grafos de dependencias y optimización combinatoria: union-find agrupa reglas y excepciones declaradas; CELF asigna el presupuesto según cobertura marginal por token y compara con el mejor bloque individual.

M1–M2 dejaron TF-IDF determinista, CELF, top-k, MMR, solución exhaustiva y benchmark sintético. M3 añade verificación real del contexto, umbrales y medición de calidad. M4 añade Knapsack 0/1, Gemini, documentos oficiales, repetición, recuperación e informes. Consulte [protocolo, garantías, complejidad y diferencias con el one-pager](doc/M3_M4.md) y [fuentes, preguntas, rúbrica y revisión](data/README.md).

Enviar un documento completo a un LLM consume tokens y repite información. La pregunta de investigación es si seleccionar contexto con cobertura y dependencias reduce al menos 50% la entrada conservando exactitud y completitud dentro de cinco puntos porcentuales del baseline. El flujo es: XML oficial → fragmentos y dependencias → índice TF-IDF → bloques por union-find → selección bajo presupuesto → verificación con countTokens → prompt común → Gemini → evaluación y agregación. La evaluación completa no confirmó la hipótesis conjunta; se detallan los incumplimientos abajo.

**Estado al 2 de diciembre de 2026:** implementación verificada con 29 pruebas y 1,053 condiciones simuladas. La evaluación de Gemini está **completa: 1,053/1,053 respuestas reales**, 351 por tamaño. La reanudación conservó las 462 respuestas anteriores y agregó 591; el último intento completó las 88 pendientes desde el punto 965. Se verificaron las 1,053 condiciones previstas, sin duplicados, con 39 grupos completos de 27 respuestas emparejadas. Los tres contextos completos tienen 2,411 / 11,643 / 39,983 tokens medidos por `countTokens`. Las interrupciones históricas por cuota HTTP 429 y permisos HTTP 403 permanecen registradas; el último intento pudo generar con la misma credencial local y Google no expuso la causa de la recuperación.

En small con B=600, cobertura ahorra 73.75% y cumple exactitud, consistencia y determinismo, pero su caída de completitud de 5.56 puntos supera el umbral de 5. En medium ahorra 94.59%, con caídas de 51.85 puntos en exactitud y 11.11 en completitud. En large ahorra 98.41%, con caídas de 66.67 y 61.11 puntos, respectivamente. Los dos tamaños mayores fallan ambos objetivos de calidad; consistencia y determinismo cumplen en los tres. La evaluación experimental está completa y conserva estos incumplimientos; el ahorro de tokens no garantiza conservar la respuesta.

## Instalación y uso

Python 3.10 o posterior. Desde la raíz del repositorio en Windows:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r token-budget-selector/requirements.txt
```

En Linux/macOS: `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r token-budget-selector/requirements.txt`. `requirements-lock.txt` registra el entorno observado en Windows/Python 3.13. Cada sesión registra sus versiones y hardware.

Definir `GEMINI_API_KEY` en el entorno o copiar `.env.example` a `token-budget-selector/.env` y completar el valor localmente. El entorno tiene precedencia. Las claves se envían por cabecera, nunca en URLs; `.env` está excluido de Git y los errores se filtran.

Con el entorno activado, desde `token-budget-selector`:

```powershell
python experiments/answer.py "Where may I light a fire during high fire danger?" --workload small --method coverage --budget 600
```

Muestra respuesta, IDs, tokens, modelo y tiempo. Usa el mismo flujo que el benchmark. El selector permanece independiente de Gemini:

```python
from tokenopt.pipeline import Index
from tokenopt.selector import celf_select, knapsack_select

idx = Index(texts, edges)
inst, pool = idx.instance(query, budget=300, m=200)
selection = celf_select(inst, m=None)
context = [texts[pool[i]] for i in selection.fragments]
```

Por compatibilidad, `Index` conserva costos por palabras por defecto; el benchmark final le pasa costos del texto renderizado y verifica el contexto con `countTokens`. La garantía del selector se refiere a su costo local y las aristas declaradas, no a la calidad de respuestas.

## Reproducción M3–M4

[config/benchmark.json](config/benchmark.json) fija B=600 principal, B=150/300 restrictivos, tres repeticiones y estos umbrales del equipo, definidos antes del experimento: ahorro de entrada ≥50%, caída de exactitud ≤5 puntos porcentuales, caída de completitud ≤5 puntos porcentuales, consistencia de hechos ≥95% y determinismo de selección 100%. Se conservan los incumplimientos.

Desde `token-budget-selector`, con el entorno activado:

```powershell
python experiments/prepare_data.py
python -m pytest -q
python experiments/benchmark.py --provider mock --output results/my-simulation
python experiments/report.py results/my-simulation
python experiments/validate_selection.py results/my-simulation
python experiments/benchmark.py --provider gemini --output results/my-real-run --preflight
python experiments/benchmark.py --provider gemini --output results/my-real-run
python experiments/report.py results/my-real-run
```

Comando exacto para **reanudar** la corrida real de esta entrega desde la raíz en Windows:

```powershell
.\.venv\Scripts\python.exe token-budget-selector/experiments/benchmark.py --provider gemini --output token-budget-selector/results/gemini-final
.\.venv\Scripts\python.exe token-budget-selector/experiments/report.py token-budget-selector/results/gemini-final
```

Repetir la orden omite éxitos y retoma fallas. `--max-runs 10` limita una invocación. En la reanudación del 2 de diciembre se usaron bloques de `--max-runs 50` para volver a intentar pronto condiciones que agotaron reintentos temporales; ese límite controla la invocación y no cambia la identidad ni el protocolo del experimento. `--questions fires-unattended --workloads small` permite un piloto en otra carpeta. Configuración, datos, código y prompt tienen hashes; cambiarlos exige otra carpeta. Hay recuperación de escrituras truncadas y bloqueo contra escritores concurrentes.

Se comparan full, Knapsack, cobertura, top-k y MMR con nueve preguntas, tres cargas reales anidadas (41/167/522 fragmentos) y tres repeticiones. Full se genera una vez por pregunta/repetición/tamaño y se comparte entre los tres B: **1,053 respuestas** planificadas. Se ejecuta secuencialmente y con un hilo numérico; la preparación del índice se mide aparte.

La API recibe el mismo prompt y generación en todos los métodos. Se le pide usar sólo contexto, citar IDs y abstenerse si falta información. `getModel` verifica métodos y límites; `modelVersion` registra la versión observada. Se omiten temperature/topP/topK/candidateCount conforme a la documentación actual; no se presupone determinismo de Gemini. El costo local es una estimación por bytes; `countTokens` verifica el contexto exacto y cualquier reparación elimina bloques completos. El ahorro se calcula con `usageMetadata.promptTokenCount`, incluyendo instrucciones y pregunta.

Las cuotas HTTP 429 se registran con identificadores filtrados y se respeta RetryInfo. Una cuota diaria reconocida o fallas persistentes detienen la corrida; no se cambia de modelo ni se activa facturación automáticamente. Un resultado incompleto se mantiene **PENDING** hasta contar con todas sus repeticiones y baselines. Una simulación siempre es **SIMULATED_ONLY**.

## Resultados y póster

- [Guía en español para entender y explicar el proyecto, con gráficas](../Documento_explicacion_implementacion_equipo5.pdf).
- [Póster A0 en PDF](../output/pdf/Poster_A0_Seleccion_Contexto.pdf) y [PPTX editable para importar a Canva](../output/presentations/Poster_A0_Seleccion_Contexto_Canva.pptx). El PDF es una exportación a 192 dpi del diseño editable; debe contrastarse con la plantilla oficial de Canvas antes de entregar.
- [Resultados reales y cumplimiento por tamaño/presupuesto](results/gemini-final/REPORT.md).
- [Discusión de resultados, incumplimientos y limitaciones](results/gemini-final/DISCUSSION.md).
- [Pruebas, determinismo local y repetición del benchmark original](results/VALIDATION.md).
- [Integridad de las 1,053 respuestas, condiciones previstas y protocolo congelado](results/gemini-final/integrity_check.json).
- [Validación compacta de los selectores y del pipeline simulado](results/selection_validation.json). Conserva 324 condiciones locales y el resumen del fixture; no es evidencia de calidad de Gemini. Las salidas simuladas completas y los pilotos se retiraron del árbol de entrega; pueden reproducirse con los comandos anteriores. El respaldo local de la limpieza está excluido de Git.
- `manifest.json`: protocolo/hashes; `sessions.jsonl`: hardware/software/modelo; `workload_sizes.jsonl`: tamaños reales; `raw.jsonl`: respuestas y métricas; `errors.jsonl`: fallas cuando las haya.
- [Tamaños originales y renderizados](results/document_sizes.csv) y [tokens reales de los tres contextos](results/document_tokens_gemini.json). Se reproducen con `python experiments/source_sizes.py` y `python experiments/measure_tokens.py`; el segundo sólo cuenta tokens, sin generar respuestas.
- `aggregate.json`: medias, DE muestral, medianas, p95 y umbrales; `poster_table.csv`: tabla completa; `poster_primary.csv`: condición principal B=600 y full para el póster; `question_types.csv`: calidad por tipo de pregunta.
- `quality_by_budget` y `resources_by_size`: SVG vectorial y PNG para el informe y el póster A0. El póster incluye autoría, afiliación, cuatro gráficas y los resultados negativos de calidad; la coincidencia con la plantilla oficial no se ha verificado.

Se separan exactitud, completitud, consistencia de hechos y determinismo de IDs/orden. Se miden entrada, salida y pensamiento, latencia del selector/recuperación/verificación/LLM/total, RSS local, costo estimado, speedup y throughput. Las barras son DE entre preguntas y repeticiones, no intervalos de confianza independientes. La memoria del servidor es desconocida; la RSS se muestrea cada 10 ms. La construcción inicial, fallas definitivas y cache de conteos se documentan aparte; no se atribuyen al selector los efectos de la red o la reanudación.

La revisión registrada en `data/manual_reviews.jsonl` identifica explícitamente persona o agente y conserva el resultado automático crudo. La rúbrica léxica acepta variantes prefijadas y detecta contradicciones enumeradas; puede perder paráfrasis nuevas, negaciones complejas o afirmaciones sin respaldo. Una auditoría de agente no es revisión humana independiente. El conjunto tiene nueve preguntas en inglés de un reglamento y no demuestra generalización a otros dominios.

La [revisión de requisitos](results/VALIDATION.md#revisión-de-la-rúbrica--4-de-diciembre-de-2026) distingue evidencia técnica, umbrales que fallan y aspectos pendientes de verificar fuera del repositorio. Tener el benchmark completo no equivale a cumplir todos los objetivos ni a tener entregados examen, defensa y archivos en Canvas.

## Pruebas y benchmark de M1–M2

Desde `token-budget-selector`:

```powershell
python -m pytest -q
python tests/test_selector.py
python experiments/run.py
```

El benchmark sintético conserva su interfaz y escribe `results/results.json` y `results/fig.pdf`; sus cifras miden selección, no respuestas del LLM. Fijar `OPENBLAS_NUM_THREADS=1` y `OMP_NUM_THREADS=1` antes de ejecutarlo permite comparar tiempos con un hilo. La verificación de esta entrega se guardó aparte para no sobrescribir la evidencia histórica.

Las pruebas cubren submodularidad, presupuesto/cierre, CELF frente a greedy, cota empírica, mejor singleton, Knapsack con óptimos conocidos y fuerza bruta aditiva, empates, casos vacíos, bloques que no caben, determinismo, integridad de datos, paráfrasis/contradicciones, reanudación, bloqueo de escritores, secretos, cuotas y estados de cumplimiento.

Las limitaciones principales son dependencias manuales simétricas, sobreagrupamiento bajo presión, relevancia léxica, costos estimados que pueden subutilizar B y falta de invariancia ante permutaciones. Top-k/MMR conservan posibles violaciones de dependencias de M1 y las reportan. La cota de cobertura no garantiza calidad de Gemini ni se conserva necesariamente tras reparar el presupuesto real. Mejoras futuras: costos reales por bloque, relaciones dirigidas, deduplicación con herencia de aristas y embeddings semánticos; cada variante necesita su protocolo previo y comparación separada.
