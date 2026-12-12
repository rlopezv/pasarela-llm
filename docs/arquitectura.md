# Arquitectura

La plataforma separa tres responsabilidades:

- **Plataforma común:** LiteLLM como pasarela, proveedores/motores, simuladores
  y configuración reutilizable.
- **Escenarios:** políticas, corpus y evaluadores específicos. El escenario
  implementado actualmente es privacidad y anonimización.
- **Despliegue:** definición de cómo ejecutar los componentes. Docker Compose
  está implementado; MicroK8s está previsto.

Los clientes usan alias estables `<modo>/<rol>`. La configuración de la
pasarela decide el destino y los controles, en lugar de delegar esa decisión al
cliente.

## Componentes comunes y escenario actual

```mermaid
flowchart LR
  C[Clientes<br/>OpenCode · scripts · pruebas] -->|API compatible OpenAI| L[LiteLLM]
  L -->|local/*| M[Motor local<br/>Ollama o vLLM]
  L -->|simulado/*| S[Proveedor simulado]
  E[Evaluador del escenario<br/>privacidad] -->|peticiones de prueba| L
  E -->|consulta de lo recibido| S
  L -. guardrail del escenario .-> P[Presidio<br/>analizador y anonimizador]
  L -. futuro .-> X[Otros escenarios<br/>calidad · rendimiento · flujos]
```

En la configuración actual, los guardrails de anonimización están asociados a
los alias simulados que se usan para probar las políticas. Presidio solo
participa en los modelos a los que se asigna un guardrail.

## Despliegue actual: Docker Compose

```mermaid
flowchart TB
  Host[Host] -->|127.0.0.1:4000| GW[LiteLLM<br/>pasarela]

  subgraph netin["Red interna · sin salida a internet"]
    PA[Presidio Analyzer]
    PZ[Presidio Anonymizer]
    SIM[Proveedor simulado]
    DB[Postgres<br/>estado y gasto de LiteLLM]
  end

  LOCAL[Ollama o vLLM]
  TEST[Evaluador<br/>perfil privacidad]
  DB --> VOL[(Volumen persistente)]
  GW -->|claves · presupuestos · gasto| DB
  GW --> PA
  GW --> PZ
  GW --> SIM
  GW --> LOCAL
  TEST --> GW
  TEST --> SIM
  FUT[Proveedores externos<br/>fase futura]
  GW -. solo cuando se habiliten .-> FUT
  LOCAL -. descarga de modelos .-> Modelos[Ollama / Hugging Face]
```

El único puerto publicado está ligado a `127.0.0.1`; Postgres no publica ninguno
y solo se conecta a la red interna. Su volumen conserva el estado de LiteLLM.
La red interna no tiene salida; la pasarela y el motor local también se conectan
a una segunda red con salida. Los proveedores comerciales aún no están
configurados. Presidio, el proveedor simulado y el evaluador pertenecen al
perfil opcional `privacidad`; el arranque normal de la pasarela no los inicia.

## Despliegue objetivo: MicroK8s

**Este diagrama es una vista conceptual, no una arquitectura ya desplegable.**
Los manifiestos, el diseño de red y la gestión de secretos para MicroK8s están
pendientes.

```mermaid
flowchart TB
  Client[Cliente local] -->|acceso local pendiente de definir| SVC[Service de LiteLLM]

  subgraph K8s["MicroK8s · diseño objetivo"]
    SVC --> GW[Deployment LiteLLM]
    GW --> PRES[Servicios Presidio<br/>si el escenario los requiere]
    GW --> SIM[Proveedor simulado]
    GW --> LOCAL[Motor local<br/>opcional]
    TEST[Job de evaluación<br/>por escenario] --> SVC
    GW -. salida externa controlada .-> EGRESS[Egreso de pasarela<br/>por diseñar]
  end

  PLAT[Componentes de plataforma] -. desplegados mediante .-> K8s
  SCEN[Escenario de privacidad<br/>o futuros escenarios] -. configura pruebas .-> TEST
```

Al implementar MicroK8s habrá que concretar, entre otros puntos, cómo mantener
el acceso local, aplicar políticas de red equivalentes a Compose, inyectar
secretos sin versionarlos y habilitar GPU para los motores que la necesiten.
