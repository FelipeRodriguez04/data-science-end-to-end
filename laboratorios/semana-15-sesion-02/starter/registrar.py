"""Etapa 3: registra el modelo de la corrida mas barata de la ultima
ejecucion de entrenar.py y le pone el alias produccion.

    python registrar.py

El umbral elegido en validacion viaja con la version, como etiqueta: quien
use el modelo no tiene que adivinarlo.
"""

import logging

import mlflow
from mlflow import MlflowClient

from hotel import CATEGORICAS, NUMERICAS

logging.getLogger("mlflow").setLevel(logging.ERROR)

EXPERIMENTO = "cancelaciones-hotel"
NOMBRE = "cancelaciones-hotel"
ALIAS = "produccion"

experimento = mlflow.get_experiment_by_name(EXPERIMENTO)
if experimento is None:
    raise ValueError("Primero ejecuta entrenar.py")
corridas = mlflow.search_runs(experiment_ids=[experimento.experiment_id])
if corridas.empty or not {"params.ejecucion", "metrics.costo_validacion"}.issubset(corridas.columns):
    raise ValueError("Vuelve a entrenar: faltan corridas con métricas de validación")
ultima = corridas["params.ejecucion"].max()
corridas = corridas[corridas["params.ejecucion"] == ultima]
if set(corridas["params.modelo"]) != {"linea-base", "bosque"} or not (
    corridas["status"].eq("FINISHED").all() and corridas["metrics.costo_validacion"].notna().all()
):
    raise ValueError("Vuelve a entrenar: la última ejecución debe tener los dos modelos finalizados")
if not corridas["params.columnas"].eq(", ".join(NUMERICAS + CATEGORICAS)).all():
    raise ValueError("Vuelve a entrenar con las columnas disponibles al puntuar")

corridas = corridas.sort_values("metrics.costo_validacion", kind="stable")
ganadora = corridas.iloc[0]

print(f"Ejecucion {ultima}:")
print(corridas[["tags.mlflow.runName", "metrics.costo_validacion", "params.umbral", "run_id"]].to_string(index=False))

cliente = MlflowClient()
version = mlflow.register_model(f"runs:/{ganadora['run_id']}/modelo", NOMBRE)
cliente.set_model_version_tag(NOMBRE, version.version, "umbral", ganadora["params.umbral"])

cliente.set_registered_model_alias(NOMBRE, ALIAS, version.version)

print(f"Version {version.version} de {NOMBRE}: {ganadora['tags.mlflow.runName']}, umbral {ganadora['params.umbral']}")
print(f"Alias de {NOMBRE}: {cliente.get_registered_model(NOMBRE).aliases}")
