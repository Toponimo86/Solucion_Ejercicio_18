import pytest
from fastapi.testclient import TestClient
from langchain_core.exceptions import OutputParserException
from langchain_core.runnables import RunnableLambda

import api
import monitorizacion
from resumen import parser, prompt


cliente = TestClient(api.app)


def test_salud():
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"


def test_resumen_devuelve_tres_vinetas(monkeypatch, tmp_path):
    salida_modelo = '{"vinetas":["Primera idea","Segunda idea","Tercera idea"]}'
    cadena_prueba = prompt | RunnableLambda(lambda _: salida_modelo) | parser
    monkeypatch.setattr(api, "cadena", cadena_prueba)
    monkeypatch.setattr(monitorizacion, "ARCHIVO_METRICAS", tmp_path / "metricas.jsonl")

    respuesta = cliente.post("/resumen", json={"texto": "Texto de prueba."})

    assert respuesta.status_code == 200
    assert len(respuesta.json()["vinetas"]) == 3


def test_rechaza_texto_vacio():
    respuesta = cliente.post("/resumen", json={"texto": ""})
    assert respuesta.status_code == 422


def test_parser_rechaza_una_sola_vineta():
    with pytest.raises(OutputParserException):
        parser.invoke('{"vinetas":["Solo una"]}')