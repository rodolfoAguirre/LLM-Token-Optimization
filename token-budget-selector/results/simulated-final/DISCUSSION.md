# Discusión — SIMULACIÓN: no representa resultados experimentales



Las decisiones del selector y las respuestas de Gemini se evalúan por separado. Los umbrales permanecen fijados; una condición que falla no se retunea dentro de este experimento.



small, B=600, n=27: ahorro de entrada 72.0%; caída de exactitud 11.1 puntos porcentuales; caída de completitud 5.6 puntos; acuerdo de hechos 100.0%; determinismo 100.0%. Resultado: sin conclusión experimental: simulación.

Preguntas con hechos omitidos o contradichos: fires-end-use (3 respuestas). Consultar respuestas y estados originales en raw.jsonl y correcciones en el log de auditoría.

medium, B=600, n=27: ahorro de entrada 94.6%; caída de exactitud 22.2 puntos porcentuales; caída de completitud 11.1 puntos; acuerdo de hechos 100.0%; determinismo 100.0%. Resultado: sin conclusión experimental: simulación.

Preguntas con hechos omitidos o contradichos: camping-distance-food (3 respuestas), fires-end-use (3 respuestas). Consultar respuestas y estados originales en raw.jsonl y correcciones en el log de auditoría.

large, B=600, n=27: ahorro de entrada 98.5%; caída de exactitud 66.7 puntos porcentuales; caída de completitud 61.1 puntos; acuerdo de hechos 100.0%; determinismo 100.0%. Resultado: sin conclusión experimental: simulación.

Preguntas con hechos omitidos o contradichos: camping-distance-food (3 respuestas), fires-end-use (3 respuestas), food-exception (3 respuestas), pets-guide-exception (3 respuestas), pets-leash (3 respuestas), pets-official-exception (3 respuestas). Consultar respuestas y estados originales en raw.jsonl y correcciones en el log de auditoría.



El cierre del grafo garantiza conservar sólo las dependencias anotadas; no garantiza recuperar cada hecho requerido por una pregunta. La cobertura léxica puede gastar el presupuesto en texto relacionado y omitir un inciso necesario. La consistencia alta puede reflejar la misma omisión en todas las repeticiones.

Knapsack optimiza relevancia aditiva y puede favorecer redundancia; cobertura descuenta ganancias repetidas. Top-k y MMR tienen una restricción distinta sobre dependencias, conservada explícitamente desde M1. Comparar calidad junto con sus violaciones y costos reales, no sólo la función objetivo.

Las esperas de cuota y la red impiden atribuir el speedup extremo de la latencia total al selector. Se publican medidas con y sin backoff, tiempos del algoritmo y construcción del índice por separado. RSS incluye memoria basal local y no informa sobre el servidor.

El conjunto pequeño y anidado, la rúbrica léxica y la auditoría parcial por agente limitan generalización y validez semántica. Las coincidencias dentro de abstenciones pueden requerir corrección registrada; no se afirma revisión humana independiente.

Próximos experimentos, con protocolo nuevo: costos por tokenizer de bloques para aprovechar B, anotación más amplia de dependencias operativas, dependencias dirigidas y relevancia semántica/aspectos de pregunta. No se incorporan los hechos gold al selector ni se ajustan los umbrales para borrar un FAIL actual.
