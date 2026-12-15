# UT2 · Agentes: del jardín al modelo de lenguaje

La unidad arranca con agentes clásicos en un entorno de simulación, sigue con un agente que
usa un modelo de lenguaje y herramientas reales, y termina conectando ese agente a un motor
de automatización mediante MCP.

| Parte | Qué contiene |
| :--- | :--- |
| 1 | Cinco arquitecturas de agentes resolviendo la misma tarea, con comparativa |
| 2 | Agente con LLM y seis herramientas sobre un Excel de notas |
| 3 | Cuatro flujos de n8n, incluido un patrón servidor/cliente MCP |
| 4 | Comparativa entre Google AI Studio, Groq + Python y n8n |
| 5 | Propuesta de automatización para una empresa y encaje en el AI Act |

---

## Parte 1 · Cinco arquitecturas, una tarea

Entorno de 8×8 con el robot en la esquina, once plantas secas, obstáculos, agua y paredes.
Cada agente recibe la misma percepción —posición, orientación, celda actual, celdas
adyacentes y estado del jardín— y decide de forma distinta:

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

La basada en utilidad riega con menos pasos; el precio es evaluar utilidades en cada
decisión. La BFS llega casi igual, pero recalculando el plan. Sin modelo interno, el agente
repite recorridos y baja a la mitad de eficiencia.

Los tres experimentos del enunciado (quitar el registro de celdas visitadas, reducir la
recompensa de 10 a 1 y añadir una planta nueva) están documentados con las capturas de antes
y después en [`docs/agentes_jardin_informe.pdf`](docs/agentes_jardin_informe.pdf).

---

## Parte 2 · Agente con herramientas

El modelo de lenguaje no recibe las notas: recibe la descripción de seis herramientas y
decide cuál pedir. El código ejecuta y le devuelve el resultado hasta que puede responder.

![Arquitectura del agente](docs/arquitectura_agente.png)

```
Pregunta → LLM → ¿pide herramienta? → ejecutar → resultado → LLM → … → respuesta
```

### Las seis herramientas

| Herramienta | Qué devuelve |
| :--- | :--- |
| `obtener_nota(alumno, asignatura)` | Nota concreta |
| `calcular_media(alumno)` | Media y todas sus notas |
| `listar_alumnos()` | Nombres de la clase |
| `alumnos_suspensos(asignatura)` | Alumnos con nota inferior a 5 |
| `comparar_alumnos(alumno1, alumno2)` | Notas y medias de los dos |
| `listar_asignaturas()` | Asignaturas disponibles |

Cada herramienta exige tres piezas: la función en Python, su descripción en JSON para el
modelo y el ejecutor que la despacha.

```python
tools.append({
    "type": "function",
    "function": {
        "name": "comparar_alumnos",
        "description": "Devuelve las notas de dos alumnos para su comparación",
        "parameters": {
            "type": "object",
            "properties": {
                "alumno1": {"type": "string", "description": "Nombre del primer alumno"},
                "alumno2": {"type": "string", "description": "Nombre del segundo alumno"},
            },
            "required": ["alumno1", "alumno2"],
        },
    },
})
```

### Las cuatro consultas de prueba

| Consulta | Herramientas encadenadas | Resultado |
| :--- | ---: | :--- |
| ¿Quién ha suspendido Historia? | 1 | Nadie: 0 suspensos |
| ¿Cuántos alumnos tienen una media superior a 7? | 11 (listar + 10 medias) | 5 alumnos |
| Compara el rendimiento de Ana García y Carlos Ruiz | 1 | 7,75 frente a 5,67 |
| ¿Qué alumno tiene más asignaturas suspensas? | 7 (asignaturas + 6 consultas) | Miguel Flores, con 3 |

La segunda y la cuarta no están programadas: el modelo decide cuántas veces llamar y con
qué argumentos. Esa es la diferencia entre un script y un agente.

Traza real de la consulta 4:

```
Paso 1: consultando al LLM...
  🔧 Herramienta: listar_asignaturas   →  Matemáticas, Física, Historia, Inglés, Lengua, Biología
Paso 2: consultando al LLM...
  🔧 Herramienta: alumnos_suspensos    →  {'asignatura': 'Matemáticas', 'total_suspensos': 2, ...}
  ...
Respuesta final:
  El alumno con más asignaturas suspensas es Miguel Flores, con 3 suspensos:
  Matemáticas 3,5 · Lengua 4,5 · Física 4,0
```

Cuaderno ejecutado: [`parte2_agente_notas.ipynb`](parte2_agente_notas.ipynb) ·
[verlo renderizado](https://nbviewer.org/github/dicotomia/modelos-inteligencia-artificial/blob/main/UT2-agentes/parte2_agente_notas.ipynb)

### Ejecutar

```bash
pip install groq pandas openpyxl
export GROQ_API_KEY="tu_clave"
python agente_notas.py
```

`agente_notas.py` es la misma lógica en versión de línea de comandos. La clave se lee de la
variable de entorno: no hay credenciales en el repositorio. En el cuaderno se obtiene de
`userdata` de Colab.

---

## Parte 3 · Cuatro flujos de n8n

Los flujos están exportados como JSON e importables directamente en n8n (*Import from
file*). Las credenciales se configuran después en cada instancia.

| Flujo | Nodos | Qué hace |
| :--- | ---: | :--- |
| [`chatbot-notas.json`](n8n/chatbot-notas.json) | 5 | Chat con agente, memoria de conversación y Google Sheets como fuente |
| [`mcp-servidor.json`](n8n/mcp-servidor.json) | 2 | Servidor **MCP** que expone la herramienta `consultar_notas` |
| [`mcp-cliente.json`](n8n/mcp-cliente.json) | 5 | Agente que consume ese servidor mediante MCP Client |
| [`postales-automaticas.json`](n8n/postales-automaticas.json) | 18 | Switch por perfil, tres redacciones distintas, envío real y actualización del estado |

### El patrón MCP

Es lo más interesante de la unidad: en lugar de declarar las herramientas dentro del agente,
un flujo actúa como **servidor MCP** y otro como **cliente**. El agente descubre las
herramientas en tiempo de ejecución en vez de tenerlas escritas.

![Flujo MCP](docs/flujo-mcp.png)

![Respuesta del cliente MCP](docs/respuesta-mcp.png)

### Automatización con envíos reales

El flujo de postales lee una hoja de cálculo, decide el tono según el perfil con un `Switch`
y genera el envío. No es una demo de laboratorio: actualiza el estado de cada fila y envía
por correo y Telegram.

![Flujo de postales](docs/flujo-postales.png)

![Postales recibidas](docs/postales-recibidas.png)

---

## Parte 4 · Comparativa de plataformas

[`docs/comparativa-plataformas.pdf`](docs/comparativa-plataformas.pdf)

La conclusión del análisis, en tres líneas:

- **Groq + Python** (Parte 2): escribes el bucle y las herramientas ejecutan datos reales.
  Máximo control y trazabilidad; más trabajo.
- **Google AI Studio** (Parte 4): el bucle lo gestiona la plataforma y la herramienta solo se
  declara, la respuesta se introduce a mano. Sirve para diseñar y probar, no para operar.
- **n8n** (Parte 3): motor de ejecución con disparadores, credenciales y envíos reales.
  Sirve para operar.

---

## Parte 5 · Propuesta de automatización y AI Act

Diseño de dos automatizaciones para una empresa de formación (consulta de información sobre
cursos y generación de avisos por perfil), con su nivel de riesgo según el AI Act, las
obligaciones del proveedor y del responsable del despliegue, y medidas de mitigación.

[`docs/propuesta_automatizacion.pdf`](docs/propuesta_automatizacion.pdf)
