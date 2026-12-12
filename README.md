# Plataforma de laboratorio LLM

Laboratorio extensible para desplegar y evaluar pasarelas de modelos LLM. La anonimización y el control de fugas son el primer caso de uso; la estructura permite añadir más adelante evaluaciones de calidad, rendimiento e integración en otros flujos.

Se basa en [LiteLLM](https://github.com/BerriAI/litellm) como pasarela, [Presidio](https://github.com/microsoft/presidio) como detector de datos personales y [Ollama](https://ollama.com) o [vLLM](https://github.com/vllm-project/vllm) para los modelos locales.

> [!WARNING]
> **Estado actual (madurez 1).** Docker Compose es el único despliegue implementado. Funcionan los modos **local** y **simulado**; Ollama y vLLM se han probado con GPU en WSL2. Corporativo, suscripción y público son plantillas; MicroK8s y otros escenarios de evaluación están previstos, no implementados. Trabajo personal, elaborado a título personal y sin medios de ninguna organización. Usa solo datos sintéticos.

## Acceso a modelos

Cada modelo se pide como `<modo>/<rol>`, por ejemplo `local/razonamiento` o `publico/ligero`. El **modo** decide el destino y la política de datos; el **rol** decide la capacidad que se necesita (`razonamiento`, `implementacion`, `revision`, `ligero`). Así un cliente nunca pide un modelo sin saber por qué vía sale.

Los modos y políticas de la tabla describen el estado actual y el primer escenario de privacidad; no pretenden enumerar todas las funcionalidades futuras de la plataforma.

| Modo | Qué es | Mecanismos | Política de datos | Límite de uso | Estado |
|---|---|---|---|---|---|
| **local** | Modelo bajo tu control | Ollama o vLLM (se elige en `.env`) | Sin anonimización | — | Fase 1 |
| **corporativo** | Contrato de empresa (región UE, sin entrenamiento, retención mínima) | Clave API de la organización | Bloquear secretos (y categorías especiales, fase 2); registro sin texto en claro | Presupuesto en € | Fase 2 |
| **suscripción** | Uso personal de pago | Clave API de pago, o plan (ChatGPT con `chatgpt/`; Claude desde Claude Code) | Seudonimizar y bloquear secretos | € con clave; peticiones o tokens con plan | Fase 2 |
| **público** | Acceso gratuito | API con nivel gratuito | La más estricta: seudonimizar, bloquear y solo consultas abstraídas | Peticiones por minuto | Fase 2 |
| **simulado** | Banco de pruebas | Proveedor simulado que registra lo que recibe | Una entrada por política: `sin-proteccion`, `publico`, `corporativo` | — | Fase 1 |

**Qué no puede simular el laboratorio.** En el modo corporativo se prueban la configuración y las políticas, no el contrato, que es lo que de verdad lo distingue. El chat web gratuito de los proveedores no pasa por ninguna pasarela: para ese caso está la [mesa de anonimización](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/fichas/anonimizacion.md).

## Arquitectura y despliegues

La documentación de arquitectura separa los componentes comunes, el escenario
actual de privacidad y los despliegues:

- [Guía de uso paso a paso](docs/guia-usuario.md): desde la preparación del
  entorno hasta la primera respuesta del modelo.
- [Diagramas de arquitectura](docs/arquitectura.md): Docker Compose (implementado)
  y MicroK8s (objetivo, aún no implementado).
- [Despliegue Docker Compose](docs/despliegues/docker.md).
- [Preparación de entornos](docs/despliegues/entornos/README.md), con requisitos
  comunes y guías por runtime.
- [Guía WSL2](docs/despliegues/entornos/wsl2.md): instalación y comprobación de
  Docker y passthrough GPU.
- [Despliegue MicroK8s](docs/despliegues/microk8s.md).

## Requisitos

- Docker Engine con Compose v2. Probado con Docker 29.
- Para GPU: GPU NVIDIA y un runtime de contenedores configurado para exponerla. Los pasos dependen del entorno; consulta la [guía WSL2](docs/despliegues/entornos/wsl2.md).
- Para vLLM: GPU NVIDIA obligatoria y controlador compatible con CUDA 13 (la imagen de vLLM 0.34 usa CUDA 13.0).
- `make` y Python 3 (solo para regenerar el corpus o ejecutar comprobaciones rápidas).
- Disco: unos 7 GB para las imágenes (LiteLLM ocupa 3 GB; vLLM, si se usa, bastante más) más los modelos locales (unos 12 GB con los de Ollama del ejemplo; unos 10 GB el modelo de vLLM del ejemplo).

## Uso

Prepara la configuración local y arranca la plataforma con Docker Compose:

```bash
cp --update=none .env.example .env
# Edita .env y define LITELLM_MASTER_KEY y los modelos del motor elegido.
docker compose --project-directory . \
  -f despliegue/docker/compose.yaml \
  --profile ollama up -d --build
```

Este arranque inicia la pasarela y el motor local, no los servicios de un
escenario de evaluación. Para GPU, añade
`-f despliegue/docker/compose.gpu.yaml`; para usar vLLM, cambia el perfil a
`vllm`. La primera vez se descargan imágenes y modelos y puede tardar varios
minutos.

`make arrancar` es una comodidad opcional para el mismo arranque. La prueba del
escenario de privacidad se ejecuta aparte con `make prueba-anonimizacion`;
`make prueba-local` comprueba los alias locales. Consulta la
[guía de Docker Compose](docs/despliegues/docker.md) para comandos directos y
requisitos.

### Motor local: Ollama o vLLM

Se elige con `MOTOR_LOCAL` en `.env`, que tiene un bloque de ejemplo para cada uno. Los alias `local/<rol>` no cambian, así que los clientes no notan el cambio de motor.

| | Ollama | vLLM |
|---|---|---|
| Modelos | Varios a la vez, se cargan bajo demanda | Uno por contenedor, sirve todos los roles |
| VRAM | La que necesita cada modelo cargado | Reserva por adelantado `VLLM_MEMORIA_GPU` (90 % por defecto) |
| Formato | GGUF de la biblioteca de Ollama | Pesos de Hugging Face (AWQ, GPTQ, FP8…) |
| Peticiones simultáneas | Algunas en paralelo | Su punto fuerte: útil para el banco de pruebas y para evaluar con un modelo real |
| Sin GPU | Funciona (lento) | No funciona |

**GPU Blackwell de consumo (RTX 50xx, sm_120).** La comunidad informa de que en una RTX 5060 Ti de 16 GB, también en WSL2, funcionan los modelos AWQ con `--quantization awq_marlin` y la atención `--attention-backend TRITON_ATTN`; AWQ simple, GPTQ y bitsandbytes fallaban y FlashAttention no está soportado en sm_120. El ejemplo de `.env.example` usa esa combinación con `Qwen/Qwen2.5-14B-Instruct-AWQ`. Si falta memoria al arrancar, baja `VLLM_CONTEXTO`.

### Resultado medido de vLLM en WSL2

Validado el 12 de diciembre de 2026 con vLLM 0.34.0, AWQ Marlin y
`TRITON_ATTN` en una RTX 5060 Ti de 16 GB. Con contexto configurado de 8192
tokens, el benchmark sintético obtuvo **42,38 tokens/s generados** (pico:
48,00 tokens/s). La memoria observada tras cargar el modelo, en reposo, fue
13.181 MiB; no es una medida de pico bajo carga. Incluye más detalles y
condiciones de la prueba el [resultado de referencia de vLLM](docs/resultados/2026-12-12-vllm-wsl2.md).

En la misma GPU, Ollama con `qwen2.5:0.5b` y contexto 4096 obtuvo **386,76
tokens/s** en una prueba sintética. Es un modelo mucho menor que el de 14B usado
en vLLM, por lo que las cifras no son una comparación directa. La lectura
completa de GPU en reposo fue 1.343 MiB; WSL no atribuyó esa memoria al proceso
de Ollama. Véanse las [condiciones y salvedades de Ollama](docs/resultados/2026-12-12-ollama-wsl2.md).

Llamar a la pasarela:

```bash
curl -s localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" -H 'content-type: application/json' \
  -d '{"model":"local/ligero","messages":[{"role":"user","content":"Hola"}]}'
```

Con OpenCode, la pasarela se configura como proveedor compatible con OpenAI en `http://localhost:4000/v1` y se eligen los modelos por `<modo>/<rol>`.

## Escenarios y documentación

La [guía de documentación](docs/README.md) organiza la información por
plataforma, despliegue y escenario. El primer escenario es
[privacidad y anonimización](docs/escenarios/privacidad.md), donde se describen
la evaluación de fugas, sus límites y los [resultados de referencia](docs/resultados/2026-12-09-fase1.md).

## Licencia

Código y configuración: [EUPL 1.2](LICENSES/EUPL-1.2.txt). Documentación: [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Detalle en [`LICENSE.md`](LICENSE.md).
