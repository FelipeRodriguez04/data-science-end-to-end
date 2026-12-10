# Semana 13, Sesión 2: Monitoreo en producción I: métricas de rendimiento

> Objetivo de la sesión: definir las métricas de monitoreo del modelo de tu proyecto en producción, distinguiendo métricas de sistema (latencia, disponibilidad) de métricas de modelo (desempeño).

**Lectura previa de esta sesión:** ["Machine learning model monitoring: Best practices"](https://www.datadoghq.com/blog/ml-model-monitoring-in-production-best-practices/), Datadog.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 8: Data Distribution Shifts and Monitoring.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los laboratorios de hoy son scripts. El Ejercicio 1 no necesita levantar uvicorn: `simular_noviembre.py` le manda las peticiones al servicio con `TestClient`, como las pruebas.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿por qué no alcanza con vigilar la salud y el volumen de peticiones del servicio? ¿Qué hay que medir además?**

Un servicio puede responder rápido y predecir mal. También mediría error, cobertura y costo una vez que llega la verdad.

**El artículo dice que la verdad (ground truth) a veces llega con demora, o no llega. ¿Qué propone medir mientras tanto?**

Mientras llega la verdad, vigilaría la distribución de entradas y scores, faltantes y la proporción superando el umbral.

## Pregunta de apertura

Tu servicio responde en unos milisegundos, `/salud` dice que todo está bien, y cada tarifa dice qué versión la calculó. ¿Qué le pasa a un modelo que responde rápido pero cada vez peor? ¿Cómo te enterarías?

El estado HTTP y la latencia miden operación técnica. El desempeño predictivo requiere los cobros reales.

## Ejercicio 1: la tarifa, instrumentada

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). Es el servicio de la tarifa con la versión 1 del modelo (la red de 64 neuronas), ahora con dos agregados. Un middleware (una función que corre alrededor de cada petición) mide cuánto tarda cada predicción y con qué código responde; `/metricas` resume esas mediciones. Y cada predicción queda guardada en `predicciones.jsonl`, con un identificador que la app guarda junto al viaje. [`simular_noviembre.py`](./starter/ejercicio1/simular_noviembre.py) manda al servicio los 1156 viajes de noviembre y escribe `cobros.csv`, lo que el sistema de cobros anotó al terminar cada viaje: el identificador de la predicción y la tarifa cobrada (no lo modifiques). [`desempeno.py`](./starter/ejercicio1/desempeno.py) une las dos cosas y calcula el error por semana. Los 4 `TODO`: medir la latencia, resumir las métricas, guardar cada predicción y calcular el error por semana.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python entrenar.py
python simular_noviembre.py
python desempeno.py
pytest -v
```

**Respuesta 1 (antes de los TODO):** los 1156 viajes recibieron su tarifa. ¿Qué dicen `/metricas` y `desempeno.py`? ¿Qué podrías afirmar sobre el servicio en noviembre?

Antes de instrumentar, la API entregaba tarifas, pero las peticiones exitosas solo demostraban disponibilidad. Sin unir predicciones con cobros no se puede afirmar cuál fue el MAE.

**Respuesta 2 (TODO 1 y 2):** antes de correr la simulación, ¿qué latencia p95 esperas, y cuántos errores de validación? ¿Esperas que la latencia cambie entre la primera y la última semana del mes?

Esperaba p95 de pocos milisegundos en una prueba local y tres errores de validación preparados por el simulador. La latencia puede variar con máquina y carga.

**Respuesta 3 (TODO 3):** el servicio devuelve `id_prediccion` y lo guarda en el registro. ¿Para qué lo necesita el sistema de cobros? ¿Qué pasaría si solo se guardaran la fecha y la tarifa estimada?

El ID une cada predicción con su tarifa cobrada, aunque coincidan horas o tarifas estimadas entre varios viajes.

**Respuesta 4 (TODO 4):** el MAE en prueba de la versión 1 fue 1.17. Antes de correr `desempeno.py`, ¿qué esperas para cada semana de noviembre?

Esperaba MAE cerca de 1,17 si noviembre se parecía al conjunto de prueba. La simulación permite verificar esa hipótesis por semana.

**Lo que mostró el monitoreo:**

1.159 peticiones, 3 errores de validación y 0 de servidor. El p95 local fue 10,48 ms. El MAE de las semanas del 2, 9, 16 y 23 de noviembre fue 1,179, 1,340, 4,292 y 4,304.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Respuesta individual de repaso.

**Tu razonamiento:**

La latencia y los códigos de error responden por el sistema. El MAE verificado contra cobros responde por la calidad del modelo.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Actividad de discusión en clase. Queda documentado el razonamiento individual.

## Ejercicio 2: el fraude, cuando la verdad tarda tres semanas

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El servicio de fraude guardó los 5874 pagos que evaluó en noviembre en [`predicciones_fraude.csv`](./starter/ejercicio2/predicciones_fraude.csv): la probabilidad, si mandó el pago a revisión y cuánto tardó. Un fraude se confirma cuando el titular de la tarjeta reclama el cobro, entre 2 y 21 días después; los confirmados están en [`contracargos.csv`](./starter/ejercicio2/contracargos.csv). Hoy es 14 de diciembre. [`monitoreo_fraude.py`](./starter/ejercicio2/monitoreo_fraude.py) arma el reporte del mes. Los pasos 1 a 3 tienen `TODO`: la latencia p95 por día, la tasa de alertas por semana y los fraudes confirmados hasta hoy. Los pasos 4 (el recall de las semanas cuyos fraudes ya se confirmaron) y 5 (las alertas) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python monitoreo_fraude.py`.

**Respuesta 1:** el reporte da tres tipos de alerta. ¿Cuáles son de sistema y cuáles de modelo? ¿El día de la latencia alta coincide con alguna semana de recall bajo?

La alerta de latencia es de **sistema**. La caída de la tasa de revisión es una **señal indirecta del modelo** y el recall bajo es una alerta de **desempeño del modelo**. El 10 de noviembre el p95 fue **78,2 ms**, por encima del límite de 50 ms. Ese día cae en la semana del 9 de noviembre, cuyo recall fue **73,6 %**. El recall bajo apareció en la semana siguiente, la del 16.

**Respuesta 2:** la tasa de alertas se puede calcular el mismo día; el recall, tres semanas después. ¿Qué semana mostró primero el problema la tasa de alertas, y cuándo lo confirmó el recall? ¿Por qué la tasa de alertas no alcanza para decir que el modelo empeoró?

La primera señal apareció en la semana del **16 de noviembre**. La tasa de revisión bajó a **5,03 %**, por debajo del límite de **5,685 %**. El **13 de diciembre** maduró esa semana y se confirmó un recall de **27,6 %** (21 de 76 fraudes), frente al **73,6 %** de la semana anterior. La proporción enviada a revisión también puede cambiar por la mezcla de pagos, la frecuencia del fraude o la política de umbral. Para saber cuántos fraudes fueron detectados hacen falta los contracargos.

**Respuesta 3:** ¿por qué el reporte no muestra el recall de la semana del 23 de noviembre, si ya hay fraudes confirmados de esa semana?

La semana del 23 terminó el **29 de noviembre**. Puede haber contracargos pendientes hasta el **20 de diciembre**, 21 días después del domingo. Usar solo los fraudes ya confirmados podría sesgar el recall si los pagos que se revisaron y los que pasaron sin alerta se confirman a ritmos distintos. Su tasa de revisión, **4,56 %**, sí se puede calcular al 14 de diciembre.

**Si terminas antes:** cambia `HOY` a `"2026-11-30"` y vuelve a correr. ¿Qué semanas tienen recall? ¿Desde qué día el reporte puede mostrar la caída del recall de la semana del 16?

Al **30 de noviembre** solo aparece la semana del **2 de noviembre**, con recall **76,7 %** (56 de 73 fraudes). La semana del 16 terminó el 22 de noviembre. El reporte mostró su caída desde el **13 de diciembre**, al cumplirse 21 días. Verifiqué el reporte con los cortes del 12 y 13 de diciembre. Los cinco pasos de `comprobar.py` muestran `OK`.

## Ejercicio 3: el monitoreo de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio de las dos sesiones anteriores. Esta vez no hay plantilla.

### Entregable 1: el servicio, instrumentado

- Un middleware que mida la latencia y el código de cada predicción, y una ruta `/metricas` con, al menos, la cantidad de peticiones, los errores de validación, los errores de servidor y la latencia p50 y p95.
- Cada predicción queda en un registro (un archivo JSONL en `monitoreo/`, por ejemplo) con su identificador, el momento, la versión del modelo, la entrada y la salida. Lo que haga falta para unirla después con la verdad tiene que estar en ese registro.
- Pruebas en `servicio/test_api.py` que comprueben que una predicción queda registrada y que `/metricas` separa los errores de validación de los de servidor, con un registro temporal (`tmp_path`).

### Entregable 2: `monitoreo/desempeno.py`

Une el registro con la verdad de tu proyecto y calcula la métrica de la Semana 11 por período (día o semana) y por versión. Si en tu proyecto la verdad no llega, o llega muy tarde, define una métrica que se pueda calcular antes y explica qué te dice y qué no.

### Entregable 3: `docs/monitoreo.md`

Una tabla con cada métrica que vigilas: si es de sistema o de modelo, de dónde sale, cuándo se conoce y con qué umbral alerta.

**¿Cuánto tarda en llegar la verdad en tu proyecto, y qué métrica te avisa mientras tanto?**

El pronóstico se emite al cierre de t y el conteo se observa al cierre de **t+3**. Para la práctica esperamos que el procesamiento publique ese conteo al día siguiente, alrededor de **t+4**. Mientras tanto vigilamos la **fracción de entradas con lags o medias históricas faltantes**. Una subida avisa que el modelo depende más de la imputación. Una vez disponible la verdad, el reporte une por cantón y fecha objetivo y calcula **MAE y costo asimétrico por semana y versión**. También muestra cuántos pronósticos vencidos siguen sin observación.

**¿Qué falla de tu modelo no vería ninguna de tus métricas de sistema?**

El bosque podría **subestimar repetidamente la demanda** en cantones de alto volumen mientras responde rápido y devuelve HTTP 200. La disponibilidad y la latencia no comparan el pronóstico con el conteo real. Al llegar la observación, el MAE mide el tamaño del error y el costo asimétrico penaliza tres veces más cada emergencia subestimada. Para localizar el patrón, se pueden revisar los errores con signo por cantón.

Las **16 pruebas del proyecto pasan**. En una reproducción histórica con el bosque versión 1 se cruzaron seis predicciones con sus conteos observados de dos semanas. Las métricas, la muestra y las instrucciones quedaron en [docs/monitoreo.md](../../psets/proyecto/docs/monitoreo.md). El reporte está en [monitoreo/desempeno.py](../../psets/proyecto/monitoreo/desempeno.py).

## Antes de la próxima sesión

**Lectura:** ["Data Drift vs. Concept Drift and Why Monitoring for Them is Important"](https://medium.com/whylabs/data-drift-vs-concept-drift-and-why-monitoring-for-them-is-important-a68c08b141f0), WhyLabs.

Desde el 16 de noviembre, el modelo de la tarifa se equivoca casi cuatro veces más que en prueba. Los viajes que recibe el servicio son del mismo tipo que los de octubre: las mismas zonas, las mismas distancias, las mismas horas. ¿Qué cambió, entonces? ¿Lo hubieras detectado mirando solo los viajes que llegan?

Compararía el error por grupos y fecha junto con las distribuciones de entrada. Que los viajes sean similares y cambie el error apunta a investigar deriva conceptual.
