.DEFAULT_GOAL := help
SHELL := /bin/bash

API := api
WEB := web

help: ## lista os comandos
	@grep -hE '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

install: ## instala dependências da api e do web
	cd $(API) && uv sync --all-extras
	cd $(WEB) && pnpm install

db-up: ## sobe o postgres local
	docker compose up -d db

db-down: ## derruba o postgres local
	docker compose down

dev: ## sobe api (:8000) e web (:5173)
	@trap 'kill 0' EXIT; \
	( cd $(API) && uv run uvicorn orbita.main:app --reload --port 8000 ) & \
	( cd $(WEB) && pnpm dev ) & \
	wait

dev-api: ## sobe só a api
	cd $(API) && uv run uvicorn orbita.main:app --reload --port 8000

dev-api-docker: ## sobe a api em container (resolve o PDF no Windows/macOS)
	docker compose up --build api

dev-web: ## sobe só o web
	cd $(WEB) && pnpm dev

migrate: ## aplica as migrações
	cd $(API) && uv run alembic upgrade head

migration: ## cria uma migração: make migration m="mensagem"
	cd $(API) && uv run alembic revision --autogenerate -m "$(m)"

seed: ## popula catálogos e planos
	cd $(API) && uv run python -m orbita.seed

secret: ## gera uma chave para FIELD_ENCRYPTION_KEY
	@python3 -c "import base64,os;print(base64.b64encode(os.urandom(32)).decode())"

openapi: ## escreve o openapi.json da api
	cd $(API) && uv run python -m orbita.openapi_dump

gen-api: openapi ## regenera o client do front
	cd $(WEB) && pnpm gen:api

check-api: ## lint, tipos e testes do backend
	cd $(API) && uv run ruff check . && uv run ruff format --check . && uv run mypy src && uv run pytest -q

check-web: ## lint, tipos e testes do front
	cd $(WEB) && pnpm lint && pnpm typecheck && pnpm test -- --run

check-gen: ## falha se o client gerado estiver desatualizado
	@$(MAKE) gen-api
	@git diff --exit-code -- $(WEB)/src/shared/api/generated $(API)/openapi.json \
		|| (echo "client gerado desatualizado: rode make gen-api e commite" && exit 1)

check: check-api check-web check-gen ## tudo

new-module: ## cria um módulo no backend: make new-module name=x
	@python3 scripts/new_module.py $(name)

new-feature: ## cria uma feature no front: make new-feature name=x
	@python3 scripts/new_feature.py $(name)

.PHONY: help install db-up db-down dev dev-api dev-api-docker dev-web migrate migration seed secret \
        openapi gen-api check-api check-web check-gen check new-module new-feature
