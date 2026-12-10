"""Carga una instantánea de ECU911 en el área de ingesta reproducible."""
import argparse
import hashlib
import os
from pathlib import Path
from shutil import copyfile

PROYECTO = Path(__file__).resolve().parents[1]
DESTINO = PROYECTO / "data/raw/emergencias.csv"


def ingerir(origen: Path, destino: Path = DESTINO) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporal = destino.with_suffix(".tmp")
    copyfile(origen, temporal)
    temporal.replace(destino)


def registrar_ingesta(ruta: Path, host: str) -> None:
    import psycopg2

    with ruta.open("rb") as archivo:
        huella = hashlib.file_digest(archivo, "sha256").hexdigest()
    with psycopg2.connect(host=host, connect_timeout=5) as con, con.cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS instantaneas_ingesta (
                sha256 TEXT PRIMARY KEY,
                bytes BIGINT NOT NULL,
                cargada_en TIMESTAMPTZ NOT NULL DEFAULT now()
            )
        """)
        cursor.execute("""
            INSERT INTO instantaneas_ingesta (sha256, bytes)
            VALUES (%s, %s)
            ON CONFLICT (sha256) DO NOTHING
        """, (huella, ruta.stat().st_size))
        print(f"Instantánea registrada en {host}: {huella}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origen", type=Path)
    parser.add_argument("--destino", type=Path, default=DESTINO)
    args = parser.parse_args()
    ingerir(args.origen, args.destino)
    if host := os.environ.get("PGHOST"):
        registrar_ingesta(args.destino, host)
