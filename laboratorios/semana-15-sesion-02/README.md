# Semana 15, Sesión 2: Laboratorio Integrador II

> Objetivo: aplicar de forma integrada los temas de modelado, despliegue, monitoreo y comunicación del curso.

**Sin lectura nueva.**

## El caso

Dos hoteles en Portugal, uno de ciudad y uno de playa. Cada lunes, el área de ingresos decide qué habitaciones de las llegadas de esa semana vuelve a vender, apostando a que esas reservas se van a cancelar. Las dos formas de equivocarse no cuestan lo mismo:

| Error | Qué pasa | Costo |
|---|---|---|
| Se sobrevende y el huésped llega | Hay que alojarlo en otro hotel | 200 euros |
| No se sobrevende y la reserva se cancela | La habitación queda vacía | 100 euros |

Tu trabajo: un modelo que estime la probabilidad de cancelación de cada reserva, puesto a correr cada lunes, vigilado mes a mes y explicado al stakeholder del negocio.

## Los datos

[`starter/reservas_hotel.parquet`](./starter/reservas_hotel.parquet): 119 208 reservas con llegada entre el 1 de julio de 2015 y el 31 de agosto de 2017, de [Hotel booking demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (Kaggle). Las publicaron Nuno Antonio, Ana de Almeida y Luís Nunes en [*Data in Brief*, 22 (2019), 41-49](https://doi.org/10.1016/j.dib.2018.11.126), con licencia CC BY 4.0. La descripción de cada columna está en la página de Kaggle; el objetivo es `is_canceled`.

El archivo ya está limpio: la fecha de llegada viene armada en `arrival_date`, el texto `"NULL"` de `country`, `agent` y `company` es un nulo, y se quitaron 180 reservas sin huéspedes y 2 con una tarifa imposible. Las filas idénticas se conservan: el dataset no trae identificador (`id_reserva` es el número de fila del original), y los autores dicen que cada fila es una reserva.

## Cómo se trabaja

Todo corre desde la carpeta `starter/`, con MLflow en el puerto 5050:

```
export MLFLOW_TRACKING_URI=http://127.0.0.1:5050
cd laboratorios/semana-15-sesion-02/starter
```

Son seis etapas. En cada una completas los `TODO` del archivo que dice la tabla, corres el script y después `python comprobar.py`. Pasas a la siguiente etapa cuando la tuya dice `OK`. Cada script lee lo que dejó el anterior. La salida de la primera corrida forma parte del laboratorio.

| Etapa | Integra | Archivos | `TODO` |
|---|---|---|---|
| 1. El warehouse | Semanas 5 y 11 | `cargar.py` | 1 y 2 |
| 2. Entrenar y elegir | Semanas 9 a 11 | `entrenar.py`, `hotel.py` | 3 a 5 |
| 3. Registrar | Semanas 11 y 13 | `registrar.py` | 6 y 7 |
| 4. Puntuar la semana | Semana 12 | `puntuar_semana.py`, `test_puntuar_semana.py` | 8 a 10 |
| 5. Monitorear y decidir | Semanas 13 a 15 | `monitorear.py` | 11, y dos pasos sin `TODO` |
| 6. Comunicar | Semana 14 | este README | |

`hotel.py` es lo que comparten todas las etapas: las columnas del modelo, la preparación, los costos y `leer(periodo)`, que trae un período desde DuckDB.

## Etapa 1: el warehouse

`cargar.py` crea `hotel.duckdb` con la tabla `reservas` y la vista `reservas_modelo`, que agrega el período de cada reserva: entrenamiento hasta 2016, validación de enero a abril de 2017 y producción de mayo a agosto de 2017. El período de producción hace de "el futuro": el modelo no lo ve hasta la Etapa 5.

```
python cargar.py
```

- [x] Corrí `cargar.py` sin resolver y leí el período provisional.
- [x] TODO 1: el período sale de `arrival_date`.
- [x] TODO 2: el resumen por período muestra reservas, tasa de cancelación y fechas.
- [x] `comprobar.py` dice `Etapa 1: OK`.

**Respuesta 1 (TODO 1 y 2):** con el período provisional, ¿desde qué fecha empezaba la validación? Si el modelo se usa por primera vez en enero de 2017, ¿qué sabría al entrenar que ese día todavía no existe?

La validación provisional empezaba el **1 de julio de 2015**. Tanto la validación como el entrenamiento incluían llegadas hasta el **30 de abril de 2017**. Al entrenar en enero de 2017, las reservas de enero a abril podrían existir, pero varias de sus cancelaciones, llegadas y estancias aún no habrían ocurrido. Con el corte temporal quedan **78.589** reservas de entrenamiento, **18.442** de validación y **22.177** de producción simulada.

## Etapa 2: entrenar y elegir

`entrenar.py` entrena una regresión logística (la línea base) y un bosque aleatorio, elige el umbral de cada uno por costo en validación y deja las dos corridas en el experimento `cancelaciones-hotel` de MLflow.

```
python entrenar.py
```

- [x] TODO 3: `mejor_umbral` devuelve el umbral de menor costo.
- [x] TODO 4: cada corrida guarda sus métricas y el pipeline como artefacto `modelo`.
- [x] Corrí `entrenar.py` y leí el costo de los dos modelos.
- [x] TODO 5 (`hotel.py`): quité la columna que no se conoce al puntuar, y volví a correr `entrenar.py`.
- [x] `comprobar.py` dice `Etapa 2: OK`.

**Respuesta 2 (antes del TODO 5):** costo 0 y recall 1.0 en los dos modelos. ¿Qué columna lo explica? ¿Qué día se conoce su valor?

`reservation_status` registra el desenlace de la reserva. El estado se confirma cuando se cancela, cuando se constata que el huésped no llegó o cuando termina su estancia. En las dos primeras corridas ambos modelos obtuvieron costo **€0** y recall **1,0** porque ese estado revelaba el resultado que se quería pronosticar. [Diccionario de datos](https://repositorio.iscte-iul.pt/server/api/core/bitstreams/88f580a0-b8a6-4e35-9910-cba3968e3351/content#page=4)

**Respuesta 3 (después del TODO 5):** ¿qué modelo gana, con qué umbral y qué costo? ¿Cuánto ahorra, en euros y en porcentaje, frente a no sobrevender nunca?

Ganó el **bosque**, con umbral **0,45**, recall **0,6155** y costo **€422.400**. La regresión logística costó **€444.600** con umbral **0,55**. Frente a los **€673.600** de no sobrevender nunca, el bosque ahorra **€251.200 (37,3 %)** en validación.

## Etapa 3: registrar

`registrar.py` toma la corrida más barata de la última ejecución de `entrenar.py`, la registra como una versión nueva de `cancelaciones-hotel` con su umbral como etiqueta y le pone el alias `produccion`.

```
python registrar.py
```

- [x] TODO 6: las corridas quedan ordenadas por `metrics.costo_validacion`.
- [x] TODO 7: la versión nueva tiene el alias `produccion`.
- [x] Verifiqué con el cliente de MLflow la versión, su etiqueta `umbral` y la corrida que figuran en **Models**.
- [x] `comprobar.py` dice `Etapa 3: OK`.

**Respuesta 4:** en MLflow, el experimento tiene también las corridas con costo 0. ¿Por qué `registrar.py` no eligió una de ellas? Si alguien pregunta dentro de un mes con qué columnas se entrenó el modelo de `produccion`, ¿dónde lo ves?

`registrar.py` compara solo las dos corridas de la última ejecución, que ya excluye `reservation_status`. Comprobé en el registro local de MLflow que el alias `produccion` apunta a la versión **1**, con etiqueta `umbral=0.45` y corrida `72a42ebaff5641f186f733e487b97451`. Las columnas están en el parámetro `columnas` de esa corrida, accesible desde la versión del modelo.

## Etapa 4: puntuar la semana

`puntuar_semana.py` carga la versión `produccion` y su umbral desde el registro, trae de DuckDB las llegadas de la semana y escribe `semana_<lunes>.csv`, con la versión que puntuó cada reserva.

```
python puntuar_semana.py 2017-08-07
pytest -v
```

- [x] TODO 8: la consulta trae las llegadas del lunes al domingo.
- [x] TODO 9: `puntuar` devuelve las cinco columnas del docstring.
- [x] TODO 10: `test_sobrevender_sigue_al_umbral` tiene sus `assert`, y `pytest -v` pasa.
- [x] `comprobar.py` dice `Etapa 4: OK`.

**Respuesta 5:** ¿cuántas llegadas tiene la semana del 7 de agosto y cuántas se sobrevenden? Esta decisión se toma en lote, el lunes. ¿Qué tendría que pasar en el hotel para que hiciera falta puntuar cada reserva en línea, al momento de hacerla?

La semana del 7 de agosto tiene **1.089 reservas con llegada programada** y el modelo marca **260** para sobrevender. La predicción en línea tendría sentido si el hotel decide cuánto inventario liberar en el momento de cada reserva o cambio, y puede consultar en ese momento las variables y la capacidad actualizada. [Lote puntuado](./starter/semana_2017-08-07.csv)

**Respuesta 6 (TODO 10):** antes de escribir los `assert`, ¿qué decía `pytest` de `test_sobrevender_sigue_al_umbral`? ¿Por qué eso no prueba nada?

Pytest mostraba **PASSED** para esa prueba porque la función terminaba sin comprobar el resultado. Los nuevos `assert` verifican tres marcas con umbral 0,3, ninguna con 0,4 y la inclusión cuando la probabilidad original es igual al umbral.

## Etapa 5: monitorear y decidir

`monitorear.py` puntúa las reservas de mayo a agosto de 2017 con la versión `produccion` y arma, mes por mes, el recall, el costo con y sin modelo, el PSI de `lead_time` contra el entrenamiento y una decisión. Después, la tasa de reubicación de los huéspedes de Portugal y del resto. El criterio está en las constantes del principio del archivo.

```
python monitorear.py
```

- [x] TODO 11: `psi`, la misma función de la Semana 14, Sesión 1.
- [x] `con_decision`, sin `TODO`: sigue el docstring.
- [x] `reubicados_por_grupo`, sin `TODO`: sigue el docstring.
- [x] `comprobar.py` dice `Etapa 5: OK`.

**Respuesta 7:** ¿qué meses dicen `ajustar`, y por cuál de las dos condiciones cada uno? ¿Algún mes dice `retirar`? ¿Qué significa eso en euros?

**Julio** pide ajustar por las dos señales: PSI **0,308** por encima de **0,25** y recall **0,508** por debajo de **0,523**, el 85 % del recall de validación. **Agosto** pide ajustar por recall **0,471**, con PSI **0,227**. El criterio de retiro exige alcanzar o superar el costo de no sobrevender. Ningún mes lo alcanzó. En julio el ahorro simulado fue de **€32.800** y en agosto de **€32.900**. [Monitoreo mensual](./starter/monitoreo.csv)

**Respuesta 8:** el PSI compara cada mes contra todo el entrenamiento, que incluye eneros y febreros. ¿El PSI de julio mide deriva, o mide el verano? ¿Contra qué referencia compararías julio de 2017?

El PSI contra todo el entrenamiento mezcla el efecto estacional con otros cambios. Comparé julio de 2017 con las **7.334 reservas de julio de 2015 y 2016**, fijando los cortes en esos meses. El PSI bajó de **0,308 a 0,096**. Parte de la señal es compatible con la estacionalidad. Para el seguimiento usaría la referencia del mismo mes por hotel y revisaría el recall por separado.

**Respuesta 9:** ¿qué meses salen para revisar? De cada 100 huéspedes de Portugal que llegaron en julio, ¿a cuántos se reubicó? ¿Y del resto? `country` es una columna del modelo: ¿la dejarías? ¿Qué necesitas saber para decidirlo, y quién decide?

Salen para revisar **julio y agosto**. En julio se habrían reubicado **16,4 de cada 100** llegadas de Portugal (95 de 578) y **8,9 de cada 100** del resto (245 de 2.748). Para desplegar, excluiría `country` de la lista inicial de variables y exigiría una revisión de la alternativa antes de autorizarla. Al quitarla, la regresión ganó en validación con **€428.100** y en julio simuló **4,3 %** de reubicaciones para Portugal y **11,3 %** para el resto. La brecha cambió de dirección. Gerencia debe decidir con Ingresos, Recepción y el equipo de datos, con los costos, los tamaños de grupo y las tasas por hotel y por canal sobre la mesa. [Tasas mensuales](./starter/reubicados.csv)

## Etapa 6: comunicar

Con los números de `monitoreo.csv` y `reubicados.csv`, escribe lo que le dirías el 1 de septiembre de 2017 a la gerencia del hotel, que decide si el modelo sigue.

**El título (la conclusión, en una oración):**

**El modelo redujo el costo simulado, pero la disparidad en reubicaciones justifica ajustar antes de automatizar.**

**El número que la sostiene, en euros, con su supuesto:**

De mayo a agosto, el costo simulado bajó de **€899.800 a €609.500**, un ahorro de **€290.300 (32,3 %)**. La estimación supone **€200** por reubicación y **€100** por habitación vacía.

**La limitación que tienen que conocer:**

La simulación usa reservas históricas y costos fijos. En julio se habrían reubicado **16,4 %** de las llegadas de Portugal y **8,9 %** del resto. Antes de operar hace falta verificar qué datos están disponibles al inicio de cada lunes y cuánto cuestan realmente las reubicaciones.

**El pedido (qué decisión necesitas de ellos):**

Pido autorizar cuatro semanas de evaluación en paralelo y mantener la decisión de sobreventa en el equipo de Ingresos. Compararemos el costo y la tasa de reubicación por grupo, en ambas direcciones, con un mínimo de 300 llegadas por grupo. Gerencia revisará esos resultados antes de autorizar cualquier automatización.

## Checklist final

- [x] `python comprobar.py` dice `OK` en las cinco etapas.
- [x] `pytest -v` pasa.
- [x] Las nueve respuestas y la Etapa 6 están escritas, con sus números.
- [x] Hiciste commit y push de `starter/` y de este README a tu fork (`hotel.duckdb` y el registro de MLflow no se suben).

**Si terminas antes:** agrega `assigned_room_type` a `CATEGORICAS`, vuelve a correr `entrenar.py` y compara el costo. ¿Cuándo se conoce el tipo de habitación asignada? ¿La usarías para puntuar la semana?

En una corrida separada con `assigned_room_type`, el bosque bajó de **€422.400 a €419.900** con umbral **0,55**, una diferencia de **€2.500**. La habitación asignada se conoce cuando el hotel la asigna y puede cambiar por razones operativas o a petición del huésped. El registro histórico carece de una marca que certifique que el dato estaba disponible el lunes. Mantengo `reserved_room_type`, que describe lo que se reservó, como variable del lote. [Diccionario de datos](https://repositorio.iscte-iul.pt/server/api/core/bitstreams/88f580a0-b8a6-4e35-9910-cba3968e3351/content#page=3)
