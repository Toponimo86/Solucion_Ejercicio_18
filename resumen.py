from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field
from monitorizacion import invocar_monitorizado
from os import getenv


class Resumen(BaseModel):
    # La lista tiene que contener exactamente tres elementos.
    vinetas: list[str] = Field(min_length=3, max_length=3)


prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "Resume el texto en español en exactamente tres viñetas. "
        "Escribe una frase breve por viñeta, recoge las ideas principales "
        "y utiliza únicamente información del texto. "
        "Devuelve un objeto JSON con una lista llamada vinetas.",
    ),
    ("human", "{texto}"),
])

modelo = ChatOllama(
    model=getenv("OLLAMA_MODEL", "llama3.1:latest"),
    base_url=getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
    temperature=0,
    format=Resumen.model_json_schema(),
)

parser = PydanticOutputParser(pydantic_object=Resumen)

cadena = prompt | modelo | parser


if __name__ == "__main__":
    ejemplos = {
        "Prueba 1 — Taller mecánico": (
            "Un taller de Tres Cantos organizaba las reparaciones en fichas de papel. "
            "Cuando un coche cambiaba de mecánico, el nuevo responsable tenía que preguntar "
            "qué se había hecho y qué piezas seguían pendientes. El taller implantó un tablero "
            "digital donde cada orden muestra su estado, el mecánico asignado y los pedidos "
            "asociados. Cada trabajador actualiza sus órdenes desde una tableta. Durante las "
            "primeras semanas mantuvieron también las fichas para comprobar que la información "
            "coincidía. El jefe de taller usa el tablero al empezar el día para repartir el trabajo "
            "y recepción consulta qué vehículos están listos antes de llamar a los clientes."
        ),
        "Prueba 2 — Biblioteca municipal": (
            "Una biblioteca municipal detectó que muchos estudiantes se quedaban sin sitio "
            "durante las semanas de exámenes, especialmente por la tarde. El ayuntamiento "
            "habilitó una sala adicional y probó un sistema gratuito de reservas por franjas. "
            "También reservó una parte de las plazas para quienes llegaban sin cita. Durante "
            "el primer mes, el personal registró la ocupación y observó que las mañanas "
            "seguían teniendo plazas libres. La biblioteca amplió el horario por la tarde y "
            "publicó los periodos de menor afluencia para repartir mejor las visitas. El "
            "ayuntamiento revisará los datos al final del trimestre para decidir si mantiene "
            "la sala abierta durante todo el curso."
        ),
    }

    for titulo, texto in ejemplos.items():
        print(f"\n{titulo} ({len(texto.split())} palabras de entrada)")
        resumen = invocar_monitorizado(cadena, {"texto": texto}, titulo)
        for vineta in resumen.vinetas:
            print(f"- {vineta}")