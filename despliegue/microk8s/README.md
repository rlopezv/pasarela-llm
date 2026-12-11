# Despliegue en MicroK8s

Este directorio está reservado para los manifiestos y ajustes del despliegue en
MicroK8s. Todavía no hay un despliegue implementado.

La intención es que MicroK8s reutilice los componentes y escenarios de
`plataforma/`, sin duplicar la lógica de la pasarela ni las pruebas de cada caso
de uso. El diseño deberá respetar los límites de red, publicación local de
puertos y gestión de secretos definidos en la especificación.
