# Semana 2, Sesión 2: Diseño de proyectos, viabilidad, riesgos y gestión de expectativas

> Objetivo de la sesión: evaluar la viabilidad técnica y de negocio de tu proyecto propio, e identificar al menos dos riesgos que podrían invalidar tus supuestos, antes de invertir en su desarrollo.

**Lectura previa de esta sesión:** ["Assessing the Feasibility of Research and Data Science Projects"](https://towardsdatascience.com/assessing-the-feasibility-of-research-and-data-science-projects-dcd8fe3215ae/), Towards Data Science.

**Referencia de esta sesión:** Designing Machine Learning Systems, Capítulo 2 (Chip Huyen).

## Antes de empezar

Antes de la sesión, responde por tu cuenta a partir de la lectura previa:

**¿Qué es el ORA Score y qué dos probabilidades combina?**

Combina la probabilidad de viabilidad técnica y la probabilidad de éxito comercial u operativo bajo el supuesto de que la solución funciona.

**¿Por qué evaluar solo la viabilidad técnica no alcanza para aprobar un proyecto?**

También deben existir un responsable, una acción viable y un beneficio que supere el costo de usar el sistema.

## Ejercicio 1: un filtro de spam

Enunciado: un servicio de correo quiere reducir el spam que llega a la bandeja de entrada de sus usuarios.

**Respuesta 1, antes de ver la solución:** con lo que sabes de viabilidad técnica y de negocio, ¿qué predicción y qué datos usarías aquí?

Estimaría la probabilidad de spam con ejemplos etiquetados y señales del encabezado y del texto disponibles al recibir el mensaje.

**Respuesta 2:** aunque este proyecto parece sencillo y viable, ¿qué riesgo le pondrías?

Los falsos positivos pueden ocultar correos legítimos. También pueden cambiar los patrones de las campañas.

**La formulación completa, tal como la resuelvo yo:**

Hay datos históricos aprovechables y una acción directa, filtrar o enviar a cuarentena. Validaría con usuarios y vigilaría etiquetas erróneas y cambios en las campañas.

## Ejercicio 2: una cadena de clínicas dentales

Enunciado: una cadena de clínicas dentales quiere que un sistema recomiende automáticamente qué tratamiento ofrecer a cada paciente, a partir de su historial.

**Respuesta 1, antes de ver la solución:** comparado con el filtro de spam del Ejercicio 1, ¿qué esperas que sea más difícil de conseguir en este caso?

Historias clínicas representativas y etiquetas revisadas por profesionales, con consentimiento, criterios de tratamiento y resultados comparables.

**Respuesta 2:** ¿qué podría salir mal con la forma en que se entrenó este sistema, si solo se probó en una sucursal?

La sucursal puede atender pacientes o usar protocolos distintos. Mediría resultados separando sucursales antes de confiar en el sistema en otra clínica.

**La formulación completa, tal como la resuelvo yo:**

Evaluaría si se puede generalizar con datos de varias sucursales. El profesional conserva la decisión. Los riesgos principales son trasladar sesgos de la primera sucursal y confundir lo que se indicó con lo que era adecuado.

## Durante la discusión socrática: el caso IBM Watson for Oncology y Stitch Fix

**Pregunta de apertura:** ¿a cuál de los dos casos (Watson o Stitch Fix) se parece más el riesgo de generalización que identificaste en el Ejercicio 2?

Se parece a Watson por la dificultad de generalizar recomendaciones clínicas a pacientes y prácticas distintos.

**Tu voto** (A, B, C o D):

Respuesta individual de repaso.

**Tu razonamiento:**

Una evaluación interna solo describe el contexto probado. Para el despliegue hacen falta validación externa y responsables de la decisión.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Actividad de discusión en clase. Dejé por escrito el razonamiento individual.

## Ejercicio 3: tu propio proyecto

Usa exactamente el mismo formato de los Ejercicios 1 y 2, aplicado a tu proyecto propio. No hay una respuesta ya construida esta vez.

### Paso 1: premortem cruzado en pareja (6 minutos)

Hazle a tu compañero, sobre su proyecto, exactamente esta pregunta, y anota lo que responda. Después, cambien de rol.

> "Estamos en la semana 16 del semestre. Tu proyecto no funcionó: nadie lo usa, o los resultados no fueron los esperados. ¿Qué fue lo que pasó?"

Respuesta de tu compañero sobre tu proyecto:

Premortem individual. El pronóstico llegó tarde porque los datos se publicaron después de cerrar los turnos que pretendía ayudar a planificar.

### Paso 2: Canvas de Viabilidad y Riesgos (6 minutos, individual)

Llena la plantilla completa: [`plantilla-canvas-viabilidad-riesgos.md`](./plantilla-canvas-viabilidad-riesgos.md). Copia el archivo con el nombre `canvas-<tu-nombre>.md` en esta misma carpeta antes de llenarlo. Si tu profesor pidió usar el tablero de Miro del curso en vez de este archivo, llena ahí las mismas siete secciones.

Incluye al menos dos riesgos, cada uno con el supuesto concreto que rompe (no una descripción genérica). Usa la respuesta del premortem del Paso 1 como punto de partida.

### Paso 3: intercambio final (3 minutos)

Intercambia tu canvas con tu pareja. Anota una pregunta o una duda sobre el suyo:

Pregunta para el intercambio. ¿Cómo probarías que tu equipo puede cambiar una decisión antes de que pierda valor?

[Entrega individual de Felipe Rodríguez](./canvas-felipe-rodriguez.md).

## Antes de la próxima sesión

El Canvas que llenaste hoy es la base directa del **PSet 1: Propuesta del proyecto y su ambiente** (ver `psets/pset-01/`), que se asigna al cierre de esta sesión.

Pregunta: si tu proyecto es viable y ya conoces sus riesgos principales, ¿por qué un notebook que funciona perfecto en mi laptop podría fallar por completo en la tuya?

El notebook depende de versiones, rutas, datos y bibliotecas del sistema. Un entorno reproducible fija esas piezas y permite repetir la ejecución en otra máquina.
