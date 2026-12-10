# Semana 1, Sesión 2: Ciclo de vida de un proyecto de ciencia de datos

> Objetivo: describir las fases del ciclo de vida de un sistema de ciencia de datos y ubicar, en un caso real, en qué fase se originó una falla del proyecto.

**Lectura previa de esta sesión:** ["Machine Learning vs Traditional Software Development"](https://billcrichmond.medium.com/machine-learning-vs-traditional-software-development-96923dc5ffbc), Bill Richmond.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 1: Overview of Machine Learning Systems (Chip Huyen).

## Antes de empezar

Lectura:

**Según el artículo, ¿en qué se diferencia construir un sistema de machine learning de construir software tradicional?**

El software tradicional ejecuta reglas escritas por su equipo. Un modelo aprende relaciones a partir de ejemplos, por lo que también hay que evaluar la calidad de esos datos y vigilar cómo cambian en uso.

**¿Qué fase necesita un proyecto de machine learning que no existiría si el mismo sistema se construyera con reglas escritas a mano?**

Desarrollar y validar un modelo con datos históricos y un conjunto reservado para evaluación.

## Las siete fases del ciclo de vida

Anota, en una frase, qué implica cada fase mientras se explica:

1. Formular el problema. Definir qué decisión cambiará, quién la toma, qué resultado se predice y con qué métrica se evaluará.
2. Conseguir y preparar los datos. Reunir datos representativos, documentar su origen y corregir problemas de calidad antes de dividirlos para evaluar.
3. Construir features. Construir variables que representen el problema y estén disponibles en el momento de predecir.
4. Desarrollar y evaluar el modelo. Entrenar candidatos, compararlos con una línea base y medir el error con ejemplos reservados.
5. Desplegar. Integrar el modelo y su preparación en el proceso que solicitará predicciones, con una versión identificable.
6. Monitorear. Medir cómo cambian los datos, el rendimiento del servicio y los errores del modelo cuando llegan los resultados reales.
7. Comunicar. Explicar resultados, costos, limitaciones y la decisión que se necesita de la persona responsable.

**¿Qué significa que el ciclo sea iterativo? Da un ejemplo de una fase que regresa a otra.**

Si el monitoreo revela más correos legítimos bloqueados, vuelvo a revisar los ejemplos etiquetados, la métrica y el umbral.

## Ejercicio 1: un filtro de spam

Enunciado: un servicio de correo quiere construir un filtro de spam.

**Respuesta 1, antes de ver la solución:** ¿qué datos necesita este proyecto, y de dónde sale la etiqueta "spam" o "no spam" de cada correo?

Necesita encabezados, dominio del remitente y contenido permitido para entrenamiento. Las etiquetas salen de revisiones y acciones como marcar como spam o recuperar un mensaje del filtro. Esas señales pueden contener errores.

**Respuesta 2:** de las siete fases, ¿cuál crees que es la más fácil de subestimar en este proyecto? ¿Por qué?

Monitorear. Los remitentes cambian sus campañas y un falso positivo puede ocultar un correo importante sin que el servicio falle técnicamente.

**Las siete fases, tal como las resuelvo yo:**

Formular el problema como filtrar correo entrante con pocos falsos positivos. Reunir correo etiquetado y separar por fecha. Construir features de contenido y remitente. Comparar el modelo con una regla base. Desplegar primero en modo observación. Monitorear falsos positivos y nuevas campañas. Comunicar la tasa de errores y cómo recuperar mensajes.

## Ejercicio 2: Zillow Offers

Enunciado: Zillow, la plataforma inmobiliaria más grande de Estados Unidos, operó Zillow Offers, un negocio en el que un algoritmo compraba casas directamente a sus dueños, a un precio calculado por el propio modelo, para revenderlas después con margen. El 2 de noviembre de 2021, Zillow anunció el cierre total del negocio: una pérdida de 304 millones de dólares en un solo trimestre, 9,680 casas compradas en ese trimestre que ya no podía revender al precio esperado, y el despido de 2,000 empleados.

**Respuesta 1, antes de ver la solución:** el modelo funcionó lo suficientemente bien como para escalar el negocio a miles de compras antes de fallar. ¿Qué te dice eso sobre si la falla estuvo en la fase de desarrollo del modelo?

Escalar las compras demuestra que el sistema operaba con un volumen alto. Para saber si el desarrollo fue adecuado también hace falta comprobar el error al precio y plazo reales de reventa.

**Respuesta 2:** ¿en qué fase ubicas el origen de la falla? Nombra el hecho del caso que sostiene tu respuesta.

Lo ubico en la formulación de la decisión y su monitoreo. Zillow compró 9.680 casas en un trimestre que ya no podía revender a los precios esperados. La exposición creció aun cuando una desviación de precio por casa se multiplicaba por miles.

**El recorrido completo, tal como lo resuelvo yo:**

El caso describe la compra y reventa como objetivo, un algoritmo de precios como desarrollo y miles de compras como despliegue. La nota reporta la pérdida y el cierre. Para evaluar los datos y las features concretas haría falta información adicional.

## Durante el ConcepTest

**Tu voto** (A, B, C o D):

Respuesta individual de repaso.

**Tu razonamiento:**

El desempeño técnico solo tiene sentido junto con el costo de los errores y la decisión que automatiza el modelo.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Actividad de discusión en clase. Dejé por escrito el razonamiento individual.

## Ejercicio 3: mapear un caso al ciclo de vida

En pareja. Cada pareja recibe uno de estos tres casos:

- [Caso A: la herramienta de reclutamiento de Amazon](./casos/caso-a-amazon-reclutamiento.md)
- [Caso B: Google Flu Trends](./casos/caso-b-google-flu-trends.md)
- [Caso C: el modelo de sepsis de Epic](./casos/caso-c-epic-sepsis.md)

Copia [`mapa-ciclo-de-vida.md`](./mapa-ciclo-de-vida.md) en esta misma carpeta con el nombre `mapa-<tu-nombre>.md` y llénalo con tu pareja a partir de los hechos del caso. Cada uno sube su propio archivo a su fork.

El criterio es el mismo de la diapositiva 12: ubicar un evento en una fase exige señalar el hecho del caso que lo sostiene (una fecha, una cifra, una decisión documentada). Si no hay un hecho que lo sostenga, escríbelo como hipótesis, no como mapeo.

[Entrega individual de Felipe Rodríguez](./mapa-felipe-rodriguez.md).

## Antes de la próxima sesión

Pregunta: si la falla de Zillow estuvo en cómo se vigiló el problema de negocio y no en el modelo en sí, ¿qué tendría que haber estado definido desde el principio del proyecto para detectar el problema antes de que costara 304 millones de dólares?

Definir margen neto por casa, inventario y capital expuesto, contrastarlos con precios reales de reventa y fijar un límite de pérdida a partir del cual se detengan las compras.
