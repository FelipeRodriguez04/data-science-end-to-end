"""Etapa 4: cada lunes, puntua las reservas que llegan esa semana con la
version produccion del modelo y marca cuales sobrevender.

    python puntuar_semana.py 2017-08-07

Escribe semana_<lunes>.csv, una fila por reserva, con la version del modelo
que la puntuo.
"""

import logging
import sys

import duckdb
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient

from hotel import RUTA_DB, X

logging.getLogger("mlflow").setLevel(logging.ERROR)

NOMBRE = "cancelaciones-hotel"
ALIAS = "produccion"


def reservas_de_la_semana(lunes):
    """Las reservas de reservas_modelo que llegan entre el lunes y el
    domingo, los dos incluidos, ordenadas por arrival_date e id_reserva."""
    domingo = (pd.Timestamp(lunes) + pd.Timedelta(days=6)).strftime("%Y-%m-%d")
    with duckdb.connect(RUTA_DB, read_only=True) as con:
        return con.execute("""
            SELECT *
            FROM reservas_modelo
            WHERE arrival_date BETWEEN CAST(? AS DATE) AND CAST(? AS DATE)
            ORDER BY arrival_date, id_reserva
        """, [lunes, domingo]).df()


def puntuar(modelo, reservas, umbral, version):
    """Una fila por reserva, en el mismo orden, con id_reserva, arrival_date,
    probabilidad (redondeada a 3 decimales), sobrevender (True si la
    probabilidad es mayor o igual que el umbral) y version_modelo."""
    probabilidad = modelo.predict_proba(X(reservas))[:, 1] if not reservas.empty else pd.Series(dtype=float)
    return reservas[["id_reserva", "arrival_date"]].assign(
        probabilidad=probabilidad.round(3),
        sobrevender=probabilidad >= umbral,
        version_modelo=version,
    )


if __name__ == "__main__":
    lunes = sys.argv[1]
    cliente = MlflowClient()
    version = cliente.get_model_version_by_alias(NOMBRE, ALIAS)
    umbral = float(version.tags["umbral"])
    modelo = mlflow.sklearn.load_model(f"models:/{NOMBRE}/{version.version}")

    reservas = reservas_de_la_semana(lunes)
    salida = puntuar(modelo, reservas, umbral, version.version)
    salida.to_csv(f"semana_{lunes}.csv", index=False)

    print(f"Version {version.version}, umbral {umbral}: {len(salida)} llegadas, "
          f"{int(salida['sobrevender'].sum())} para sobrevender")
    print(salida.head(8).to_string(index=False))
