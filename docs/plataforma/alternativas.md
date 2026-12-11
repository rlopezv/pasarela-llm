# Alternativas de pasarela LLM

> **Lista exploratoria, no comparativa verificada ni recomendación.** Se
> registran opciones mencionadas durante la investigación. Funciones, licencias,
> nombres y límites de edición cambian: verificar la documentación y el código
> del proyecto antes de comparar o elegir.

## Candidatas

| Proyecto | Por qué se ha apuntado | Qué verificar |
|---|---|---|
| [Bifrost](https://github.com/maximhq/bifrost) (Maxim AI) | Gateway autoalojable; documenta claves virtuales, presupuestos, límites y control de herramientas MCP. Está implementado en Go. | Licencia y límites de la edición abierta; rendimiento medido con la misma carga que las demás opciones; almacenamiento y despliegue local. No asumir que estar escrito en Go garantiza menor latencia en este uso. |
| [Portkey AI Gateway](https://github.com/portkey-ai/rubeus) | Gateway con routing y guardrails; la documentación actual también usa el nombre Prisma AIRS AI Gateway para partes del producto. | Qué piezas son open source, qué guardrails o controles requieren servicio/plan comercial, y dónde se procesan y retienen las trazas. |
| [Helicone](https://github.com/Helicone/helicone) | Gateway compatible con APIs habituales, con foco también en observabilidad y depuración. | Diferencias entre gateway autoalojado y servicio gestionado, almacenamiento de prompts/trazas, opciones de routing y dependencias externas. |
| [Agent Router](https://theagentrouter.ai/) (antes Envoy AI Gateway) | Opción basada en Envoy y orientada a tráfico de modelos y herramientas; relevante para despliegues Kubernetes/Envoy. | Requisitos del plano de control/datos, experiencia local en MicroK8s, madurez de MCP y políticas necesarias para el laboratorio. |
| [Kong AI Gateway](https://developer.konghq.com/ai-gateway/) | Opción a considerar cuando ya se opera Kong; ofrece conceptos y despliegues ligados a su ecosistema de gateway. | Qué topologías son autoalojadas, qué depende de Konnect o de planes comerciales, y coste operativo frente a una pasarela dedicada. |
| [MLflow AI Gateway](https://mlflow.org/docs/latest/genai/governance/ai-gateway/) | Puede interesar si el entorno ya usa MLflow para tracking, evaluación y gestión de modelos. | Dependencias del servidor/almacén MLflow, alcance del proxy frente a la orquestación de workflows y adecuación a un despliegue local mínimo. |

## Criterios para una futura comparación

Usar los mismos casos y requisitos para todas las opciones:

- autoalojamiento, funcionamiento sin salida a internet y publicación solo en
  loopback;
- API compatible con los clientes que se quieren probar;
- routing, retries, fallbacks y comportamiento ante errores;
- permisos, claves, presupuestos y rate limits, incluyendo dependencia de
  bases de datos o licencias;
- guardrails y control efectivo de datos de entrada/salida;
- MCP y herramientas: autorización, ejecución, streaming y trazabilidad;
- integración con búsqueda/RAG, distinguiendo proxy de orquestación;
- registro de prompts, retención, redacción y exportación de métricas;
- latencia, rendimiento, uso de recursos, mantenimiento y complejidad de
  despliegue;
- licencia y coste total de la edición que realmente incluye las funciones
  necesarias.

Las afirmaciones de rendimiento o popularidad no se consideran evidencia sin
una fuente primaria y una prueba reproducible propia.

## Referencias consultadas

- [Bifrost: documentación](https://docs.getbifrost.ai/overview)
- [Bifrost: claves virtuales](https://docs.getbifrost.ai/features/governance/virtual-keys)
- [Portkey: documentación del AI Gateway](https://docs.portkey.ai/docs/product/ai-gateway)
- [Portkey: código del gateway](https://github.com/portkey-ai/rubeus)
- [Helicone: documentación del AI Gateway](https://docs.helicone.ai/gateway/overview)
- [Agent Router: documentación](https://theagentrouter.ai/docs)
- [Anuncio del cambio de nombre de Envoy AI Gateway a Agent Router](https://aigateway.envoyproxy.io/blog/envoy-ai-gateway-is-now-agent-router)
- [Kong: documentación del AI Gateway](https://developer.konghq.com/ai-gateway/)
- [MLflow: documentación del AI Gateway](https://mlflow.org/docs/latest/genai/governance/ai-gateway/)
