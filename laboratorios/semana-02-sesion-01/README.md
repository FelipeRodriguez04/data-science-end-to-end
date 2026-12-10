# Semana 2, Sesión 1: Formulación de problemas de negocio y métricas de éxito

> Objetivo: traducir el problema de negocio de tu proyecto propio en un problema de ciencia de datos con una métrica de éxito medible y un criterio de decisión explícito.

**Lectura previa de esta sesión:** ["Data Science: How to Frame the Business Problems as Machine-Learning Problems (Part I)"](https://vinaysays.medium.com/data-science-how-to-frame-the-business-problems-as-machine-learning-problems-part-i-f4c71993f147), Vinay Roy.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 2 (Chip Huyen).

## Antes de empezar

Lectura:

**¿Qué pasos sugiere el artículo antes de convertir un problema de negocio en un proyecto de machine learning?**

Identificar usuario y decisión, definir una salida y un horizonte medibles, revisar datos disponibles y acordar una métrica y una línea base.

**¿Por qué, según el artículo, a veces conviene preferir una solución basada en reglas simples en vez de un modelo?**

Una regla puede resolver la decisión con menor costo de operación y mayor trazabilidad. Primero mediría qué valor adicional podría aportar un modelo.

## Ejercicio 1: un servicio de streaming

Enunciado: un servicio de streaming quiere reducir cuántos usuarios cancelan su suscripción cada mes.

**Respuesta 1, antes de ver la solución:** ¿qué predicción concreta usarías aquí, en una sola frase?

Estimar hoy la probabilidad de que una suscripción activa se cancele en los próximos 30 días.

**Respuesta 2:** si el umbral de decisión bajara de 70% a 30%, ¿a cuántos más usuarios se contactaría, y qué le pasaría al costo del equipo de retención?

Se sumarían los usuarios con probabilidades desde 30 % hasta menos de 70 %. Para contar personas hace falta la distribución de scores. A mayor cantidad de contactos, mayor costo si el costo unitario se mantiene.

**La formulación completa, tal como la resuelvo yo:**

Usaría actividad, pagos y cancelaciones históricas. Mediría cancelaciones evitadas y costo por retención contra un grupo sin contacto. Empezaría con 70 % en una prueba acotada y ajustaría según el beneficio y la capacidad del equipo.

## Ejercicio 2: una universidad

Enunciado: una universidad quiere identificar a qué estudiantes ofrecerles tutoría académica antes de que abandonen la carrera.

**Respuesta 1, antes de ver la solución:** ¿qué dato hace falta aquí que no estaba disponible en el Ejercicio 1?

Hace falta un registro longitudinal que permita distinguir abandono, pausa autorizada y graduación, y saber quién recibió tutoría y cuándo.

**Respuesta 2:** si el umbral de decisión fuera 90% en vez de 60%, ¿qué tipo de estudiante se quedaría sin tutoría que sí la necesitaba?

Una persona con riesgo estimado de 75 %. Con 60 % recibe la oferta y con 90 % queda fuera.

**La formulación completa, tal como la resuelvo yo:**

Predecir abandono en el próximo período con asistencia, matrícula y calificaciones disponibles a tiempo. Evaluar permanencia frente a la oferta actual. Empezar con un umbral de 60 % y confirmar cupos y falsos negativos con el equipo de tutoría.

## Durante el ConcepTest

**Tu voto** (A, B o C):

Respuesta individual de repaso.

**Tu razonamiento:**

El umbral determina la acción. Su evaluación debe contemplar cuántas intervenciones se pueden atender y cuánto cuesta omitir un caso.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Actividad de discusión en clase. Dejé por escrito el razonamiento individual.

## Ejercicio 3: tu propio proyecto

Usa exactamente el mismo formato de los Ejercicios 1 y 2, aplicado a tu proyecto. No hay una respuesta ya construida esta vez: defiende tu elección de umbral con una razón de negocio concreta.

**Respuesta:** ¿qué necesitas predecir exactamente? Debe ser un evento o valor concreto y medible, no el objetivo de negocio completo.

Al cierre del día t, estimar la demanda de emergencias por cantón a t+3 para apoyar la planificación. El proyecto final plantea además alertas de demanda alta a t+3 y t+7.

**Datos:** ¿qué datos necesitas para esa predicción? ¿Existen ya, o hay que conseguirlos?

Usar el histórico diario por cantón de ECU911 y un calendario de feriados. La tabla agregada ya está disponible. Para medir el impacto operativo hacen falta registros de decisiones de capacidad y cobertura.

**Métrica de éxito:** ¿cómo medirás si el proyecto funcionó? Debe ser verificable con datos existentes, idealmente con un punto de comparación (grupo de control o línea base).

Medir el MAE frente a la mediana de entrenamiento y, en una evaluación operativa, comparar la cobertura de turnos de alta demanda con la planificación habitual.

**Umbral de decisión:** ¿en qué punto esa predicción se convierte en una acción? ¿Por qué ese punto y no otro? Nombra qué tipo de error (falsa alarma o caso no detectado) es cuesta más caro a tu proyecto.

Propondría revisión al superar el percentil 90 histórico del cantón, calculado antes del período evaluado. La subestimación puede dejar capacidad insuficiente. Revisaría también cuántas alertas puede atender el equipo.


## Antes de la próxima sesión

Pregunta: ya tienes una predicción concreta y una métrica medible, ¿pero es realista conseguir esos datos, y hay evidencia de que el negocio va a actuar sobre esa predicción?

Los conteos y el calendario permiten probar el pronóstico. La capacidad de actuar y los costos deben validarse con el equipo de planificación antes del uso operativo.
