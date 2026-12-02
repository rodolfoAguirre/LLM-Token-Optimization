# Resultados reales de Gemini

**Corrida incompleta por cuota diaria de generación HTTP 429. Faltan 591 respuestas.** Identificador: GenerateRequestsPerDayPerProjectPerModel-FreeTier. Reanudar con la misma orden después de restablecer o ampliar la cuota; no se repiten éxitos guardados.

Respuestas: 462/1053. Versiones: gemini-3.5-flash-lite.
Versión en getModel: 3.5-flash-lite-07-2026. Costo estándar estimado (no factura): 0.16225576 USD.
Eventos de error API: 32. Revisiones registradas aplicadas: 38.

Umbrales fijados antes de correr; B=600 es la condición principal. Los resultados parciales no reciben PASS.

| Tamaño | Método | B | n | Exactitud % | Completitud % | Ahorro entrada % | Consistencia % | Determinismo % | Umbrales (ahorro/exact./compl./consist./determ.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| small | full | full | 27 | 92.6 | 100.0 | 0.0 | 100.0 | 100.0 | FAIL/PASS/PASS/PASS/PASS |
| small | knapsack | 150 | 27 | 25.9 | 38.9 | 90.9 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| small | knapsack | 300 | 27 | 66.7 | 87.0 | 85.4 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| small | knapsack | 600 | 27 | 77.8 | 87.0 | 73.5 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| small | coverage | 150 | 27 | 25.9 | 33.3 | 90.9 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| small | coverage | 300 | 27 | 66.7 | 83.3 | 85.1 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| small | coverage | 600 | 27 | 88.9 | 94.4 | 73.8 | 100.0 | 100.0 | PASS/PASS/FAIL/PASS/PASS |
| small | top-k | 150 | 27 | 44.4 | 61.1 | 90.6 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| small | top-k | 300 | 27 | 77.8 | 85.2 | 85.5 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| small | top-k | 600 | 27 | 88.9 | 94.4 | 74.4 | 100.0 | 100.0 | PASS/PASS/FAIL/PASS/PASS |
| small | MMR | 150 | 27 | 48.1 | 61.1 | 90.4 | 92.6 | 100.0 | PASS/FAIL/FAIL/FAIL/PASS |
| small | MMR | 300 | 27 | 77.8 | 88.9 | 85.4 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| small | MMR | 600 | 27 | 88.9 | 94.4 | 75.0 | 100.0 | 100.0 | PASS/PASS/FAIL/PASS/PASS |
| medium | full | full | 9 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | knapsack | 150 | 7 | 42.9 | 50.0 | 97.9 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | knapsack | 300 | 9 | 77.8 | 88.9 | 96.7 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | knapsack | 600 | 5 | 80.0 | 90.0 | 94.1 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | coverage | 150 | 5 | 20.0 | 30.0 | 98.0 | 100.0 | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | coverage | 300 | 12 | 41.7 | 54.2 | 96.8 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | coverage | 600 | 8 | 37.5 | 87.5 | 94.7 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | top-k | 150 | 11 | 45.5 | 68.2 | 97.9 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | top-k | 300 | 8 | 62.5 | 75.0 | 96.8 | 75.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | top-k | 600 | 11 | 81.8 | 90.9 | 94.6 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | MMR | 150 | 6 | 16.7 | 25.0 | 97.9 | 100.0 | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | MMR | 300 | 13 | 92.3 | 96.2 | 96.9 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| medium | MMR | 600 | 7 | 85.7 | 92.9 | 94.6 | 100.0 | 100.0 | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | full | full | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | knapsack | 150 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | knapsack | 300 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | knapsack | 600 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | coverage | 150 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | coverage | 300 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | coverage | 600 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | top-k | 150 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | top-k | 300 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | top-k | 600 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | MMR | 150 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | MMR | 300 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |
| large | MMR | 600 | 0 | — | — | — | — | — | PENDING/PENDING/PENDING/PENDING/PENDING |

La variabilidad (DE muestral, mediana y p95), recursos, speedup y throughput están en aggregate.json y poster_table.csv.
La memoria es RSS local muestreada cada 10 ms; no mide memoria del servidor. Las latencias totales incluyen verificaciones de tokens; el índice es caliente y su construcción se registra aparte.
Los límites de la API afectan latencia y throughput. Se publica api_backoff_ms y speedup también sin esas esperas registradas; ninguna de las dos comparaciones demuestra por sí sola aceleración causal del algoritmo.
Top-k y MMR conservan su comportamiento de M1 y pueden romper dependencias; consulte broken_dependency_answers.
La consistencia también cuenta omisiones repetidas: evalúese junto a exactitud y completitud.
Costos: estimación con tarifa estándar versionada; puede haber uso facturado en fallas sin metadatos. No se imputan tokens reales a una simulación.
Las barras muestran DE entre preguntas y repeticiones, no intervalos de confianza independientes.

![Calidad por presupuesto](quality_by_budget.png)

![Recursos por tamaño](resources_by_size.png)
