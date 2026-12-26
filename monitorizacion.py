import json
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter


ARCHIVO_METRICAS = Path(__file__).with_name("metricas_lcel.jsonl")


def invocar_monitorizado(cadena, entrada, caso):
    inicio = perf_counter()
    evento = {"fecha_utc": datetime.now(UTC).isoformat(), "caso": caso}

    try:
        resultado = cadena.invoke(entrada)
    except Exception as error:
        evento.update(estado="ERROR", error=type(error).__name__)
        raise
    else:
        evento.update(estado="OK", vinetas=len(resultado.vinetas))
        return resultado
    finally:
        evento["latencia_ms"] = round((perf_counter() - inicio) * 1000)
        with ARCHIVO_METRICAS.open("a", encoding="utf-8") as archivo:
            archivo.write(json.dumps(evento, ensure_ascii=False) + "\n")