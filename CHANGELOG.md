# Cambios

## 0.1.0 · 9 de diciembre de 2026

Primera versión (fase 1). Sustituye a `ollama-environment`.

- Pasarela LiteLLM 1.111.0 con modos `local` y `simulado` y alias `<modo>/<rol>`.
- Políticas `anonimizar` y `bloquear-secretos` como guardrails de Presidio a nivel de modelo.
- Analizador de Presidio 2.2.362 en español con reconocedores de NIF, NIE, CIF, IBAN, tarjeta, teléfono y secretos.
- Proveedor simulado y evaluación de fugas con corpus sintético (`make prueba`).
- Red interna sin salida a internet; solo la pasarela publicada en `127.0.0.1`.
