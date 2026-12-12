# SPDX-License-Identifier: EUPL-1.2
GPU ?= 1
MOTOR ?= $(or $(shell sed -n 's/^MOTOR_LOCAL=//p' .env 2>/dev/null),ollama)
COMPOSE := docker compose --project-directory . -f despliegue/docker/compose.yaml $(if $(filter 1,$(GPU)),-f despliegue/docker/compose.gpu.yaml) --profile $(MOTOR)

.PHONY: ayuda arrancar parar estado registros prueba-anonimizacion prueba-local corpus comprobar limpiar

ayuda:            ## Muestra esta ayuda
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-13s %s\n", $$1, $$2}'

.env:
	@echo "Falta .env: cp .env.example .env y edítalo" && exit 1

arrancar: .env    ## Construye y arranca (motor de MOTOR_LOCAL en .env; GPU=0 para solo CPU)
	$(COMPOSE) up -d --build

parar:            ## Para todos los servicios
	$(COMPOSE) down

estado:           ## Estado de los servicios
	$(COMPOSE) ps

registros:        ## Registros de la pasarela
	$(COMPOSE) logs -f litellm

prueba-anonimizacion: .env ## Evalúa las políticas de privacidad contra el proveedor simulado
	$(COMPOSE) --profile privacidad up -d --build --wait litellm presidio-analizador presidio-anonimizador simulador
	$(COMPOSE) --profile privacidad run --rm evaluacion

prueba-local: .env ## Prueba de humo del modo local: cada local/<rol> responde
	$(COMPOSE) up -d --build --wait litellm $(MOTOR)
	$(if $(filter ollama,$(MOTOR)),$(COMPOSE) run --rm ollama-descarga)
	$(COMPOSE) --profile privacidad build simulador
	$(COMPOSE) run --rm --entrypoint python evaluacion humo_local.py

corpus:           ## Regenera el corpus sintético
	python3 plataforma/escenarios/privacidad/evaluacion/generar_corpus.py > plataforma/escenarios/privacidad/evaluacion/corpus.jsonl

comprobar:        ## Comprobaciones rápidas sin levantar servicios: sintaxis y configuración
	python3 -m py_compile plataforma/simuladores/proveedor/simulador.py plataforma/escenarios/privacidad/evaluacion/*.py
	docker compose --project-directory . -f despliegue/docker/compose.yaml -f despliegue/docker/compose.gpu.yaml --profile ollama config --quiet
	docker compose --project-directory . -f despliegue/docker/compose.yaml -f despliegue/docker/compose.gpu.yaml --profile vllm config --quiet
	@echo "Comprobaciones superadas."

limpiar:          ## Para y borra volúmenes (incluidos los modelos descargados)
	$(COMPOSE) down -v
