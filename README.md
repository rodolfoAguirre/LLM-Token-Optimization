# LLM-Token-Optimization · TC2038

Sistema que responde preguntas sobre documentos largos con Gemini 3.5 Flash-Lite. Su aporte es seleccionar contexto mediante grafos de dependencias y optimización de cobertura bajo un presupuesto, conservando juntas reglas y excepciones declaradas.

La implementación, instalación, reproducción y estado de M3–M4 están en [token-budget-selector/README.md](token-budget-selector/README.md). El selector es independiente de la API y el benchmark sintético de M1–M2 continúa disponible.

- [Protocolo, garantías, complejidad y diferencias con el one-pager](token-budget-selector/doc/M3_M4.md)
- [Configuración fija de M3](token-budget-selector/config/benchmark.json)
- [Fuentes reales, preguntas, rúbrica y auditoría](token-budget-selector/data/README.md)
- [Resultados reales y estado de los umbrales](token-budget-selector/results/gemini-final/REPORT.md)
- [Guía en español del proyecto, implementación y resultados con gráficas](output/pdf/Explicacion_proyecto_LLM_Token_Optimization.pdf)
- [Validación simulada: no es evidencia de calidad de Gemini](token-budget-selector/results/simulated-final/REPORT.md)

La condición principal usa 600 tokens de contexto; 150 y 300 prueban presión de recursos. Se comparan documento completo, Knapsack 0/1, cobertura, top-k y MMR, con nueve preguntas, tres tamaños y tres repeticiones: 1,053 respuestas planificadas, compartiendo el baseline completo entre presupuestos. El informe marca PENDING cuando faltan respuestas reales o sus baselines; nunca convierte una simulación en resultado experimental.
