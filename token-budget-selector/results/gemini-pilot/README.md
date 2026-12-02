# Prueba real de integración, excluida del benchmark final

Se conservan las respuestas crudas, configuración, versiones y eventos de una prueba real previa a fijar el número de hilos numéricos y el manejo de cuotas del runner final. Parte de esta prueba coincidió con validaciones locales en paralelo, por lo que sus latencias no son la comparación final controlada.

`PILOT.json` indica la cantidad de respuestas. No se mezclan con `gemini-final`, ni se usan para aprobar umbrales. Sus solicitudes sí consumieron cuota de generación. Este directorio permite auditar ese consumo y conservar los datos sin presentar la prueba como un experimento completo.
