import json
from pathlib import Path

from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    messages_from_dict,
    messages_to_dict,
)
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool

from resumen import modelo, parser


ARCHIVO_HISTORIAL = Path(__file__).with_name("historial_lcel.json")


@tool
def contar_palabras(texto: str) -> int:
    """Cuenta las palabras del texto introducido en el turno actual."""
    return len(texto.split())


prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "Responde en español en exactamente tres viñetas breves. "
        "Si recibes un texto nuevo, resume sus ideas principales. "
        "Si el usuario se refiere a un turno anterior, recupera los datos "
        "del historial para responder. No inventes información. "
        "La herramienta ha contado {palabras} palabras en el mensaje actual. "
        "Menciona ese recuento solo si el usuario lo pide. "
        "Devuelve un objeto JSON con una lista llamada vinetas.",
    ),
    MessagesPlaceholder("historial"),
    ("human", "{texto}"),
])

cadena = prompt | modelo | parser


if __name__ == "__main__":
    texto = input("Texto o petición: ").strip()
    if not texto:
        raise SystemExit("Introduce un texto o una petición.")

    historial = []
    if ARCHIVO_HISTORIAL.exists():
        datos = json.loads(ARCHIVO_HISTORIAL.read_text(encoding="utf-8"))
        historial = messages_from_dict(datos)

    turnos_previos = len(historial) // 2
    palabras = contar_palabras.invoke({"texto": texto})

    resumen = cadena.invoke({
        "texto": texto,
        "historial": historial,
        "palabras": palabras,
    })
    salida = "\n".join(f"- {vineta}" for vineta in resumen.vinetas)

    historial.extend([
        HumanMessage(content=texto),
        AIMessage(content=salida),
    ])
    datos = messages_to_dict(historial)
    ARCHIVO_HISTORIAL.write_text(
        json.dumps(datos, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"\nTurnos recuperados del historial: {turnos_previos}")
    print(f"Herramienta contar_palabras: {palabras} palabras")
    print(salida)