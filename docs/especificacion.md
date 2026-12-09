# Especificación: Pasarela LLM

| Estado | Responsable | Revisada por | Fecha |
|---|---|---|---|
| borrador | Ramón López Viana | — | 9 de diciembre de 2026 |

Sigue la [plantilla de especificación](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/plantillas/especificacion.md) de la guía.

## Qué y por qué

Una persona u organización accede a modelos de IA por vías distintas: modelos propios, contratos de empresa, suscripciones o claves personales y servicios gratuitos. Cada vía tiene un riesgo distinto para los datos. La pasarela da un único punto de acceso que aplica a cada vía su política de datos, de forma que el cliente no pueda saltársela. El laboratorio permite medir si esas políticas funcionan antes de confiar en ellas.

## Criterios de aceptación

**Modos y roles**

- CA-1: Cada modelo se pide como `<modo>/<rol>`, con modo `local`, `corporativo`, `suscripcion`, `publico` o `simulado`, y rol `razonamiento`, `implementacion`, `revision` o `ligero`.
- CA-2: La política de datos de un modo se aplica siempre que se pide un modelo de ese modo, aunque el cliente intente desactivarla en la petición.
- CA-3: Cambiar el modelo que hay detrás de un `<modo>/<rol>`, o el motor local (Ollama o vLLM), solo requiere tocar la configuración de la pasarela, no la de los clientes.
- CA-3b: `make prueba-local` comprueba que cada `local/<rol>` responde, con cualquiera de los dos motores.

**Políticas de datos**

- CA-4: Modos `suscripcion` y `publico`: ningún identificador con dígito de control (DNI, NIE, CIF, IBAN, tarjeta), correo ni teléfono llega al proveedor.
- CA-5: Modos `suscripcion`, `publico` y `corporativo`: una petición con un secreto (clave privada, token de proveedor, contraseña asignada) se bloquea y no llega al proveedor.
- CA-6: Cuando se seudonimiza, el cliente recibe la respuesta con los datos restaurados, también en respuestas por *streaming*.
- CA-7: Un texto sin datos personales pasa sin bloqueo y sin cambios.
- CA-8: Los registros de la pasarela no guardan el texto de las peticiones ni de las respuestas.

**Red**

- CA-9: Solo la pasarela tiene salida a internet hacia proveedores; los demás servicios no la tienen (salvo el motor local, para descargar modelos).
- CA-10: Solo la pasarela se publica, y solo en `127.0.0.1`.

**Laboratorio**

- CA-11: `make prueba` mide las fugas por categoría y política contra el proveedor simulado y falla si no se cumplen CA-4, CA-5, CA-6 y CA-7.
- CA-12: El corpus es sintético y reproducible a partir de una semilla; los identificadores tienen dígito de control válido.

**Límites de uso** (fase 2)

- CA-13: Las claves de los modos `corporativo`, `suscripcion` (con clave API) y `publico` tienen presupuesto o límite de peticiones; las de planes de suscripción, límite de peticiones o tokens.

## Fuera de alcance

- Chat web de los proveedores (gratuito o de pago): no pasa por la pasarela. Ver la mesa de anonimización.
- Validar las condiciones contractuales del modo corporativo.
- Detección de categorías especiales (salud, ideología…) y de cuasi-identificadores en la fase 1.
- Uso compartido de una suscripción personal entre varias personas: lo prohíben las condiciones de los proveedores.

## Referencias

- [Ficha de anonimización de consultas a modelos públicos](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/fichas/anonimizacion.md): controles G1 (salida solo por pasarela), G2 (recall por categoría) y G3 (trazas sin datos en claro).
- [Ejemplo de marco de desarrollo con OpenCode](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/ejemplos/opencode/marco.md): roles de modelo y matriz de tipos de acceso.

## Preguntas abiertas

- ¿Se aplican los guardrails al tráfico de los planes de suscripción (`chatgpt/` y Claude Code)? La documentación de LiteLLM dice que los controles disponibles dependen de la integración. Se comprueba en la fase 2.
- Umbral aceptable de fugas para nombres y lugares, que dependen de un modelo estadístico y no de un patrón.
