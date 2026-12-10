# Semana 7, Sesión 2: Repaso Medio Semestre

> Objetivo de la sesión: consolidar los conceptos de formulación de problemas e infraestructura de datos mediante preguntas dirigidas por ustedes mismos, y relacionar el concepto de contrato de datos con el pipeline de su propio proyecto.

**Lectura previa de esta sesión:** ["What Is a Data Contract?"](https://www.ibm.com/think/topics/data-contract), IBM Think.

**Referencia:** ["From Monolith to Contract-Driven Data Mesh"](https://towardsdatascience.com/from-monolith-to-contract-driven-data-mesh/), Towards Data Science.

Esta sesión no tiene un ejercicio de código nuevo. Es una guía de repaso: la llenas antes de la sesión, con tus propias preguntas sin resolver, y la usas durante la sesión para seguir el turno de preguntas y la discusión del cierre.

## Antes de la sesión: tu pregunta por categoría

Para cada categoría, escribe la pregunta concreta que todavía no puedes responder con seguridad, no una duda general. "No entendí bien Kestra" no se puede resolver en dos minutos; "no sé por qué mi flow no espera a que Postgres esté listo" sí.

Si una categoría ya te quedó completamente clara, escribe "sin pregunta" y seguimos a la siguiente en clase.

**Formulación de problemas (Semanas 1-2):**

¿Cómo fijo un umbral si planificación puede revisar solo un número limitado de cantones al día?

**Contenedores e infraestructura como código (Semana 3):**

¿Cómo compruebo que un contenedor usa el nombre del servicio y que la base ya está lista?

**Orquestación y calidad de datos (Semana 4):**

¿Qué clave impide duplicar un mes si se reintenta la ingesta?

**Warehouse y modelado analítico (Semana 5):**

¿Cómo distingue dbt el linaje declarado con ref de una referencia SQL directa?

**Procesamiento batch y streaming (Semana 6):**

¿Cómo comparo resultados de Spark y DuckDB si los decimales difieren por redondeo?

**Integración de principio a fin (Semana 7, Sesión 1):**

¿Qué reconciliación demuestra que cada etapa consumió la salida de la anterior?

## Durante el turno de preguntas

Espacio para anotar, de las preguntas de tus compañeros, la que más te sirvió a ti también (la que resolvió algo que no habías anotado como tu propia pregunta):

Pregunta de repaso individual. ¿Cómo impido que un backfill sobrescriba los datos de una fecha equivocada?

## Discusión complementaria, contrato de datos

**Antes de la discusión, a partir de la lectura:** según el artículo de IBM, ¿qué distingue a un contrato de datos de la documentación tradicional de un esquema?

Un contrato añade significado, calidad, disponibilidad y responsabilidades al esquema.

**Pregunta de la discusión:** ¿qué garantiza un contrato de datos entre el equipo que produce y el equipo que consume un pipeline, que una prueba de dbt corriendo en silencio no garantiza por sí sola?

Fija el compromiso entre productor y consumidor sobre el significado de los datos, la entrega y cómo se notifican cambios e incumplimientos.

**Después de la discusión, ¿qué agregarías o cambiarías de tu respuesta?**

Añadiría responsable, política de compatibilidad y procedimiento de aviso ante cambios de esquema.

**Aplicado a tu propio proyecto:** de las pruebas `unique`/`not_null` que ya escribiste en el `schema.yml` de dbt (Semana 5, Sesión 2), elige una columna de tu warehouse cuyo significado exacto no queda claro solo con el nombre de la columna (¿una fecha en qué huso horario? ¿un monto con o sin impuesto?). Escribe, en una frase, la aclaración que le harías a alguien que fuera a consumir esa tabla sin haber visto tu código.

`fecha` identifica el día calendario en Ecuador del conteo por cantón. La combinación fecha y cantón es única.

## Antes de la próxima sesión

La próxima sesión es la Evaluación Medio Semestre. Repasa las seis categorías del mapa de repaso de esta sesión, con especial atención a las preguntas que anotaste arriba.
