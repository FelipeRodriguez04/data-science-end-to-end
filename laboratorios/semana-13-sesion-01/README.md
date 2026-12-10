# Semana 13, Sesión 1: Despliegue en producción: versionado y registro de modelos

> Objetivo de la sesión: versionar y registrar el modelo desplegado de tu proyecto, explicando qué problema resuelve un registro de modelos frente a sobrescribir el mismo archivo cada vez que se reentrena.

**Lectura previa de esta sesión:** ["What Is Model Governance?"](https://www.ibm.com/think/topics/model-governance), IBM.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 10: Infrastructure and Tooling for MLOps.

## Requisitos antes de esta sesión

Nada nuevo que instalar. El registro de modelos es parte del mismo servidor de MLflow que usas desde la Semana 11: se levanta solo al iniciar el Codespace, en el puerto 5050 (si no responde, `bash .devcontainer/mlflow-server.sh`). Los scripts lo encuentran por la variable `MLFLOW_TRACKING_URI`. Los laboratorios de hoy son scripts.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la gobernanza de modelos, y qué componentes la forman?**

La gobernanza asigna responsables y reglas para registrar, aprobar, desplegar, monitorear, revertir y retirar modelos.

**El artículo pide un inventario central de modelos. ¿Qué datos tendría que tener ese inventario sobre cada modelo, y para qué los necesita alguien que no lo entrenó?**

El inventario necesita dueño, objetivo, datos y artefacto versionados, métricas, aprobación, alias y dependientes. Ayuda a auditar y reproducir el servicio.

## Pregunta de apertura

La sesión pasada, tu servicio cargaba `modelo.joblib`. Si la semana que viene reentrenas y vuelves a exportar, el archivo se reemplaza. Si mañana un usuario reclama por una predicción de hoy, ¿cómo sabrías qué modelo la produjo? ¿Y cómo volverías al modelo anterior si el nuevo resulta peor?

El archivo reemplazado pierde la identidad anterior. Un registro con versiones y un log por predicción permiten reconstruirla.

## Ejercicio 1: la tarifa, con registro

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). Es el servicio de la tarifa de la sesión pasada, ahora con el modelo en el registro de MLflow en vez de un archivo. [`registrar_modelo.py`](./starter/ejercicio1/registrar_modelo.py) entrena la red neuronal con el número de neuronas que le pases y la registra como una versión nueva del modelo `tarifa-taxis`. [`promover.py`](./starter/ejercicio1/promover.py) pone el alias `produccion` en la versión que le pases. [`versiones.py`](./starter/ejercicio1/versiones.py) lista las versiones con su error y sus alias (no lo modifiques). [`servicio.py`](./starter/ejercicio1/servicio.py) carga la versión que tiene el alias `produccion`. Los 4 `TODO`: registrar, promover, cargar desde el registro y responder qué versión calculó cada tarifa.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python registrar_modelo.py 64
python versiones.py
python promover.py 1
pytest -v
```

**Respuesta 1 (antes de los TODO):** `registrar_modelo.py` dice `Version None`, `versiones.py` no imprime nada y `promover.py` termina con un error. ¿Qué dice el error, y qué te dice sobre lo que hay en el registro?

Al faltar una versión registrada, el alias no puede apuntar a una versión del modelo. El artefacto de corrida todavía no aparece como versión en Models.

**Respuesta 2 (TODO 1):** registra dos versiones, una con 64 neuronas y otra con 8. Antes de correr `versiones.py`, ¿cuántas versiones esperas ver, y qué pasó con la primera cuando registraste la segunda?

Cada entrenamiento crea una versión y deja la anterior recuperable. Los números dependen de cuántas versiones existan en el registro.

**Respuesta 3 (TODO 2 y 3):** pon `produccion` en la versión 2 y levanta el servicio (`uvicorn servicio:app --port 8000`). ¿Qué versión dice `/salud`? Ahora mueve el alias a la versión 1 sin reiniciar uvicorn: ¿qué versión responde el servicio? ¿Y después de reiniciarlo?

`/salud` informa la versión cargada al iniciar. Cambiar el alias modifica cuál cargará el próximo arranque del servicio.

**Respuesta 4 (TODO 4):** las pruebas usan un modelo de prueba y una versión inventada, `"7"`, sin servidor de MLflow. ¿Qué prueba falla antes del `TODO 4`, y qué comprueba que el `/salud` no comprobaba?

Falla la prueba de que cada respuesta indique la versión. La prueba sustituye el modelo y exige que la predicción devuelva también la versión ficticia 7.

**Lo que respondió el servicio:**

El registro local asignó versiones 4 y 5. Tras promover la versión 5 y cargar el servicio, el viaje Midtown–JFK devolvió 69,98 y `version_modelo=5`. Tras promover la versión 4 y recargar, devolvió 70,07 y `version_modelo=4`.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Respuesta individual de repaso.

**Tu razonamiento:**

El alias decide qué versión adoptar. El identificador numérico dice cuál generó una respuesta específica.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Actividad de discusión en clase. Queda documentado el razonamiento individual.

## Ejercicio 2: el ciclo de vida del modelo de fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El equipo de fraude entrena modelos candidatos cada tanto, y quiere una regla: una versión llega a `produccion` solo si detecta más fraudes (mayor recall al umbral de 0.10) que la que está ahí. [`ciclo_fraude.py`](./starter/ejercicio2/ciclo_fraude.py) entrena tres candidatos, registra cada uno y decide si lo promueve. Los pasos 1 a 3 tienen `TODO`: registrar una versión con sus métricas, leer la métrica de una versión y averiguar qué versión está en producción. Los pasos 4 (decidir y mover el alias) y 5 (etiquetar la versión con el resultado) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python ciclo_fraude.py`.

**Respuesta 1:** ¿qué versión quedó en producción, y por qué no la última que se registró?

Quedó **la versión 2 (gradient boosting)**, con recall **0,661017** al umbral 0,10, superior al 0,644068 de la versión 1. La versión 3, aunque se registró después, obtiene solo 0,101695 de recall y no se promueve. La regla compara el recall, no el orden de registro.

| Versión inicial | Candidato | Recall | Precisión | Resultado inicial |
|---|---|---:|---:|---|
| 1 | Logística | 0,644068 | 0,304000 | Aprobada: no había producción |
| 2 | Gradient boosting | 0,661017 | 0,428571 | Aprobada frente a la 1 |
| 3 | Logística muy regularizada | 0,101695 | 0,666667 | Rechazada frente a la 2 |

La primera versión se registró antes de corregir el manejo del alias ausente de MLflow; se recuperó y promovió esa misma versión sin eliminar ni duplicar el modelo. Después se completaron los otros dos candidatos. La comprobación final mostró los cinco pasos `OK`.

**Respuesta 2:** la regresión logística muy regularizada tiene la mayor precisión de las tres. ¿Por qué la regla la rechazó? ¿Qué tendría que cambiar en la regla si la empresa decide que las falsas alarmas cuestan más que los fraudes no detectados?

La regla solo exige mejorar recall, por eso rechaza la logística muy regularizada aunque su precisión sea 0,666667: con recall 0,101695 deja sin detectar casi el 90% de los fraudes del conjunto evaluado. La precisión alta describe la proporción de alertas que aciertan, no cuántos fraudes se recuperan. Si las falsas alarmas pasan a costar más, habría que comparar el costo `FN × costo_fraude + FP × costo_revision`, y revisar el umbral sobre validación independiente. No bastaría invertir la regla y maximizar precisión, pues podría reducir las alertas a casi ninguna. Estos resultados usan una única partición estratificada 80/20 con semilla 42; no son los promedios de validación cruzada de Semana 11.

**Respuesta 3:** abre el modelo `fraude-pagos` en la interfaz de MLflow (puerto 5050, pestaña **Models**). Si dentro de un mes alguien pregunta por qué la versión 3 nunca llegó a producción, ¿dónde está la respuesta?

En **Models → fraude-pagos → versión 3**, las etiquetas dicen `validacion=rechazada` y `comparada_con=2`. La versión enlaza su corrida de entrenamiento: allí están recall 0,101695 y precisión 0,666667. La corrida de la versión 2 conserva recall 0,661017. Esas etiquetas más las métricas de ambas corridas explican la decisión; el alias `produccion` identifica la versión desplegable actual, no demuestra por sí solo por qué se rechazó una candidata.

**Si terminas antes:** vuelve a correr `python ciclo_fraude.py`. ¿Cuántas versiones hay ahora, y cuál está en producción? ¿Es lo que esperabas?

Después de repetir el ciclo hay **6 versiones** y el alias `produccion` sigue en la **2**. Las nuevas versiones 4, 5 y 6 corresponden a los mismos tres algoritmos y quedan rechazadas frente a la 2. La versión 5 empata su recall (0,661017), pero la condición exige una mejora estricta (`>`). Es lo esperado: cada ejecución registra versiones nuevas sin sobrescribir las anteriores, y registrar no implica promover.

## Ejercicio 3: el registro de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio que construiste la sesión pasada. Esta vez no hay plantilla.

Entregables completados en `psets/proyecto/`:

- [servicio/registrar_modelo.py](../../psets/proyecto/servicio/registrar_modelo.py): reentrena el bosque con el número de árboles elegido, registra métricas y crea una versión nueva.
- [servicio/promover.py](../../psets/proyecto/servicio/promover.py): compara versiones y mueve `produccion`, guardando responsable y motivo; admite rollback explícito.
- [servicio/exportar_modelo.py](../../psets/proyecto/servicio/exportar_modelo.py): exporta el alias a archivos locales con versión y huella, incorporados por el [Dockerfile](../../psets/proyecto/servicio/Dockerfile).
- [servicio/api.py](../../psets/proyecto/servicio/api.py) y [servicio/test_api.py](../../psets/proyecto/servicio/test_api.py): versión numérica en salud y predicción, probada con versión inventada `"7"`. **14 pruebas del proyecto aprobadas**, sin MLflow ni modelos reales para el contrato.
- [docs/despliegue.md — Versionado y registro](../../psets/proyecto/docs/despliegue.md#versionado-y-registro): criterio, responsables, comandos y rollback.

El registro `ecu911-volumen-emergencias-t3` tiene dos versiones:

| Versión | Árboles | MAE prueba | Producción | Decisión |
|---|---:|---:|---|---|
| 1 | 100 | **5,632802** | Sí | Referencia inicial aprobada |
| 2 | 50 | 5,639604 | No | Rechazada frente a la 1 |

La primera usa la corrida `564e0872f87e4c48801b363c9014425c`; la segunda, `7f62f3997b3846f1993ecb7036abcb05`. Ambas usan los mismos datos y corte. El registro y los archivos exportados son locales e ignorados por Git; otro clon debe recuperar el registro o regenerarlo.

### Entregable 1: el modelo, en el registro

- `servicio/registrar_modelo.py`: entrena tu modelo final, guarda su métrica principal en la corrida y lo registra como una versión nueva de un modelo con el nombre de tu proyecto. Cada vez que lo corres crea una versión; ninguna reemplaza a otra.
- `servicio/promover.py`: pone el alias `produccion` en la versión que le pases.
- Al menos dos versiones registradas (por ejemplo, con dos valores de un hiperparámetro), y una de ellas con el alias `produccion`.

Corre los scripts desde `psets/proyecto/` como módulos (`python -m servicio.registrar_modelo`), para que encuentren `modelado/`.

### Entregable 2: el servicio sabe qué versión sirve

- El script que exportaba el modelo (Semana 12) ahora exporta la versión con el alias `produccion`, y guarda su número junto al modelo (por ejemplo, en `servicio/modelo_version.txt`). La imagen lleva los dos archivos adentro: el contenedor no necesita llegar al servidor de MLflow.
- `/salud` y cada predicción responden `version_modelo`.
- Una prueba en `servicio/test_api.py` que compruebe que la predicción incluye la versión, con un modelo de prueba y una versión inventada.

### Entregable 3: `docs/despliegue.md`

Agrega la sección **Versionado y registro**: cómo se llama tu modelo en el registro, qué versión está en producción y con qué métrica, con qué criterio se mueve el alias, y los pasos para volver a la versión anterior.

**¿Con qué criterio decides que una versión nueva de tu modelo pasa a producción? ¿Quién lo decide en tu proyecto, y dónde queda registrada la decisión?**

En esta práctica, el responsable de modelado del proyecto ejecuta la promoción con su identidad y un motivo. El script exige datos y evaluación comparables (misma huella del CSV, corte temporal, separación y filas de prueba) y **MAE estrictamente menor** que el de producción. Si no hay versión previa establece una referencia; un empate o MAE mayor se rechaza. Las etiquetas `validacion`, `comparada_con`, `responsable`, `motivo`, `fecha_decision_utc` y `tipo_decision` quedan en la candidata del registro.

En la ejecución asistida se consignó `FelipeRodriguez04` como responsable de la práctica: la versión 1 fue referencia inicial, y la 2 fue rechazada por MAE 5,639604 frente a 5,632802. Para una operación real debe validar la decisión el usuario responsable de planificación, con evaluación temporal independiente y revisión del costo de subestimar. Esta diferencia pequeña no demuestra significancia estadística, y la repetición de selección sobre el mismo conjunto puede generar optimismo. El rollback queda documentado como excepción explícita con responsable y motivo; no elimina las versiones previas.

**Si tu servicio corre en un contenedor sin acceso al servidor de MLflow, ¿cómo sabe qué versión está sirviendo?**

El exportador consulta el alias `produccion` una vez y descarga la versión numérica resuelta. Guarda `modelo.joblib`, `modelo_version.txt` y `modelo_metadata.json`; la imagen incluye esos tres archivos. La API lee el número al arrancar, valida su correspondencia con los metadatos y la huella SHA-256 del modelo y responde esa versión en `/salud` y `/predecir`. El número ya no es la huella: esta se conserva separadamente como `huella_modelo`.

Se construyó y arrancó `servicio-ecu911-registro` en **8002:8000**, sin MLflow instalado. `/salud` y la predicción del ejemplo respondieron `version_modelo="1"` y `run_id="564e0872f87e4c48801b363c9014425c"`; la predicción fue **7,0791 emergencias**. Cambiar el alias en MLflow no altera esa copia: para desplegar otra versión hay que exportar, reconstruir y recrear el contenedor.

Respuesta real del ejemplo sintético:

```json
{
  "cod_canton": "0101",
  "fecha_corte": "2026-11-05",
  "fecha_objetivo": "2026-11-08",
  "horizonte_dias": 3,
  "emergencias_estimadas": 7.0791,
  "version_modelo": "1",
  "run_id": "564e0872f87e4c48801b363c9014425c",
  "huella_modelo": "ea7725843adaa53303713e36a94d12ec612183bef7be61674f54056cb18c55bb"
}
```

## Antes de la próxima sesión

**Lectura:** ["Machine learning model monitoring: Best practices"](https://www.datadoghq.com/blog/ml-model-monitoring-in-production-best-practices/), Datadog.

Tu servicio responde en unos milisegundos, `/salud` dice que todo está bien, y cada tarifa dice qué versión la calculó. ¿Qué le pasa a un modelo que responde rápido pero cada vez peor? ¿Cómo te enterarías?

Puede estar saludable como API y degradado como modelo. Hay que enlazar predicciones con cobros para medir su MAE con el tiempo.
