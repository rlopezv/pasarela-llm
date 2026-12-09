# SPDX-License-Identifier: EUPL-1.2
GPU ?= 1
COMPOSE := docker compose -f compose.yaml $(if $(filter 1,$(GPU)),-f compose.gpu.yaml)

.PHONY: ayuda arrancar parar estado registros prueba corpus comprobar limpiar

ayuda:            ## Muestra esta ayuda
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

.env:
	@echo "Falta .env: cp .env.example .env y edítalo" && exit 1

arrancar: .env    ## Construye y arranca la pasarela (GPU=0 para solo CPU)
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

corpus:           ## Regenera el corpus sintético
	python3 evaluacion/generar_corpus.py > evaluacion/corpus.jsonl

comprobar:        ## Comprobaciones rápidas sin levantar servicios: sintaxis y configuración
	python3 -m py_compile simulador/simulador.py evaluacion/*.py
	$(COMPOSE) config --quiet

limpiar:          ## Para y borra volúmenes (incluidos los modelos descargados)
	$(COMPOSE) down -v
