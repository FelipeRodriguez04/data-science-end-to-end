# ECU911: planificación de demanda de emergencias

El modelo actual estima el volumen de emergencias por cantón en t+3, al cierre de t, como práctica exploratoria para apoyar planificación de capacidad. Las alertas de demanda alta a t+3 y t+7 del proyecto final requieren todavía sus etiquetas y evaluación de clasificación.

El monitoreo usa el MAE en emergencias por cantón y día y un costo relativo que pondera tres veces la subestimación. Los umbrales y las acciones se describen en el [criterio de retirada](docs/criterio_retirada.md).

## Datos

| Fuente | Qué contiene | Cómo se obtiene | Dónde queda |
|---|---|---|---|
| Tabla agregada de ECU911 | Conteos diarios por cantón desde julio de 2021, históricos, calendario y objetivos a t+3 y t+7 | El clon incluye la [tabla de la práctica de EDA](../../laboratorios/semana-08-sesion-02/plantilla-eda/obt_emergencias_canton_dia.csv) | `laboratorios/semana-08-sesion-02/plantilla-eda/obt_emergencias_canton_dia.csv` |

El registro de MLflow y los artefactos exportados se generan localmente. El CSV agregado incluido permite reproducir el bosque de este servicio sin descargar los datos crudos.

## Cómo correr el pipeline de datos

La reproducción del servicio comienza con la tabla agregada del laboratorio de EDA. El módulo `modelado/pipeline_proyecto.py` prepara las variables y separa entrenamiento y prueba por fecha. Para reproducir el PSet 4, sigue los pasos de MLflow y Docker de abajo.

## Cómo entrenar y evaluar el modelo

Los candidatos y el corte temporal se documentan en la [decisión del modelo](docs/decision_modelo.md). El script de registro reutiliza la preparación y la partición del PSet 3. Los pasos desde una copia limpia están en [Cómo correr el servicio](#cómo-correr-el-servicio).

## Modelo final

El bosque regularizado de 100 árboles obtuvo **5,632802** de MAE frente a **36,630104** de la mediana de entrenamiento. La corrida elegida es `0c40681fa7d54d56a75a95cd8ee29f5e`. La [decisión del modelo](docs/decision_modelo.md) vincula la corrida con la versión servida y explica cómo comprobar la correspondencia en otro registro.

## Cómo correr el servicio

El servicio exporta el alias `produccion` del registro **`ecu911-volumen-emergencias-t3`**, con scikit-learn **1.5.2**. En el registro histórico, es la **versión 1**, corrida `564e0872f87e4c48801b363c9014425c`, verificada contra las predicciones de la corrida elegida en PSet 3. La API estima el volumen diario a t+3. [Versionado y rollback](docs/despliegue.md#versionado-y-registro)

### 1. Registrar y exportar desde MLflow

Abre el fork en un Codespace con Docker y Python 3.11, usando la rama `main` o el tag `pset-04`. Deja que el Dev Container instale el `requirements.txt` de la raíz, que fija tanto MLflow como SQLAlchemy. Desde la raíz del repositorio, comprueba que Docker y MLflow responden:

```bash
docker info --format '{{.OSType}}'
bash .devcontainer/mlflow-server.sh
export MLFLOW_TRACKING_URI=http://127.0.0.1:5050
curl -fsS "$MLFLOW_TRACKING_URI/health"
cd psets/proyecto
```

En un registro nuevo, registra y promueve el bosque reproducido:

```bash
python -m servicio.registrar_modelo --arboles 100 --reproducir-pset3
python -m servicio.promover 1 --responsable TU_NOMBRE --motivo "Reproducción verificada del PSet 3"
python -m servicio.exportar_modelo
```

En un registro vacío la versión creada es **1**. Si ya hay corridas, usa el número que imprime `registrar_modelo`. Si ese registro ya tiene el alias `produccion` de la práctica, ejecuta directamente `python -m servicio.exportar_modelo`. El entrenamiento toma algunos minutos. El modo `--reproducir-pset3` exige que el CSV y las 84.448 predicciones de prueba coincidan con las huellas de la [corrida original](docs/decision_modelo.md#correspondencia-con-el-servicio).

Esto resuelve `models:/ecu911-volumen-emergencias-t3@produccion`, carga la versión numérica resuelta y escribe `servicio/modelo.joblib`, `servicio/modelo_version.txt` y `servicio/modelo_metadata.json`. Los tres son locales, están ignorados por Git y se regeneran juntos. El script verifica que la versión de scikit-learn coincida con la registrada y guarda el número de versión, el run ID y la huella SHA-256 del archivo exportado. Al arrancar, la API comprueba esa huella y su correspondencia con `modelo_version.txt`.

Cada registro nuevo asigna un identificador propio. Para comprobar el vínculo con el PSet 3, consulta el alias recién promovido y la etiqueta de la corrida:

```bash
python - <<'PY'
from mlflow import MlflowClient

cliente = MlflowClient()
version = cliente.get_model_version_by_alias("ecu911-volumen-emergencias-t3", "produccion")
corrida = cliente.get_run(version.run_id)
print(version.version, version.run_id, corrida.data.tags.get("run_id_pset3"))
PY
```

En la reproducción, el tercer valor debe ser `0c40681fa7d54d56a75a95cd8ee29f5e`. Los dos primeros deben coincidir con `version_modelo` y `run_id` en `GET /salud` y en la respuesta de predicción.

### 2. Construir y levantar

Desde `psets/proyecto/`:

```bash
docker build -f servicio/Dockerfile -t servicio-ecu911 .
docker run -d --name servicio-ecu911-registro -p 127.0.0.1:8002:8000 servicio-ecu911
```

El contexto debe ser `psets/proyecto/`, porque la imagen copia tanto `modelado/pipeline_proyecto.py` como `servicio/`. El puerto **8002** evita ocupar los puertos 8000 y 8001 usados por los ejercicios de taxis. Abre `/docs` en ese puerto para la documentación interactiva.

Para ejecutarlo directamente, también desde `psets/proyecto/`: `uvicorn servicio.api:app --port 8002` (con el puerto libre). `RUTA_MODELO` permite indicar otro archivo; por defecto carga el que está junto a `api.py`.

### 3. Petición y contrato

El llamador manda la fecha de cierre t, el código de cantón como texto de cuatro dígitos, el conteo del día, sus lags y medias históricas y el indicador de feriado de t+3. Los históricos deben provenir de datos disponibles hasta t y usar las ventanas del entrenamiento. La API no consulta ni calcula el historial desde eventos crudos. Lags y medias faltantes pueden enviarse como `null`; la preparación aprendida maneja sus faltantes. El indicador de feriado se proporciona desde un calendario oficial; la API no lo infiere.

`agregar_features`, importada de `modelado.pipeline_proyecto`, calcula el cociente media de 7 días / media de 28 días y si t+3 cae en fin de semana. La misma implementación es usada por los notebooks de entrenamiento mediante el archivo de compatibilidad de Semana 9. Dentro del pipeline exportado se reutilizan imputación, escalado y codificación ya ajustados; el servicio no entrena ni ajusta de nuevo.

Desde `psets/proyecto/`, usando el ejemplo sintético guardado:

```bash
curl -fsS --retry 10 --retry-all-errors --retry-delay 1 http://localhost:8002/salud
curl -fsS -X POST http://localhost:8002/predecir \
  -H 'Content-Type: application/json' \
  --data-binary @servicio/ejemplo.json
```

El JSON de ejemplo es:

```json
{
  "fecha": "2026-11-05",
  "cod_canton": "0101",
  "n_emergencias": 12,
  "lag_1d": 10,
  "lag_7d": 11,
  "lag_14d": 9,
  "lag_28d": 8,
  "media_prev_7d": 10,
  "media_prev_28d": 5,
  "es_feriado_t3": 0
}
```

Ejemplo de respuesta HTTP **200** con el registro histórico. Cada petición agrega un `id_prediccion` único. Al reconstruir el modelo, usa la versión y el identificador que devolvió tu registro:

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

`GET /salud` informa si hay modelo cargado y su identidad. La predicción devuelve HTTP 503 si falta el modelo; las entradas inválidas (fecha incorrecta, cantón mal formado, conteos negativos o campos obligatorios ausentes) reciben HTTP 422 antes de llegar al modelo. La salida identifica el corte, objetivo, horizonte, corrida MLflow y versión de registro y huella SHA-256 para trazabilidad. Es una estimación continua de volumen, no un conteo observado ni una garantía de capacidad operativa.

### 4. Pruebas

Desde la raíz del repositorio:

```bash
pytest psets/proyecto -v
```

Hay pruebas del pipeline y del contrato HTTP: salud, predicción conocida con modelo sintético, entradas inválidas rechazadas antes de llamar al modelo, cálculo de features y respuesta sin modelo. No requieren datos privados ni MLflow. El workflow `.github/workflows/pruebas.yml` ya ejecuta este comando en cada push.
