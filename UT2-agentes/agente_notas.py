"""Agente de consulta de notas con function calling sobre Groq.

El modelo no recibe las notas: se le declaran tres herramientas en JSON y
el codigo decide cual ejecutar y le devuelve el resultado.

Uso:
    export GROQ_API_KEY="tu_clave"
    pip install groq openpyxl pandas
    python agente_notas.py
"""

import json
import os

import groq
import pandas as pd

# La clave se lee del entorno: nunca se escribe en el codigo
client = groq.Groq(api_key=os.environ["GROQ_API_KEY"])

# ---------------------------------------------------------------- datos
df = pd.read_excel("notas_clase.xlsx")
df = df.set_index("Alumno")
notas = df.to_dict(orient="index")

print(f"Cargados {len(notas)} alumnos")
print(f"Asignaturas: {list(df.columns)}")


# ------------------------------------------------------------ herramientas
def obtener_nota(alumno, asignatura):
    """Devuelve la nota de un alumno en una asignatura."""
    if alumno in notas and asignatura in notas[alumno]:
        return {"alumno": alumno, "asignatura": asignatura, "nota": notas[alumno][asignatura]}
    return {"error": f"No encontrado: {alumno} / {asignatura}"}


def calcular_media(alumno):
    """Calcula la media de todas las notas de un alumno."""
    if alumno in notas:
        media = sum(notas[alumno].values()) / len(notas[alumno])
        return {"alumno": alumno, "media": round(media, 2), "notas": notas[alumno]}
    return {"error": f"Alumno no encontrado: {alumno}"}


def listar_alumnos():
    """Lista todos los alumnos disponibles."""
    return {"alumnos": list(notas.keys())}


# ------------------------------------- descripcion de las herramientas para el LLM
tools = [
    {
        "type": "function",
        "function": {
            "name": "obtener_nota",
            "description": "Obtiene la nota de un alumno en una asignatura",
            "parameters": {
                "type": "object",
                "properties": {
                    "alumno": {"type": "string", "description": "Nombre del alumno"},
                    "asignatura": {"type": "string", "description": "Nombre de la asignatura"},
                },
                "required": ["alumno", "asignatura"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_media",
            "description": "Calcula la media de todas las notas de un alumno",
            "parameters": {
                "type": "object",
                "properties": {"alumno": {"type": "string", "description": "Nombre del alumno"}},
                "required": ["alumno"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "listar_alumnos",
            "description": "Lista todos los alumnos disponibles",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

HERRAMIENTAS = {
    "obtener_nota": obtener_nota,
    "calcular_media": calcular_media,
    "listar_alumnos": listar_alumnos,
}


def ejecutar_herramienta(nombre, argumentos):
    """Recibe el nombre de la herramienta elegida por el LLM y la ejecuta."""
    if nombre in HERRAMIENTAS:
        return HERRAMIENTAS[nombre](**argumentos)
    return {"error": f"Herramienta desconocida: {nombre}"}


# -------------------------------------------------------------- bucle agente
def agente(pregunta, max_pasos=6):
    print(f"\n{'=' * 55}\nPregunta: {pregunta}\n{'=' * 55}")

    mensajes = [
        {
            "role": "system",
            "content": (
                "Eres un asistente academico que consulta notas de alumnos. "
                "Usa siempre las herramientas disponibles para dar informacion "
                "precisa. Responde en espanol."
            ),
        },
        {"role": "user", "content": pregunta},
    ]

    for paso in range(1, max_pasos + 1):
        respuesta = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=mensajes,
            tools=tools,
            tool_choice="auto",
        )
        mensaje = respuesta.choices[0].message

        # Si el modelo no pide herramientas, ya tiene la respuesta
        if not mensaje.tool_calls:
            print(f"\nRespuesta: {mensaje.content}")
            return mensaje.content

        mensajes.append(mensaje)
        for llamada in mensaje.tool_calls:
            argumentos = json.loads(llamada.function.arguments)
            print(f"  paso {paso}: {llamada.function.name}({argumentos})")
            resultado = ejecutar_herramienta(llamada.function.name, argumentos)
            mensajes.append({
                "role": "tool",
                "tool_call_id": llamada.id,
                "content": json.dumps(resultado, ensure_ascii=False),
            })

    print("Se agotaron los pasos sin respuesta final")
    return None


if __name__ == "__main__":
    agente("¿Qué nota tiene Ana García en Matemáticas?")
    agente("¿Cuál es la media de Luis Martínez?")
    agente("¿Qué alumno tiene la media más alta de toda la clase?")
