# Hoja de ruta

| Revisado | Estado |
|---|---|
| 12 de diciembre de 2026 | Fase 1 probada en WSL2 con GPU: Ollama y vLLM |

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
- [x] Lo mismo con **vLLM** (imagen 0.34.0, AWQ + `awq_marlin` + `TRITON_ATTN`): los cuatro alias `local/<rol>` responden en WSL2 con RTX 5060 Ti de 16 GB. Medidas y condiciones anotadas en el [README](README.md#resultado-medido-de-vllm-en-wsl2) y el [resultado de referencia](docs/resultados/2026-12-12-vllm-wsl2.md).

## Integración continua (opcional)

- [x] Workflow [Comprobar](.github/workflows/comprobar.yml) para `make comprobar` y `make prueba-anonimizacion GPU=0`. No valida motores locales ni es requisito para la madurez de la fase.

## Fase 2 · Modos comerciales

- [ ] Postgres para claves virtuales, presupuestos y registro de gasto.
- [ ] Modo `publico` con una API de nivel gratuito: política estricta y límite de peticiones.
- [ ] Modo `suscripcion` con plan de ChatGPT (`chatgpt/`) y con Claude Code: **comprobar si los guardrails se aplican** a ese tráfico (enviar un DNI y ver qué llega). Actualizar la matriz de canales de la ficha de anonimización con el resultado.
- [ ] Modo `corporativo` como plantilla documentada; probarlo con una clave propia (valida la configuración, no el contrato).
- [ ] Pruebas de política por modo con la misma estructura: un dato que se bloquea, uno que se seudonimiza y uno que pasa.
- [ ] Detector de categorías especiales (lista de términos o LLM local) para el modo corporativo.

## Fase 3 · Clientes

- [ ] OpenCode contra la pasarela: proveedor compatible con OpenAI y modelos por `<modo>/<rol>`.
- [ ] Open WebUI apuntando a la pasarela, con autenticación.
- [ ] Mesa de anonimización servida como página estática y comparada con la pasarela sobre el mismo corpus (cuando la mesa tenga su lógica separada en un módulo).

## Fase 4 · Observabilidad

- [ ] Prometheus y Grafana con un panel provisionado: peticiones, latencia, tokens, bloqueos por modo y uso de GPU.

## Despliegues

- [ ] Añadir despliegue en MicroK8s bajo `despliegue/microk8s/`, manteniendo la configuración de plataforma y los escenarios independientes del entorno.

## Nuevos escenarios de laboratorio

- [ ] Evaluar la calidad de las respuestas con corpus y criterios específicos, independientes del escenario de privacidad.
- [ ] Probar integraciones de la pasarela en clientes y otros flujos de trabajo.
- [ ] Añadir mediciones de rendimiento y resiliencia reutilizando la infraestructura común.

## Mejoras de detección (continuas)

- [ ] Ampliar el corpus: direcciones, fechas, referencias de expediente, texto sin datos con falsos positivos típicos.
- [ ] Medir falsos positivos (texto alterado sin necesidad), no solo fugas.
- [ ] Comparar detectores: Presidio con spaCy `md` y `lg`, y un LLM local como detector (vLLM permite evaluar el corpus completo con un modelo real en tiempo razonable).
