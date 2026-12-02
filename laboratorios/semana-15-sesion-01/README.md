# Semana 15, Sesión 1: Ética operativa y criterios de retirada de modelos

> Objetivo de la sesión: argumentar bajo qué criterios operativos y éticos el modelo de tu proyecto, u otro caso real discutido en clase, debería ajustarse o retirarse de producción.

**Lectura previa de esta sesión:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los dos ejercicios usan los datos de noviembre de la Semana 13: los viajes con la tarifa estimada y la cobrada, y los pagos con sus contracargos.

## Antes de empezar

A partir de la lectura previa:

**¿En qué fases divide el artículo la vida de un modelo? ¿Qué dice sobre cuándo hay que retirarlo y qué hay que hacer al retirarlo?**

El artículo distingue desarrollo y entrenamiento, evaluación y pruebas, despliegue y monitoreo, mantenimiento y mejora, y retirada. Propone retirar el modelo cuando queda obsoleto o deja de cumplir una norma. Al hacerlo, hay que documentar la decisión, aplicar la política de retención o eliminación a los datos y dejar evidencia para auditoría. [Lectura de CognitiveView](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/)

**El artículo dice que un modelo se retira cuando queda obsoleto o deja de cumplir una norma. ¿Alcanza eso para decidir, un lunes cualquiera, si el modelo de tu proyecto se apaga?**

El equipo necesita saber qué métrica revisa, con qué umbral, durante cuánto tiempo y con cuántos conteos confirmados. También debe saber quién toma la decisión y qué proceso reemplaza al pronóstico ese mismo día.

## Pregunta de apertura

La sesión pasada te pregunté bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse. Escribe tu respuesta de entonces, o la de hoy si cambió.

Suspendería el pronóstico de ECU911 si el MAE supera **7,73 emergencias por cantón y día** durante **dos semanas completas consecutivas**, con al menos **95 %** de cobertura de conteos observados en cada semana. Avisaría a Operaciones, Planificación, ingeniería de datos y las coordinaciones cantonales afectadas para volver a la revisión manual de cobertura.

## Ejercicio 1: el criterio de la tarifa, en código

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) son los mismos 1156 viajes de la sesión pasada. [`criterio_retirada.py`](./starter/ejercicio1/criterio_retirada.py) aplica, semana por semana, un criterio escrito en las constantes del principio: cuándo se reentrena el modelo, cuándo se apaga y qué zonas hay que revisar. Los 4 `TODO`: el ajuste, el retiro, las zonas y la decisión.

```
python criterio_retirada.py
```

**Respuesta 1 (TODO 1 y 2):** el 47% de los pasajeros pagó más de 20% sobre lo estimado en la semana del 16 de noviembre. ¿Apagarías el modelo esa misma semana, o esperarías a la siguiente? ¿Qué pierdes en cada caso?

El criterio pide ajustar desde la semana del 16, cuando el MAE fue **4,292** y **46,8 %** de los viajes superó en más de un 20 % la estimación. Retiraría la versión tras el segundo incumplimiento, en la semana del 23, con **46,0 %**. Retirarla en la primera semana reduce la exposición de los pasajeros, pero elimina la estimación antes de confirmar la persistencia. Esperar conserva esa funcionalidad y da tiempo para preparar el reemplazo, a costa de exponer durante otra semana a los pasajeros a estimaciones bajas. Mientras tanto, señalaría en la app la incertidumbre en los viajes con taxímetro.

**Respuesta 2 (TODO 3):** antes del aumento del 16 de noviembre, el modelo parecía funcionar: solo 4.4% de los pasajeros pagaba más de 20% sobre lo estimado. ¿Crees que eso vale igual para todas las zonas de origen? ¿Cuál esperas que esté peor, y por qué?

Esperaría más error en zonas con una mezcla de recorridos distinta de la de entrenamiento. **Harlem** quedó para revisión: **4 de 39 viajes (10,3 %)**, frente a **27 de 609 (4,4 %)** en total. Compararía distancias, destinos y horarios antes de atribuir la diferencia a una causa.

**Respuesta 3 (TODO 4):** la tabla final dice `ajustar` en la semana del 16 y `retirar` en la del 23. ¿Qué tiene que pasar el día que el script dice `retirar`? ¿Qué ve el pasajero en la app a partir de ese momento?

Operaciones suspende la versión y retira sus estimaciones de la app, incluidas las que queden en caché. Si hay una tarifa oficial validada, la app la muestra con sus condiciones. Para un viaje que depende del taxímetro y para el que todavía falta una regla validada, la app muestra «El cobro se calculará por taxímetro. La estimación previa está temporalmente suspendida». El equipo registra el incidente y valida el reemplazo con cobros recientes antes de publicarlo.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Queda pendiente la letra. El material disponible no incluye las opciones del ConcepTest.

**Tu razonamiento:**

En el caso de tarifas, avisaría y empezaría el ajuste tras el primer incumplimiento. Aplicaría el retiro al confirmarse la segunda semana y revisaría daños por zona aunque el promedio general se mantenga.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

La discusión en pareja queda pendiente.

## Ejercicio 2: el criterio del fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). Los pagos de noviembre de la Semana 13, con un archivo nuevo, [`tarjetas.csv`](./starter/ejercicio2/tarjetas.csv), que dice si cada tarjeta es nacional o extranjera. Hoy es 14 de diciembre. [`criterio_fraude.py`](./starter/ejercicio2/criterio_fraude.py) tiene los mismos pasos del Ejercicio 1, con el recall en vez del MAE, el costo semanal de la Semana 14 en vez de los pasajeros que pagan de más, y el origen de la tarjeta en vez de la zona. Los pasos 1 a 3 tienen `TODO`. Los pasos 4 (la decisión) y 5 (nuevo: las semanas que todavía no se pueden juzgar) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python criterio_fraude.py`.

**Respuesta 1:** ¿qué decisión te dio la semana del 23 de noviembre? ¿Por qué el script no la juzga todavía, si su recall ya está calculado?

Al 14 de diciembre dio **`esperar`**, con recall provisional de **0,394** (26 de 66 fraudes confirmados) y costo de **USD 1.717**. El plazo de 21 días desde el domingo 29 vence el 20 de diciembre. Las confirmaciones pendientes todavía pueden cambiar el denominador, las falsas alarmas y el costo.

**Respuesta 2:** ¿qué origen de tarjeta te salió para revisar? Ponlo en la unidad de quien paga: de cada 100 compras legítimas de ese grupo, ¿a cuántas el sistema las manda a revisión? ¿Y en el total?

Las tarjetas **extranjeras**. Se enviaron a revisión **9,8 de cada 100** compras legítimas de ese grupo (24 de 244), frente a **3,5 de cada 100** en el total (98 de 2.832).

**Respuesta 3:** ese grupo aparece en las semanas en que el modelo funcionaba bien: el recall era 0.77 y 0.74. ¿Ajustar, retirar o seguir igual? ¿Quién tendría que decidirlo, y qué necesita saber?

Revisaría la disparidad y prepararía un ajuste acotado si se confirma. El equipo de riesgo de pagos debería decidirlo con Operaciones y Atención al Cliente. Necesita conocer cuántas compras legítimas se demoran, cuánto duran las revisiones, si los titulares tienen un canal para reclamar y qué pasaría con el fraude detectado si cambia el umbral. Evaluaría el ajuste en semanas maduras, con resultados globales y por origen de tarjeta.

**Si terminas antes:** cambia `HOY` a `"2026-12-21"` y corre de nuevo. ¿Qué cambia en la semana del 23, y por qué una semana de espera cambió la decisión?

Al 21 de diciembre la decisión pasó a **`retirar`**. La semana maduró con **82 fraudes**, recall **0,402** y costo **USD 2.056**. Los costos de las semanas del 16 y del 23 (USD 2.359 y USD 2.056) alcanzaron el umbral de **USD 1.734** en dos semanas consecutivas.

## Ejercicio 3: el criterio de retirada de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/proyecto/README.md). Esta vez no hay plantilla.

### Entregable: `docs/criterio_retirada.md`

[Criterio de retirada de ECU911](../../psets/proyecto/docs/criterio_retirada.md)

- **Qué reemplaza al modelo** si se apaga: la línea base de tu PSet 3, una regla o el proceso de antes, y qué pierde quien usa las predicciones mientras tanto.
- **Las condiciones**, cada una con su respuesta (revisar, ajustar o retirar), una métrica que tu monitoreo ya registra (la de desempeño, la de deriva o una de sistema), el umbral, cuántos períodos seguidos tiene que cumplirse y por qué ese número.
- **Al menos una condición por grupo:** el grupo de tus datos donde un error del modelo cae sobre alguien distinto (una zona, un tipo de cliente, un producto), con su métrica desagregada y el mínimo de casos para juzgarlo. Si en tu proyecto ninguno aplica, explica por qué.
- **Qué riesgo justifica cada condición:** operativo (lo que cuesta un error) o ético (a quién perjudica y si puede reclamar).
- **Quién decide y quién se entera** en cada respuesta, y qué tiene que cumplir una versión nueva para volver a producción.
- **Lo que tu criterio no ve:** una situación en que el modelo empeora sin que ninguna condición se cumpla.

**¿Qué condición de tu criterio se hubiera cumplido ya, con los datos de tu monitoreo de las Semanas 13 y 14?**

En la simulación de la Semana 14, la revisión por **PSI > 0,35** se habría abierto en 172 de 377 ventanas sesgadas y en cero de 377 históricas. Los MAE altos de la Semana 13 correspondían a tres pronósticos de un solo día por semana. Con ellos aún no se puede aplicar la regla de retirada.

**¿En qué grupo de tus datos el error del modelo perjudica más, y por qué ese y no otro?**

Prioricé los **23 cantones de mayor demanda histórica**. En la prueba, la subestimación media fue de **12,80 emergencias por cantón y día**, frente a **1,52** en el resto. Allí el desfase absoluto puede dejar más atenciones sin cobertura prevista. El criterio también documenta cómo un pico aislado en un cantón pequeño puede pasar desapercibido.

## Antes de la próxima sesión

**Sin lectura nueva.** La próxima sesión es el Laboratorio Integrador II, para cerrar el PSet 4. Revisa la tabla de entregables de [`psets/pset-04/README.md`](../../psets/pset-04/README.md) y anota qué pieza de tu proyecto falta o no corre todavía.

El verificador encontró **11 de 12 piezas**. Falta `docs/decision_modelo.md` para vincular la corrida elegida en PSet 3 con la versión publicada en el registro. También queda verificar en un Codespace limpio que el modelo pueda exportarse, que la imagen se construya y que la API responda con la identidad esperada. [Verificación de la próxima sesión](../semana-15-sesion-02/README.md)
