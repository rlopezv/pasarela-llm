# Hoja de ruta

| Revisado | Estado |
|---|---|
| 12 de diciembre de 2026 | Fase 1 probada en WSL2 con GPU: Ollama y vLLM; primer punto de Fase 2 (Postgres/UI) validado en Compose aislado |

Este repositorio sustituye a `ollama-environment`, que se archivará cuando la fase 1 funcione en el equipo del autor. Sirve también de base para el banco de pruebas V1 de la [guía](https://github.com/rlopezv/guia-flujos-agentes) (modelos locales por rol).

## Fase 1 · Circuito local y simulado

- [x] Analizador de Presidio en español (spaCy `es_core_news_md`, NIF/NIE/CIF/IBAN/tarjeta/teléfono/secretos).
- [x] Proveedor simulado que registra lo recibido.
- [x] Pasarela con modos `local` y `simulado`, políticas como guardrails a nivel de modelo.
- [x] Corpus sintético con dígitos de control válidos y evaluación de fugas (`make prueba-anonimizacion`).
- [x] Red interna sin salida y puertos solo en `127.0.0.1`.
- [x] Motor local intercambiable: Ollama o vLLM (profiles), alias `local/<rol>` sin cambios. Cableado de vLLM probado contra el simulador.
- [x] Prueba de humo del modo local (`make prueba-local`).
- [x] Probar el arranque con GPU y `make prueba-local` en WSL2 (RTX 5060 Ti, 16 GB) con **Ollama**; los cuatro alias `local/<rol>` responden.
- [x] Lo mismo con **vLLM** (imagen 0.34.0, AWQ + `awq_marlin` + `TRITON_ATTN`): los cuatro alias `local/<rol>` responden en WSL2 con RTX 5060 Ti de 16 GB. Medidas y condiciones anotadas en los [resultados de referencia](docs/resultados/2026-12-12-vllm-wsl2.md) y [Ollama](docs/resultados/2026-12-12-ollama-wsl2.md).

## Integración continua (opcional)

- [x] Workflow [Comprobar](.github/workflows/comprobar.yml) para `make comprobar` y `make prueba-anonimizacion GPU=0`. No valida motores locales ni es requisito para la madurez de la fase.

## Fase 2 · Base de pasarela

- [x] Postgres para estado de LiteLLM, claves virtuales, presupuestos y registro
  de gasto; habilitar y validar su UI (`/ui`). Fijar versiones de imagen,
  persistir datos, mantener la base en la red interna y no publicar su puerto.
- [ ] Hacer una preselección experimental de modelos locales por rol
  (`razonamiento`, `implementacion`, `revision`, `ligero`), empezando con
  Ollama en el hardware probado. Comparar calidad por tarea, uso de herramientas,
  licencia y memoria real (pesos, contexto y caché KV); usar corpus sintéticos.
  Candidatos propuestos, aún sin verificar: Qwen3-abliterated 14B,
  Gemma 4 26B-A4B Uncensored, Gemma3-Instruct-Abliterated 12B y Dolphin
  Mistral Nemo 12B. Comparar patrones de rechazo observables y distinguir las
  declaraciones de las fichas de lo medido; “abliterated” y “uncensored” no
  garantizan capacidad ni ausencia de controles. Esta preselección no cambia
  todavía los valores predeterminados ni la configuración para vLLM.

## Fase 3 · Clientes

- [ ] OpenCode contra la pasarela: proveedor compatible con OpenAI y modelos por `<modo>/<rol>`.
- [ ] Open WebUI apuntando a la pasarela, con autenticación y puerto publicado
  solo en `127.0.0.1`; versiones de imagen fijadas.
- [ ] SearXNG como búsqueda web opcional para Open WebUI. Antes de implementarlo,
  aprobar en la especificación el flujo de consultas, el posible envío de datos
  personales a buscadores y la excepción de salida a Internet. Mantener el
  servicio interno, limitar su salida y no desactivar el limitador por defecto.
- [ ] Mesa de anonimización servida como página estática y comparada con la pasarela sobre el mismo corpus (cuando la mesa tenga su lógica separada en un módulo).

## Fase 4 · Perfiles de acceso y políticas

- [ ] Modo `publico` con una API de nivel gratuito: política estricta y límite de peticiones.
- [ ] Modo `suscripcion` con plan de ChatGPT (`chatgpt/`) y con Claude Code: **comprobar si los guardrails se aplican** a ese tráfico (enviar un DNI y ver qué llega). Actualizar la matriz de canales de la ficha de anonimización con el resultado.
- [ ] Modo `corporativo` como plantilla documentada; probarlo con una clave propia (valida la configuración, no el contrato).
- [ ] Pruebas de política por modo con la misma estructura: un dato que se bloquea, uno que se seudonimiza y uno que pasa.
- [ ] Automatizar las pruebas de privacidad con Promptfoo y datos sintéticos.
  Ejecutar el cliente dentro de la red de Compose (`http://litellm:4000/v1`);
  comprobar lo recibido por el simulador, no solo el texto de respuesta.
- [ ] Detector de categorías especiales (lista de términos o LLM local) para el modo corporativo.

## Fase 5 · Endurecimiento y observabilidad

- [ ] Cerrar y fijar la selección de modelos locales por rol
  (`razonamiento`, `implementacion`, `revision`, `ligero`) y su mapeo por motor.
  Validar Ollama y vLLM por separado: pueden requerir formatos, cuantizaciones
  o artefactos distintos. Mantener los alias de la pasarela y la
  intercambiabilidad para los clientes, sin exigir los mismos pesos en ambos
  motores. Confirmar versiones, licencias, compatibilidad, calidad, uso de
  herramientas y memoria en el hardware objetivo.
  No inferir los guardrails internos de proveedores públicos a partir de unas
  pocas respuestas.
- [ ] Evaluar si el entorno justifica un gestor de secretos (por ejemplo, Vault
  o Infisical). Para el Compose local de una persona se mantiene `.env`; no
  desplegar un gestor por ahora. Si el entorno se comparte o automatiza,
  adelantar esta evaluación. Antes de elegir o desplegar una opción, probar con
  la versión fijada de LiteLLM el arranque y la rotación de claves.
- [ ] Prometheus y Grafana con un panel provisionado: peticiones, latencia, tokens, bloqueos por modo y uso de GPU.
- [ ] Evaluar Langfuse para trazas y costes. Definir retención, accesos y qué
  contenido se registra antes de activar callbacks; probar solo con datos
  sintéticos y fijar las versiones y dependencias necesarias.

## Despliegues

- [ ] Añadir despliegue en MicroK8s bajo `despliegue/microk8s/`, manteniendo la configuración de plataforma y los escenarios independientes del entorno.

## Nuevos escenarios de laboratorio

- [ ] Evaluar la calidad de las respuestas con corpus y criterios específicos, independientes del escenario de privacidad.
- [ ] Probar integraciones de la pasarela en clientes y otros flujos de trabajo.
- [ ] Añadir mediciones de rendimiento y resiliencia reutilizando la infraestructura común.

## Experimentos con motores locales (continuos)

- [ ] Medir en Ollama el efecto de Flash Attention, caché KV `q8_0`, contexto
  en la RTX 5060 Ti, una vez fijado el modelo de referencia. Publicar cada
  resultado con modelo, cuantización, versiones, contexto, calidad y memoria;
  no inferir mejoras de rendimiento o pérdida de calidad antes de medir.
- [ ] Mantener Ollama y vLLM intercambiables mientras las pruebas de rendimiento
  no justifiquen cambiar los valores predeterminados. Fijar versiones/digest y
  revisar licencia y requisitos de memoria de cada modelo antes de adoptarlo.

## Mejoras de detección (continuas)

- [ ] Ampliar el corpus: direcciones, fechas, referencias de expediente, texto sin datos con falsos positivos típicos.
- [ ] Medir falsos positivos (texto alterado sin necesidad), no solo fugas.
- [ ] Comparar detectores: Presidio con spaCy `md` y `lg`, y un LLM local como detector (vLLM permite evaluar el corpus completo con un modelo real en tiempo razonable).
