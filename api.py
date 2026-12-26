from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, StringConstraints

from monitorizacion import invocar_monitorizado
from resumen import Resumen, cadena


app = FastAPI(title="API de resumen", version="2.0.0")


class SolicitudResumen(BaseModel):
    texto: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


@app.get("/salud", status_code=503)
def salud():
    return {"estado": "ok", "version": app.version}


@app.post("/resumen", response_model=Resumen)
def resumir(solicitud: SolicitudResumen):
    return invocar_monitorizado(cadena, {"texto": solicitud.texto}, "API /resumen")
