# Cambios

## 0.2.0 · 9 de diciembre de 2026

- Motor local intercambiable: Ollama o vLLM 0.34.0, elegido con `MOTOR_LOCAL` en `.env` (profiles de Compose). Los alias `local/<rol>` no cambian.
- Variables `LOCAL_MODELO_*` y `LOCAL_URL_*` en lugar de `OLLAMA_MODELO_*`.
- Ejemplo de vLLM para GPU Blackwell de consumo (AWQ con `awq_marlin` y atención `TRITON_ATTN`).
- Prueba de humo del modo local: `make prueba-local`.

## 0.1.0 · 9 de diciembre de 2026

Primera versión (fase 1). Sustituye a `ollama-environment`.

- Pasarela LiteLLM 1.111.0 con modos `local` y `simulado` y alias `<modo>/<rol>`.
- Políticas `anonimizar` y `bloquear-secretos` como guardrails de Presidio a nivel de modelo.
- Analizador de Presidio 2.2.362 en español con reconocedores de NIF, NIE, CIF, IBAN, tarjeta, teléfono y secretos.
- Proveedor simulado y evaluación de fugas con corpus sintético (`make prueba-anonimizacion`).
- Red interna sin salida a internet; solo la pasarela publicada en `127.0.0.1`.
