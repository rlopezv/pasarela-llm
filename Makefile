# SPDX-License-Identifier: EUPL-1.2
GPU ?= 1
MOTOR ?= $(or $(shell sed -n 's/^MOTOR_LOCAL=//p' .env 2>/dev/null),ollama)
COMPOSE := docker compose -f compose.yaml $(if $(filter 1,$(GPU)),-f compose.gpu.yaml) --profile $(MOTOR)

.PHONY: ayuda arrancar parar estado registros prueba prueba-local corpus comprobar limpiar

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

prueba: .env      ## Evaluación de fugas contra el proveedor simulado (falla si no se cumple la política)
	$(COMPOSE) up -d --build --wait litellm
	$(COMPOSE) run --rm evaluacion

prueba-local: .env ## Prueba de humo del modo local: cada local/<rol> responde
	$(COMPOSE) up -d --build --wait
	$(COMPOSE) run --rm --entrypoint python evaluacion humo_local.py

corpus:           ## Regenera el corpus sintético
	python3 evaluacion/generar_corpus.py > evaluacion/corpus.jsonl

comprobar:        ## Comprobaciones rápidas sin levantar servicios: sintaxis y configuración
	python3 -m py_compile simulador/simulador.py evaluacion/*.py
	docker compose -f compose.yaml -f compose.gpu.yaml --profile ollama config --quiet
	docker compose -f compose.yaml -f compose.gpu.yaml --profile vllm config --quiet

limpiar:          ## Para y borra volúmenes (incluidos los modelos descargados)
	$(COMPOSE) down -v
