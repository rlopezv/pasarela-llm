# Especificación: plataforma y escenario de privacidad

| Estado | Responsable | Revisada por | Fecha |
|---|---|---|---|
| borrador | Ramón López Viana | — | 12 de diciembre de 2026 |

Sigue la [plantilla de especificación](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/plantillas/especificacion.md) de la guía.

## Alcance

Esta especificación recoge los requisitos de la pasarela común que necesita el
laboratorio y del primer escenario implementado: privacidad y anonimización.
Los criterios de privacidad solo se aplican al escenario que los implementa;
no se presuponen para futuros escenarios.

Docker Compose es el despliegue actual. Las instrucciones para preparar el
entorno están organizadas por runtime en
[`docs/despliegues/entornos/`](despliegues/entornos/README.md). Ollama y vLLM
se han validado con GPU en WSL2 en una RTX 5060 Ti de 16 GB; no se infiere
compatibilidad con otras GPU o entornos.

La [investigación de LiteLLM](plataforma/litellm.md) y la lista de
[alternativas](plataforma/alternativas.md) son material de contexto, no
requisitos aprobados ni decisiones de producto. Las capacidades futuras
requieren criterios propios antes de implementarse.

## Criterios de aceptación

### Plataforma base

- CA-1: Los modelos de esta integración se piden como `<modo>/<rol>`, con modo
  `local`, `corporativo`, `suscripcion`, `publico` o `simulado`, y rol
  `razonamiento`, `implementacion`, `revision` o `ligero`.
- CA-3: Cambiar el modelo detrás de un `<modo>/<rol>` o el motor local (Ollama
  o vLLM) solo requiere cambiar la configuración de la pasarela, no la de los
  clientes.
- CA-3b: `make prueba-local` comprueba que cada `local/<rol>` responde con
  cualquiera de los motores.
- CA-3c: El despliegue base con Docker Compose arranca la pasarela y el motor
  local seleccionado sin habilitar el perfil `privacidad` ni arrancar Presidio,
  el proveedor simulado o el evaluador. La guía permite comprobar el recorrido
  completo descargando un modelo pequeño fijado por etiqueta y enviando una
  petición a `local/ligero`.

**Decisión vigente del despliegue local:** Ollama es el motor predeterminado
para desarrollo y uso interactivo; vLLM sigue siendo una alternativa
intercambiable y validada. Esta preferencia responde al uso previsto, no a una
comparación concluyente de rendimiento o consumo. La
[justificación y sus límites](despliegues/seleccion-motor-local.md) detallan la
decisión y las pruebas disponibles.

- CA-8: Los registros de la pasarela no guardan el texto de las peticiones ni
  de las respuestas.
- CA-9: Solo la pasarela tiene salida a internet hacia proveedores; los demás
  servicios no la tienen, salvo el motor local para descargar modelos.
- CA-10: Solo la pasarela se publica, y solo en `127.0.0.1`.
- CA-14: La documentación separa requisitos comunes de instrucciones por
  runtime y distingue los entornos probados de los pendientes. No se afirma
  compatibilidad de GPU, CPU o volúmenes sin validarla.
- CA-15: LiteLLM persiste en Postgres el estado necesario para claves virtuales,
  presupuestos y gasto. Postgres usa una imagen Alpine fijada, volumen
  persistente y red interna; no publica puertos. La UI de LiteLLM se accede por
  la pasarela local existente y requiere autenticación.

### Escenario: privacidad y anonimización

- CA-2: La política configurada para un modelo de este escenario se aplica
  aunque el cliente intente desactivarla en la petición.
- CA-4: En los modos `suscripcion` y `publico`, ningún identificador con dígito
  de control (DNI, NIE, CIF, IBAN, tarjeta), correo ni teléfono llega al
  proveedor.
- CA-5: En los modos `suscripcion`, `publico` y `corporativo`, una petición
  con un secreto (clave privada, token de proveedor o contraseña asignada) se
  bloquea y no llega al proveedor.
- CA-6: Cuando se seudonimiza, el cliente recibe la respuesta con los datos
  restaurados, también en respuestas por *streaming*.
- CA-7: Un texto sin datos personales pasa sin bloqueo y sin cambios.
- CA-11: `make prueba-anonimizacion` mide las fugas por categoría y política
  contra el proveedor simulado y falla si no se cumplen CA-4, CA-5, CA-6 y CA-7.
- CA-12: El corpus de evaluación es sintético y reproducible a partir de una
  semilla; los identificadores tienen dígito de control válido.

### Capacidades futuras

- CA-13: En una fase futura, las claves de los modos `corporativo`,
  `suscripcion` (con clave API) y `publico` tendrán presupuesto o límite de
  peticiones; las de planes de suscripción, límite de peticiones o tokens.

CA-13 aún no está implementado. Las funciones de MCP, RAG, búsqueda,
orquestación, gobernanza avanzada y evaluación de calidad tampoco son
requisitos de esta especificación; deben definirse y aprobarse por separado.

## Fuera de alcance

- Orquestar un flujo general de búsqueda, recuperación vectorial, reranking e
  inyección de contexto. La pasarela puede participar en flujos con
  herramientas, pero no se presupone que reemplace a la aplicación o al motor
  de workflows.
- Evaluar la calidad de las respuestas de modelos, más allá de comprobar la
  restauración en el escenario de privacidad.
- Comparar LiteLLM con otras pasarelas; la lista de candidatas es exploratoria.
- Chat web de proveedores (gratuito o de pago): no pasa por la pasarela. Ver
  la mesa de anonimización.
- Validar las condiciones contractuales del modo corporativo.
- Detectar categorías especiales (salud, ideología…) y cuasi-identificadores
  en la fase 1.
- Compartir una suscripción personal entre varias personas; las condiciones de
  los proveedores pueden prohibirlo.

## Referencias

- [Arquitectura](arquitectura.md): componentes y despliegues.
- [Escenario de privacidad](escenarios/privacidad.md): política, corpus,
  evaluación y límites actuales.
- [Entornos de ejecución](despliegues/entornos/README.md): requisitos comunes
  y estado de validación por runtime.
- [Ficha de anonimización de consultas a modelos públicos](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/fichas/anonimizacion.md):
  controles G1 (salida solo por pasarela), G2 (recall por categoría) y G3
  (trazas sin datos en claro).
- [Marco de desarrollo agéntico con OpenCode](https://github.com/rlopezv/guia-flujos-agentes/blob/main/docs/ejemplos/opencode/marco.md):
  roles de modelo y matriz de tipos de acceso.

## Preguntas abiertas

- La evaluación automática actual no demuestra todos los criterios de
  privacidad: no tiene un caso de *streaming* para CA-6 y sus comprobaciones
  explícitas de CA-4 omiten CIF y teléfono, aunque el informe muestra las
  fugas por categoría. Hay que ampliar `make prueba-anonimizacion` antes de
  considerar esos criterios cubiertos automáticamente.
- CA-2 (intento del cliente de desactivar guardrails) se ha comprobado
  manualmente, pero no forma parte de la evaluación automatizada.
- ¿Se aplican los guardrails al tráfico de los planes de suscripción
  (`chatgpt/` y Claude Code)? La documentación de LiteLLM indica que los
  controles dependen de la integración; comprobarlo antes de habilitar esos
  modos.
- ¿Qué umbral de fugas y falsos positivos es aceptable para nombres y lugares,
  que dependen de un modelo estadístico y no de un patrón?
- ¿Dónde debe vivir la orquestación de búsqueda/RAG y cómo se atribuye el coste
  de herramientas externas además del coste de inferencia?
