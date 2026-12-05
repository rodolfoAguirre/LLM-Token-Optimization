# LLM-Token-Optimization · TC2038

Sistema que responde preguntas sobre documentos largos con Gemini 3.5 Flash-Lite. Su aporte es seleccionar contexto mediante grafos de dependencias y optimización de cobertura bajo un presupuesto, conservando juntas reglas y excepciones declaradas.

La implementación, instalación, reproducción y estado de M3–M4 están en [token-budget-selector/README.md](token-budget-selector/README.md). El selector es independiente de la API y el benchmark sintético de M1–M2 continúa disponible.

- [Protocolo, garantías, complejidad y diferencias con el one-pager](token-budget-selector/doc/M3_M4.md)
- [Configuración fija de M3](token-budget-selector/config/benchmark.json)
- [Fuentes reales, preguntas, rúbrica y auditoría](token-budget-selector/data/README.md)
- [Resultados reales y estado de los umbrales](token-budget-selector/results/gemini-final/REPORT.md)
- [Guía en español del proyecto, implementación y resultados con gráficas](Documento_explicacion_implementacion_equipo5.pdf)
- [Póster A0 en PDF](output/pdf/Poster_A0_Seleccion_Contexto.pdf) y [versión editable para Canva](output/presentations/Poster_A0_Seleccion_Contexto_Canva.pptx)
- [Pruebas y revisión de la rúbrica](token-budget-selector/results/VALIDATION.md)
- [Validación de decisiones locales; las respuestas del pipeline de prueba eran simuladas](token-budget-selector/results/selection_validation.json)

La condición principal usa 600 tokens de contexto; 150 y 300 prueban presión de recursos. Se comparan documento completo, Knapsack 0/1, cobertura, top-k y MMR, con nueve preguntas, tres tamaños y tres repeticiones: **1,053/1,053 respuestas reales completas**, compartiendo el baseline completo entre presupuestos.

La hipótesis conjunta de ahorro y preservación de calidad **no se confirmó**: cobertura con B=600 ahorra 73.75–98.41% de entrada, pero falla completitud en los tres tamaños y exactitud en medium/large. La consistencia de hechos y el determinismo cumplen. Se conservan los FAIL y sus respuestas originales. El PDF tiene tamaño A0; falta contrastarlo con la plantilla oficial de Canvas y verificar por separado publicación del repositorio, entrega, examen y defensa. La evidencia técnica no permite afirmar cumplimiento total de la evaluación.
