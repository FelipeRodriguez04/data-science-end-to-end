"""Carga el CSV limpio y resume las emergencias por cantón."""
from pathlib import Path

import duckdb

CARPETA = Path(__file__).resolve().parent
LIMPIO = CARPETA.parent / "data/processed/emergencias_limpias.csv"

if __name__ == "__main__":
    with duckdb.connect(str(CARPETA / "ecu911.duckdb")) as con:
        con.execute("""
            CREATE OR REPLACE TABLE raw_emergencias AS
            SELECT * FROM read_csv_auto(?, types={'cod_canton': 'VARCHAR'})
        """, [str(LIMPIO)])
        print("Filas:", con.execute("SELECT count(*) FROM raw_emergencias").fetchone()[0])
        print(con.execute("""
            SELECT cod_canton, sum(n_emergencias) AS emergencias
            FROM raw_emergencias GROUP BY cod_canton
            ORDER BY emergencias DESC, cod_canton LIMIT 5
        """).df().to_string(index=False))
