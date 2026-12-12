# Documentación

La documentación distingue la plataforma común de sus escenarios y de los
entornos de despliegue. La anonimización es el primer escenario implementado,
no el límite funcional de la plataforma.

## Plataforma

- [Guía de uso](guia-usuario.md): pasos de primera puesta en marcha y pruebas
  de la plataforma base y del escenario de privacidad.
- [Arquitectura](arquitectura.md): componentes compartidos y diagramas de los
  despliegues Docker Compose y MicroK8s.
- [LiteLLM como pasarela](plataforma/litellm.md): SDK frente a proxy, patrones
  avanzados y líneas de evaluación.
- [Alternativas de pasarela](plataforma/alternativas.md): lista exploratoria y
  criterios para una futura comparación.
- [Especificación](especificacion.md): requisitos actuales del escenario de
  privacidad y de la pasarela que lo soporta.

## Escenarios

- [Privacidad y anonimización](escenarios/privacidad.md): política de datos,
  corpus sintético, evaluación de fugas y resultados de referencia.

## Despliegues

- [Docker Compose](despliegues/docker.md): único despliegue implementado,
  comandos y motores locales.
- [Selección del motor local](despliegues/seleccion-motor-local.md): decisión
  entre Ollama y vLLM, comparación para este despliegue y límites de las pruebas.
- [Preparación de entornos](despliegues/entornos/README.md): requisitos comunes
  y matriz de runtimes.
- [WSL2](despliegues/entornos/wsl2.md): instalación, configuración y
  verificación de Docker y GPU en WSL.
- [MicroK8s](despliegues/microk8s.md): objetivo de despliegue y estado pendiente.

## Referencias

- [Resultados de referencia](resultados/).
- [Hoja de ruta](../ROADMAP.md).
