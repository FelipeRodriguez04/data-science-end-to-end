# Mapa del ciclo de vida de Google Flu Trends

**Caso B · Felipe Rodríguez · Resolución individual**

| Fase | Qué hizo el equipo y qué evidencia lo sustenta |
| --- | --- |
| Formular | Estimó semanalmente la proporción de visitas por síntomas de influenza para anticipar unas dos semanas al reporte de los CDC. |
| Conseguir y preparar datos | Usó búsquedas de Google y 1.152 observaciones históricas de los CDC. |
| Construir features | Seleccionó 45 términos entre unos 50 millones y descartó manualmente indicadores estacionales como el baloncesto escolar. |
| Desarrollar y evaluar | Ajustó el modelo a la serie de los CDC. Un estudio de 2010 encontró que apenas mejoraba la proyección basada en datos de los CDC de dos semanas antes. |
| Desplegar | Lanzó el estimador en 2008. Tras no detectar la pandemia de H1N1, Google actualizó el algoritmo en 2009. |
| Monitorear | La comparación con los reportes de los CDC mostró sobreestimaciones en 100 de 108 semanas entre 2011 y 2013. |
| Comunicar | Google anunció cambios al modelo en octubre de 2013 y dejó de publicar las estimaciones en agosto de 2015. |

La falla se originó en la selección y validación de features. El caso describe búsquedas que coincidían con la temporada sin medir influenza. H1N1, fuera del patrón, permitió detectar la fragilidad en 2009. Los cambios posteriores del buscador también pudieron cambiar el vínculo entre búsquedas y síntomas.

Habría vuelto a la validación temporal, comparado cada semana con una línea base que usara los últimos datos disponibles de los CDC y suspendido la publicación automática tras una degradación sostenida. [Caso y evidencias](casos/caso-b-google-flu-trends.md)
