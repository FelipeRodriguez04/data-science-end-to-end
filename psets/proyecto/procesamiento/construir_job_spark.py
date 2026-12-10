"""Reproduce en Spark el agregado de emergencias mensuales de dbt."""
from pathlib import Path

import pandas as pd
from pyspark.sql import SparkSession, functions as F

PROYECTO = Path(__file__).resolve().parents[1]
entrada = PROYECTO / "data/processed/emergencias_limpias.csv"
salida = PROYECTO / "data/processed/emergencias_mensuales_spark"

if __name__ == "__main__":
    spark = SparkSession.builder.appName("ecu911-mensual").master("local[2]").getOrCreate()
    try:
        historico = spark.read.csv(str(entrada), header=True)
        resumen = historico.groupBy(F.substring("fecha", 1, 7).alias("mes")).agg(
            F.sum(F.col("n_emergencias").cast("long")).alias("emergencias")
        )
        resumen.write.mode("overwrite").csv(str(salida), header=True)
        esperado = pd.read_csv(entrada, usecols=["fecha", "n_emergencias"])
        esperado = esperado.groupby(esperado["fecha"].str[:7])["n_emergencias"].sum().to_dict()
        obtenido = {fila.mes: fila.emergencias for fila in resumen.collect()}
        if obtenido != esperado:
            raise ValueError("El agregado mensual de Spark difiere de pandas.")
        print(f"{len(obtenido)} meses coinciden entre Spark y pandas.")
    finally:
        spark.stop()
