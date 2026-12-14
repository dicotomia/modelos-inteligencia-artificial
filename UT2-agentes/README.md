# UT2 · Agentes: del jardín al modelo de lenguaje

La unidad arranca con agentes clásicos en un entorno de simulación y termina con un agente
que usa un modelo de lenguaje y herramientas reales. Cinco arquitecturas, un problema
común, y después un salto a *function calling*.

| Parte | Qué contiene |
| :--- | :--- |
| 1 | Cinco arquitecturas de agentes resolviendo la misma tarea, con comparativa |
| 2 | Agente con LLM y tres herramientas sobre un Excel de notas |
| 3 | Automatización con n8n |
| 5 | Propuesta de automatización con IA para una empresa y encaje en el AI Act |

## Parte 1 · Cinco arquitecturas, una tarea

Entorno de 8×8 con el robot en la esquina, once plantas secas, obstáculos, agua y paredes.
Cada agente recibe la misma percepción —posición, orientación, celda actual, celdas
adyacentes y estado del jardín— y elige una acción distinta según su arquitectura:

| Arquitectura | Cómo decide |
| :--- | :--- |
| Reactiva simple | Reglas condición-acción, sin memoria |
| Reactiva con modelo | Mantiene estado interno de lo visitado y regado |
| Basada en objetivos (BFS) | Planifica la ruta hasta las plantas secas |
| Basada en utilidad | Puntúa acciones y elige la de mayor utilidad |
| Que aprende (Q-Learning) | Entrena una política por episodios antes de actuar |

**Resultado de la ejecución base:**

| Agente | Pasos | Plantas | Choques | Eficiencia |
| :--- | ---: | ---: | ---: | ---: |
| Utilidad | **76** | 11 / 11 | 0 | **14,5 %** |
| Objetivos (BFS) | 79 | 11 / 11 | 0 | 13,9 % |
| Reactiva con modelo | 165 | 11 / 11 | 0 | 6,7 % |

La basada en utilidad es la que mejor riega; el precio es evaluar utilidades en cada paso.
La BFS llega casi igual pero recalculando el plan. Sin modelo interno, el agente repite
recorridos y baja a la mitad de eficiencia.

Los tres experimentos del enunciado (quitar el registro de celdas visitadas, reducir la
recompensa de 10 a 1 y añadir una planta nueva) están documentados en el informe con las
capturas de antes y después: [`docs/agentes_jardin_informe.pdf`](docs/agentes_jardin_informe.pdf).

## Parte 2 · Agente con herramientas

El modelo de lenguaje no recibe las notas: recibe la descripción de tres herramientas y
decide cuál pedir. El código ejecuta y le devuelve el resultado hasta que puede responder.

![Arquitectura del agente](docs/arquitectura_agente.png)

```
Pregunta → LLM → ¿pide herramienta? → ejecutar → resultado → LLM → … → respuesta
```

Tres piezas por herramienta, y esto es lo que más cuesta asimilar: la función en Python, su
descripción en JSON para el modelo, y el ejecutor que la despacha. Añadir una herramienta
son tres cambios, no uno.

```python
tools = [{
    "type": "function",
    "function": {
        "name": "obtener_nota",
        "description": "Obtiene la nota de un alumno en una asignatura",
        "parameters": {
            "type": "object",
            "properties": {
                "alumno": {"type": "string"},
                "asignatura": {"type": "string"},
            },
            "required": ["alumno", "asignatura"],
        },
    },
}]
```

Código completo en [`agente_notas.py`](agente_notas.py). Modelo: `llama-3.3-70b-versatile`
a través de Groq.

### Ejecutar

```bash
pip install groq pandas openpyxl
export GROQ_API_KEY="tu_clave"
python agente_notas.py
```

`notas_clase.xlsx` se incluye con datos de ejemplo. La clave se lee de `GROQ_API_KEY`: no
hay credenciales en el repositorio.

## Partes 3 y 5 · Automatización y AI Act

Diseño de dos automatizaciones para una empresa de formación (consulta de información
sobre cursos y generación de avisos por perfil), con su nivel de riesgo según el AI Act, las
obligaciones del proveedor y del responsable del despliegue, y medidas de mitigación.
Propuesta completa: [`docs/propuesta_automatizacion.pdf`](docs/propuesta_automatizacion.pdf).
