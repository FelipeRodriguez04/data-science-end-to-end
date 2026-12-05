"""Etapa 5: monitorea, mes por mes, la version produccion sobre las reservas
que llegaron de mayo a agosto de 2017, y decide que hacer con ella.

    python monitorear.py

Escribe monitoreo.csv (una fila por mes) y reubicados.csv (una fila por mes,
con la tasa de reubicacion de cada grupo). Un mes se puede juzgar recien
cuando termina: hasta la fecha de llegada no se sabe quien cancelo.
"""

import logging

import mlflow.sklearn
import numpy as np
import pandas as pd
from mlflow import MlflowClient

from hotel import COSTO_HABITACION_VACIA, OBJETIVO, costo_decisiones, leer
from puntuar_semana import ALIAS, NOMBRE, puntuar

logging.getLogger("mlflow").setLevel(logging.ERROR)

MINIMO = 0.0001
UMBRAL_PSI = 0.25        # deriva de lead_time a partir de la cual se reentrena
CAIDA_RECALL = 0.85      # se reentrena si el recall del mes baja de 0.85 veces el de validacion
MINIMO_GRUPO = 300       # reservas que llegaron, minimas por grupo para juzgarlo
VECES_GRUPO = 1.25       # un grupo se revisa si lo reubican 1.25 veces mas que al resto


def proporciones(valores, cortes):
    """Proporcion de los valores en cada casilla, con los cortes interiores
    de la Semana 14. Dado."""
    conteo, _ = np.histogram(valores, bins=[-np.inf] + list(cortes) + [np.inf])
    return conteo / conteo.sum()


def psi(referencia, actual):
    """El PSI entre dos listas de proporciones, con MINIMO en las casillas
    vacias."""
    referencia = np.clip(referencia, MINIMO, None)
    actual = np.clip(actual, MINIMO, None)
    return float(np.sum((actual - referencia) * np.log(actual / referencia)))


def resumen_mensual(puntuadas, cortes, referencia):
    """Por mes: reservas, cancelaciones, recall, costo con el modelo, costo
    sin modelo y PSI de lead_time contra el entrenamiento. Dado."""
    filas = []
    for mes, grupo in puntuadas.groupby("mes"):
        y = grupo[OBJETIVO]
        marcadas = grupo["sobrevender"]
        cancelaciones = int(y.sum())
        filas.append({
            "mes": mes,
            "reservas": len(grupo),
            "cancelaciones": cancelaciones,
            "recall": float((marcadas & (y == 1)).sum() / cancelaciones) if cancelaciones else np.nan,
            "costo_modelo": costo_decisiones(y, marcadas),
            "costo_sin_modelo": cancelaciones * COSTO_HABITACION_VACIA,
            "psi_lead_time": psi(referencia, proporciones(grupo["lead_time"], cortes)),
        })
    return pd.DataFrame(filas)


def con_decision(resumen, recall_validacion):
    """Agrega a una copia la columna "decision": "retirar" si el modelo
    cuesta lo mismo o mas que no usarlo; si no, "ajustar" si el PSI de
    lead_time pasa UMBRAL_PSI o el recall baja de CAIDA_RECALL veces el de
    validacion; si no, "mantener"."""
    resumen = resumen.copy()
    retirar = resumen["costo_modelo"].ge(resumen["costo_sin_modelo"])
    ajustar = resumen["psi_lead_time"].gt(UMBRAL_PSI) | resumen["recall"].lt(CAIDA_RECALL * recall_validacion)
    resumen["decision"] = np.where(retirar, "retirar", np.where(ajustar, "ajustar", "mantener"))
    return resumen


def reubicados_por_grupo(puntuadas):
    """Entre las reservas que no cancelaron (el huesped llego), la tasa de
    sobrevendidas, que son las que terminan reubicadas, por mes y por grupo
    (columna "grupo": "Portugal" o "resto"). Una fila por mes, con las
    columnas reservas_Portugal, reservas_resto, tasa_Portugal, tasa_resto
    (redondeadas a 3 decimales) y revisar: True si los dos grupos tienen al
    menos MINIMO_GRUPO reservas y la tasa de Portugal es mas de VECES_GRUPO
    veces la del resto."""
    llegaron = puntuadas[puntuadas[OBJETIVO] == 0]
    por_grupo = llegaron.groupby(["mes", "grupo"]).agg(
        reservas=("sobrevender", "size"), tasa=("sobrevender", "mean")
    )
    grupos = ["Portugal", "resto"]
    meses = pd.Index(sorted(puntuadas["mes"].unique()), name="mes")
    conteos = por_grupo["reservas"].unstack(fill_value=0).reindex(index=meses, columns=grupos, fill_value=0)
    tasas = por_grupo["tasa"].unstack().reindex(index=meses, columns=grupos)
    revisar = conteos.ge(MINIMO_GRUPO).all(axis=1) & tasas["Portugal"].gt(VECES_GRUPO * tasas["resto"])
    return (
        conteos.add_prefix("reservas_").join(tasas.round(3).add_prefix("tasa_"))
        .assign(revisar=revisar).reset_index()
    )


if __name__ == "__main__":
    cliente = MlflowClient()
    version = cliente.get_model_version_by_alias(NOMBRE, ALIAS)
    umbral = float(version.tags["umbral"])
    recall_validacion = cliente.get_run(version.run_id).data.metrics["recall"]
    modelo = mlflow.sklearn.load_model(f"models:/{NOMBRE}/{version.version}")

    entrenamiento = leer("entrenamiento")
    cortes = np.quantile(entrenamiento["lead_time"], np.linspace(0.1, 0.9, 9))
    referencia = proporciones(entrenamiento["lead_time"], cortes)

    produccion = leer("produccion")
    puntuadas = puntuar(modelo, produccion, umbral, version.version)
    puntuadas[OBJETIVO] = produccion[OBJETIVO]
    puntuadas["lead_time"] = produccion["lead_time"]
    puntuadas["mes"] = pd.to_datetime(produccion["arrival_date"]).dt.strftime("%Y-%m")
    puntuadas["grupo"] = np.where(produccion["country"] == "PRT", "Portugal", "resto")

    resumen = con_decision(resumen_mensual(puntuadas, cortes, referencia), recall_validacion)
    resumen = resumen.round({"recall": 3, "psi_lead_time": 3})
    resumen.to_csv("monitoreo.csv", index=False)
    grupos = reubicados_por_grupo(puntuadas)
    grupos.to_csv("reubicados.csv", index=False)

    print(f"Version {version.version}, umbral {umbral}, recall en validacion {recall_validacion}")
    print(resumen.to_string(index=False))
    print()
    print("Reubicados entre quienes llegaron:")
    print(grupos.to_string(index=False))
