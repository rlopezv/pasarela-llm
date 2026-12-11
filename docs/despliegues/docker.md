# Despliegue con Docker Compose

Docker Compose es el único despliegue implementado actualmente. Su definición
está en `despliegue/docker/`; los servicios reutilizan componentes de
`plataforma/`.

## Requisitos

- Docker Engine con Compose v2.
- Para GPU: GPU NVIDIA, driver compatible y passthrough configurado en el runtime.
- Para vLLM: GPU NVIDIA compatible con CUDA 13.
- `make` y Python 3.

Para comprobar la instalación según el sistema anfitrión, consulta
[Preparación de entornos](entornos/README.md), en particular la guía de
[WSL2](entornos/wsl2.md).

## Puesta en marcha

```bash
cp --update=none .env.example .env
# Edita .env y define LITELLM_MASTER_KEY y los modelos del motor elegido.
docker compose --project-directory . \
  -f despliegue/docker/compose.yaml \
  --profile ollama up -d --build
```

Este comando arranca la pasarela y Ollama, sin iniciar los servicios del
escenario de privacidad. Para arrancar solo con CPU, no añadas el fichero de
GPU (como en el ejemplo). Para GPU, añade
`-f despliegue/docker/compose.gpu.yaml`. Para vLLM, sustituye el perfil
`ollama` por `vllm`.

La pasarela se publica solo en `127.0.0.1`. Los detalles de red y componentes
están en [Arquitectura](../arquitectura.md#despliegue-actual-docker-compose).

Los comandos equivalentes de `make` son opcionales:

```bash
make arrancar             # GPU=0 para usar solo CPU (solo con Ollama)
make parar
make prueba-anonimizacion # escenario de privacidad contra el simulador
make prueba-local         # comprueba los alias local/<rol>
```

`make prueba-anonimizacion` activa el perfil `privacidad` y levanta Presidio y
el proveedor simulado. No hace falta arrancar el motor local para esa
evaluación.

## Probar la plataforma base con un modelo pequeño

Para comprobar descarga, arranque del motor local y una petición a LiteLLM sin
iniciar el escenario de privacidad, usa Ollama con un modelo pequeño fijado por
etiqueta, por ejemplo `qwen2.5:0.5b`. En una shell, ejecuta:

```bash
MODELOS_OLLAMA=qwen2.5:0.5b \
LOCAL_MODELO_PRINCIPAL=ollama_chat/qwen2.5:0.5b \
LOCAL_MODELO_LIGERO=ollama_chat/qwen2.5:0.5b \
LOCAL_URL_PRINCIPAL=http://ollama:11434 \
LOCAL_URL_LIGERO=http://ollama:11434 \
docker compose --project-directory . \
  -f despliegue/docker/compose.yaml \
  --profile ollama up -d --build
```

La clave `LITELLM_MASTER_KEY` debe estar definida en `.env` para Compose. Para
la petición `curl` siguiente, asegúrate también de tenerla exportada en la
shell; no la escribas en el historial del shell:

```bash
curl -sS http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H 'content-type: application/json' \
  -d '{"model":"local/ligero","messages":[{"role":"user","content":"Responde solo: listo"}]}'
```

El arranque descarga el modelo si aún no está en la caché. Comprueba el
resultado y que no se ha iniciado el escenario con:

```bash
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama ps -a
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama logs --tail=50 ollama-descarga
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama config --services
```

La lista de servicios debe limitarse a `litellm`, `ollama` y
`ollama-descarga`; no se inician Presidio, el proveedor simulado ni el
evaluador.

El modelo pequeño sirve para probar el recorrido y la descarga, no para medir
calidad o rendimiento. No uses `make limpiar` ni `docker compose down -v` si
quieres conservar la caché descargada.

## Elegir motor local

Se selecciona en `.env` con `MOTOR_LOCAL`; los alias `local/<rol>` permanecen
iguales para los clientes.

| | Ollama | vLLM |
|---|---|---|
| Modelos | Varios, cargados bajo demanda | Un modelo por contenedor |
| VRAM | Según los modelos cargados | Reserva anticipada configurable |
| Sin GPU | Funciona, aunque más lento | No funciona |

Para GPU Blackwell de consumo (RTX 50xx, `sm_120`), el ejemplo de `.env.example`
usa AWQ con `awq_marlin` y `TRITON_ATTN`. Si falta memoria, reduce
`VLLM_CONTEXTO`.

## Comprobaciones

- `make comprobar`: sintaxis y configuración de Compose, sin levantar servicios;
  muestra `Comprobaciones superadas.` si termina correctamente.
- `make prueba-anonimizacion GPU=0`: evaluación del escenario de privacidad sin GPU.
- `make prueba-local`: prueba de humo que requiere el motor local arrancado;
  construye también la imagen local del simulador usada para ejecutar la prueba.
