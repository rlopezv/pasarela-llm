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

Edita `.env` y define `LITELLM_MASTER_KEY`. Es una clave local de acceso a la
pasarela: no la compartas ni la añadas a Git. El fichero `.env` está excluido
del repositorio. Puedes generar la parte aleatoria con `openssl rand -hex 24`
y usarla después del prefijo `sk-`.

Docker Compose lee `.env` automáticamente porque los comandos indican
`--project-directory .`. La pasarela usa de ahí la clave maestra, el puerto y
la configuración del motor/modelos. Para la prueba inicial en CPU, edita las
variables existentes con estos valores; así la configuración también servirá
para los siguientes arranques:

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

Valida la sintaxis y la configuración antes de arrancar. Si todo va bien, el
comando termina con `Comprobaciones superadas.`; si falla, Make muestra el
error y devuelve un código de salida distinto de cero:

```bash
make comprobar
```

## 3. Arranca la plataforma base

Este comando inicia LiteLLM, Ollama y la descarga del modelo. No inicia
Presidio, el proveedor simulado ni el evaluador del escenario de privacidad:

```bash
docker compose --project-directory . \
  -f despliegue/docker/compose.yaml \
  --profile ollama up -d --build
```

La primera vez se descargan imágenes Docker y el modelo de Ollama. Espera a que
termine la descarga y comprueba qué servicios están activos:

```bash
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama ps -a
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama logs --tail=50 ollama-descarga
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama config --services
```

La lista del último comando debe incluir `litellm`, `ollama` y
`ollama-descarga`, y no debe incluir `presidio-analizador`,
`presidio-anonimizador`, `simulador` ni `evaluacion`.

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
LiteLLM y al modelo local. La pasarela solo se publica en `127.0.0.1`. El
modelo pequeño sirve para esta comprobación, no para evaluar calidad ni
rendimiento.

## 5. Ejecuta el escenario de privacidad (opcional)

Esta prueba es independiente del arranque base y solo usa datos sintéticos.
Necesita la clave maestra configurada en `.env`; no necesita arrancar Ollama:

```bash
make prueba-anonimizacion GPU=0
```

Activa Presidio, el proveedor simulado y el evaluador. Genera un informe de
fugas y falla si no se cumplen las comprobaciones implementadas. Más detalles
en [Privacidad y anonimización](escenarios/privacidad.md).

## 6. Para GPU o vLLM

Primero completa el arranque base en CPU. Después valida por separado el
passthrough de GPU desde el runtime y sigue la
[guía de Docker Compose](despliegues/docker.md) para añadir el fichero de
GPU y elegir el perfil `ollama` o `vllm`.

vLLM requiere GPU NVIDIA y una imagen compatible con CUDA 13. La GPU en WSL2
con Ollama y vLLM está pendiente de validación en este repositorio; consulta
la [matriz de entornos](despliegues/entornos/README.md) antes de asumir que
está probada.

## 7. Arrancar en otra sesión y detener la plataforma

La configuración del modelo permanece en `.env`, así que en una sesión futura
puedes arrancar la misma plataforma base repitiendo:

```bash
docker compose --project-directory . \
  -f despliegue/docker/compose.yaml \
  --profile ollama up -d --build
```

Los contenedores permanecen en segundo plano. Para ver estado o registros:

```bash
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama ps
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama logs -f litellm
```

Para detener los contenedores sin borrar el modelo descargado:

```bash
docker compose --project-directory . -f despliegue/docker/compose.yaml \
  --profile ollama down
```

El comando `down` detiene y elimina los contenedores, pero conserva la caché
del modelo. No uses `make limpiar` ni `docker compose down -v` si quieres
conservar los modelos descargados.

## Problemas habituales

- **`docker compose ps -a` no muestra ningún contenedor:** el arranque no se
  ha ejecutado en este directorio o falló antes de crear los servicios.
  Comprueba que sigues en la raíz del repositorio y ejecuta de nuevo el
  comando del paso 3. Si devuelve un error, resuélvelo antes de probar `curl`.
- **LiteLLM aparece como `Exited` o reiniciándose:** consulta
  `docker compose --project-directory . -f despliegue/docker/compose.yaml --profile ollama logs --tail=80 litellm`.
  Comprueba en particular que `LITELLM_MASTER_KEY` está definida en `.env`;
  no compartas su valor al pedir ayuda.
- **`ollama-descarga` aparece como `Exited (0)`:** es normal si ya terminó de
  descargar el modelo. Si tiene otro código de salida, mira sus registros con
  `docker compose --project-directory . -f despliegue/docker/compose.yaml --profile ollama logs --tail=80 ollama-descarga`.
- **`curl` no conecta aunque LiteLLM esté en ejecución:** consulta el puerto
  publicado con `docker compose --project-directory . -f despliegue/docker/compose.yaml --profile ollama port litellm 4000`.
  Si configuraste `PASARELA_PUERTO`, usa ese puerto en la URL de `curl`.
- **Falta `LITELLM_MASTER_KEY`:** revisa que esté definida en `.env`.
- **Docker no conecta con el daemon:** comprueba que Docker Engine o Docker
  Desktop esté arrancado y que la terminal use el runtime correcto.
- **El puerto 4000 ya está ocupado:** detén el servicio que lo usa o configura
  otro `PASARELA_PUERTO` en `.env`.
- **La descarga no avanza:** revisa `ollama-descarga` y que el runtime tenga
  salida a los registros de imágenes y Ollama pueda descargar el modelo.
- **No se ve la GPU:** comprueba primero `nvidia-smi` en el host/WSL y luego
  la prueba de GPU en un contenedor de la guía de [WSL2](despliegues/entornos/wsl2.md).

## Documentación relacionada

- [Arquitectura](arquitectura.md)
- [Docker Compose](despliegues/docker.md)
- [Preparación de entornos](despliegues/entornos/README.md)
- [Escenario de privacidad](escenarios/privacidad.md)
- [Índice de documentación](README.md)
