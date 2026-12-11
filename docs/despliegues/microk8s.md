# Despliegue con MicroK8s

**Estado: previsto, no implementado.** `despliegue/microk8s/` está reservado
para los manifiestos y ajustes del despliegue. No hay todavía una instalación
reproducible ni pruebas de aceptación para Kubernetes.

La intención es desplegar la misma plataforma y ejecutar los mismos escenarios,
sin duplicar su lógica. El diseño deberá cubrir:

- publicación solo local de la pasarela;
- políticas de red que limiten la salida de los servicios;
- gestión de secretos fuera del repositorio;
- ejecución de evaluadores como Jobs;
- soporte opcional de GPU para Ollama o vLLM.

La arquitectura conceptual está en
[Arquitectura](../arquitectura.md#despliegue-objetivo-microk8s). Esos puntos no
deben interpretarse como decisiones de implementación ya tomadas.
