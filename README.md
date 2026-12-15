# Modelos de Inteligencia Artificial

Entregas del módulo **Modelos de Inteligencia Artificial** del Máster en Inteligencia
Artificial y Big Data. El hilo del módulo es cómo se pasa de describir un sistema de IA a
construirlo: primero se analiza un caso real y su encaje legal, después se implementan
agentes con arquitecturas distintas y por último se propone una automatización con IA para
una empresa.

| Unidad | Entrega | Qué demuestra |
| :--- | :--- | :--- |
| [UT1](UT1-informe/) | Informe técnico de un sistema de IA en el entorno sanitario | Análisis de perspectivas, riesgos, RAG frente a fine-tuning, AI Act |
| [UT2](UT2-agentes/) | Cinco arquitecturas de agentes y un agente con herramientas | Agentes reactivos, con modelo, BFS, utilidad, Q-Learning y *function calling* |

## Los dos resultados que importan

**1. La misma tarea, cinco formas de resolverla.** Un robot de 8×8 tiene que regar once
plantas secas esquivando obstáculos. Según la arquitectura, el resultado cambia mucho:

| Arquitectura | Pasos | Plantas regadas | Choques | Eficiencia |
| :--- | ---: | ---: | ---: | ---: |
| Basada en utilidad | **76** | 11 / 11 | 0 | **14,5 %** |
| Basada en objetivos (BFS) | 79 | 11 / 11 | 0 | 13,9 % |
| Reactiva con modelo | 165 | 11 / 11 | 0 | 6,7 % |

La reactiva simple y la que aprende con Q-Learning se quedan por debajo. La conclusión de
la práctica es que planificar sale caro en cómputo pero barato en pasos, y que sin memoria
del entorno el agente da vueltas.

**2. Un agente que consulta datos reales.** El segundo ejercicio da el salto a un modelo de
lenguaje con herramientas: el LLM no ve el Excel de notas, pide `obtener_nota`,
`calcular_media` o `listar_alumnos` y el código decide qué ejecutar y qué devolverle. Con
seis herramientas, la consulta «¿qué alumno tiene más asignaturas suspensas?» encadena siete
llamadas por su cuenta.

![Arquitectura del agente](UT2-agentes/docs/arquitectura_agente.png)

**3. El mismo agente, servido por MCP.** Los flujos de n8n incluyen un servidor y un cliente
MCP: el agente descubre las herramientas en tiempo de ejecución en lugar de tenerlas
declaradas en el código.

![Flujo MCP](UT2-agentes/docs/flujo-mcp.png)

## Estructura

```
.
├── UT1-informe/
│   ├── README.md
│   └── docs/
│       ├── flujo_dermasys.png
│       └── arquitectura_dermasys.png
└── UT2-agentes/
    ├── README.md
    ├── parte2_agente_notas.ipynb
    ├── agente_notas.py
    ├── notas_clase.xlsx
    ├── n8n/
    │   ├── chatbot-notas.json
    │   ├── mcp-servidor.json
    │   ├── mcp-cliente.json
    │   └── postales-automaticas.json
    └── docs/
        ├── agentes_jardin_informe.pdf
        ├── propuesta_automatizacion.pdf
        ├── comparativa-plataformas.pdf
        ├── arquitectura_agente.png
        ├── flujo-mcp.png
        ├── respuesta-mcp.png
        ├── flujo-postales.png
        └── postales-recibidas.png
```

## Nota sobre el informe de UT1

El informe completo no se incluye en el repositorio: describe un sistema en desarrollo con
terceros y contiene referencias a un proyecto en curso. Se publican los dos diagramas y un
resumen del enfoque en [`UT1-informe/README.md`](UT1-informe/README.md).

## Ejecutar el agente

```bash
pip install groq pandas openpyxl
export GROQ_API_KEY="tu_clave"
python UT2-agentes/agente_notas.py
```

La clave se lee de la variable de entorno: el código no contiene credenciales.

## Licencia

Código y textos bajo licencia MIT. Ver [LICENSE](LICENSE).
