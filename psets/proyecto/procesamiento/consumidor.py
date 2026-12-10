"""Lee un cierre por cantón del tópico de demostración."""
import json

from kafka import KafkaConsumer

from productor import BROKER, TOPICO

if __name__ == "__main__":
    consumidor = KafkaConsumer(
        TOPICO,
        bootstrap_servers=BROKER,
        auto_offset_reset="earliest",
        consumer_timeout_ms=10000,
        value_deserializer=lambda valor: json.loads(valor.decode("utf-8")),
    )
    try:
        for mensaje in consumidor:
            cierre = mensaje.value
            print(f"{cierre['fecha']} · cantón {cierre['cod_canton']} · {cierre['n_emergencias']} emergencias")
            break
        else:
            raise SystemExit(f"No llegó ningún cierre de {TOPICO}.")
    finally:
        consumidor.close()
