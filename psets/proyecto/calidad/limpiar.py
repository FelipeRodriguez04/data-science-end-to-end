"""Diagnostica y escribe el histórico diario de ECU911 que consume el warehouse."""
from pathlib import Path

import pandas as pd

PROYECTO = Path(__file__).resolve().parents[1]
ORIGEN = PROYECTO / "data/raw/emergencias.csv"
DESTINO = PROYECTO / "data/processed/emergencias_limpias.csv"


def diagnosticar(datos):
    fecha = pd.to_datetime(datos["fecha"], format="%Y-%m-%d", errors="coerce")
    canton = datos["cod_canton"].str.strip()
    volumen = pd.to_numeric(datos["n_emergencias"], errors="coerce")
    return {
        "filas": len(datos),
        "duplicados_exactos": int(datos.duplicated().sum()),
        "fechas_invalidas": int(fecha.isna().sum()),
        "cantones_invalidos": int((~canton.str.fullmatch(r"[0-9]{4}", na=False)).sum()),
        "conteos_invalidos": int((~volumen.ge(0) | volumen.mod(1).ne(0)).sum()),
    }


def limpiar(origen=ORIGEN, destino=DESTINO):
    datos = pd.read_csv(origen, dtype={"cod_canton": "string", "cod_provincia": "string"})
    informe = diagnosticar(datos)
    print(informe)
    if any(informe[campo] for campo in ("fechas_invalidas", "cantones_invalidos", "conteos_invalidos")):
        raise ValueError("El histórico contiene fechas, códigos de cantón o conteos inválidos.")
    datos = datos.drop_duplicates().copy()
    datos["cod_canton"] = datos["cod_canton"].str.strip()
    if datos.duplicated(["fecha", "cod_canton"]).any():
        raise ValueError("Hay filas con datos distintos para la misma fecha y cantón.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporal = destino.with_suffix(".tmp")
    datos.to_csv(temporal, index=False)
    temporal.replace(destino)
    print(f"{len(datos)} filas limpias en {destino.name}")


if __name__ == "__main__":
    limpiar()
