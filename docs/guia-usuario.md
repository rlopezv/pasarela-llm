# Guía de uso

Esta guía lleva desde una copia recién descargada del repositorio hasta una
petición de prueba a la pasarela. El arranque base no activa ningún escenario;
la evaluación de privacidad se ejecuta aparte.

> **Estado actual:** Docker Compose es el único despliegue implementado. Para
> probar el primer arranque se usa Ollama con un modelo pequeño y sin GPU.
> MicroK8s está previsto, pero aún no se puede usar.

## 1. Comprueba el entorno

Abre una terminal en la raíz del repositorio. Antes de continuar, comprueba
que Docker y Compose funcionan:

```bash
docker version
docker compose version
docker info
```

`docker version` debe mostrar cliente y servidor; `docker info` debe poder
conectar con el daemon.

- **Linux:** consulta los [requisitos comunes](despliegues/entornos/README.md#requisitos-comunes).
- **Windows con WSL2:** sigue la guía de [preparación de WSL2](despliegues/entornos/wsl2.md).
- **GPU NVIDIA:** primero valida que el runtime ve la GPU con la guía del
  entorno. Para el primer arranque no hace falta GPU.
- Para ejecutar los comandos `make` de las pruebas, necesitas `make`; para
  regenerar corpus o ejecutar comprobaciones Python, también Python 3.

## 2. Prepara la configuración local

Crea tu fichero local de configuración si aún no existe. No sobrescribas un
`.env` que ya tengas:

```bash
cp --update=none .env.example .env
```

Edita `.env` y define `LITELLM_MASTER_KEY` y `LITELLM_DB_PASSWORD`. La clave
maestra da acceso a la pasarela: no la compartas ni la añadas a Git. Para la
contraseña de Postgres, sustituye el valor de ejemplo por el resultado de
`openssl rand -hex 32`; se usa hexadecimal para que pueda incluirse con
seguridad en la URL de conexión. El fichero `.env` está excluido del repositorio.
Puedes generar la parte aleatoria de la clave maestra con `openssl rand -hex 24`
y usarla después del prefijo `sk-`.

Docker Compose lee `.env` automáticamente porque los comandos indican
`--project-directory .`. La pasarela usa de ahí las claves, el puerto y la
configuración del motor/modelos. Para seguir el recorrido inicial en CPU
con Ollama, edita las variables existentes con estos valores:

```text
MOTOR_LOCAL=ollama
MODELOS_OLLAMA=qwen2.5:0.5b
LOCAL_MODELO_PRINCIPAL=ollama_chat/qwen2.5:0.5b
LOCAL_MODELO_LIGERO=ollama_chat/qwen2.5:0.5b
LOCAL_URL_PRINCIPAL=http://ollama:11434
LOCAL_URL_LIGERO=http://ollama:11434
```

No añadas una segunda copia de una variable si ya existe: cambia su valor.
Compose usa `.env` para interpolar los valores al crear los contenedores. La
terminal, en cambio, **no** importa `.env` como variables del shell; por eso el
paso de `curl` pedirá la clave por separado.

Si vas a usar vLLM desde el principio, en lugar de esos valores configura
`MOTOR_LOCAL=vllm` y las variables de modelo indicadas en
[Elegir motor local](despliegues/docker.md#elegir-motor-local). vLLM requiere
GPU NVIDIA.

Valida la sintaxis y la configuración antes de arrancar. Si todo va bien, el
comando termina con `Comprobaciones superadas.`; si falla, Make muestra el
error y devuelve un código de salida distinto de cero:

```bash
make comprobar
```

## 3. Arranca la plataforma base

Arranca Postgres y el motor seleccionado en `.env` junto con LiteLLM. Para el
ejemplo Ollama en CPU configurado en el paso anterior:

```bash
make arrancar GPU=0
```

Si configuraste vLLM, o quieres usar GPU con Ollama, ejecuta `make arrancar`
(GPU está activada por defecto). Antes, valida el acceso a la GPU siguiendo la
guía de tu [entorno](despliegues/entornos/README.md).

La primera vez se descargan imágenes y el modelo, lo que puede tardar.
Comprueba el estado con `make estado` y los registros de LiteLLM con
`make registros`. En Ollama, los registros de descarga se consultan con:

```bash
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama logs --tail=50 ollama-descarga
```

En vLLM, consulta los del motor con:

```bash
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  -f despliegue/docker/compose.gpu.yaml \
  --profile vllm logs --tail=80 vllm
```

El arranque base no inicia Presidio, el proveedor simulado ni el evaluador del
escenario de privacidad. La UI de LiteLLM está en `http://127.0.0.1:4000/ui`.

## 4. Envía una petición de prueba

La pasarela se publica en `http://localhost:4000`. Para no dejar la clave en
el historial del shell, puedes pedirla de forma interactiva y ocultar lo que
escribes:

```bash
read -rsp "Clave maestra de LiteLLM: " LITELLM_MASTER_KEY
printf '\n'
export LITELLM_MASTER_KEY
curl -sS http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H 'content-type: application/json' \
  -d '{"model":"local/ligero","messages":[{"role":"user","content":"Responde solo: listo"}]}'
unset LITELLM_MASTER_KEY
```

Una respuesta HTTP correcta con contenido confirma que la petición llegó a
LiteLLM y al modelo local configurado. La pasarela solo se publica en
`127.0.0.1`. Esta petición solo comprueba el recorrido; no evalúa calidad ni
rendimiento.

## 5. Ejecuta el escenario de privacidad (opcional)

Esta prueba es independiente del arranque base y solo usa datos sintéticos.
Necesita la clave maestra configurada en `.env`; no necesita arrancar un motor
local:

```bash
make prueba-anonimizacion GPU=0
```

Activa Presidio, el proveedor simulado y el evaluador. Genera un informe de
fugas y falla si no se cumplen las comprobaciones implementadas. Más detalles
en [Privacidad y anonimización](escenarios/privacidad.md).

## 6. Elegir motor y usar GPU

La selección del motor se configura con `MOTOR_LOCAL` y las variables del
modelo en `.env`, siguiendo
[Elegir motor local](despliegues/docker.md#elegir-motor-local). La selección
determina el perfil de Compose y si hace falta GPU:

| Motor | Perfil | GPU |
|---|---|---|
| Ollama | `ollama` | Opcional |
| vLLM | `vllm` | NVIDIA obligatoria |

Para usar GPU, valida primero su acceso siguiendo la guía de tu
[entorno](despliegues/entornos/README.md). Después, desde la raíz del
repositorio, arranca y prueba los alias locales:

```bash
make arrancar             # usa el motor de .env; GPU=1 por defecto
make prueba-local
```

vLLM necesita GPU NVIDIA y una imagen compatible con CUDA 13. Se ha validado
con GPU en WSL2 en una RTX 5060 Ti de 16 GB; consulta la
[matriz de entornos](despliegues/entornos/README.md) y el
[resultado medido](resultados/2026-12-12-vllm-wsl2.md). Esta prueba no implica
que cualquier GPU o configuración sea compatible.

## 7. Gestionar la plataforma

Los comandos `make` usan el motor configurado en `MOTOR_LOCAL` en `.env`, por
lo que sirven tanto para Ollama como para vLLM:

```bash
make arrancar
make estado
make registros
make parar
```

`make parar` detiene y elimina los contenedores, pero conserva los modelos y
las cachés descargados. No uses `make limpiar` si quieres conservarlos.

## Problemas habituales

- **`docker compose ps -a` no muestra ningún contenedor:** el arranque no se
  ha ejecutado en este directorio o falló antes de crear los servicios.
  Comprueba que sigues en la raíz del repositorio y ejecuta de nuevo el
  comando del paso 3. Si devuelve un error, resuélvelo antes de probar `curl`.
- **LiteLLM aparece como `Exited` o reiniciándose:** ejecuta `make registros`.
  Comprueba en particular que `LITELLM_MASTER_KEY` está definida en `.env`;
  no compartas su valor al pedir ayuda.
- **El motor local no termina de arrancar:** consulta `make estado` y
  `make registros`. En Ollama, `ollama-descarga` con estado `Exited (0)` indica
  que la descarga terminó; en vLLM, la primera carga puede tardar varios
  minutos.
- **`curl` no conecta aunque LiteLLM esté en ejecución:** comprueba `make estado`
  y el puerto configurado en `PASARELA_PUERTO` en `.env`.
- **Falta `LITELLM_MASTER_KEY`:** revisa que esté definida en `.env`.
- **Docker no conecta con el daemon:** comprueba que Docker Engine o Docker
  Desktop esté arrancado y que la terminal use el runtime correcto.
- **El puerto 4000 ya está ocupado:** detén el servicio que lo usa o configura
  otro `PASARELA_PUERTO` en `.env`.
- **La descarga no avanza:** revisa `make registros` y que el runtime tenga
  salida a los registros de imágenes y al repositorio de modelos del motor elegido.
- **No se ve la GPU:** comprueba primero `nvidia-smi` en el host/WSL y luego
  la prueba de GPU en un contenedor de la guía de [WSL2](despliegues/entornos/wsl2.md).

## Documentación relacionada

- [Arquitectura](arquitectura.md)
- [Docker Compose](despliegues/docker.md)
- [Preparación de entornos](despliegues/entornos/README.md)
- [Escenario de privacidad](escenarios/privacidad.md)
- [Índice de documentación](README.md)
