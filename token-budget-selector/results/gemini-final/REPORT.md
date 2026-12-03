# Resultados reales de Gemini

Respuestas: 1053/1053. Versiones: gemini-3.5-flash-lite.
Versión en getModel: 3.5-flash-lite-07-2026. Costo estándar estimado (no factura): 0.6048728 USD.
Eventos de error API: 121. Revisiones registradas aplicadas: 66.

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
| medium | full | full | 27 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | FAIL/PASS/PASS/PASS/PASS |
| medium | knapsack | 150 | 27 | 40.7 | 50.0 | 98.0 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | knapsack | 300 | 27 | 74.1 | 87.0 | 96.7 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | knapsack | 600 | 27 | 55.6 | 88.9 | 94.3 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | coverage | 150 | 27 | 11.1 | 33.3 | 98.1 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | coverage | 300 | 27 | 33.3 | 38.9 | 96.8 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | coverage | 600 | 27 | 48.1 | 88.9 | 94.6 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | top-k | 150 | 27 | 55.6 | 72.2 | 97.9 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | top-k | 300 | 27 | 77.8 | 87.0 | 96.9 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | top-k | 600 | 27 | 77.8 | 88.9 | 94.5 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | MMR | 150 | 27 | 44.4 | 55.6 | 98.0 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | MMR | 300 | 27 | 77.8 | 87.0 | 96.9 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| medium | MMR | 600 | 27 | 77.8 | 85.2 | 94.7 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | full | full | 27 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | FAIL/PASS/PASS/PASS/PASS |
| large | knapsack | 150 | 27 | 37.0 | 50.0 | 99.4 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | knapsack | 300 | 27 | 66.7 | 83.3 | 99.1 | 88.9 | 100.0 | PASS/FAIL/FAIL/FAIL/PASS |
| large | knapsack | 600 | 27 | 70.4 | 88.9 | 98.3 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | coverage | 150 | 27 | 22.2 | 27.8 | 99.4 | 92.6 | 100.0 | PASS/FAIL/FAIL/FAIL/PASS |
| large | coverage | 300 | 27 | 22.2 | 33.3 | 99.1 | 92.6 | 100.0 | PASS/FAIL/FAIL/FAIL/PASS |
| large | coverage | 600 | 27 | 33.3 | 38.9 | 98.4 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | top-k | 150 | 27 | 55.6 | 72.2 | 99.4 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | top-k | 300 | 27 | 77.8 | 85.2 | 99.1 | 96.3 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | top-k | 600 | 27 | 77.8 | 88.9 | 98.5 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | MMR | 150 | 27 | 55.6 | 66.7 | 99.4 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | MMR | 300 | 27 | 66.7 | 77.8 | 99.1 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |
| large | MMR | 600 | 27 | 66.7 | 83.3 | 98.5 | 100.0 | 100.0 | PASS/FAIL/FAIL/PASS/PASS |

La variabilidad (DE muestral, mediana y p95), recursos, speedup y throughput están en aggregate.json y poster_table.csv.
La memoria es RSS local muestreada cada 10 ms; no mide memoria del servidor. Las latencias totales incluyen verificaciones de tokens; el índice es caliente y su construcción se registra aparte.
Los límites de la API afectan latencia y throughput. Se publica api_backoff_ms y speedup también sin esas esperas registradas; ninguna de las dos comparaciones demuestra por sí sola aceleración causal del algoritmo.
Top-k y MMR conservan su comportamiento de M1 y pueden romper dependencias; consulte broken_dependency_answers.
La consistencia también cuenta omisiones repetidas: evalúese junto a exactitud y completitud.
Costos: estimación con tarifa estándar versionada; puede haber uso facturado en fallas sin metadatos. No se imputan tokens reales a una simulación.
Cambios de credencial, cuando existen, se registran sin secretos en session_notes.jsonl. El proyecto y su nivel de facturación no son observables por el benchmark; los límites, la latencia y el caché pueden variar entre sesiones.
Las barras muestran DE entre preguntas y repeticiones, no intervalos de confianza independientes.

![Calidad por presupuesto](quality_by_budget.png)

![Recursos por tamaño](resources_by_size.png)
