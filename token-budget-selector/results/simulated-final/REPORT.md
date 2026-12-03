# SIMULACIÓN: no representa resultados experimentales

Respuestas: 1053/1053. Versiones: SIMULATED-mock-v1.
Versión en getModel: mock-v1. Costo estándar estimado (no factura): None USD.
Eventos de error API: 0. Revisiones registradas aplicadas: 0.

Umbrales fijados antes de correr; B=600 es la condición principal. Los resultados parciales no reciben PASS.

| Tamaño | Método | B | n | Exactitud % | Completitud % | Ahorro entrada % | Consistencia % | Determinismo % | Umbrales (ahorro/exact./compl./consist./determ.) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| small | full | full | 27 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | knapsack | 150 | 27 | 44.4 | 50.0 | 88.3 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | knapsack | 300 | 27 | 77.8 | 88.9 | 82.9 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | knapsack | 600 | 27 | 77.8 | 88.9 | 72.1 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | coverage | 150 | 27 | 33.3 | 38.9 | 88.4 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | coverage | 300 | 27 | 77.8 | 83.3 | 83.1 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | coverage | 600 | 27 | 88.9 | 94.4 | 72.0 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | top-k | 150 | 27 | 55.6 | 72.2 | 88.3 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | top-k | 300 | 27 | 77.8 | 88.9 | 82.9 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | top-k | 600 | 27 | 88.9 | 94.4 | 72.1 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | MMR | 150 | 27 | 55.6 | 72.2 | 88.3 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | MMR | 300 | 27 | 77.8 | 88.9 | 82.7 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| small | MMR | 600 | 27 | 88.9 | 94.4 | 72.2 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | full | full | 27 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | knapsack | 150 | 27 | 44.4 | 50.0 | 97.7 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | knapsack | 300 | 27 | 77.8 | 88.9 | 96.6 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | knapsack | 600 | 27 | 77.8 | 88.9 | 94.6 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | coverage | 150 | 27 | 22.2 | 27.8 | 97.7 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | coverage | 300 | 27 | 33.3 | 38.9 | 96.7 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | coverage | 600 | 27 | 77.8 | 88.9 | 94.6 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | top-k | 150 | 27 | 66.7 | 83.3 | 97.7 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | top-k | 300 | 27 | 77.8 | 88.9 | 96.7 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | top-k | 600 | 27 | 77.8 | 88.9 | 94.6 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | MMR | 150 | 27 | 77.8 | 88.9 | 97.7 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | MMR | 300 | 27 | 77.8 | 88.9 | 96.7 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| medium | MMR | 600 | 27 | 77.8 | 88.9 | 94.6 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | full | full | 27 | 100.0 | 100.0 | 0.0 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | knapsack | 150 | 27 | 44.4 | 50.0 | 99.4 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | knapsack | 300 | 27 | 77.8 | 88.9 | 99.1 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | knapsack | 600 | 27 | 77.8 | 88.9 | 98.5 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | coverage | 150 | 27 | 22.2 | 22.2 | 99.4 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | coverage | 300 | 27 | 22.2 | 27.8 | 99.1 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | coverage | 600 | 27 | 33.3 | 38.9 | 98.5 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | top-k | 150 | 27 | 66.7 | 83.3 | 99.4 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | top-k | 300 | 27 | 77.8 | 88.9 | 99.1 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | top-k | 600 | 27 | 77.8 | 88.9 | 98.5 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | MMR | 150 | 27 | 66.7 | 83.3 | 99.4 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | MMR | 300 | 27 | 66.7 | 83.3 | 99.1 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |
| large | MMR | 600 | 27 | 66.7 | 83.3 | 98.5 | 100.0 | 100.0 | SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY/SIMULATED_ONLY |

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
