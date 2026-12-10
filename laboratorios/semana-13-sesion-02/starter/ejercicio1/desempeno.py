"""El desempeno del modelo en produccion: une cada prediccion guardada con
la tarifa que se cobro, y calcula el error por semana.

    python desempeno.py
"""

import json
import os
import sys

import pandas as pd

MAE_REFERENCIA = 1.17  # el error en prueba con que se aprobo la version 1

if not os.path.exists("predicciones.jsonl"):
    sys.exit("No hay predicciones.jsonl: el servicio no esta guardando sus predicciones.")

predicciones = pd.read_json("predicciones.jsonl", lines=True)
cobros = pd.read_csv("cobros.csv")

viajes = predicciones.merge(cobros, on="id_prediccion", validate="one_to_one")
viajes["error"] = (viajes["tarifa_estimada"] - viajes["tarifa_cobrada"]).abs()
fecha = viajes.get("fecha_hora_inicio", pd.Series(index=viajes.index, dtype="object"))
if "request_data" in viajes:
    fechas_anteriores = viajes["request_data"].dropna().map(
        lambda datos: json.loads(datos)["fecha_hora_inicio"]
    )
    fecha = fecha.fillna(fechas_anteriores)
inicio = pd.to_datetime(fecha)
viajes["semana"] = inicio.dt.to_period("W").dt.start_time.dt.date
por_semana = viajes.groupby("semana").agg(viajes=("error", "size"), mae=("error", "mean"))

por_semana["veces_la_referencia"] = (por_semana["mae"] / MAE_REFERENCIA).round(2)
print(por_semana.to_string())
