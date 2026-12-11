# Escenario: privacidad y anonimización

Este es el primer escenario implementado en la plataforma. Prueba las políticas
de datos asociadas a los modelos y mide qué contenido recibe un proveedor
simulado. Usa únicamente datos sintéticos.

## Políticas actuales

- **Sin protección:** línea base para verificar que el evaluador detecta fugas.
- **Pública:** seudonimiza identificadores, datos personales y referencias; los
  secretos se bloquean.
- **Corporativa:** bloquea secretos, pero permite los demás datos en esta fase.

Presidio analiza el texto en español. Los guardrails se asocian a modelos en la
configuración de LiteLLM, no a opciones que el cliente pueda retirar.

## Evaluación

`make prueba-anonimizacion` envía el corpus sintético
(`plataforma/escenarios/privacidad/evaluacion/corpus.jsonl`) por cada política
simulada y comprueba qué recibió el proveedor. El informe muestra fugas por
categoría, bloqueos, restauración de respuestas y comprobaciones de política.

El corpus se puede regenerar con `make corpus`. Se genera de forma reproducible
a partir de una semilla y usa identificadores sintéticos con dígitos de control.

Resultado de referencia: [fase 1](../resultados/2026-12-09-fase1.md). En esa
medición, la política pública evitó que llegaran identificadores validables,
correos y teléfonos, y bloqueó secretos. Se escapó una localidad de ocho porque
el modelo estadístico no la reconoció.

## Límites

- La evaluación mide fugas y cumplimiento de políticas, no la calidad de las
  respuestas del modelo.
- El modo corporativo simulado no valida condiciones contractuales.
- La detección estadística de nombres y lugares puede producir falsos positivos
  o fugas; el umbral aceptable está pendiente.
- No se evalúan todavía categorías especiales ni cuasi-identificadores.

Los aprendizajes y criterios de aceptación están en la
[especificación](../especificacion.md).

## Aprendizajes técnicos

- Al restaurar las respuestas, `presidio_filter_scope` debe ser `input`.
  Con `both`, LiteLLM restaura los datos y luego vuelve a enmascararlos.
- Los marcadores (`<PERSON_1>`, `<ES_NIF_2>`) se numeran por petición, no por
  conversación. El cliente reenvía el historial completo en cada turno.
- El detector de correos valida el dominio de primer nivel; por eso el corpus
  usa `example.com`, `example.org` y `example.net`, no dominios `.example` o
  `.test`.
- El reconocedor telefónico de Presidio no cubre el formato español sin
  prefijo (`612 345 678`); se añadió un patrón propio.
- spaCy puede clasificar palabras que no son lugares como ubicaciones. Es un
  falso positivo que altera el texto, aunque no filtre datos.
