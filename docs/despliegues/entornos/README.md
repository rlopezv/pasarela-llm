# Preparar el entorno de ejecución

Estas guías separan los requisitos de la plataforma de los pasos específicos
de cada sistema anfitrión o runtime. La aplicación se despliega actualmente
con Docker Compose; el runtime afecta a cómo se instala y valida Docker, no a
la configuración de los escenarios.

## Entornos

| Entorno | Estado | Guía |
|---|---|---|
| Linux con Docker Engine | Probado en Linux con Docker 29, sin GPU | [Requisitos comunes](#requisitos-comunes) y [Docker Compose](../docker.md) |
| Windows con WSL2 y Docker Desktop | GPU validada con Ollama y vLLM en RTX 5060 Ti de 16 GB | [WSL2](wsl2.md) |
| Windows con Docker Engine dentro de WSL2 | Alternativa; no es la ruta principal probada | [WSL2](wsl2.md#alternativa-docker-engine-dentro-de-wsl2) |
| MicroK8s | Despliegue no implementado | [Guía de MicroK8s](../microk8s.md) |

Para documentar otro runtime, añade una guía específica en este directorio y
mantén aquí su estado y los resultados de validación. No des por compatibles
GPU, arquitectura de CPU o montaje de volúmenes sin probarlos.

## Requisitos comunes

- Docker Engine accesible desde la terminal y Docker Compose v2.
- Acceso a los registros de imágenes para descargar las imágenes fijadas.
- Espacio libre: el orden de magnitud actual es 7 GB para las imágenes, más
  los modelos locales. vLLM puede necesitar bastante más.
- Puerto `4000` libre en el host, salvo que se configure otro
  `PASARELA_PUERTO`.
- Para ejecución solo CPU, Ollama; vLLM requiere GPU NVIDIA.
- Para GPU NVIDIA, además de un driver compatible en el host, el runtime de
  contenedores debe exponer la GPU a los contenedores.

Comprobaciones generales desde el entorno donde se ejecutará Compose:

```bash
docker version
docker compose version
docker info
df -h .
```

`docker version` debe mostrar tanto cliente como servidor; `docker info` debe
poder consultar el daemon. En Docker Desktop, el daemon puede ejecutarse fuera
de la distro Linux, pero la CLI de esa distro debe estar integrada con él.

Con GPU, comprueba primero el driver en el host y después el acceso desde un
contenedor. Los comandos concretos dependen del runtime; WSL2 tiene una guía
específica. Si solo interesa validar el arranque en CPU, omite esta
comprobación y no incluyas `compose.gpu.yaml`.

## Verificación de la plataforma

Una vez instalado el runtime:

1. Ejecuta las comprobaciones de ese entorno.
2. Sigue [la prueba de arranque base con un modelo pequeño](../docker.md#probar-la-plataforma-base-con-un-modelo-pequeño).
3. Prueba los escenarios por separado; por ejemplo,
   `make prueba-anonimizacion` activa el escenario de privacidad.

Así se distingue un fallo del runtime (Docker, red, GPU o volúmenes) de un
fallo de un escenario concreto.
