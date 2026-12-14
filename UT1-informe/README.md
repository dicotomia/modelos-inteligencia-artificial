# UT1 · Informe técnico: sistema de IA en el entorno sanitario

Análisis de un sistema de apoyo a la decisión en dermatitis atópica pediátrica. El
problema de partida: la enfermedad está infradiagnosticada y el pediatra de atención
primaria no tiene tiempo de releer cada historial clínico para detectar los patrones de
gravedad.

## Cómo funciona el sistema

![Flujo del sistema](docs/flujo_dermasys.png)

1. Lectura de historiales clínicos electrónicos pediátricos.
2. Filtro y anonimización antes de cualquier procesamiento.
3. Módulo de NLP médico que extrae síntomas y texto libre.
4. Modelo de *scoring* que calcula una probabilidad de riesgo.
5. Si supera el umbral, se genera una **alerta explicable**; si no, el caso queda en
   seguimiento rutinario.
6. El pediatra revisa y valida siempre la alerta (human-in-the-loop). El sistema no
   diagnostica ni deriva por su cuenta.

![Arquitectura y técnicas](docs/arquitectura_dermasys.png)

## Perspectivas, RAG y fine-tuning

El sistema se encuadra en la perspectiva de **actuar racionalmente**: opera como agente
autónomo orientado a un objetivo, pero con supervisión humana en la decisión final. Sobre
las técnicas:

- **Modelo predictivo de scoring**: convierte antecedentes y síntomas en una puntuación de
  riesgo.
- **NLP médico**: lee el texto libre y extrae síntomas sin que nadie los transcriba a mano.
- **RAG**: antes de emitir la alerta, contrasta el caso con protocolos y documentación
  verificada, para que la respuesta esté fundamentada.
- **Fine-tuning**: ajuste del modelo con casos reales para que aprenda la jerga clínica.

## Riesgos y ética

| Riesgo | Medida |
| :--- | :--- |
| Confianza excesiva del profesional | La alerta es una ayuda: el diagnóstico y la derivación son del pediatra |
| Sesgo por datos incompletos | Revisión humana del caso y feedback del médico (alerta aceptada o rechazada) |
| Datos personales de menores | Anonimización previa y acceso restringido |
| Deriva del modelo | Reentrenamiento con el *feedback* de las alertas revisadas |

## Qué se trabaja en este informe

Perspectivas de la IA clásica frente a la agéntica, campos de aplicación, comparación entre
RAG y *fine-tuning*, análisis de riesgos, AI Act, interacción hombre-máquina y explicabilidad
de las alertas. El documento completo se ha retirado del repositorio porque hace referencia
a un proyecto en desarrollo con terceros; aquí quedan los diagramas y el enfoque.
