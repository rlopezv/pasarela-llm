# Pasarela LLM

Pasarela local para acceder a modelos de IA según el **tipo de acceso** (local, corporativo, suscripción o público), con una política de datos para cada uno, y laboratorio para **medir** qué datos llegan realmente al proveedor.

Se basa en [LiteLLM](https://github.com/BerriAI/litellm) como pasarela, [Presidio](https://github.com/microsoft/presidio) como detector de datos personales y [Ollama](https://ollama.com) o [vLLM](https://github.com/vllm-project/vllm) para los modelos locales. Es la implementación de referencia de la pasarela que describen la [ficha de anonimización](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/fichas/anonimizacion.md) y el [marco de desarrollo agéntico](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/ejemplos/opencode/marco.md) de la *Guía de flujos de trabajo con agentes*.

> [!WARNING]
> **Fase 1 (madurez 1).** Funcionan los modos **local** y **simulado**. Los modos corporativo, suscripción y público están definidos, pero son plantillas hasta la fase 2. Trabajo personal, elaborado a título personal y sin medios de ninguna organización. Usa solo datos sintéticos.

## Modos

Cada modelo se pide como `<modo>/<rol>`, por ejemplo `local/razonamiento` o `publico/ligero`. El **modo** decide el destino y la política de datos; el **rol** decide la capacidad que se necesita (`razonamiento`, `implementacion`, `revision`, `ligero`). Así un cliente nunca pide un modelo sin saber por qué vía sale.

| Modo | Qué es | Mecanismos | Política de datos | Límite de uso | Estado |
|---|---|---|---|---|---|
| **local** | Modelo bajo tu control | Ollama o vLLM (se elige en `.env`) | Sin anonimización | — | Fase 1 |
| **corporativo** | Contrato de empresa (región UE, sin entrenamiento, retención mínima) | Clave API de la organización | Bloquear secretos (y categorías especiales, fase 2); registro sin texto en claro | Presupuesto en € | Fase 2 |
| **suscripción** | Uso personal de pago | Clave API de pago, o plan (ChatGPT con `chatgpt/`; Claude desde Claude Code) | Seudonimizar y bloquear secretos | € con clave; peticiones o tokens con plan | Fase 2 |
| **público** | Acceso gratuito | API con nivel gratuito | La más estricta: seudonimizar, bloquear y solo consultas abstraídas | Peticiones por minuto | Fase 2 |
| **simulado** | Banco de pruebas | Proveedor simulado que registra lo que recibe | Una entrada por política: `sin-proteccion`, `publico`, `corporativo` | — | Fase 1 |

**Qué no puede simular el laboratorio.** En el modo corporativo se prueban la configuración y las políticas, no el contrato, que es lo que de verdad lo distingue. El chat web gratuito de los proveedores no pasa por ninguna pasarela: para ese caso está la [mesa de anonimización](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/fichas/anonimizacion.md).

## Arquitectura

```mermaid
flowchart LR
  C[Clientes<br/>OpenCode · scripts · evaluación] -->|clave| L[LiteLLM]
  L -->|guardrail por modelo| P[Presidio<br/>analizador ES + anonimizador]
  L --> O[Ollama o vLLM<br/>modo local]
  L --> S[Proveedor simulado<br/>registra lo recibido]
  L -.->|fase 2| E[APIs comerciales<br/>corporativo · suscripción · público]
  subgraph interna [red interna sin salida a internet]
    P
    O
    S
  end
```

- **Red:** todo va en una red Docker sin salida a internet. Solo la pasarela (y el motor local, para descargar modelos) tiene una segunda red con salida. Es el control «salida solo por pasarela» de la ficha.
- **Puertos:** solo la pasarela se publica, y solo en `127.0.0.1`.
- **Políticas como guardrails a nivel de modelo:** van con el alias y el cliente no puede quitarlas. Comprobado: una petición con `"guardrails": []` o `disable_global_guardrails` sigue seudonimizada. (Los guardrails por clave o por equipo son de la edición Enterprise de LiteLLM.)
- **Registro sin texto en claro:** `turn_off_message_logging` activado.

## Requisitos

- Docker Engine con Compose v2. Probado con Docker 29.
- Para GPU: NVIDIA Container Toolkit. En WSL2, el controlador de NVIDIA de Windows y el toolkit dentro de la distribución.
- Para vLLM: GPU NVIDIA obligatoria y controlador compatible con CUDA 13 (la imagen de vLLM 0.34 usa CUDA 13.0).
- `make` y Python 3 (solo para regenerar el corpus o ejecutar comprobaciones rápidas).
- Disco: unos 7 GB para las imágenes (LiteLLM ocupa 3 GB; vLLM, si se usa, bastante más) más los modelos locales (unos 12 GB con los de Ollama del ejemplo; unos 10 GB el modelo de vLLM del ejemplo).

## Uso

```bash
cp .env.example .env
# Edita .env: genera LITELLM_MASTER_KEY con  echo "sk-$(openssl rand -hex 24)"
make arrancar          # GPU=0 para usar solo CPU (solo con Ollama)
make prueba            # evaluación de fugas; falla si no se cumple la política
make prueba-local      # cada local/<rol> responde
```

La primera vez, `make arrancar` construye el analizador en español y descarga los modelos locales; tarda varios minutos. `make prueba` no necesita el motor local.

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

Llamar a la pasarela:

```bash
curl -s localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" -H 'content-type: application/json' \
  -d '{"model":"local/ligero","messages":[{"role":"user","content":"Hola"}]}'
```

Con OpenCode, la pasarela se configura como proveedor compatible con OpenAI en `http://localhost:4000/v1` y se eligen los modelos por `<modo>/<rol>`.

## Evaluación de fugas

`make prueba` envía el corpus sintético (`evaluacion/corpus.jsonl`) por cada política simulada y comprueba en el proveedor simulado qué datos le llegaron. El informe incluye:

- las fugas por categoría y política;
- los casos bloqueados;
- si la respuesta se restauró;
- las comprobaciones de política, que hacen fallar el comando si no se cumplen.

Resultado de referencia de la fase 1: [`docs/resultados/2026-12-09-fase1.md`](docs/resultados/2026-12-09-fase1.md). En resumen, con la política pública:

- no pasa ningún identificador validable (DNI, NIE, CIF, IBAN, tarjeta, correo, teléfono);
- los secretos se bloquean;
- las respuestas se restauran completas;
- se escapa 1 de 8 localidades, porque el modelo de spaCy no la reconoce como lugar.

## Lo que se ha aprendido al montarlo

- **`presidio_filter_scope` debe ser `input`** cuando se restaura la respuesta. Con el valor por defecto (`both`), LiteLLM restaura los datos y a continuación los vuelve a enmascarar: el usuario recibe `<PERSON>` en lugar del nombre.
- **Los marcadores se numeran por petición** (`<PERSON_1>`, `<ES_NIF_2>`), no por conversación. Como el cliente reenvía el historial completo en cada turno, son coherentes dentro de cada petición.
- **El detector de correos valida el dominio de primer nivel.** Direcciones con dominios no reales (`.example`, `.test`) no se detectan; el corpus usa `example.com`, `example.org` y `example.net`.
- **El reconocedor de teléfonos de Presidio no detecta el formato español sin prefijo** (`612 345 678`). Se sustituye por un patrón propio.
- **spaCy en español marca como lugar palabras que no lo son** (por ejemplo «Tel»). Son falsos positivos que estropean un poco el texto, pero no filtran datos.

## Estructura

| Ruta | Qué es |
|---|---|
| `compose.yaml`, `compose.gpu.yaml` | Servicios, redes, motores locales (profiles `ollama` y `vllm`) y reserva de GPU |
| `litellm/config.yaml` | Modos, roles y políticas (guardrails) |
| `presidio/analizador/` | Analizador en español: modelo de spaCy y reconocedores |
| `simulador/` | Proveedor simulado compatible con OpenAI |
| `evaluacion/` | Generador del corpus sintético, corpus, evaluación de fugas y prueba de humo del modo local |
| `docs/especificacion.md` | Qué debe cumplir la pasarela |
| `docs/resultados/` | Resultados de referencia |
| `ROADMAP.md` | Fases y trabajo pendiente |
| `AGENTS.md` | Instrucciones para agentes |

## Licencia

Código y configuración: [EUPL 1.2](LICENSES/EUPL-1.2.txt). Documentación: [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Detalle en [`LICENSE.md`](LICENSE.md).
