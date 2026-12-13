# Selección del motor de inferencia local: Ollama y vLLM

La pasarela usa la abstracción `<modo>/<rol>` para que LiteLLM pueda cambiar el
motor local sin cambiar los nombres de modelo que usan los clientes. En este
despliegue se pueden seleccionar Ollama o vLLM mediante `MOTOR_LOCAL`.

## Decisión

**Ollama es el motor predeterminado** para desarrollo y uso interactivo en una
estación de trabajo local. Se prioriza un recorrido sencillo para descargar y
servir modelos, y gestionar modelos locales desde un mismo servicio. La guía
oficial de [inicio rápido de Ollama](https://docs.ollama.com/quickstart) muestra
ese flujo.

**vLLM se mantiene como alternativa validada** para experimentar con el servicio
de modelos y evaluar cargas concurrentes. vLLM documenta mecanismos como
*PagedAttention* y *continuous batching*; son motivos para evaluarlo bajo carga,
no una garantía de que vaya a rendir mejor en cualquier equipo o petición.
Véanse la [documentación de vLLM](https://docs.vllm.ai/en/stable/) y el artículo
de [PagedAttention](https://arxiv.org/abs/2309.06180).

Esta decisión responde al uso previsto del repositorio —desarrollo y consultas
interactivas locales— y no afirma que Ollama sea universalmente mejor, más
rápido o menos consumidor de recursos. No hemos publicado una comparación
controlada de ambos motores con el mismo modelo, cuantización, contexto y
concurrencia.

## Prueba de instalación de un modelo abliterated

El 13 de diciembre de 2026 se validó con Ollama 0.40.16 la descarga de
`huihui_ai/qwen3-abliterated:14b-q4_K_M` (9,0 GB) mediante el servicio
`ollama-descarga` y la variable temporal `MODELOS_OLLAMA`. El modelo apareció
en `ollama list` y respondió a una inferencia directa con `ollama run`.

La prueba demuestra que este artefacto se puede instalar y ejecutar en el
entorno probado. No evalúa su calidad para tareas concretas ni garantiza que no
produzca rechazos o que carezca de otros controles. La selección de modelos se
pospone hasta definir tareas y criterios de evaluación.

## Comparación en la configuración actual

| Criterio | Ollama | vLLM |
|---|---|---|
| Uso previsto aquí | Motor predeterminado para desarrollo y consultas interactivas | Alternativa para experimentar con servicio y cargas concurrentes |
| Modelos en el despliegue | El servicio puede gestionar modelos locales; los modelos cargados dependen de la memoria disponible y de su configuración | Esta configuración de Compose sirve un modelo por instancia |
| Memoria GPU | Depende de los modelos cargados y de la configuración de Ollama | `VLLM_MEMORIA_GPU` se pasa como `--gpu-memory-utilization`; el valor predeterminado del repositorio es `0.90` |
| Ejecución sin GPU | Admitida por este despliegue, con menor rendimiento | No admitida por el perfil de este repositorio |
| Compatibilidad probada en WSL2 | Ollama arrancó y `make prueba-local` respondió con los alias configurados | vLLM también arrancó; en la RTX 5060 Ti se usaron AWQ Marlin y `TRITON_ATTN` |

La intercambiabilidad es a nivel de alias y API: no implica que los dos motores
puedan cargar el mismo fichero de pesos o la misma cuantización. El mapeo por
rol puede apuntar a artefactos distintos según el motor; cada combinación debe
validarse por separado.

El ciclo de vida de memoria no debe resumirse como «Ollama libera la VRAM al
terminar cada petición»: Ollama permite configurar cuánto tiempo permanece
cargado un modelo (`OLLAMA_KEEP_ALIVE`). Consulta su [FAQ sobre carga y
memoria](https://docs.ollama.com/faq). Asimismo, el `0.90` de vLLM es el valor
configurado por este repositorio, no una regla universal para todas las
instalaciones de vLLM.

En la configuración actual, `local/razonamiento`, `local/implementacion` y
`local/revision` comparten el modelo principal; `local/ligero` usa el modelo
ligero. Por tanto, aunque la pasarela conserva los alias al cambiar de motor,
esta configuración no asigna un modelo especializado distinto a cada rol.
La selección y fijación de un catálogo de modelos por rol queda pendiente para
las siguientes fases: en Fase 2 se hará una preselección experimental empezando
con Ollama; la selección final y la validación de los candidatos en ambos
motores corresponden al endurecimiento. Las pruebas actuales validan la
intercambiabilidad del motor, no una selección óptima de modelos para cada tarea.

## Qué muestran las pruebas locales

Ollama y vLLM se validaron en WSL2 con una RTX 5060 Ti de 16 GB. Las pruebas de
rendimiento no son comparables directamente:

- Ollama: `qwen2.5:0.5b`, contexto de 4096 tokens.
- vLLM: modelo AWQ de 14B, contexto de 8192 tokens.

Por esa diferencia, los tokens/s y las lecturas de memoria publicados no
demuestran que un motor sea más rápido ni que consuma menos recursos. Consulta
las condiciones completas en los resultados de
[Ollama](../resultados/2026-12-12-ollama-wsl2.md) y
[vLLM](../resultados/2026-12-12-vllm-wsl2.md).

## Referencias

- [Ollama: inicio rápido](https://docs.ollama.com/quickstart).
- [Ollama: FAQ sobre carga y memoria](https://docs.ollama.com/faq).
- [vLLM: documentación oficial](https://docs.vllm.ai/en/stable/).
- [PagedAttention: Efficient Memory Management for Large Language Model
  Serving](https://arxiv.org/abs/2309.06180).
- [Resultados de referencia del repositorio](../resultados/).
