# LiteLLM como pasarela

> **Estado: notas de investigación, no especificación.** Las capacidades y
> límites dependen de la versión y pueden cambiar. Esta revisión se consultó el
> 11 de diciembre de 2026; el repositorio fija LiteLLM `v1.111.0`. Antes de
> adoptar una función, comprobar que existe y funciona en esa versión y en la
> edición que se pretende usar.

## SDK y proxy son formas de uso distintas

LiteLLM ofrece una biblioteca Python (SDK) y un servidor proxy/gateway
autoalojado. El SDK unifica llamadas que hace una aplicación; el proxy ofrece
un endpoint común a varios clientes y centraliza configuración y controles.
Este repositorio utiliza **el proxy**, configurado en
`plataforma/pasarela/config.yaml`; no importa el SDK de LiteLLM desde las
aplicaciones.

La guía de DataCamp es una introducción útil al uso general y a las llamadas
desde el SDK. Para entender el proxy y sus capacidades avanzadas, consultar
también la documentación oficial de LiteLLM.

## Pasarela, herramientas y orquestación

Una pasarela puede centralizar el acceso a modelos, credenciales, enrutamiento,
límites y observabilidad. Eso no significa que la pasarela sea automáticamente
un motor general de workflows o de RAG.

Conviene distinguir estas piezas:

1. **Pasarela de modelos:** recibe la petición del cliente y la enruta a un
   modelo/proveedor aplicando la configuración común.
2. **Herramientas:** el modelo puede solicitar una herramienta mediante
   *function calling* o MCP. LiteLLM documenta un gateway MCP que registra
   servidores y aplica permisos; algunos flujos pueden ejecutar herramientas
   y devolver el resultado al modelo.
3. **Orquestación de una aplicación:** decide los pasos de un flujo, por
   ejemplo buscar documentos, recuperar resultados de una base vectorial,
   reranquearlos, construir contexto, llamar al modelo y validar la respuesta.
   Esa lógica puede vivir en la aplicación, en un servidor de herramientas o
   en una plataforma de workflows. No hay que asumir que se obtiene por
   desplegar solo el proxy.

La búsqueda web, el acceso a una base vectorial y el coste asociado a esos
servicios deben evaluarse explícitamente. Que LiteLLM registre el coste de una
llamada al modelo no demuestra que conozca también el coste de una búsqueda o
de una consulta a un servicio externo.

## Posibles líneas de evaluación

| Línea | Qué investigar o medir | Estado en este repositorio |
|---|---|---|
| Enrutamiento entre modelos/proveedores | Selección, fallbacks, reintentos y comportamiento ante errores | No evaluado de forma general |
| Gobernanza | Claves virtuales, equipos, permisos, límites y presupuestos; persistencia y dependencias operativas | Postgres y UI para estado, claves, presupuestos y gasto integrados; gobernanza avanzada no evaluada como escenario |
| Observabilidad | Latencia, tokens, costes, errores y política de retención de trazas | La configuración actual desactiva el registro del texto; no hay escenario de observabilidad |
| Herramientas y MCP | Autorización, ciclo de vida de llamadas, streaming, errores y qué se reenvía a cada servidor | No evaluado |
| RAG | Recuperación, ranking, construcción de contexto y calidad de respuesta de extremo a extremo | No implementado; requeriría componentes y un escenario propios |
| Integración en flujos | Clientes, agentes y workflows que usan el endpoint del proxy | Parcial / pendiente en `ROADMAP.md` |

Antes de ampliar la gobernanza, verificar además qué funciones están
disponibles en la edición comunitaria y cuáles requieren LiteLLM Enterprise.
Por ejemplo, la documentación distingue controles por clave/equipo de los
guardrails disponibles en la edición comunitaria.

## Relación con esta plataforma

La plataforma organiza capacidades como escenarios medibles y despliegues
intercambiables. LiteLLM es el componente de pasarela elegido para la
implementación actual, no el límite de lo que puede estudiar el laboratorio.

- El escenario implementado es [privacidad y anonimización](../escenarios/privacidad.md).
- La arquitectura de despliegue actual está en
  [Arquitectura](../arquitectura.md).
- Las capacidades que se decida implementar deben convertirse en requisitos
  verificables en la especificación correspondiente y anotarse en la hoja de
  ruta.
- No guardar claves, prompts ni datos reales como ejemplos de configuración o
  corpus.

## Referencias

- [DataCamp: LiteLLM, guía con ejemplos prácticos (español)](https://www.datacamp.com/es/tutorial/litellm): introducción general, especialmente al SDK.
- [LiteLLM: AI Gateway](https://docs.litellm.ai/docs/simple_proxy): concepto y funciones del proxy.
- [LiteLLM: claves virtuales](https://docs.litellm.ai/docs/proxy/virtual_keys): acceso y control de claves.
- [LiteLLM: presupuestos y límites](https://docs.litellm.ai/docs/proxy/budgets): presupuestos por ámbito.
- [LiteLLM: MCP Gateway](https://docs.litellm.ai/docs/mcp): configuración del gateway MCP.
- [LiteLLM: uso de herramientas MCP](https://docs.litellm.ai/docs/mcp_usage): interacción con herramientas en peticiones al modelo.
- [LiteLLM: control de acceso MCP](https://docs.litellm.ai/docs/proxy/access_management/mcp): permisos por equipo y clave.

Las páginas oficiales describen el producto actual; no sustituyen pruebas con
la versión fijada por el repositorio.
