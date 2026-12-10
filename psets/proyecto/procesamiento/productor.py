"""Publica un cierre diario sintético de ECU911 para la práctica de Redpanda."""
import json
import os

from kafka import KafkaProducer

TOPICO = "ecu911-cierre-diario"
BROKER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

if __name__ == "__main__":
    evento = {"fecha": "2026-11-05", "cod_canton": "0101", "n_emergencias": 12, "simulado": True}
    productor = KafkaProducer(
        bootstrap_servers=BROKER,
        value_serializer=lambda valor: json.dumps(valor).encode("utf-8"),
    )
    try:
        publicacion = productor.send(TOPICO, key=b"0101", value=evento).get(timeout=10)
        print(f"Publicado en {publicacion.topic}, offset {publicacion.offset}: {evento}")
    finally:
        productor.close()
