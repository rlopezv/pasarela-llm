# Entorno Windows con WSL2

Esta guía prepara WSL2 y verifica Docker antes de arrancar la plataforma. Hay
dos formas de proporcionar Docker a la distro: **Docker Desktop con
integración WSL** (recomendada para esta guía) o Docker Engine instalado dentro
de WSL2. Elige una; no ejecutes dos daemons Docker a la vez desde la misma
distro.

El estado de referencia general del repositorio es Linux con Docker 29 y sin
GPU. En WSL2 con Docker Desktop se ha validado el arranque con GPU y la prueba
de humo de los cuatro alias locales (`local/<rol>`) con Ollama y vLLM en una
RTX 5060 Ti de 16 GB. La configuración y medidas de vLLM están en el
[resultado de referencia](../../resultados/2026-12-12-vllm-wsl2.md).

## 1. Comprobar y preparar WSL2

Ejecuta en PowerShell:

```powershell
wsl --status
wsl --version
wsl --list --verbose
```

La distro que vayas a usar debe mostrar versión `2`. Si WSL no está instalado,
instálalo desde PowerShell como administrador siguiendo la
[guía de Microsoft](https://learn.microsoft.com/windows/wsl/install). Para
actualizar WSL y el kernel:

```powershell
wsl --update
```

Docker Desktop requiere WSL actualizado (como mínimo WSL 2.1.5; se recomienda
la versión actual). Consulta también los
[requisitos de Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/#system-requirements).

Reinicia WSL si actualizaste el kernel:

```powershell
wsl --shutdown
```

En Windows, instala el driver NVIDIA compatible con WSL desde
[NVIDIA](https://www.nvidia.com/Download/index.aspx). Comprueba en PowerShell:

```powershell
nvidia-smi
```

Debe aparecer la GPU. Si no aparece, resuelve primero el driver de Windows;
Docker y el proyecto todavía no intervienen.

## 2. Opción recomendada: Docker Desktop integrado con WSL2

1. Instala o actualiza
   [Docker Desktop para Windows](https://docs.docker.com/desktop/setup/install/windows-install/).
2. En **Settings → General**, habilita el motor basado en WSL 2.
3. En **Settings → Resources → WSL Integration**, habilita la distro elegida.
4. Abre esa distro y comprueba:

```bash
uname -r
docker version
docker compose version
docker info
```

`uname -r` debe indicar un kernel WSL2 y `docker version` debe mostrar cliente
y servidor. Docker Desktop proporciona el daemon: no instales además Docker
Engine dentro de esa distro. Para trabajar con bind mounts, guarda el
repositorio dentro del sistema de archivos Linux de WSL, no bajo `/mnt/c`;
Docker recomienda esa ubicación por rendimiento.

### Verificar GPU de contenedores

La GPU en Docker Desktop requiere una GPU NVIDIA, driver de Windows
actualizado, kernel WSL actualizado y el backend WSL2 habilitado. Primero,
desde WSL:

```bash
nvidia-smi
```

Si el comando no está en el `PATH`, prueba
`/usr/lib/wsl/lib/nvidia-smi`.

Después prueba el passthrough desde Docker:

```bash
docker run --rm --gpus all nvidia/cuda:13.0.0-base-ubuntu24.04 nvidia-smi
```

Debe listar la GPU desde el contenedor. Esta imagen CUDA está fijada a una
versión; la prueba solo comprueba acceso al dispositivo, no el rendimiento del
modelo. Si falla, consulta las guías oficiales de
[GPU en Docker Desktop](https://docs.docker.com/desktop/features/gpu/) y
[GPU/CUDA en WSL](https://learn.microsoft.com/windows/wsl/tutorials/gpu-compute).

## 3. Alternativa: Docker Engine dentro de WSL2

Usa esta opción solo si quieres que el daemon Docker viva dentro de la distro,
en vez de usar Docker Desktop. Sigue las instrucciones oficiales de
[instalación de Docker Engine para la distro](https://docs.docker.com/engine/install/)
y habilita el servicio Docker según cómo esté configurado systemd en WSL.

Para GPU, instala y configura el
[NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)
para Docker dentro de esa distro, siguiendo las instrucciones de instalación
correspondientes a la distribución. Después, configura Docker y reinicia el
daemon:

```bash
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Si la distro no tiene systemd habilitado, sigue la guía de Microsoft para
[configurar systemd en WSL](https://learn.microsoft.com/windows/wsl/systemd)
antes de usar esos comandos. El driver NVIDIA se instala en Windows y se
proyecta a WSL: **no instales un driver gráfico NVIDIA de Linux dentro de
WSL**. NVIDIA mantiene las instrucciones para
[CUDA en WSL](https://docs.nvidia.com/cuda/wsl-user-guide/).

Comprueba el daemon y el acceso a GPU con los mismos comandos de las secciones
anteriores. No mezcles la instalación de Docker Engine en WSL con la
integración de Docker Desktop.

## 4. Arrancar y probar la plataforma

Cuando Docker y, si aplica, la GPU estén verificados, sigue la guía de
[Docker Compose](../docker.md). Para aislar la prueba del runtime, empieza con
el arranque base en CPU o con el modelo pequeño de Ollama; luego prueba GPU y
los escenarios por separado.

No es necesario instalar el CUDA Toolkit dentro de WSL para ejecutar
contenedores preconstruidos. vLLM necesita una GPU NVIDIA y una imagen
compatible con CUDA 13.0. La prueba GPU de esta guía no sustituye a la prueba
de humo de los modelos locales.

## Referencias oficiales

- [Instalar WSL](https://learn.microsoft.com/windows/wsl/install)
- [Docker Desktop con backend WSL2](https://docs.docker.com/desktop/features/wsl/)
- [GPU en Docker Desktop para Windows](https://docs.docker.com/desktop/features/gpu/)
- [CUDA en WSL](https://docs.nvidia.com/cuda/wsl-user-guide/)
- [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)
