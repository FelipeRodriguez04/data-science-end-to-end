"""python -m servicio.registrar_modelo --arboles 100"""
import argparse
import hashlib
import time
import platform
from pathlib import Path

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from threadpoolctl import threadpool_limits
from modelado.pipeline_proyecto import RUTA_DATOS, cargar_y_dividir, construir_preparacion

NOMBRE = "ecu911-volumen-emergencias-t3"
RUN_PSET3 = "0c40681fa7d54d56a75a95cd8ee29f5e"
HUELLA_DATOS_PSET3 = "0a60005c287f3607254b4ded1014146c2deadc793372c75a4bd54b1d2ec34861"
HUELLA_PREDICCIONES_PSET3 = "9b51881509a3a0d214a8d89958b4b3eff5323f3aca0e946e5c3c2f635be533b8"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arboles", type=int, default=100)
    parser.add_argument("--reproducir-pset3", action="store_true",
                        help="Verifica la huella de datos y las predicciones del modelo elegido en PSet 3")
    args = parser.parse_args()
    if args.arboles < 1:
        parser.error("--arboles debe ser positivo")
    huella = hashlib.sha256(RUTA_DATOS.read_bytes()).hexdigest()
    if args.reproducir_pset3 and (args.arboles != 100 or huella != HUELLA_DATOS_PSET3):
        parser.error("La reproducción del PSet 3 requiere 100 árboles y el CSV original")
    X_ent, X_prueba, y_ent, y_prueba = cargar_y_dividir()
    fechas = pd.read_csv(RUTA_DATOS, usecols=["fecha"], parse_dates=["fecha"])
    corte = fechas.loc[X_prueba.index, "fecha"].min().date().isoformat()
    modelo = Pipeline([("preparar", construir_preparacion()), ("modelo", RandomForestRegressor(
        n_estimators=args.arboles, max_depth=12, min_samples_leaf=20, random_state=42, n_jobs=2))])
    mlflow.set_experiment(NOMBRE + "-registro")
    with mlflow.start_run(run_name=f"bosque-{args.arboles}") as corrida:
        mlflow.log_params({"arboles": args.arboles, "max_depth": 12, "min_samples_leaf": 20,
            "random_state": 42, "huella_sha256": huella, "fecha_corte": corte, "separacion_dias": 3,
            "filas_entrenamiento": len(X_ent), "filas_prueba": len(X_prueba),
            "sklearn": sklearn.__version__, "python": platform.python_version()})
        inicio = time.perf_counter()
        with threadpool_limits(limits=2):
            modelo.fit(X_ent, y_ent)
        predicciones = modelo.predict(X_prueba)
        if args.reproducir_pset3:
            serializadas = np.round(predicciones, 4).astype("<f8").tobytes()
            huella_predicciones = hashlib.sha256(serializadas).hexdigest()
            if huella_predicciones != HUELLA_PREDICCIONES_PSET3:
                raise ValueError("Las predicciones difieren de las del PSet 3")
            mlflow.set_tag("run_id_pset3", RUN_PSET3)
            mlflow.log_param("huella_predicciones_pset3", huella_predicciones)
        mlflow.log_metrics({"mae": mean_absolute_error(y_prueba, predicciones),
            "mae_entrenamiento": mean_absolute_error(y_ent, modelo.predict(X_ent)),
            "segundos": time.perf_counter() - inicio})
        mlflow.log_artifact(str(Path(__file__).resolve().parents[1] / "modelado/pipeline_proyecto.py"), "codigo")
        registro = mlflow.sklearn.log_model(modelo, "modelo", registered_model_name=NOMBRE)
        print(f"Modelo {NOMBRE}; versión {registro.registered_model_version}; run_id {corrida.info.run_id}", flush=True)


if __name__ == "__main__":
    main()
