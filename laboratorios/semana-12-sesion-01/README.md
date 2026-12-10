# Semana 12, Sesión 1: Patrones de despliegue: ¿batch u online?

> Objetivo de la sesión: elegir entre servir el modelo de tu proyecto en modalidad batch o en modalidad online, justificando la decisión según la latencia que exige el caso de uso propuesto, y proteger con pruebas automáticas, que corren en cada cambio, el código que lo sirve.

**Lectura previa de esta sesión:** ["MLOps: Batch vs Online ML Systems"](https://medium.com/mlops-republic/mlops-batch-vs-online-ml-system-cbacee834837), MLOps Republic.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Chip Huyen, capítulo 7 (despliegue de modelos y servicio de predicción).

## Requisitos antes de esta sesión

Hoy se agregan tres herramientas: joblib (guardar un modelo entrenado en un archivo), pytest (pruebas automáticas) y GitHub Actions (integración continua). Las librerías nuevas ya están en `requirements.txt`, junto con FastAPI para la sesión siguiente. Sincroniza tu fork y reconstruye el contenedor ("Rebuild Container"), como en la Semana 11. Comprueba desde una terminal:

```
bash .devcontainer/verificar.sh
```

Debe mostrar `pytest 8.3.3` y `fastapi 0.115.4`.

Los laboratorios de hoy son scripts, no notebooks: lo que producen corre sin nadie mirando. Cada ejercicio entrena primero su modelo con un script que ya viene completo (`entrenar.py`), que lo guarda en un archivo `.joblib` dentro de la carpeta del ejercicio. Ese archivo no se sube al repositorio (`*.joblib` está en `.gitignore`).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué distingue un sistema de predicción batch de uno online? Da un ejemplo de cada uno.**

Batch genera predicciones por grupos, como tarifas de reservas de mañana. Online responde una solicitud específica, como la evaluación de un pago nuevo.

**¿Qué limitación tiene el sistema batch que el online resuelve, y qué cuesta resolverla?**

Batch depende de que la entrada ya exista cuando se calcula el lote. Online gana oportunidad a cambio de un servicio con disponibilidad y latencia controladas.

## Pregunta de apertura

La app de taxis usa dos modelos: uno estima la tarifa antes de pedir el viaje, otro decide si un pago es fraude. ¿Alguno de los dos se podría calcular una vez por noche para todos los casos posibles? ¿Cuál tiene que responder en el momento, y en cuánto tiempo?

La tarifa de viajes programados se puede preparar en lote. El fraude en el momento del pago necesita variables de la transacción que acaba de llegar.

## Ejercicio 1: la tarifa de los viajes programados, por lotes

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). La app permite reservar un viaje para el día siguiente. Cada noche, [`predecir_lote.py`](./starter/ejercicio1/predecir_lote.py) estima la tarifa de los 60 viajes reservados en [`viajes_programados.csv`](./starter/ejercicio1/viajes_programados.csv) con la red neuronal que elegiste en la Semana 11, y deja las estimaciones en una tabla que la app lee por la mañana. [`test_predecir_lote.py`](./starter/ejercicio1/test_predecir_lote.py) tiene sus pruebas. Los 5 `TODO`: cargar el modelo, estimar, armar la tabla de salida y dos pruebas.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python entrenar.py
python predecir_lote.py
pytest -v
```

**Respuesta 1 (antes de los TODO):** sin resolver, `predecir_lote.py` escribe una tabla con una sola columna, y `pytest` dice `1 failed, 2 passed`. ¿Cómo pueden pasar dos pruebas si el script no estima ninguna tarifa?

Las funciones de prueba incompletas podían pasar sin comprobar el contrato. La que sí revisaba la salida detectó la columna faltante.

**Respuesta 2 (TODO 1 y 2):** 4 de los 60 viajes no tienen pasajeros y 2 no tienen método de pago. ¿Esperas que el script falle en esos viajes, que los salte, o que les estime una tarifa? ¿Por qué?

El pipeline utiliza la imputación ajustada con el entrenamiento. Los 60 viajes pueden recibir una tarifa aunque falten pasajeros o método de pago.

**Respuesta 3 (TODO 3):** todas las filas de la tabla llevan la misma `version_modelo`. ¿Para qué guardarla en cada fila?

Cada fila conserva trazabilidad si se mezcla con salidas de otro día o se vuelve a ejecutar con otro modelo.

**Respuesta 4 (TODO 4 y 5):** antes de escribir las dos pruebas, ¿qué cambio en `predecir_lote.py` haría fallar la del `TODO 4`? ¿Y la del `TODO 5`?

La prueba 4 detecta perder filas o columnas del contrato. La prueba 5 detecta cambiar el cálculo o clasificación esperada de las features de tiempo y zona.

**Lo que mostró el lote:**

El lote contiene 60 filas de la versión `3154797e1ba6`, con tarifas de 4,67 a 70,26. Las cuatro filas sin pasajeros recibieron tarifas de 33,94, 29,88, 25,80 y 17,58. [CSV del lote](./starter/ejercicio1/tarifas_estimadas.csv)

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Respuesta individual de repaso.

**Tu razonamiento:**

Batch encaja si la lista de casos existe antes de que el resultado sea requerido.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Actividad de discusión en clase. Queda documentado el razonamiento individual.

## Ejercicio 2: la cola de revisión de fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). Cada madrugada, [`puntuar_pagos.py`](./starter/ejercicio2/puntuar_pagos.py) calcula la probabilidad de fraude de los 300 pagos de ayer ([`pagos_ayer.csv`](./starter/ejercicio2/pagos_ayer.csv)) con el gradient boosting de la Semana 11, y arma la cola de revisión manual con los pagos que alcanzan el umbral de 0.10 que elegiste ese día. Mismo esqueleto del Ejercicio 1: los pasos 1 a 3 tienen `TODO`; el paso 4 (la cola) y el paso 5 (las pruebas de [`test_puntuar_pagos.py`](./starter/ejercicio2/test_puntuar_pagos.py)) solo tienen un comentario que dice qué hacer. Primero `python entrenar_fraude.py`; después resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`.

**Respuesta 1:** ¿cuántos pagos quedaron en la cola de revisión? ¿Cuántos fraudes esperarías encontrar en los 300 pagos, si la proporción es la de la Semana 11?

Quedaron **26 de 300 pagos** en la cola al aplicar `probabilidad_fraude >= 0.10`, ordenados de mayor a menor probabilidad. Se puntuaron los 300 sin perder ni reordenar identificadores en la tabla completa; la versión del modelo de esta ejecución fue `f3038612d4f2`. Con la proporción observada en Semana 11 (295/6000 = 4,9167%), se esperarían **14,75 fraudes**, aproximadamente 15. Los 26 casos marcados no son 26 fraudes confirmados: también habrá falsas alarmas y podrían quedar fraudes fuera de la cola.

**Respuesta 2:** este modelo corre por lotes, una vez al día. ¿Qué pierde la empresa por no evaluar cada pago en el momento en que ocurre? ¿Qué tendría que pasar con la revisión para que eso importe?

Pierde la posibilidad de intervenir antes de autorizar o liquidar cada pago; un fraude puede llevar casi 24 horas esperando el siguiente lote, más el tiempo de revisión. Eso importa si una revisión a tiempo puede bloquear, retener o recuperar el pago y el equipo tiene capacidad para actuar antes del plazo operativo. Si solo se auditan pagos ya cerrados sin una acción preventiva posible, puntuar en milisegundos no genera por sí solo esa ventaja. El lote sirve para priorizar revisión, no reemplaza un bloqueo online.

**Respuesta 3:** la prueba de la cola de revisión arma su propia tabla de cuatro pagos con probabilidades escritas a mano, en vez de usar el modelo. ¿Qué gana la prueba con eso?

La tabla manual permite saber exactamente el resultado esperado sin entrenar ni depender de probabilidades que cambien con el modelo. Comprueba el contrato del filtrado: entra el límite 0,10, sale 0,05 y el orden debe ser 0,90; 0,40; 0,10 (pagos 4, 2, 3). Así detecta cambiar `>=` por `>` o invertir el orden, y distingue errores de la cola de cambios en el clasificador.

**Si terminas antes:** sube `UMBRAL` a 0.50 y vuelve a correr `puntuar_pagos.py`. ¿Cuántos pagos quedan en la cola? ¿Siguen pasando todas las pruebas? ¿Por qué?

Con umbral **0,50** quedan **13 pagos**, frente a 26 con 0,10. Las cuatro pruebas siguen pasando: la función recibe el umbral como argumento y la prueba de la cola usa explícitamente 0,10 sobre cuatro probabilidades conocidas, no la constante global del lote. Por eso verifican la lógica sin obligar a una política de umbral concreta. Se realizó la comparación sobre los mismos pagos puntuados y se conserva `UMBRAL=0.10` en el script final y sus archivos de salida. `comprobar.py` muestra los cinco pasos `OK` y pytest indica `4 passed`.


Archivos generados: [pagos_puntuados.csv](./starter/ejercicio2/pagos_puntuados.csv) y [cola_revision.csv](./starter/ejercicio2/cola_revision.csv). El archivo del modelo `.joblib` queda local y se regenera con `python entrenar_fraude.py`.

## Ejercicio 3: el despliegue y las pruebas de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

Entregables completados:

- [docs/despliegue.md](../../psets/proyecto/docs/despliegue.md): patrón, usuarios, latencia, datos y operación propuesta.
- [modelado/pipeline_proyecto.py](../../psets/proyecto/modelado/pipeline_proyecto.py): punto de entrada que reutiliza la implementación de Semana 9 sin duplicarla.
- [modelado/test_pipeline_proyecto.py](../../psets/proyecto/modelado/test_pipeline_proyecto.py): cinco pruebas con datos sintéticos. Cubren exclusión del objetivo, features calculadas a mano sin modificar la entrada, denominador cero, categorías desconocidas/faltantes y separación temporal de etiquetas. No leen datos reales ni requieren MLflow.

### Entregable 1: `docs/despliegue.md`

Una página que diga si tu modelo se sirve por lotes o en línea, y por qué:

- Qué decisión habilita la predicción, quién la usa y cuánto tiempo puede esperar por ella (un número: milisegundos, horas, un día).
- Cuántos casos distintos hay que predecir, y si se conocen de antemano.
- Qué datos necesitan tus features en el momento de predecir, y si están disponibles en ese momento.
- Qué se pierde con el patrón que descartas.

### Entregable 2: las primeras pruebas de tu proyecto

Un archivo `psets/proyecto/modelado/test_pipeline_proyecto.py` con al menos tres pruebas sobre tu `pipeline_proyecto.py`, cada una con al menos un `assert`. Las pruebas arman sus propios datos (un `DataFrame` de pocas filas escrito a mano), no leen tu archivo de `data/`: en GitHub Actions ese archivo no existe. Ideas de qué probar: que la columna objetivo no está entre las que recibe el modelo; que una feature calculada da el valor que sabes calcular a mano; que una feature que mira hacia atrás en el tiempo no usa una fila del futuro; que la preparación acepta una categoría que no vio al entrenar.

Comprueba desde la raíz de tu fork que pasan, con el mismo comando que va a usar GitHub:

```
pytest psets/proyecto -v
```

### Entregable 3: la integración continua de tu fork

El archivo [`.github/workflows/pruebas.yml`](../../.github/workflows/pruebas.yml) le pide a GitHub que, en cada push, cree una máquina limpia, instale `requirements.txt` y corra `pytest psets/proyecto`. En tu fork viene apagado: en la página de tu fork, pestaña **Actions**, presiona "I understand my workflows, go ahead and enable them". Haz push de tus pruebas y espera la marca verde junto a tu commit.

**Pega el enlace a la ejecución de GitHub Actions donde pasan tus pruebas:**

[Ejecución de las pruebas corregidas en GitHub Actions](https://github.com/FelipeRodriguez04/data-science-end-to-end/actions/runs/42667625082). El comando del workflow es `pytest psets/proyecto -v`, con cinco pruebas del pipeline y datos sintéticos.

**¿Qué patrón elegiste para tu proyecto, y qué número de latencia lo decide?**

Elegí **batch diario**, con meta de publicación de **60 minutos** después del cierre y disponibilidad de datos de t. Es un requisito propuesto para planificación de recursos por cantón a t+3, que debe confirmarse con los usuarios; no es una latencia ya medida ni un sistema de despacho inmediato. Los 224 cantones son conocidos de antemano: 224 predicciones diarias para el horizonte actual. El documento diferencia la regresión exploratoria actual de las alertas de demanda alta a t+3/t+7 aún pendientes.

**Rompe a propósito una de tus pruebas (cambia un valor esperado), haz push y mira qué pasa en GitHub. Después arréglala. ¿Qué te dijo GitHub, y dónde lo viste?**

Cambié deliberadamente el valor esperado de `demanda_relativa_7d_28d` de 2,0 a 999,0 en la rama `semana12-sesion01-ejercicios-2-3`. GitHub mostró el job `pytest` en rojo: **1 failed, 4 passed**, `AssertionError: assert 2.0 == 999.0`, y salida con código 1 en el paso “Correr las pruebas de psets/proyecto”. Se puede ver en [la ejecución fallida](https://github.com/FelipeRodriguez04/data-science-end-to-end/actions/runs/42667310657).

Después restauré el esperado correcto, 2,0, y subí la corrección. La [ejecución corregida](https://github.com/FelipeRodriguez04/data-science-end-to-end/actions/runs/42667625082) comprueba las cinco pruebas. La demostración se hizo en una rama de trabajo para conservar `master` estable; las pruebas no necesitan el CSV privado ni archivos del registro de modelos.

## Antes de la próxima sesión

**Lectura:** ["Journey to Full-Stack Data Scientist: Model Deployment"](https://towardsdatascience.com/journey-to-full-stack-data-scientist-model-deployment-f385f244ec67/), Towards Data Science.

Hoy la app lee las tarifas de una tabla calculada de noche. Pero cuando un pasajero escribe un destino que no estaba reservado, no hay ninguna fila que leer. ¿Qué tendría que existir para que la app le pregunte al modelo en ese momento, y qué le mandaría?

La app necesita un servicio que reciba los datos del viaje nuevo, prepare las features y devuelva la tarifa de ese caso.
