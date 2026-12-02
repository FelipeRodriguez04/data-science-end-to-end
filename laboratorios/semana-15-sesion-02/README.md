# Semana 15, Sesión 2: Laboratorio Integrador II, cierre de un proyecto de principio a fin

> Objetivo de la sesión: aplicar de forma integrada los temas de modelado, despliegue, monitoreo y comunicación del curso al cierre del Proyecto Final.

**Sin lectura nueva.** Hoy no hay concepto nuevo: es la sesión para cerrar el PSet 4, que vence hoy. El enunciado completo está en [`psets/pset-04/README.md`](../../psets/pset-04/README.md).

## Antes de empezar

Sincroniza tu fork, abre tu Codespace y corre, desde la raíz del repositorio:

```
python laboratorios/semana-15-sesion-02/revisar_entrega.py psets/proyecto
```

El script revisa que cada pieza del PSet 4 esté donde se pide y tenga lo mínimo. Mira los archivos, no los ejecuta: un `OK` dice que la pieza está, no que funcione.

**Copia aquí lo que te dio el script, la primera vez que lo corriste:**

```text
OK     Patron de despliegue
OK     Pruebas del pipeline
OK     Servicio de prediccion
OK     Modelo registrado y versionado
OK     Metricas del servicio
OK     Simulacion de deriva
OK     Alerta de deriva en el servicio
OK     Resultados, tecnico y ejecutivo
OK     Criterio de retirada
OK     README: Como correr el servicio
FALTA  run_id del modelo elegido: no existe docs/decision_modelo.md
OK     GitHub Actions

11 de 12 piezas en su lugar.
```

## Parte 1: lo que falta

Ordena lo que el script marcó como `FALTA` o `REVISA`, más lo que tú sabes que no funciona aunque el script diga `OK`. Para cada pieza, escribe qué te falta hacer y cuánto tiempo crees que te toma.

| Pieza | Qué falta | Tiempo estimado |
|---|---|---|
| Identidad del modelo | Documentar el `run_id` original y comprobar que la versión exportada reproduce sus predicciones de prueba. | 20 min |
| Inicio en un registro vacío | Poner el registro, la promoción y la exportación en el orden que necesita un clon nuevo. | 25 min |
| Prueba de la máquina limpia | Crear un entorno Linux y un registro vacíos, construir la imagen y verificar salud y predicción. | 25 min |
| Entrega y CI | Verificar las 12 piezas, comprobar GitHub Actions para el commit de entrega y subir el tag. | 10 min más la espera del workflow |

Empieza por lo que impide que otra persona corra tu proyecto: el workflow de GitHub Actions, la sección **Cómo correr el servicio** del `README.md` y el `run_id` de `docs/decision_modelo.md`. Una pieza que existe pero que nadie más puede correr no se puede revisar.

## Parte 2: la prueba de la máquina limpia

Cuando el script te dé `OK` en las piezas que pide el enunciado, trabaja en pareja. Tu compañero abre un Codespace nuevo sobre tu fork (no el tuyo, que ya tiene todo instalado) y sigue tu `README.md` al pie de la letra, sin preguntarte nada: construye la imagen del servicio, la levanta y manda la petición de ejemplo. Tú solo miras y anotas. Después cambian.

**¿En qué paso de tu README se detuvo tu compañero? ¿Qué daba por hecho tu README que en una máquina nueva no estaba?**

La prueba se hizo en un clon limpio con la imagen Linux de Python 3.11 del Dev Container del curso. Una instalación parcial dejó una versión de SQLAlchemy incompatible con MLflow. Con el `requirements.txt` de la raíz, el servidor arrancó y el registro comenzó vacío, sin alias `produccion`. El README ahora indica instalar las versiones del curso y registrar y promover el modelo antes de exportarlo. Queda pendiente la repetición por un compañero en su Codespace.

**¿La versión del modelo que respondió el servicio es la que corresponde al `run_id` de `docs/decision_modelo.md`? ¿Cómo lo comprobaron?**

Sí. La corrida elegida en PSet 3 es `0c40681fa7d54d56a75a95cd8ee29f5e`. La versión 1 del registro histórico reprodujo las 84.448 predicciones del original a cuatro decimales. En el registro limpio, la versión 1 quedó en la corrida `0038184c55584d08b31002642c4ff1a5`, con la misma huella de predicciones y el identificador original en la etiqueta `run_id_pset3`. El contenedor devolvió HTTP 200 y **7,0791 emergencias estimadas** para el cantón 0101. Salud y predicción devolvieron la versión y la corrida de MLflow y la huella del archivo exportado. [Decisión del modelo](../../psets/proyecto/docs/decision_modelo.md)

**El último commit de tu entrega, ¿tiene el check verde de GitHub Actions? Pega el enlace a la ejecución:**

[Ejecución de GitHub Actions asociada al tag pset-04](https://github.com/FelipeRodriguez04/data-science-end-to-end/actions/workflows/pruebas.yml?query=branch%3Apset-04)

## Parte 3: cada decisión con su razón

El PSet 4 se revisa por las decisiones, no solo por las piezas. Para cada una, escribe en una línea la razón que está en tu proyecto (en qué archivo y con qué número). Si no la encuentras escrita, es lo siguiente que agregas.

| Decisión | La razón, con su número | Dónde está escrita |
|---|---|---|
| Batch u online | Lote diario de 224 cantones, con meta de publicación de 60 minutos tras el cierre de datos para planificar a tres días. | [Despliegue](../../psets/proyecto/docs/despliegue.md#decisión-usuario-y-latencia) |
| Las métricas del servicio | Un 5xx activa revisión del servicio. El costo del error pondera 3× la subestimación porque puede dejar turnos con cobertura insuficiente. | [Monitoreo](../../psets/proyecto/docs/monitoreo.md) |
| El umbral de la alerta de deriva | PSI > 0,35 por variable en 224 predicciones. Alertó en 0 de 377 lotes históricos y en 172 de 377 sesgados. | [Deriva](../../psets/proyecto/docs/monitoreo.md#deriva) |
| El criterio de retirada | MAE > 7,73 durante dos semanas completas consecutivas, con 95 % de cobertura por semana, por riesgo de asignar mal la capacidad. | [Criterio de retirada](../../psets/proyecto/docs/criterio_retirada.md#señales-y-respuesta) |

## Checklist final

- [x] `revisar_entrega.py` da `OK` en las 12 piezas.
- [ ] Un compañero corrió tu servicio desde un Codespace nuevo, siguiendo solo tu `README.md`.
- [x] El servicio carga la versión registrada que corresponde al `run_id` del PSet 3.
- [x] El último commit tiene el check verde de GitHub Actions.
- [x] Cada decisión de la Parte 3 tiene su razón escrita en el proyecto.
- [x] Hiciste el tag `pset-04` y lo subiste, como dice "Cómo entregar" en [`psets/README.md`](../../psets/README.md).

## Antes de la próxima sesión

**Sin lectura nueva.** En la Semana 16, Sesión 1 presentas tu proyecto completo, de la formulación al monitoreo, en 5 minutos, ante el resto de la clase como audiencia ejecutiva. Revisa la lectura de comunicación de la Semana 14, Sesión 2.

¿Cuál es la única oración que quieres que quien te escucha recuerde de tu proyecto?

El pronóstico ayuda a planificar la cobertura de ECU911 con tres días de anticipación y reduce en unas 31 emergencias por cantón y día la diferencia frente a usar una cifra histórica fija.
