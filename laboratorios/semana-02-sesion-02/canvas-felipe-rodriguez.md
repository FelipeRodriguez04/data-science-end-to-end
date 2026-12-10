# Canvas de viabilidad y riesgos de ECU911

**Felipe Rodríguez · Semana 2, sesión 2**

1. **Problema y usuario.** El equipo de planificación necesita anticipar picos de demanda para revisar la capacidad por cantón.
2. **Predicción.** Al cierre del día t, estimar el volumen diario de emergencias de cada cantón en t+3. La versión de alertas identificaría demanda alta a t+3 y t+7 con umbrales históricos calculados en entrenamiento.
3. **Datos.** Disponible, histórico agregado de ECU911 con conteos por cantón y fecha. Disponible, calendario de feriados. Por confirmar, la latencia del dato diario operativo y los registros de cobertura de turnos que servirían para evaluar el efecto.
4. **Acción.** El responsable revisa si debe reforzar la cobertura de los cantones con mayor riesgo antes de cerrar las asignaciones.
5. **Juicio.** El modelo ordena alertas. Planificación decide la acción según capacidad, eventos locales y el costo de mover recursos. Un piloto revisaría la demanda que supere el P90 histórico del cantón.
6. **Resultado.** Comparar con la planificación habitual el número de días de alta demanda con cobertura suficiente y el número de refuerzos innecesarios. Medir además MAE y subestimaciones frente a la mediana histórica durante la evaluación técnica.
7. **Riesgos.**
   - **Disponibilidad.** El supuesto es que los conteos están listos antes del cierre de turnos. Se comprueba midiendo la demora de publicación frente al momento de decidir. Si el dato llega después, la propuesta pierde utilidad operativa.
   - **Cambios de registro.** El supuesto es que los conteos son comparables entre fechas. Una caída persistente por cantón, campos nuevos o una brecha inesperada contra el agregado publicado activarían una revisión. El riesgo es confundir un cambio de reporte con una reducción de demanda.

[Histórico agregado y alcance de la práctica](../../psets/proyecto/README.md)
