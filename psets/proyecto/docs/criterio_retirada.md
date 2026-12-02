# Criterio de retirada del pronóstico de ECU911 a t+3

El pronóstico estima el volumen de emergencias por cantón y día para apoyar la revisión de cobertura. Planificación conserva la decisión sobre dotación. Los umbrales de esta política son iniciales y se interpretan con los períodos y la cobertura definidos abajo.

## Qué reemplaza al pronóstico

Al retirar una versión, Operaciones deja de publicar sus pronósticos en el tablero de planificación y marca las salidas pendientes como suspendidas. Planificación pasa a una revisión manual de cobertura con los conteos oficiales recientes y el calendario de eventos conocidos. Si lo necesita, usa la mediana histórica del PSet 3 como referencia, etiquetada como línea base. Se pierde una estimación diaria específica para cada cantón a tres días y aumenta el trabajo de revisión. En la prueba temporal, la mediana tuvo un MAE de 36,63 frente a 5,63 del bosque, en emergencias por cantón y día.

## Señales y respuesta

Se evalúan semanas completas de lunes a domingo por **fecha objetivo y versión**, una vez vencido el plazo de cierre de los siete días y con verdad para al menos el 95 % de los pronósticos vencidos. Una semana insuficiente interrumpe la cuenta de semanas consecutivas y se comunica como pendiente al equipo de datos. Para evitar contar reintentos, antes de ejecutar el reporte se conserva el evento con el `momento_utc` más reciente de cada combinación de versión, cantón y fecha objetivo. Para el PSI se toma una lectura al cierre de cada lote con una ventana completa de 224 predicciones.

| Respuesta | Métrica, umbral y persistencia | Riesgo y motivo del plazo | Quién decide y a quién avisa |
|---|---|---|---|
| Revisar entradas | PSI **> 0,35** en `n_emergencias` o `media_prev_7d`, en **1 lote diario completo**. | Un cambio de mezcla o una carga defectuosa puede afectar la cobertura. Un lote basta para investigar faltantes, distribución y duplicados mientras llega la verdad. | La persona responsable de monitoreo abre la revisión y avisa a ingeniería de datos y a Planificación. |
| Ajustar | Costo asimétrico global **> 14,54** en **1 semana completa evaluable**. La referencia temporal fue 11,63. | Subestimar pesa tres veces más que sobreestimar porque puede dejar turnos con cobertura insuficiente. Una semana permite preparar y comparar un ajuste antes de que se repita el daño. | La persona responsable del modelo decide si corrige datos, recalibra o propone un nuevo entrenamiento. Informa a Planificación y a Operaciones. |
| Revisar un grupo | Costo asimétrico **> 67,57** en **1 semana completa** en los 23 cantones de mayor demanda histórica. Se exige **al menos 140 pares cantón-día distintos con conteo observado** y cobertura del grupo de al menos 95 %. | El error concentrado puede afectar la planificación de cobertura de esos cantones aunque el promedio general parezca aceptable. Una semana con suficientes pares permite examinar pronto los casos de subestimación. | Planificación y la persona responsable del modelo revisan los errores con las coordinaciones de los cantones afectados. Esas coordinaciones pueden solicitar la revisión de días concretos. |
| Retirar | MAE global **> 7,73** durante **2 semanas completas evaluables consecutivas**. La referencia de validación temporal fue 6,18. | Los errores persistentes aumentan el riesgo de preparar capacidad insuficiente o asignarla innecesariamente. Dos semanas dan margen para distinguir un episodio puntual de un deterioro sostenido. | La jefatura de Operaciones decide el retiro. El equipo del servicio suspende la publicación y avisa a Planificación, a ingeniería de datos y a las coordinaciones cantonales afectadas. |

El costo asimétrico es `3 × subestimación + sobreestimación`, en unidades de costo relativo. El grupo se fija con el decil superior del conteo diario medio **en entrenamiento**, como en la simulación de Semana 14. Para medirlo se filtra el JSONL por esos códigos de cantón y se aplica el mismo cruce por cantón y fecha objetivo que usa `monitoreo.desempeno`. En la prueba histórica, el grupo obtuvo costo medio **54,05** y subestimación media **12,80**, frente a **6,06** y **1,52** en los otros cantones. El umbral de **67,57** corresponde a un 25 % sobre la referencia del grupo. Se esperan 161 pares para los 23 cantones en siete días. El mínimo de 140 evita juzgar el grupo con unos pocos cantones o días si faltó emitir parte del lote.

Si coinciden varias señales, el retiro tiene prioridad y las revisiones aportan evidencia para la recuperación. El registro del incidente conserva fechas, versión, métricas, cobertura, motivo de la decisión y plan de retorno.

## Condiciones para volver a publicar

El equipo del modelo valida la versión candidata en un período posterior reservado y la ejecuta en paralelo durante dos semanas completas evaluables. Debe quedar en **MAE ≤ 7,73**, **costo global ≤ 14,54** y **costo del grupo ≤ 67,57**, con la cobertura y el mínimo definidos arriba. También debe mejorar el reemplazo operativo o la mediana de referencia en MAE y costo global sobre los mismos pares. El equipo prueba la API, el registro de predicciones, las métricas y el retiro de la versión. Operaciones autoriza el retorno tras revisar los resultados con Planificación. El servicio registra la versión promovida y su corrida de MLflow.

## Evidencia y punto ciego

En la reproducción de Semana 13 hubo tres pronósticos evaluados en cada una de dos semanas distintas. Los MAE fueron 135,48 y 154,04, pero las muestras cubrían un solo día objetivo por semana y no alcanzan para aplicar las reglas semanales. En Semana 14, el PSI disparó la revisión de entradas en **172 de 377 lotes simulados** con más solicitudes de cantones de alta demanda y en **0 de 377 lotes históricos**. Esto comprueba la señal bajo la perturbación simulada.

Un pico en un cantón de baja demanda puede quedar diluido en el MAE y el costo globales. Si además las distribuciones de las dos entradas vigiladas siguen estables y el cantón está fuera del grupo priorizado, las cuatro reglas pueden pasar por alto una subestimación importante para esa comunidad.

[Monitoreo de ECU911](monitoreo.md) · [Despliegue y versionado](despliegue.md)
